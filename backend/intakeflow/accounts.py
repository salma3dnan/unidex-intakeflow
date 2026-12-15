"""Student account lifecycle (M11): email ownership verification, password reset, transactional email outbox,
consent records and self-service account deletion.

Email delivery: MAIL_BACKEND=smtp with SMTP_HOST/SMTP_PORT/SMTP_USERNAME/SMTP_PASSWORD/MAIL_FROM sends immediately;
otherwise messages stay queued in email_outbox (never written to logs) and the UI says delivery is not configured.
Responses never reveal whether an email address has an account (no enumeration)."""
from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import smtplib
from datetime import timedelta
from email.message import EmailMessage

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import delete, select, update
from typing import Literal

from . import audit_log
from .models import (AccountToken, ApplicationMessage, ConsentRecord, DeletionLog, EmailOutbox, StudentAccount, StudentApplication,
                     StudentDocument, StudentProfile, utc_now)
from .security import client_ip

POLICY_VERSION = '2026-12-draft'
TOKEN_TTL = {'verify_email': timedelta(hours=24), 'reset_password': timedelta(hours=1)}
ph = PasswordHasher()

TEMPLATES = {
    'verify_email': (('تأكيد بريدك الإلكتروني في UNidex', 'افتح الرابط لتأكيد بريدك (صالح 24 ساعة):\n{link}\nإن لم تطلب ذلك فتجاهل الرسالة.'),
                     ('Confirm your email for UNidex', 'Open this link to confirm your email (valid for 24 hours):\n{link}\nIf you did not ask for this, ignore this message.')),
    'reset_password': (('إعادة تعيين كلمة المرور في UNidex', 'افتح الرابط لتعيين كلمة مرور جديدة (صالح ساعة واحدة):\n{link}\nإن لم تطلب ذلك فتجاهل الرسالة.'),
                       ('Reset your UNidex password', 'Open this link to set a new password (valid for 1 hour):\n{link}\nIf you did not ask for this, ignore this message.')),
    'application_update': (('تحديث على طلبك {reference}', 'هناك تحديث على طلبك {reference} في UNidex. سجّل الدخول لرؤيته:\n{link}'),
                           ('Update on your request {reference}', 'There is an update on your UNidex request {reference}. Sign in to see it:\n{link}')),
    'account_deleted': (('تم حذف حسابك في UNidex', 'تم حذف حسابك وبياناتك الشخصية في البوابة بناءً على طلبك.'),
                        ('Your UNidex account was deleted', 'Your account and your portal personal data were deleted at your request.')),
}


