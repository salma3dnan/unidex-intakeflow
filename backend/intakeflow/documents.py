"""Private student document storage (M11, Phase 6).

Uploads are OFF unless DOCUMENT_UPLOADS_ENABLED=true. They must stay off on the current free staging: there is no private
object storage there, and only synthetic data may be used. This module implements and tests the secure handling so that a
real backend can be plugged in later:

* bytes are encrypted (Fernet: AES-128-CBC + HMAC-SHA256) before they touch storage, under a random key name;
* storage lives outside the web root and the repository; production refuses the local backend (object storage required);
* only PDF/JPEG/PNG verified by magic bytes, at most 10 MB; the SHA-256 of the plaintext is recorded;
* a student sees only their own documents; staff see a student's documents only as admin or as the assigned case owner;
* every upload, download, denial and deletion is written to audit_events; deletion removes the ciphertext (crypto-shred)
  and records a DeletionLog entry without personal data.
"""
from __future__ import annotations

import hashlib
import os
import secrets
from pathlib import Path

from fastapi import Depends, HTTPException, Query, Request
from fastapi.responses import Response
from sqlalchemy import select

from . import audit_log
from .models import Case, DeletionLog, StudentAccount, StudentDocument, utc_now

MAX_BYTES = 10 * 1024 * 1024
TYPES = {'passport', 'transcript', 'certificate', 'english_test', 'photo', 'offer_letter', 'other'}
MAGIC = [(b'%PDF-', 'application/pdf'), (b'\xff\xd8\xff', 'image/jpeg'), (b'\x89PNG\r\n\x1a\n', 'image/png')]
ROOT = Path(__file__).resolve().parents[2]


class DocumentConfigError(RuntimeError):
    pass


def enabled() -> bool:
    return (os.getenv('DOCUMENT_UPLOADS_ENABLED') or '').strip().lower() == 'true'


class LocalEncryptedStorage:
    """Development/test backend. Directory must be outside the repository and the web root."""

    def __init__(self, directory: str, key: str):
        from cryptography.fernet import Fernet
        d = Path(directory).resolve()
        if d == ROOT or ROOT in d.parents:
            raise DocumentConfigError('DOCUMENT_STORAGE_DIR must be outside the application and repository folder')
        d.mkdir(parents=True, exist_ok=True)
        os.chmod(d, 0o700)
        self.dir, self.f = d, Fernet(key.encode() if isinstance(key, str) else key)

    def _path(self, k: str) -> Path:
        if not (len(k) == 32 and all(c in '0123456789abcdef' for c in k)):
            raise ValueError('bad storage key')
        return self.dir / k[:2] / k

    def put(self, k: str, data: bytes) -> None:
        p = self._path(k); p.parent.mkdir(exist_ok=True)
        tmp = p.with_suffix('.tmp'); tmp.write_bytes(self.f.encrypt(data)); os.chmod(tmp, 0o600); tmp.replace(p)

    def get(self, k: str) -> bytes:
        return self.f.decrypt(self._path(k).read_bytes())

    def delete(self, k: str) -> None:
        p = self._path(k)
        if p.exists():
            p.unlink()


def storage_from_env(production: bool) -> LocalEncryptedStorage | None:
    if not enabled():
        return None
    backend = (os.getenv('DOCUMENT_STORAGE') or 'local_encrypted').strip()
    if backend != 'local_encrypted':
        raise DocumentConfigError(f'DOCUMENT_STORAGE={backend!r} is not implemented')
    if production:
        raise DocumentConfigError('Document uploads in production need private object storage with backups; the local backend is refused')
    key, directory = os.getenv('DOCUMENT_ENCRYPTION_KEY'), os.getenv('DOCUMENT_STORAGE_DIR')
    if not key or not directory:
        raise DocumentConfigError('DOCUMENT_ENCRYPTION_KEY and DOCUMENT_STORAGE_DIR are required when uploads are enabled')
    return LocalEncryptedStorage(directory, key)


def sniff(data: bytes) -> str | None:
    return next((ct for sig, ct in MAGIC if data.startswith(sig)), None)


def view(d: StudentDocument) -> dict:
    return {'id': d.id, 'doc_type': d.doc_type, 'content_type': d.content_type, 'size_bytes': d.size_bytes,
            'sha256': d.sha256, 'created_at': d.created_at.isoformat(), 'uploaded_by': d.uploaded_by_kind}


