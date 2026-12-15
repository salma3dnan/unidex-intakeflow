"""M10 routes: public catalogue + enquiries, staff enquiry triage, personal student invitations."""
from __future__ import annotations

import hashlib
import hmac
import logging
import re
import secrets
from datetime import timedelta
from typing import Literal

from fastapi import Depends, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from . import assistant, audit_log, catalog, directory, programmes, research_admin, research_workflow
import json

from .models import (Case, CaseEvent, DeletionLog, Enquiry, EnquiryEvent, Stage, Staff, StudentAccount, StudentInvitation,
                     ENQUIRY_STATUSES, utc_now)
from .security import audit, client_ip

EMAIL_RE = re.compile(r'[a-z0-9][a-z0-9._+\-]{0,63}@[a-z0-9-]+(?:\.[a-z0-9-]+)+', re.I)
CODE_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
INVITATION_DAYS = 7
log = logging.getLogger('intakeflow.public')


def clean_text(value: str, *, multiline: bool = False) -> str:
    value = value.replace('\r\n', '\n').strip()
    allowed = {'\n'} if multiline else set()
    if any((ord(c) < 32 and c not in allowed) or ord(c) == 127 for c in value):
        raise ValueError('Text contains unsupported control characters')
    return value if multiline else re.sub(r'\s+', ' ', value)


def normalise_email(value: str) -> str:
    value = value.strip().lower()
    if len(value) > 120 or not EMAIL_RE.fullmatch(value):
        raise ValueError('A valid email address is required')
    return value


class ProposalIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    record_kind: Literal['institution', 'programme']
    record_id: str = Field(min_length=3, max_length=180)
    field: str = Field(min_length=2, max_length=40)
    new_value: str | int | float | bool | list | dict
    source_url: str = Field(min_length=10, max_length=500)
    source_title: str | None = Field(None, max_length=200)
    note: str | None = Field(None, max_length=500)

class ReviewIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    decision: Literal['approve', 'reject']
    review_note: str | None = Field(None, max_length=300)


class AssistantIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    question: str = Field(min_length=3, max_length=300)
    lang: Literal['ar', 'en'] = 'ar'


class EnquiryIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=6, max_length=120)
    phone: str | None = Field(default=None, max_length=32)
    country: str | None = Field(default=None, max_length=60)
    service: Literal['university', 'english', 'summer', 'application', 'visa', 'arrival', 'accommodation', 'other']
    study_level: Literal['foundation', 'diploma', 'bachelor', 'master', 'doctorate', 'english', 'not_sure'] | None = None
    institution_slug: str | None = Field(default=None, max_length=80)
    message: str = Field(min_length=10, max_length=2000)
    preferred_language: Literal['ar', 'en'] = 'ar'
    consent: Literal[True]
    website: str | None = Field(default=None, max_length=200)  # honeypot: humans never see or fill this

    @field_validator('full_name')
    @classmethod
    def _name(cls, v):
        v = clean_text(v)
        if len(v) < 2 or not any(c.isalpha() for c in v):
            raise ValueError('Please enter your name')
        return v

    @field_validator('email')
    @classmethod
    def _email(cls, v):
        return normalise_email(v)

    @field_validator('phone')
    @classmethod
    def _phone(cls, v):
        if v is None or not v.strip():
            return None
        v = v.strip()
        if not re.fullmatch(r'\+?[0-9 ()\-]{6,30}', v):
            raise ValueError('Use digits, spaces, brackets, dashes and an optional leading +')
        return v

    @field_validator('country')
    @classmethod
    def _country(cls, v):
        return clean_text(v) or None if v else None

    @field_validator('message')
    @classmethod
    def _message(cls, v):
        v = clean_text(v, multiline=True)
        if len(v) < 10:
            raise ValueError('Please describe what you need in at least 10 characters')
        return v

    @field_validator('institution_slug')
    @classmethod
    def _slug(cls, v):
        if not v:
            return None
        if catalog.get_institution(v) is None:
            raise ValueError('Unknown institution')
        return v


class EnquiryUpdate(BaseModel):
    status: Literal['new', 'contacted', 'in_progress', 'closed'] | None = None
    assign_to_me: bool = False
    assigned_staff_id: int | None = None
    unassign: bool = False
    note: str | None = Field(default=None, max_length=500)

    @field_validator('note')
    @classmethod
    def _note(cls, v):
        if v is None:
            return None
        v = clean_text(v, multiline=True)
        return v or None


