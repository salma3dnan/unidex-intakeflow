"""Student journey (M11): academic profile, personal recommendations, application requests, tracking and messages,
and the staff review side. Synthetic data only on staging. Messages must not carry documents or passwords."""
from __future__ import annotations

import re

from fastapi import Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select
from typing import Literal

from . import accounts, audit_log, directory, programmes
from .models import ApplicationMessage, StudentAccount, StudentApplication, StudentProfile, Staff, utc_now

STATUSES = ('submitted', 'under_review', 'info_requested', 'sent_to_institution', 'offer_received', 'unsuccessful', 'withdrawn')
PID = re.compile(r'^my-[a-z0-9-]{1,90}--[a-z0-9-]{1,80}$')


class ProfileIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    qualification: Literal['secondary_gcc', 'spm', 'igcse_olevel', 'stpm', 'a_level', 'ib', 'foundation', 'diploma', 'bachelor', 'master'] | None = None
    english_test: Literal['ielts', 'toefl_ibt', 'pte', 'muet', 'none'] | None = None
    english_score: float | None = Field(None, ge=0, le=120)
    budget_myr: int | None = Field(None, ge=0, le=2_000_000)
    preferred_field: str | None = Field(None, max_length=30)
    preferred_level: str | None = Field(None, max_length=30)
    preferred_state: str | None = Field(None, max_length=30)
    student_type: Literal['international', 'local'] = 'international'


class ApplyIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    programme_id: str = Field(min_length=8, max_length=180)
    message: str | None = Field(None, max_length=1500)


class MessageIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    body: str = Field(min_length=1, max_length=2000)


class StatusIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    status: Literal['under_review', 'info_requested', 'sent_to_institution', 'offer_received', 'unsuccessful']
    message: str | None = Field(None, max_length=2000)


def profile_dict(p: StudentProfile | None) -> dict:
    if not p:
        return {'student_type': 'international'}
    return {k: getattr(p, k) for k in ('qualification', 'english_test', 'english_score', 'budget_myr', 'preferred_field', 'preferred_level', 'preferred_state', 'student_type')}


def app_view(a: StudentApplication, session, staff_view=False) -> dict:
    msgs = session.scalars(select(ApplicationMessage).where(ApplicationMessage.application_id == a.id).order_by(ApplicationMessage.created_at)).all()
    out = {'id': a.id, 'reference': a.reference, 'programme_id': a.programme_id, 'programme_title': a.programme_title,
           'institution_id': a.institution_id, 'institution_name': (directory.get(a.institution_id) or {}).get('name'),
           'status': a.status, 'eligibility': a.eligibility, 'created_at': a.created_at.isoformat(), 'updated_at': a.updated_at.isoformat(),
           'messages': [{'from': m.sender_kind, 'body': m.body, 'at': m.created_at.isoformat()} for m in msgs]}
    if staff_view:
        st = session.get(StudentAccount, a.student_account_id)
        out['student'] = {'id': st.id, 'display_name': st.display_name, 'case_id': st.case_id} if st else None
        out['profile'] = profile_dict(session.scalar(select(StudentProfile).where(StudentProfile.student_account_id == a.student_account_id)))
    return out


def notify(session, a: StudentApplication) -> None:
    """Transactional notice to a verified address: reference + sign-in link only."""
    st = session.get(StudentAccount, a.student_account_id)
    if st and st.contact_verified:
        base = (accounts.os.getenv('PUBLIC_BASE_URL') or accounts.os.getenv('RENDER_EXTERNAL_URL') or '').rstrip('/')
        accounts.enqueue(session, st.username, 'application_update', {'reference': a.reference, 'link': f'{base}/student'})