def register(app, settings, get_session, get_user, check_csrf, student_auth, student_csrf):
    store = storage_from_env(settings.is_production)
    app.state.document_store = store

    def need():
        if store is None:
            raise HTTPException(503, 'Document uploads are disabled on this server')
        return store

    def staff_can(session, user, student: StudentAccount) -> bool:
        if user.role == 'admin':
            return True
        if not student.case_id:
            return False
        case = session.get(Case, student.case_id)
        return bool(case and case.assigned_staff_id == user.id)

    def save(session, request_body: bytes, doc_type: str, student: StudentAccount, kind: str, actor_id: int) -> StudentDocument:
        s = need()
        if doc_type not in TYPES:
            raise HTTPException(400, 'Unknown document type')
        if not request_body or len(request_body) > MAX_BYTES:
            raise HTTPException(413, 'Document must be between 1 byte and 10 MB')
        ct = sniff(request_body)
        if not ct:
            audit_log.record(session, kind, actor_id, 'document_upload', 'student', str(student.id), outcome='denied', detail='type rejected')
            raise HTTPException(415, 'Only PDF, JPEG or PNG files are accepted')
        key = secrets.token_hex(16)
        s.put(key, request_body)
        doc = StudentDocument(student_account_id=student.id, doc_type=doc_type, storage_key=key, content_type=ct, size_bytes=len(request_body),
                              sha256=hashlib.sha256(request_body).hexdigest(), status='stored', uploaded_by_kind=kind, uploaded_by_id=actor_id, created_at=utc_now())
        session.add(doc); session.flush()
        audit_log.record(session, kind, actor_id, 'document_upload', 'student_document', str(doc.id), commit=False)
        session.commit()
        return doc

    def stream(doc: StudentDocument) -> Response:
        data = need().get(doc.storage_key)
        return Response(data, media_type=doc.content_type, headers={
            'Content-Disposition': f'attachment; filename="document-{doc.id}{ {"application/pdf": ".pdf", "image/jpeg": ".jpg", "image/png": ".png"}[doc.content_type] }"',
            'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff'})

    # ---------------- student
    @app.get('/api/student/documents')
    def my_documents(student=Depends(student_auth), session=Depends(get_session)):
        need()
        rows = session.scalars(select(StudentDocument).where(StudentDocument.student_account_id == student.id, StudentDocument.status == 'stored'))
        return {'items': [view(d) for d in rows]}

    @app.post('/api/student/documents', status_code=201)
    async def upload_my_document(request: Request, doc_type: str = Query(..., max_length=30), student=Depends(student_csrf), session=Depends(get_session)):
        need()
        body = await request.body()
        return view(save(session, body, doc_type, student, 'student', student.id))

    @app.get('/api/student/documents/{doc_id}')
    def download_my_document(doc_id: int, student=Depends(student_auth), session=Depends(get_session)):
        need()
        doc = session.get(StudentDocument, doc_id)
        if not doc or doc.status != 'stored' or doc.student_account_id != student.id:
            audit_log.record(session, 'student', student.id, 'document_download', 'student_document', str(doc_id), outcome='denied')
            raise HTTPException(404, 'Document not found')
        audit_log.record(session, 'student', student.id, 'document_download', 'student_document', str(doc.id))
        return stream(doc)

    # ---------------- staff
    @app.get('/api/staff/students/{student_id}/documents')
    def student_documents(student_id: int, user=Depends(get_user), session=Depends(get_session)):
        need()
        st = session.get(StudentAccount, student_id)
        if not st or not staff_can(session, user, st):
            audit_log.record(session, 'staff', user.id, 'document_list', 'student', str(student_id), outcome='denied')
            raise HTTPException(404, 'Student not found')
        rows = session.scalars(select(StudentDocument).where(StudentDocument.student_account_id == st.id, StudentDocument.status == 'stored'))
        return {'items': [view(d) for d in rows]}

    @app.get('/api/staff/documents/{doc_id}')
    def staff_download(doc_id: int, user=Depends(get_user), session=Depends(get_session)):
        need()
        doc = session.get(StudentDocument, doc_id)
        st = doc and session.get(StudentAccount, doc.student_account_id)
        if not doc or doc.status != 'stored' or not staff_can(session, user, st):
            audit_log.record(session, 'staff', user.id, 'document_download', 'student_document', str(doc_id), outcome='denied')
            raise HTTPException(404, 'Document not found')
        audit_log.record(session, 'staff', user.id, 'document_download', 'student_document', str(doc.id))
        return stream(doc)

    @app.delete('/api/staff/documents/{doc_id}')
    def staff_delete(doc_id: int, reason: str = Query(..., min_length=3, max_length=200), user=Depends(check_csrf), session=Depends(get_session)):
        need()
        if user.role != 'admin':
            audit_log.record(session, 'staff', user.id, 'document_delete', 'student_document', str(doc_id), outcome='denied')
            raise HTTPException(403, 'Administrator permission required')
        doc = session.get(StudentDocument, doc_id)
        if not doc or doc.status != 'stored':
            raise HTTPException(404, 'Document not found')
        store.delete(doc.storage_key)
        doc.status, doc.deleted_at = 'deleted', utc_now()
        session.add(DeletionLog(entity='student_document', entity_reference=f'DOC-{doc.id}', staff_id=user.id, reason=reason, deleted_at=utc_now()))
        audit_log.record(session, 'staff', user.id, 'document_delete', 'student_document', str(doc.id), commit=False)
        session.commit()
        return {'id': doc.id, 'status': 'deleted'}