class DeleteRequest(BaseModel):
    reason: str = Field(min_length=5, max_length=200)

    @field_validator('reason')
    @classmethod
    def _reason(cls, v):
        v = clean_text(v)
        if len(v) < 5:
            raise ValueError('Give a reason of at least 5 characters')
        return v


class CaseFromEnquiry(BaseModel):
    program: str = Field(min_length=2, max_length=120)
    assigned_staff_id: int | None = None

    @field_validator('program')
    @classmethod
    def _program(cls, v):
        v = clean_text(v)
        if len(v) < 2:
            raise ValueError('Describe the programme or service')
        return v


class InvitationIn(BaseModel):
    email: str = Field(min_length=6, max_length=120)
    enquiry_id: int | None = None

    @field_validator('email')
    @classmethod
    def _email(cls, v):
        return normalise_email(v)


def make_reference() -> str:
    return 'ENQ-' + ''.join(secrets.choice(CODE_ALPHABET) for _ in range(6))


def make_invitation_code() -> str:
    return 'UNX-' + '-'.join(''.join(secrets.choice(CODE_ALPHABET) for _ in range(4)) for _ in range(4))


def hash_code(secret: str, code: str) -> str:
    normal = re.sub(r'[^A-Z0-9]', '', code.upper())
    return hmac.new(('invitation:' + secret).encode(), normal.encode(), hashlib.sha256).hexdigest()


def enquiry_summary(e: Enquiry) -> dict:
    inst = catalog.get_institution(e.institution_slug) if e.institution_slug else None
    return {'id': e.id, 'reference': e.reference, 'full_name': e.full_name, 'email': e.email, 'service': e.service,
            'study_level': e.study_level, 'status': e.status, 'preferred_language': e.preferred_language,
            'institution': {'slug': inst['slug'], 'en': inst['name_en'], 'ar': inst['name_ar']} if inst else None,
            'assigned_to': e.assigned_staff.display_name if e.assigned_staff else None,
            'assigned_staff_id': e.assigned_staff_id,
            'created_at': e.created_at.isoformat() + 'Z', 'updated_at': e.updated_at.isoformat() + 'Z',
            'age_hours': round((utc_now() - e.created_at).total_seconds() / 3600, 1)}


def enquiry_detail(e: Enquiry) -> dict:
    return {**enquiry_summary(e), 'phone': e.phone, 'country': e.country, 'message': e.message,
            'consent_at': e.consent_at.isoformat() + 'Z',
            'events': [{'type': ev.event_type, 'detail': ev.detail, 'at': ev.happened_at.isoformat() + 'Z',
                        'actor': ev.actor.display_name if ev.actor else 'System'}
                       for ev in sorted(e.events, key=lambda x: (x.happened_at, x.id), reverse=True)]}


def invitation_view(inv: StudentInvitation, now) -> dict:
    state = ('revoked' if inv.revoked_at else 'used' if inv.used_at else 'expired' if inv.expires_at <= now else 'active')
    return {'id': inv.id, 'email': inv.email, 'state': state, 'created_at': inv.created_at.isoformat() + 'Z',
            'expires_at': inv.expires_at.isoformat() + 'Z', 'created_by': inv.created_by.display_name,
            'enquiry_id': inv.enquiry_id}