def register(app, get_session, get_user, check_csrf, student_auth, student_csrf):
    def clean_profile(body: ProfileIn) -> dict:
        d = body.model_dump()
        for k, table in (('preferred_field', programmes.FIELDS), ('preferred_level', programmes.LEVELS), ('preferred_state', directory.STATES)):
            if d[k] and d[k] not in table:
                raise HTTPException(400, f'unknown {k}')
            d[k] = d[k] or None
        if d['english_test'] in (None, 'none'):
            d['english_score'] = None
        return d

    def my_profile(session, student):
        return session.scalar(select(StudentProfile).where(StudentProfile.student_account_id == student.id))

    @app.get('/api/student/profile')
    def get_profile(student=Depends(student_auth), session=Depends(get_session)):
        return profile_dict(my_profile(session, student))

    @app.put('/api/student/profile')
    def put_profile(body: ProfileIn, student=Depends(student_csrf), session=Depends(get_session)):
        d = clean_profile(body)
        p = my_profile(session, student) or StudentProfile(student_account_id=student.id)
        for k, v in d.items():
            setattr(p, k, v)
        p.updated_at = utc_now(); session.add(p)
        audit_log.record(session, 'student', student.id, 'profile_updated', commit=False)
        session.commit()
        return profile_dict(p)

    @app.get('/api/student/recommendations')
    def my_recommendations(student=Depends(student_auth), session=Depends(get_session)):
        return programmes.personal_recommendations(profile_dict(my_profile(session, student)))

    @app.get('/api/student/assess/{pid}')
    def assess_one(pid: str, student=Depends(student_auth), session=Depends(get_session)):
        p = next((x for x in programmes.load()['items'] if x['id'] == pid), None) if PID.match(pid) else None
        if not p:
            raise HTTPException(404, 'Programme not found')
        return programmes.assess(p, profile_dict(my_profile(session, student)))

    @app.get('/api/student/applications')
    def my_applications(student=Depends(student_auth), session=Depends(get_session)):
        rows = session.scalars(select(StudentApplication).where(StudentApplication.student_account_id == student.id).order_by(StudentApplication.created_at.desc()))
        return {'items': [app_view(a, session) for a in rows]}

    @app.post('/api/student/applications', status_code=201)
    def apply(body: ApplyIn, student=Depends(student_csrf), session=Depends(get_session)):
        p = next((x for x in programmes.load()['items'] if x['id'] == body.programme_id), None) if PID.match(body.programme_id) else None
        if not p:
            raise HTTPException(404, 'Programme not found')
        if session.scalar(select(StudentApplication).where(StudentApplication.student_account_id == student.id, StudentApplication.programme_id == p['id'])):
            raise HTTPException(409, 'You already have a request for this programme')
        active = session.scalar(select(func.count()).select_from(StudentApplication).where(StudentApplication.student_account_id == student.id,
                                StudentApplication.status.notin_(('withdrawn', 'unsuccessful')))) or 0
        if active >= 10:
            raise HTTPException(429, 'Up to 10 active requests per student')
        a_ = programmes.assess(p, profile_dict(my_profile(session, student)))
        n = (session.scalar(select(func.max(StudentApplication.id))) or 0) + 1
        a = StudentApplication(reference=f'APP-{n:04d}', student_account_id=student.id, programme_id=p['id'], institution_id=p['institution_id'],
                               programme_title=p['title'][:250], status='submitted', eligibility=a_['status'], created_at=utc_now(), updated_at=utc_now())
        session.add(a); session.flush()
        if body.message:
            session.add(ApplicationMessage(application_id=a.id, sender_kind='student', sender_id=student.id, body=body.message.strip(), created_at=utc_now()))
        audit_log.record(session, 'student', student.id, 'application_submitted', 'student_application', a.reference, commit=False)
        session.commit()
        return app_view(a, session)

    def own_app(session, student, app_id):
        a = session.get(StudentApplication, app_id)
        if not a or a.student_account_id != student.id:
            raise HTTPException(404, 'Application not found')
        return a

    @app.post('/api/student/applications/{app_id}/messages', status_code=201)
    def student_message(app_id: int, body: MessageIn, student=Depends(student_csrf), session=Depends(get_session)):
        a = own_app(session, student, app_id)
        session.add(ApplicationMessage(application_id=a.id, sender_kind='student', sender_id=student.id, body=body.body.strip(), created_at=utc_now()))
        a.updated_at = utc_now(); session.commit()
        return app_view(a, session)

    @app.post('/api/student/applications/{app_id}/withdraw')
    def withdraw(app_id: int, student=Depends(student_csrf), session=Depends(get_session)):
        a = own_app(session, student, app_id)
        if a.status in ('withdrawn', 'unsuccessful', 'offer_received'):
            raise HTTPException(409, 'This request can no longer be withdrawn')
        a.status, a.updated_at = 'withdrawn', utc_now()
        audit_log.record(session, 'student', student.id, 'application_withdrawn', 'student_application', a.reference, commit=False)
        session.commit()
        return app_view(a, session)

    @app.get('/api/staff/analytics/journey')
    def journey_analytics(user=Depends(get_user), session=Depends(get_session)):
        if user.role != 'admin':
            raise HTTPException(403, 'Administrator permission required')
        return analytics(session)

    # ---------------- staff side
    def staff_scope(q, user):
        return q if user.role == 'admin' else q.where((StudentApplication.assigned_staff_id == user.id) | (StudentApplication.assigned_staff_id.is_(None)))

    @app.get('/api/staff/applications')
    def staff_applications(status: str = Query('', pattern='^(|' + '|'.join(STATUSES) + ')$'), user=Depends(get_user), session=Depends(get_session)):
        q = staff_scope(select(StudentApplication), user).order_by(StudentApplication.updated_at.desc()).limit(200)
        if status:
            q = q.where(StudentApplication.status == status)
        rows = session.scalars(q).all()
        counts = dict(session.execute(staff_scope(select(StudentApplication.status, func.count()), user).group_by(StudentApplication.status)).all())
        return {'items': [app_view(a, session, True) for a in rows], 'counts': {s: counts.get(s, 0) for s in STATUSES}}

    def staff_app(session, user, app_id):
        a = session.get(StudentApplication, app_id)
        if not a or (user.role != 'admin' and a.assigned_staff_id not in (None, user.id)):
            raise HTTPException(404, 'Application not found')
        return a

    @app.post('/api/staff/applications/{app_id}/status')
    def staff_status(app_id: int, body: StatusIn, user=Depends(check_csrf), session=Depends(get_session)):
        a = staff_app(session, user, app_id)
        if a.status == 'withdrawn':
            raise HTTPException(409, 'The student withdrew this request')
        a.status, a.updated_at = body.status, utc_now()
        if a.assigned_staff_id is None:
            a.assigned_staff_id = user.id
        if body.message:
            session.add(ApplicationMessage(application_id=a.id, sender_kind='staff', sender_id=user.id, body=body.message.strip(), created_at=utc_now()))
        audit_log.record(session, 'staff', user.id, 'application_status_' + body.status, 'student_application', a.reference, commit=False)
        notify(session, a)
        session.commit()
        return app_view(a, session, True)

    @app.post('/api/staff/applications/{app_id}/messages', status_code=201)
    def staff_message(app_id: int, body: MessageIn, user=Depends(check_csrf), session=Depends(get_session)):
        a = staff_app(session, user, app_id)
        session.add(ApplicationMessage(application_id=a.id, sender_kind='staff', sender_id=user.id, body=body.body.strip(), created_at=utc_now()))
        a.updated_at = utc_now()
        if a.assigned_staff_id is None:
            a.assigned_staff_id = user.id
        notify(session, a)
        session.commit()
        return app_view(a, session, True)


