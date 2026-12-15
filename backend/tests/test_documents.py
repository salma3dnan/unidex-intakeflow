"""M11 Phase 6: private document storage - disabled by default; when enabled (synthetic test only): encryption at rest,
type/size checks, per-student isolation, staff role/assignment checks, audit trail, crypto-shred deletion."""
import sqlite3

import pytest
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient

from conftest import migrate_test_sqlite
from intakeflow.main import create_app

PDF = b'%PDF-1.4\n% synthetic test document - not real\n%%EOF\n'


def student_login(c, user, pw):
    r = c.post('/api/student/auth/login', json={'username': user, 'password': pw}); assert r.status_code == 200, r.text
    return {'X-CSRF-Token': r.json()['csrf']}


def staff_login(c, user, pw):
    r = c.post('/api/auth/login', json={'username': user, 'password': pw}); assert r.status_code == 200
    return {'X-CSRF-Token': r.json()['csrf']}


def test_documents_disabled_by_default(client):
    assert client.get('/api/student/documents').status_code in (401, 503)
    h = staff_login(client, 'demo.admin', 'Test-Admin-Only-1A')
    assert client.get('/api/staff/documents/1').status_code == 503
    assert client.get('/api/staff/students/1/documents').status_code == 503


def test_production_refuses_local_document_storage(monkeypatch, tmp_path):
    from intakeflow import documents
    monkeypatch.setenv('DOCUMENT_UPLOADS_ENABLED', 'true')
    with pytest.raises(documents.DocumentConfigError):
        documents.storage_from_env(production=True)
    monkeypatch.setenv('DOCUMENT_STORAGE_DIR', str(documents.ROOT / 'frontend' / 'uploads'))
    monkeypatch.setenv('DOCUMENT_ENCRYPTION_KEY', Fernet.generate_key().decode())
    with pytest.raises(documents.DocumentConfigError):  # never inside the web root / repository
        documents.storage_from_env(production=False)


@pytest.fixture
def docs_app(tmp_path, monkeypatch):
    store = tmp_path / 'private-store'
    monkeypatch.setenv('DOCUMENT_UPLOADS_ENABLED', 'true')
    monkeypatch.setenv('DOCUMENT_STORAGE_DIR', str(store))
    monkeypatch.setenv('DOCUMENT_ENCRYPTION_KEY', Fernet.generate_key().decode())
    db = tmp_path / 'docs.db'; url = f'sqlite:///{db}'
    migrate_test_sqlite(url)
    with TestClient(create_app(url, seed_demo=True)) as c:
        yield c, db, store


def test_upload_isolation_rbac_audit_and_deletion(docs_app):
    c, db, store = docs_app
    h1 = student_login(c, 'demo.student1', 'Test-Student-Only-3C')
    assert c.post('/api/student/documents?doc_type=passport', content=PDF).status_code == 403          # CSRF required
    assert c.post('/api/student/documents?doc_type=passport', content=b'MZ\x90 not allowed', headers=h1).status_code == 415
    assert c.post('/api/student/documents?doc_type=nonsense', content=PDF, headers=h1).status_code == 400
    assert c.post('/api/student/documents?doc_type=passport', content=b'%PDF' + b'0' * (10 * 1024 * 1024), headers=h1).status_code == 413
    doc = c.post('/api/student/documents?doc_type=passport', content=PDF, headers=h1).json()
    assert doc['content_type'] == 'application/pdf'
    # encrypted at rest under a random name; plaintext never on disk
    files = [p for p in store.rglob('*') if p.is_file()]
    assert len(files) == 1 and PDF not in files[0].read_bytes() and 'passport' not in files[0].name
    r = c.get(f"/api/student/documents/{doc['id']}")
    assert r.content == PDF and r.headers['cache-control'] == 'no-store' and 'attachment' in r.headers['content-disposition']
    # another student cannot see or fetch it
    c.cookies.clear()
    student_login(c, 'demo.student2', 'Test-Student-Only-4D')
    assert c.get('/api/student/documents').json()['items'] == []
    assert c.get(f"/api/student/documents/{doc['id']}").status_code == 404
    # staff: only admin or the assigned case owner
    con = sqlite3.connect(db)
    sid, assigned = con.execute("select s.id, c.assigned_staff_id from student_accounts s join cases c on c.id=s.case_id where s.username='demo.student1'").fetchone()
    staff_id = con.execute("select id from staff where username='demo.staff'").fetchone()[0]
    c.cookies.clear(); hs = staff_login(c, 'demo.staff', 'Test-Staff-Only-2B')
    expected = 200 if assigned == staff_id else 404
    assert c.get(f'/api/staff/students/{sid}/documents').status_code == expected
    assert c.get(f"/api/staff/documents/{doc['id']}").status_code == expected
    assert c.delete(f"/api/staff/documents/{doc['id']}?reason=test", headers=hs).status_code == 403
    c.cookies.clear(); ha = staff_login(c, 'demo.admin', 'Test-Admin-Only-1A')
    assert c.get(f"/api/staff/documents/{doc['id']}").content == PDF
    assert c.delete(f"/api/staff/documents/{doc['id']}?reason=retention%20ended", headers=ha).json()['status'] == 'deleted'
    assert not [p for p in store.rglob('*') if p.is_file()]                                            # ciphertext removed
    assert c.get(f"/api/staff/documents/{doc['id']}").status_code == 404
    actions = {(a['action'], a['outcome']) for a in c.get('/api/staff/audit?limit=200').json()['items']}
    assert {('document_upload', 'ok'), ('document_upload', 'denied'), ('document_download', 'ok'), ('document_download', 'denied'),
            ('document_delete', 'ok'), ('document_delete', 'denied')} <= actions
    assert con.execute("select count(*) from deletion_log where entity='student_document'").fetchone()[0] == 1
    # audit rows hold identifiers only - no file contents or names
    assert not con.execute("select count(*) from audit_events where detail like '%PDF%' or entity_ref like '%@%'").fetchone()[0]