def register_m10_routes(app, settings, get_session, get_user, check_csrf, limiter):
    assistant.provider()  # fail closed at startup on an unimplemented ASSISTANT_PROVIDER
    # ------------------------------------------------------------------ public catalogue
    @app.get('/api/public/catalog/facets')
    def catalog_facets():
        return catalog.facets()

    @app.get('/api/public/institutions')
    def list_institutions(q: str = Query('', max_length=80), type: str = Query('', max_length=20),
                          state: str = Query('', max_length=30), level: str = Query('', max_length=20),
                          field: str = Query('', max_length=30)):
        items = catalog.search_institutions(q, type, state, level, field)
        return {'count': len(items), 'items': items}

    @app.get('/api/public/institutions/{slug}')
    def institution(slug: str):
        item = catalog.get_institution(slug)
        if not item:
            raise HTTPException(404, 'Institution not found')
        return item

    @app.get('/api/public/study-options')
    def list_study_options(q: str = Query('', max_length=80), type: str = Query('', max_length=20),
                           state: str = Query('', max_length=30), level: str = Query('', max_length=20),
                           field: str = Query('', max_length=30)):
        rows = catalog.study_options(q, type, state, level, field)
        return {'count': len(rows), 'items': rows}

    @app.get('/api/public/language-centres')
    def list_language_centres(state: str = Query('', max_length=30), course_type: str = Query('', max_length=20),
                              q: str = Query('', max_length=80)):
        items = catalog.language_centres(state, course_type, q)
        return {'count': len(items), 'items': items}

    # ------------------------------------------------------------------ institution directory (research dataset)
    @app.get('/api/public/directory/facets')
    def directory_facets():
        return directory.facets()

    @app.get('/api/public/directory')
    def directory_search(q: str = Query('', max_length=80), category: str = Query('', max_length=40),
                         state: str = Query('', max_length=30), international: str = Query('', max_length=30),
                         limit: int = Query(30, ge=1, le=directory.MAX_LIMIT), offset: int = Query(0, ge=0, le=100000)):
        try:
            return directory.search(q, category, state, international, limit, offset)
        except ValueError as exc:
            raise HTTPException(400, str(exc))

    @app.get('/api/public/directory/{item_id}')
    def directory_item(item_id: str):
        if not re.fullmatch(r'my-[a-z0-9-]{1,90}', item_id):
            raise HTTPException(404, 'Institution not found')
        item = directory.get(item_id)
        if not item:
            raise HTTPException(404, 'Institution not found')
        return item

    # ------------------------------------------------------------------ programmes, comparison, eligibility (M11 Phase 3)
    def _bad(fn, *a, **k):
        try:
            return fn(*a, **k)
        except ValueError as exc:
            raise HTTPException(400, str(exc))

    @app.get('/api/public/programmes/facets')
    def programme_facets():
        return programmes.facets()

    @app.get('/api/public/programmes')
    def programme_search(q: str = Query('', max_length=80), level: str = Query('', max_length=30), field: str = Query('', max_length=30),
                         institution: str = Query('', max_length=100), category: str = Query('', max_length=40), state: str = Query('', max_length=30),
                         student_type: str = Query('international', max_length=20), max_fee: int | None = Query(None, ge=0, le=5_000_000),
                         has_fee: bool = False, sort: str = Query('title', max_length=10),
                         limit: int = Query(30, ge=1, le=programmes.MAX_LIMIT), offset: int = Query(0, ge=0, le=100000)):
        return _bad(programmes.search, q, level, field, institution, category, state, student_type, max_fee, has_fee, sort, limit, offset)

    @app.get('/api/public/programmes/{pid}')
    def programme_item(pid: str):
        p = programmes.get(pid) if re.fullmatch(r'my-[a-z0-9-]{1,90}--[a-z0-9-]{1,80}', pid) else None
        if not p:
            raise HTTPException(404, 'Programme not found')
        return p

    @app.get('/api/public/compare')
    def compare(programme_ids: str = Query('', max_length=800), institution_ids: str = Query('', max_length=500)):
        return {'programmes': programmes.compare_programmes([x for x in programme_ids.split(',') if x]),
                'institutions': programmes.compare_institutions([x for x in institution_ids.split(',') if x])}

    @app.get('/api/public/eligibility')
    def eligibility_check(qualification: str = Query(..., max_length=30), student_type: str = Query('international', max_length=20),
                          field: str = Query('', max_length=30), budget: int | None = Query(None, ge=0, le=5_000_000)):
        return _bad(programmes.eligibility, qualification, student_type, field, budget)

    @app.get('/api/public/recommendations')
    def recommendations(field: str = Query('', max_length=30), level: str = Query('', max_length=30), student_type: str = Query('international', max_length=20),
                        budget: int | None = Query(None, ge=0, le=5_000_000), state: str = Query('', max_length=30), limit: int = Query(10, ge=1, le=20)):
        return _bad(programmes.recommend, field, level, student_type, budget, state, limit)

    @app.get('/api/public/intakes')
    def intake_calendar():
        return programmes.intakes()

    @app.get('/api/public/scholarships')
    def scholarships():
        return programmes.scholarships()

    # ------------------------------------------------------------------ public assistant (grounded retrieval, no model)
    @app.post('/api/public/assistant')
    def ask_assistant(body: AssistantIn, request: Request, session=Depends(get_session)):
        limiter.consume(session, 'assistant_ip', client_ip(request), 'Too many questions from this connection. Try again later')
        try:
            return assistant.ask(body.question, body.lang)
        except ValueError:
            raise HTTPException(400, 'Question must be 3 to 300 characters')

    # ------------------------------------------------------------------ public enquiries
    @app.post('/api/public/enquiries', status_code=201)
    def create_enquiry(body: EnquiryIn, request: Request, session=Depends(get_session)):
        ip = client_ip(request)
        limiter.consume(session, 'enquiry_ip', ip, 'Too many enquiries from this connection. Try again later')
        if body.website:  # honeypot filled: accept silently, store nothing
            audit.info('enquiry_honeypot ip_bucket=1')
            return {'received': True, 'reference': make_reference()}
        limiter.consume(session, 'enquiry_email', body.email, 'Too many enquiries for this email today. We will reply to the earlier one')
        now = utc_now()
        for _ in range(5):
            ref = make_reference()
            if not session.scalar(select(Enquiry.id).where(Enquiry.reference == ref)):
                break
        enquiry = Enquiry(reference=ref, full_name=body.full_name, email=body.email, phone=body.phone, country=body.country,
                          service=body.service, study_level=body.study_level, institution_slug=body.institution_slug,
                          message=body.message, preferred_language=body.preferred_language, consent_at=now,
                          status='new', created_at=now, updated_at=now)
        session.add(enquiry)
        session.flush()
        session.add(EnquiryEvent(enquiry_id=enquiry.id, actor_id=None, event_type='received',
                                 detail='Enquiry received from the public website', happened_at=now))
        session.commit()
        audit.info('enquiry_created reference=%s service=%s', ref, body.service)
        return {'received': True, 'reference': ref}

    # ------------------------------------------------------------------ staff: enquiry triage
    def load_enquiry(session, enquiry_id: int) -> Enquiry:
        e = session.scalar(select(Enquiry).options(selectinload(Enquiry.events).selectinload(EnquiryEvent.actor),
                                                   selectinload(Enquiry.assigned_staff)).where(Enquiry.id == enquiry_id))
        if not e:
            raise HTTPException(404, 'Enquiry not found')
        return e

    @app.get('/api/staff/enquiries')
    def staff_enquiries(status: str = Query('', max_length=20), user=Depends(get_user), session=Depends(get_session)):
        stmt = select(Enquiry).options(selectinload(Enquiry.assigned_staff)).order_by(Enquiry.created_at.desc())
        if status:
            if status not in ENQUIRY_STATUSES:
                raise HTTPException(422, 'Unknown status')
            stmt = stmt.where(Enquiry.status == status)
        items = [enquiry_summary(e) for e in session.scalars(stmt.limit(500))]
        counts = dict(session.execute(select(Enquiry.status, func.count(Enquiry.id)).group_by(Enquiry.status)).all())
        return {'items': items, 'counts': {s: counts.get(s, 0) for s in ENQUIRY_STATUSES},
                'unassigned_new': sum(1 for i in items if i['status'] == 'new' and not i['assigned_staff_id'])}

    @app.get('/api/staff/enquiries/{enquiry_id}')
    def staff_enquiry(enquiry_id: int, user=Depends(get_user), session=Depends(get_session)):
        return enquiry_detail(load_enquiry(session, enquiry_id))

    @app.post('/api/staff/enquiries/{enquiry_id}')
    def update_enquiry(enquiry_id: int, body: EnquiryUpdate, user=Depends(check_csrf), session=Depends(get_session)):
        e = load_enquiry(session, enquiry_id)
        now = utc_now()
        changes = []
        if body.status and body.status != e.status:
            changes.append(('status_changed', f'{e.status} → {body.status}'))
            e.status = body.status
        target = None
        if body.assign_to_me:
            target = user
        elif body.assigned_staff_id is not None:
            if user.role != 'admin':
                raise HTTPException(403, 'Only an administrator can assign enquiries to colleagues')
            target = session.get(Staff, body.assigned_staff_id)
            if not target:
                raise HTTPException(422, 'Unknown staff member')
        if target and target.id != e.assigned_staff_id:
            changes.append(('assigned', f'Assigned to {target.display_name}'))
            e.assigned_staff_id = target.id
        if body.unassign and e.assigned_staff_id is not None:
            if user.role != 'admin' and e.assigned_staff_id != user.id:
                raise HTTPException(403, 'Only an administrator can unassign a colleague')
            changes.append(('unassigned', 'Assignment removed'))
            e.assigned_staff_id = None
        if body.note:
            changes.append(('note', body.note))
        if not changes:
            return {'changed': False, 'enquiry': enquiry_detail(e)}
        for kind, detail in changes:
            session.add(EnquiryEvent(enquiry_id=e.id, actor_id=user.id, event_type=kind, detail=detail[:500], happened_at=now))
        e.updated_at = now
        session.commit()
        session.expire_all()
        return {'changed': True, 'enquiry': enquiry_detail(load_enquiry(session, enquiry_id))}

    @app.post('/api/staff/enquiries/{enquiry_id}/case', status_code=201)
    def case_from_enquiry(enquiry_id: int, body: CaseFromEnquiry, user=Depends(check_csrf), session=Depends(get_session)):
        """Open an internal follow-up case for a real enquiry (M09 only had seeded cases)."""
        if session.get_bind().dialect.name == 'sqlite':
            session.connection().exec_driver_sql('BEGIN IMMEDIATE')
        e = load_enquiry(session, enquiry_id)
        if any(ev.event_type == 'case_created' for ev in e.events):
            raise HTTPException(409, 'A case was already opened for this enquiry')
        first_stage = session.scalar(select(Stage).order_by(Stage.sequence).limit(1))
        if first_stage is None:
            raise HTTPException(409, 'No case stages are configured; run scripts/bootstrap_admin.py')
        owner = user
        if body.assigned_staff_id is not None and body.assigned_staff_id != user.id:
            if user.role != 'admin':
                raise HTTPException(403, 'Only an administrator can assign a case to a colleague')
            owner = session.get(Staff, body.assigned_staff_id)
            if not owner:
                raise HTTPException(422, 'Unknown staff member')
        now = utc_now()
        number = (session.scalar(select(func.max(Case.id))) or 0) + 1
        code = f'UN-{number:05d}'
        while session.scalar(select(Case.id).where(Case.code == code)):
            number += 1
            code = f'UN-{number:05d}'
        case = Case(code=code, student_alias=e.full_name, program=body.program, stage=first_stage, assigned_staff_id=owner.id,
                    intake_date=None, stage_started_at=now, created_at=now)
        session.add(case)
        session.flush()
        session.add(CaseEvent(case_id=case.id, actor_id=user.id, event_type='case_created', message='Case opened from a website enquiry',
                              payload_json=json.dumps({'source': 'enquiry', 'enquiry_reference': e.reference, 'stage': first_stage.name}),
                              happened_at=now))
        session.add(EnquiryEvent(enquiry_id=e.id, actor_id=user.id, event_type='case_created', detail=f'Case {code} opened', happened_at=now))
        if e.status in ('new', 'contacted'):
            e.status = 'in_progress'
        e.updated_at = now
        session.commit()
        audit.info('case_created_from_enquiry case=%s by=%s', code, user.id)
        return {'created': True, 'case_id': case.id, 'case_code': code}

    @app.delete('/api/staff/enquiries/{enquiry_id}')
    def delete_enquiry(enquiry_id: int, body: DeleteRequest, user=Depends(check_csrf), session=Depends(get_session)):
        if user.role != 'admin':
            raise HTTPException(403, 'Administrator permission required')
        e = load_enquiry(session, enquiry_id)
        ref = e.reference
        session.add(DeletionLog(entity='enquiry', entity_reference=ref, staff_id=user.id, reason=body.reason, deleted_at=utc_now()))
        session.delete(e)
        session.commit()
        audit.info('enquiry_deleted reference=%s by=%s', ref, user.id)
        return {'deleted': True, 'reference': ref}

    @app.get('/api/staff/team')
    def team(user=Depends(get_user), session=Depends(get_session)):
        return {'staff': [{'id': s.id, 'display_name': s.display_name, 'role': s.role}
                          for s in session.scalars(select(Staff).order_by(Staff.display_name))]}

    # ------------------------------------------------------------------ staff: research dashboard (read-only)
    @app.get('/api/staff/research/summary')
    def research_summary(user=Depends(get_user)):
        return research_admin.summary()

    @app.get('/api/staff/research/records')
    def research_records(user=Depends(get_user), filter: str = Query('all', max_length=30), category: str = Query('', max_length=40),
                         q: str = Query('', max_length=80), limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0, le=100000)):
        try:
            return research_admin.records(filter, category, q, limit, offset)
        except ValueError as exc:
            raise HTTPException(400, str(exc))

    @app.get('/api/staff/research/export.csv')
    def research_export(user=Depends(get_user), session=Depends(get_session)):
        from fastapi.responses import Response
        audit.info('research_export staff_id=%s', user.id)
        audit_log.record(session, 'staff', user.id, 'research_export_csv', 'research', None)
        return Response(research_admin.export_csv(), media_type='text/csv; charset=utf-8',
                        headers={'Content-Disposition': 'attachment; filename="unidex_research_institutions.csv"', 'Cache-Control': 'no-store'})

    # ------------------------------------------------------------------ staff: research proposals, approvals, Excel (M11 Phase 4)
    @app.get('/api/staff/research/changes')
    def research_changes(status: str = Query('', pattern='^(|pending|approved|rejected|applied)$'), user=Depends(get_user), session=Depends(get_session)):
        return {'items': research_workflow.history(session, status)}

    @app.post('/api/staff/research/changes', status_code=201)
    def research_propose(body: ProposalIn, user=Depends(check_csrf), session=Depends(get_session)):
        errs = research_workflow.validate_proposal(body.record_kind, body.record_id, body.field, body.new_value, body.source_url)
        if errs:
            raise HTTPException(400, '; '.join(errs))
        rc = research_workflow.propose(session, user, body.record_kind, body.record_id, body.field, body.new_value, body.source_url, body.source_title, body.note)
        session.flush()
        audit_log.record(session, 'staff', user.id, 'research_change_proposed', 'research_change', str(rc.id), commit=False)
        session.commit()
        return {'id': rc.id, 'status': rc.status}

    @app.post('/api/staff/research/changes/{change_id}/review')
    def research_review(change_id: int, body: ReviewIn, user=Depends(check_csrf), session=Depends(get_session)):
        from .models import ResearchChange
        rc = session.get(ResearchChange, change_id)
        if not rc:
            raise HTTPException(404, 'Change not found')
        try:
            research_workflow.review(session, user, rc, body.decision, body.review_note)
        except PermissionError as exc:
            audit_log.record(session, 'staff', user.id, 'research_change_review', 'research_change', str(change_id), outcome='denied')
            raise HTTPException(403, str(exc))
        except ValueError as exc:
            raise HTTPException(409, str(exc))
        audit_log.record(session, 'staff', user.id, 'research_change_' + ('approved' if body.decision == 'approve' else 'rejected'), 'research_change', str(change_id), commit=False)
        session.commit()
        return {'id': rc.id, 'status': rc.status}

    @app.get('/api/staff/research/changes/approved.json')
    def research_approved_export(user=Depends(get_user), session=Depends(get_session)):
        if user.role != 'admin':
            raise HTTPException(403, 'Administrator permission required')
        from fastapi.responses import Response
        audit_log.record(session, 'staff', user.id, 'research_approved_export', 'research_change', None)
        return Response(json.dumps(research_workflow.approved_export(session), ensure_ascii=False, indent=1), media_type='application/json',
                        headers={'Content-Disposition': 'attachment; filename="unidex_approved_research_changes.json"', 'Cache-Control': 'no-store'})

    @app.get('/api/staff/research/export.xlsx')
    def research_export_xlsx(user=Depends(get_user), session=Depends(get_session)):
        from fastapi.responses import Response
        audit_log.record(session, 'staff', user.id, 'research_export_xlsx', 'research', None)
        return Response(research_workflow.export_xlsx(), media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                        headers={'Content-Disposition': 'attachment; filename="unidex_research.xlsx"', 'Cache-Control': 'no-store'})

    @app.post('/api/staff/research/import.xlsx')
    async def research_import_xlsx(request: Request, user=Depends(check_csrf), session=Depends(get_session)):
        data = await request.body()
        rows, errs = research_workflow.parse_import(data[:research_workflow.MAX_IMPORT_BYTES + 1])
        if errs:
            audit_log.record(session, 'staff', user.id, 'research_import_xlsx', 'research', None, outcome='error', detail=f'{len(errs)} errors')
            return JSONResponse({'created': 0, 'errors': errs[:50]}, status_code=200)
        for r in rows:
            research_workflow.propose(session, user, r['kind'], r['record_id'], r['field'], r['new_value'], r['source_url'], r['source_title'], r['note'], origin='excel')
        audit_log.record(session, 'staff', user.id, 'research_import_xlsx', 'research', None, detail=f'{len(rows)} proposals', commit=False)
        session.commit()
        return {'created': len(rows), 'errors': []}

    @app.get('/api/staff/audit')
    def audit_events(user=Depends(get_user), session=Depends(get_session), limit: int = Query(100, ge=1, le=500)):
        if user.role != 'admin':
            raise HTTPException(403, 'Administrator permission required')
        from .models import AuditEvent
        rows = session.scalars(select(AuditEvent).order_by(AuditEvent.id.desc()).limit(limit))
        return {'items': [{'id': a.id, 'actor_type': a.actor_type, 'actor_id': a.actor_id, 'action': a.action, 'entity': a.entity,
                           'entity_ref': a.entity_ref, 'outcome': a.outcome, 'detail': a.detail, 'created_at': a.created_at.isoformat()} for a in rows]}

    # ------------------------------------------------------------------ admin: personal invitations
    @app.post('/api/staff/invitations', status_code=201)
    def create_invitation(body: InvitationIn, user=Depends(check_csrf), session=Depends(get_session)):
        if user.role != 'admin':
            raise HTTPException(403, 'Administrator permission required')
        if not settings.invitation_registration_enabled:
            raise HTTPException(409, 'Invitation-based registration is disabled on this server')
        if session.scalar(select(StudentAccount.id).where(StudentAccount.username == body.email)) or \
                session.scalar(select(Staff.id).where(Staff.username == body.email)):
            raise HTTPException(409, 'An account already exists for this email')
        if body.enquiry_id is not None and not session.get(Enquiry, body.enquiry_id):
            raise HTTPException(422, 'Unknown enquiry')
        now = utc_now()
        # One active invitation per email: revoke earlier active ones.
        for old in session.scalars(select(StudentInvitation).where(StudentInvitation.email == body.email,
                                                                    StudentInvitation.used_at.is_(None),
                                                                    StudentInvitation.revoked_at.is_(None))):
            old.revoked_at = now
        code = make_invitation_code()
        inv = StudentInvitation(email=body.email, code_hash=hash_code(settings.session_secret, code), created_by_id=user.id,
                                enquiry_id=body.enquiry_id, created_at=now, expires_at=now + timedelta(days=INVITATION_DAYS))
        session.add(inv)
        if body.enquiry_id is not None:
            session.add(EnquiryEvent(enquiry_id=body.enquiry_id, actor_id=user.id, event_type='invited',
                                     detail='Personal account invitation issued', happened_at=now))
        session.commit()
        audit.info('invitation_created id=%s by=%s', inv.id, user.id)
        # The code is shown once and never stored in plain text.
        return {'id': inv.id, 'email': inv.email, 'code': code, 'expires_at': inv.expires_at.isoformat() + 'Z'}

    @app.get('/api/staff/invitations')
    def list_invitations(user=Depends(get_user), session=Depends(get_session)):
        if user.role != 'admin':
            raise HTTPException(403, 'Administrator permission required')
        now = utc_now()
        rows = session.scalars(select(StudentInvitation).options(selectinload(StudentInvitation.created_by))
                               .order_by(StudentInvitation.created_at.desc()).limit(200))
        return {'items': [invitation_view(i, now) for i in rows]}

    @app.post('/api/staff/invitations/{invitation_id}/revoke')
    def revoke_invitation(invitation_id: int, user=Depends(check_csrf), session=Depends(get_session)):
        if user.role != 'admin':
            raise HTTPException(403, 'Administrator permission required')
        inv = session.get(StudentInvitation, invitation_id)
        if not inv:
            raise HTTPException(404, 'Invitation not found')
        if inv.used_at or inv.revoked_at:
            raise HTTPException(409, 'Invitation is no longer active')
        inv.revoked_at = utc_now()
        session.commit()
        return {'revoked': True}


def consume_invitation(session, settings, email: str, code: str) -> StudentInvitation | None:
    """Return the matching active invitation for this email, or None. Constant-time hash lookup."""
    if not code or not code.upper().startswith('UNX'):
        return None
    inv = session.scalar(select(StudentInvitation).where(StudentInvitation.code_hash == hash_code(settings.session_secret, code)))
    now = utc_now()
    if not inv or inv.email != email or inv.used_at or inv.revoked_at or inv.expires_at <= now:
        return None
    return inv