def analytics(session) -> dict:
    """Aggregates only; counts below 3 are shown as '<3' so no single student can be singled out."""
    from .models import Enquiry
    def mask(n):
        return n if n >= 3 or n == 0 else '<3'
    status = dict(session.execute(select(StudentApplication.status, func.count()).group_by(StudentApplication.status)).all())
    inst = session.execute(select(StudentApplication.institution_id, func.count()).group_by(StudentApplication.institution_id)
                           .order_by(func.count().desc()).limit(10)).all()
    quals = dict(session.execute(select(StudentProfile.qualification, func.count()).group_by(StudentProfile.qualification)).all())
    load = session.execute(select(Staff.display_name, func.count()).select_from(StudentApplication).join(Staff, Staff.id == StudentApplication.assigned_staff_id)
                           .where(StudentApplication.status.notin_(('withdrawn', 'unsuccessful', 'offer_received'))).group_by(Staff.display_name)).all()
    enq = dict(session.execute(select(Enquiry.status, func.count()).group_by(Enquiry.status)).all())
    total = sum(status.values())
    decided = status.get('offer_received', 0) + status.get('unsuccessful', 0)
    return {'applications_total': total, 'by_status': {k: mask(v) for k, v in status.items()},
            'offer_rate_of_decided': (round(status.get('offer_received', 0) / decided * 100) if decided >= 3 else None),
            'top_institutions': [{'institution': (directory.get(i) or {}).get('name', i), 'requests': mask(n)} for i, n in inst],
            'profiles_by_qualification': {(k or 'not_set'): mask(v) for k, v in quals.items()},
            'staff_open_workload': [{'staff': n, 'open': c} for n, c in load],
            'enquiries_by_status': {k: mask(v) for k, v in enq.items()},
            'privacy_note': 'Aggregates only. Counts below 3 are shown as <3.'}