def token_hash(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


def strong(pw: str) -> bool:
    return 10 <= len(pw) <= 200 and all(re.search(p, pw) for p in (r'[a-z]', r'[A-Z]', r'[0-9]'))


def mail_configured() -> bool:
    return os.getenv('MAIL_BACKEND') == 'smtp' and all(os.getenv(k) for k in ('SMTP_HOST', 'MAIL_FROM'))


def deliver(row: EmailOutbox) -> None:
    if not mail_configured():
        return
    ar, en = TEMPLATES[row.template]
    subj, body = ar if row.language == 'ar' else en
    params = json.loads(row.params)
    msg = EmailMessage()
    msg['From'], msg['To'], msg['Subject'] = os.environ['MAIL_FROM'], row.to_address, subj.format(**params)
    msg.set_content(body.format(**params))
    row.attempts += 1
    try:
        with smtplib.SMTP(os.environ['SMTP_HOST'], int(os.getenv('SMTP_PORT', '587')), timeout=15) as s:
            s.starttls()
            if os.getenv('SMTP_USERNAME'):
                s.login(os.environ['SMTP_USERNAME'], os.environ.get('SMTP_PASSWORD', ''))
            s.send_message(msg)
        row.status, row.sent_at = 'sent', utc_now()
    except Exception:
        row.status = 'failed' if row.attempts >= 3 else 'queued'


def enqueue(session, to: str, template: str, params: dict, language: str = 'ar') -> EmailOutbox:
    row = EmailOutbox(to_address=to, template=template, language=language if language in ('ar', 'en') else 'ar',
                      params=json.dumps(params, ensure_ascii=False), status='queued', created_at=utc_now())
    session.add(row); session.flush()
    deliver(row)
    return row


def issue_token(session, account: StudentAccount, kind: str) -> str:
    session.execute(update(AccountToken).where(AccountToken.student_account_id == account.id, AccountToken.kind == kind,
                                               AccountToken.used_at.is_(None)).values(used_at=utc_now()))
    raw = secrets.token_urlsafe(32)
    session.add(AccountToken(kind=kind, student_account_id=account.id, token_hash=token_hash(raw), expires_at=utc_now() + TOKEN_TTL[kind], created_at=utc_now()))
    return raw


def consume_token(session, raw: str, kind: str) -> AccountToken | None:
    t = session.scalar(select(AccountToken).where(AccountToken.token_hash == token_hash(raw), AccountToken.kind == kind))
    if not t or t.used_at is not None or t.expires_at < utc_now():
        return None
    t.used_at = utc_now()
    return t


class TokenIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    token: str = Field(min_length=20, max_length=100)


class ForgotIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    email: str = Field(min_length=5, max_length=120)
    language: Literal['ar', 'en'] = 'ar'


class ResetIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    token: str = Field(min_length=20, max_length=100)
    password: str = Field(min_length=10, max_length=200)


class ConsentIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    privacy_policy: bool
    terms: bool
    email_updates: bool = False


class DeleteIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    password: str = Field(min_length=1, max_length=200)
    confirm: Literal['DELETE']


def register(app, settings, get_session, get_user, student_auth, student_csrf, limiter):
    def base(request: Request) -> str:
        return settings.public_base_url or str(request.base_url).rstrip('/')

    @app.get('/api/student/account')
    def account_status(student=Depends(student_auth), session=Depends(get_session)):
        consents = {}
        for c in session.scalars(select(ConsentRecord).where(ConsentRecord.student_account_id == student.id).order_by(ConsentRecord.id)):
            consents[c.kind] = {'granted': c.granted, 'version': c.version, 'at': c.created_at.isoformat()}
        return {'email_verified': bool(student.contact_verified), 'email_delivery_configured': mail_configured(),
                'policy_version': POLICY_VERSION, 'consents': consents}

    @app.post('/api/student/verify-email/request', status_code=202)
    def request_verification(request: Request, lang: Literal['ar', 'en'] = 'ar', student=Depends(student_csrf), session=Depends(get_session)):
        limiter.consume(session, 'enquiry_ip', client_ip(request), 'Too many requests. Try again later')
        if student.contact_verified:
            return {'sent': False, 'already_verified': True}
        raw = issue_token(session, student, 'verify_email')
        enqueue(session, student.username, 'verify_email', {'link': f'{base(request)}/verify-email#{raw}'}, lang)
        audit_log.record(session, 'student', student.id, 'email_verification_requested', commit=False)
        session.commit()
        return {'sent': mail_configured(), 'queued': True}

    @app.post('/api/student/verify-email/confirm')
    def confirm_verification(body: TokenIn, request: Request, session=Depends(get_session)):
        limiter.consume(session, 'login_ip', client_ip(request), 'Too many attempts. Try again later')
        t = consume_token(session, body.token, 'verify_email')
        if not t:
            raise HTTPException(400, 'This link is invalid or has expired')
        acct = session.get(StudentAccount, t.student_account_id)
        acct.contact_verified = True
        audit_log.record(session, 'student', acct.id, 'email_verified', commit=False)
        session.commit()
        return {'verified': True}

    @app.post('/api/student/password/forgot', status_code=202)
    def forgot(body: ForgotIn, request: Request, session=Depends(get_session)):
        limiter.consume(session, 'enquiry_ip', client_ip(request), 'Too many requests. Try again later')
        email = body.email.strip().lower()
        acct = session.scalar(select(StudentAccount).where(StudentAccount.username == email))
        if acct is not None:
            raw = issue_token(session, acct, 'reset_password')
            enqueue(session, acct.username, 'reset_password', {'link': f'{base(request)}/reset-password#{raw}'}, body.language)
            audit_log.record(session, 'student', acct.id, 'password_reset_requested', commit=False)
            session.commit()
        # identical response whether or not the address has an account
        return {'message': 'If an account exists for this address, a reset link has been sent.'}

    @app.post('/api/student/password/reset')
    def reset(body: ResetIn, request: Request, session=Depends(get_session)):
        limiter.consume(session, 'login_ip', client_ip(request), 'Too many attempts. Try again later')
        if not strong(body.password):
            raise HTTPException(400, 'Password needs 10+ characters with uppercase and lowercase letters and a number')
        t = consume_token(session, body.token, 'reset_password')
        if not t:
            raise HTTPException(400, 'This link is invalid or has expired')
        acct = session.get(StudentAccount, t.student_account_id)
        acct.password_hash = ph.hash(body.password)
        acct.contact_verified = True  # the link proves control of the mailbox
        audit_log.record(session, 'student', acct.id, 'password_reset_completed', commit=False)
        session.commit()
        return {'reset': True}

    @app.post('/api/student/consents', status_code=201)
    def record_consents(body: ConsentIn, student=Depends(student_csrf), session=Depends(get_session)):
        for kind in ('privacy_policy', 'terms', 'email_updates'):
            session.add(ConsentRecord(student_account_id=student.id, kind=kind, version=POLICY_VERSION, granted=getattr(body, kind), created_at=utc_now()))
        audit_log.record(session, 'student', student.id, 'consents_recorded', commit=False)
        session.commit()
        return {'recorded': True, 'version': POLICY_VERSION}

    @app.post('/api/student/account/delete')
    def delete_account(body: DeleteIn, response: Response, student=Depends(student_csrf), session=Depends(get_session)):
        try:
            ph.verify(student.password_hash, body.password)
        except VerifyMismatchError:
            audit_log.record(session, 'student', student.id, 'account_delete', outcome='denied')
            raise HTTPException(403, 'Password is incorrect')
        sid, email = student.id, student.username
        if student.case_id is not None:
            # A linked consultancy case is a staff record; the portal login and personal portal data are removed,
            # the case itself is handled by staff under the retention policy.
            student.case_id = None
        apps = [a.id for a in session.scalars(select(StudentApplication).where(StudentApplication.student_account_id == sid))]
        if apps:
            session.execute(delete(ApplicationMessage).where(ApplicationMessage.application_id.in_(apps)))
        session.execute(delete(StudentApplication).where(StudentApplication.student_account_id == sid))
        session.execute(delete(StudentProfile).where(StudentProfile.student_account_id == sid))
        session.execute(delete(AccountToken).where(AccountToken.student_account_id == sid))
        docs = session.scalars(select(StudentDocument).where(StudentDocument.student_account_id == sid)).all()
        store = getattr(app.state, 'document_store', None)
        for d in docs:
            if store is not None:
                store.delete(d.storage_key)
            session.delete(d)
        session.flush()
        session.delete(student)
        session.add(DeletionLog(entity='student_account', entity_reference=f'SA-{sid}', staff_id=None, reason='self-service deletion', deleted_at=utc_now()))
        enqueue(session, email, 'account_deleted', {}, 'ar')
        audit_log.record(session, 'student', sid, 'account_deleted', 'student_account', f'SA-{sid}', commit=False)
        session.commit()
        response.delete_cookie('intakeflow_student_session', path='/')
        return {'deleted': True}

    @app.get('/api/staff/email-outbox')
    def outbox(user=Depends(get_user), session=Depends(get_session)):
        if user.role != 'admin':
            raise HTTPException(403, 'Administrator permission required')
        rows = session.scalars(select(EmailOutbox).order_by(EmailOutbox.id.desc()).limit(100))
        # addresses are masked; links/tokens are never returned
        return {'configured': mail_configured(), 'items': [{'id': r.id, 'to': (re.sub(r'^(.).*(@.*)$', r'\1***\2', r.to_address) if '@' in r.to_address else r.to_address[:1] + '***'), 'template': r.template,
                                                            'status': r.status, 'attempts': r.attempts, 'created_at': r.created_at.isoformat()} for r in rows]}
