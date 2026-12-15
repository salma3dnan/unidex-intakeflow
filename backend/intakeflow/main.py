from __future__ import annotations
import csv, io, json, os, secrets, re, time, threading
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from argon2 import PasswordHasher, exceptions as argon_errors
from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.responses import FileResponse, StreamingResponse, RedirectResponse, PlainTextResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel, Field, field_validator
from typing import Literal
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import selectinload
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from .db import make_session_factory
from .models import Staff, Case, Stage, DocumentRequirement, FollowupTask, CaseEvent, StudentAccount, StudentAccountLink, StudentPublication, StudentPublicRequirement, StudentPublicMilestone, PublicationDraft, PublicationRecord, utc_now
from .startup_policy import assert_migrated
from . import audit_log
from .seed import seed
from .student_seed import seed_student_demo
from .attention import evaluate_case
from .analytics import overview
from .time_metrics import elapsed_stage_days
from .settings import load_settings
from .security import RateLimiter, install_security_middleware, configure_logging, client_ip, audit
from .public_api import register_m10_routes, consume_invitation
from .models import Enquiry
from .publication import (PublicationContent, DraftSave, PublishRequest, WithdrawRequest,
    public_content, make_public_application, head_record, existing_publication,
    write_public_snapshot, history_item)

ROOT = Path(__file__).resolve().parents[2]
LOCAL_DATE_ZONE = ZoneInfo('Asia/Kuala_Lumpur')
DOC_STATUSES = {'missing','received','correction','verified'}
REASONS = {'unreadable','expired','missing_page','mismatch','other'}
ph = PasswordHasher()


def get_today():
    return datetime.now(LOCAL_DATE_ZONE).date()


def get_now():
    return utc_now()


class Credentials(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=200)




class NewStudentRegistration(BaseModel):
    display_name: str = Field(min_length=3, max_length=100)
    email: str = Field(min_length=6, max_length=80)
    password: str = Field(min_length=12, max_length=128)
    service_interest: Literal['university','english','other']
    invitation_code: str = Field(min_length=4, max_length=80)

    @field_validator('display_name')
    @classmethod
    def validate_name(cls, value):
        value = re.sub(r'\s+', ' ', value).strip()
        if len(value) < 3 or not any(c.isalpha() for c in value) or any(ord(c) < 32 for c in value):
            raise ValueError('Please enter a valid student name')
        return value

    @field_validator('email')
    @classmethod
    def validate_email(cls, value):
        value=value.strip().lower()
        if not re.fullmatch(r'[a-z0-9][a-z0-9._+\-]{0,63}@[a-z0-9-]+(?:\.[a-z0-9-]+)+',value,re.I):
            raise ValueError('A valid email address is required')
        return value

    @field_validator('password')
    @classmethod
    def validate_password(cls, value):
        if not (re.search(r'[A-Z]',value) and re.search(r'[a-z]',value) and re.search(r'[0-9]',value)):
            raise ValueError('Password needs uppercase and lowercase letters and a number')
        return value


class VerifiedCaseLink(BaseModel):
    case_code: str = Field(min_length=5,max_length=16)
    identity_confirmed: Literal[True]
    evidence_note: str = Field(min_length=12,max_length=300)

    @field_validator('evidence_note')
    @classmethod
    def validate_evidence(cls,value):
        value=value.strip()
        if len(value)<12: raise ValueError('Describe how identity was verified')
        return value

class DocumentUpdate(BaseModel):
    status: Literal['missing', 'received', 'correction', 'verified']
    correction_reason: Literal['unreadable', 'expired', 'missing_page', 'mismatch', 'other'] | None = None


class StageUpdate(BaseModel):
    stage_id: int
    reason: str = Field(min_length=5, max_length=240)

    @field_validator('reason')
    @classmethod
    def meaningful_reason(cls, value: str):
        value = value.strip()
        if len(value) < 5:
            raise ValueError('Please provide a meaningful reason (at least 5 non-space characters)')
        return value


class TaskUpdate(BaseModel):
    completed: bool


def serialize_event(event):
    return {'id':event.id,'type':event.event_type,'message':event.message,'at':event.happened_at.isoformat()+'Z','actor':event.actor.display_name if event.actor else 'System','evidence':json.loads(event.payload_json)}


def serialize_case(case, today, now, detail=False):
    alerts=evaluate_case(case,today,now)
    result={'id':case.id,'code':case.code,'student_alias':case.student_alias,'program':case.program,
      'stage':case.stage.name,'stage_id':case.stage.id,
      'stage_age_days':elapsed_stage_days(case.stage_started_at,now),
      'intake_date':case.intake_date.isoformat() if case.intake_date else None,
      'days_to_intake':(case.intake_date-today).days if case.intake_date else None,
      'assigned_staff':case.assigned_staff.display_name if case.assigned_staff else None,
      'partner':case.partner.name if case.partner else None,
      'outstanding_documents':sum(d.status != 'verified' for d in case.documents),
      'alert_count':len(alerts),'alerts':alerts}
    if detail:
        result['documents']=[{'id':d.id,'label':d.label,'status':d.status,'correction_reason':d.correction_reason,'updated_at':d.updated_at.isoformat()+'Z'} for d in sorted(case.documents,key=lambda x:x.id)]
        result['tasks']=[{'id':t.id,'title':t.title,'due_date':t.due_date.isoformat(),'completed':t.completed_at is not None} for t in sorted(case.tasks,key=lambda x:x.id)]
        result['events']=[serialize_event(e) for e in sorted(case.events,key=lambda x:(x.happened_at,x.id),reverse=True)]
    return result


def get_session(request:Request):
    with request.app.state.Session() as s:
        try:
            yield s
        except Exception:
            s.rollback()
            raise


def get_user(request:Request, session=Depends(get_session)):
    token=request.cookies.get('intakeflow_session')
    if not token:
        raise HTTPException(401,'Sign in required')
    try:
        payload=request.app.state.signer.loads(token,max_age=8*60*60)
    except (BadSignature, SignatureExpired):
        raise HTTPException(401,'Session expired or invalid')
    user=session.get(Staff,payload.get('uid'))
    if not user:
        raise HTTPException(401,'Account no longer exists')
    request.state.csrf=payload.get('csrf')
    return user


def check_csrf(request:Request, user=Depends(get_user)):
    if not secrets.compare_digest(request.headers.get('X-CSRF-Token',''),request.state.csrf or '_none_'):
        raise HTTPException(403,'CSRF token missing or invalid')
    # Strict browser same-site cookie, no cross-origin CORS. Additional origin check.
    origin=request.headers.get('origin')
    if origin:
        from urllib.parse import urlsplit
        original=urlsplit(origin)
        target=urlsplit(str(request.base_url))
        if (original.scheme,original.netloc)!=(target.scheme,target.netloc):
            raise HTTPException(403,'Cross-origin write not permitted')
    return user


def case_query():
    return select(Case).options(selectinload(Case.stage),selectinload(Case.partner),selectinload(Case.assigned_staff),selectinload(Case.documents),selectinload(Case.tasks),selectinload(Case.events).selectinload(CaseEvent.actor))


def authorized_case(session,case_id:int,user:Staff,lock:bool=False):
    query=case_query().where(Case.id==case_id)
    # SQLite has no SELECT FOR UPDATE. Acquire a RESERVED write transaction
    # before reading any mutable case state to serialize concurrent demo edits.
    # Production PostgreSQL uses the case row lock below.
    if lock and session.get_bind().dialect.name=='sqlite':
        try:
            session.connection().exec_driver_sql('BEGIN IMMEDIATE')
        except OperationalError as exc:
            raise HTTPException(409,'Another case edit is in progress; retry after refreshing') from exc
    # Serialize edits to one case on PostgreSQL.
    if lock and session.get_bind().dialect.name=='postgresql':
        query=query.with_for_update(of=Case)
    case=session.scalar(query)
    if not case:
        raise HTTPException(404,'Case not found')
    if user.role!='admin' and case.assigned_staff_id!=user.id:
        raise HTTPException(403,'Case is not assigned to this staff member')
    return case


def all_visible_cases(session,user:Staff):
    q=case_query()
    if user.role!='admin': q=q.where(Case.assigned_staff_id==user.id)
    return list(session.scalars(q).all())


def create_app(database_url:str|None=None, seed_demo:bool|None=None):
    """seed_demo=None reads DEMO_MODE (default false). Production refuses demo data and unsafe settings."""
    configure_logging()
    db_url = database_url or os.getenv('DATABASE_URL') or f'sqlite:///{ROOT / "backend" / "intakeflow_demo.db"}'
    settings = load_settings(db_url, seed_demo)
    seed_demo = settings.demo_mode
    engine, Session = make_session_factory(db_url)
    secret = settings.session_secret

    @asynccontextmanager
    async def lifespan(app:FastAPI):
        # Database initialization and upgrades belong to the explicit Alembic setup.
        # Never create, stamp, or upgrade unrecognized schemas during app startup.
        assert_migrated(engine)
        if seed_demo:
            with Session() as s:
                seed(s)
                seed_student_demo(s)
        yield
        engine.dispose()

    app=FastAPI(title='IntakeFlow API',version='0.1.0',lifespan=lifespan)
    app.state.Session=Session
    app.state.signer=URLSafeTimedSerializer(secret,salt='intakeflow-session-v1')
    app.state.student_signer=URLSafeTimedSerializer(secret,salt='intakeflow-student-session-v1')
    app.state.db_url=db_url
    app.state.settings=settings
    app.state.limiter=limiter=RateLimiter(secret)
    app.state.demo_registration_enabled=settings.demo_registration_enabled
    cookie_secure=settings.cookie_secure
    install_security_middleware(app,settings)
    if settings.allowed_hosts:
        app.add_middleware(TrustedHostMiddleware,allowed_hosts=list(settings.allowed_hosts)+['localhost','127.0.0.1','testserver'])
    if settings.staging_notice:
        @app.middleware('http')
        async def staging_noindex(request,call_next):
            response=await call_next(request)
            response.headers['X-Robots-Tag']='noindex, nofollow'
            return response

    @app.get('/api/health')
    def health():
        notice={'staging_notice':True} if settings.staging_notice else {}
        if settings.is_production: return {'status':'ok',**notice}
        return {'status':'ok',**notice,'demo_mode':seed_demo,'environment':settings.env,'database':'sqlite' if db_url.startswith('sqlite') else 'postgresql'}

    @app.get('/api/ready')
    def ready(session=Depends(get_session)):
        from sqlalchemy import text as sql_text
        try: session.execute(sql_text('SELECT 1'))
        except Exception: raise HTTPException(503,'Database unavailable')
        return {'status':'ready'}

    def guarded_login(session,request,username,password,lookup):
        """Shared credential check with database-backed throttling of failed attempts."""
        ip=client_ip(request)
        limiter.check(session,'login_ip',ip,'Too many sign-in attempts. Try again in 15 minutes')
        limiter.check(session,'login_user',username,'Too many sign-in attempts. Try again in 15 minutes')
        candidate=lookup()
        try: valid=bool(candidate) and ph.verify(candidate.password_hash,password)
        except (argon_errors.VerifyMismatchError,argon_errors.VerificationError,argon_errors.InvalidHashError): valid=False
        if not valid:
            limiter.hit(session,'login_ip',ip,commit=False); limiter.hit(session,'login_user',username)
            audit.info('login_failed')
            audit_log.record(session,'public',None,'login_failed',outcome='denied')
            return None
        limiter.clear(session,'login_user',username)
        audit_log.record(session,'staff' if isinstance(candidate,Staff) else 'student',candidate.id,'login_success')
        return candidate

    @app.post('/api/auth/login')
    def login(creds:Credentials,request:Request,response:Response,session=Depends(get_session)):
        user=guarded_login(session,request,creds.username,creds.password,lambda:session.scalar(select(Staff).where(Staff.username==creds.username)))
        if not user:
            raise HTTPException(401,'Incorrect credentials')
        csrf=secrets.token_urlsafe(24)
        token=app.state.signer.dumps({'uid':user.id,'csrf':csrf})
        secure=cookie_secure
        response.set_cookie('intakeflow_session',token,httponly=True,samesite='strict',secure=secure,max_age=8*60*60,path='/')
        return {'user':{'id':user.id,'display_name':user.display_name,'role':user.role},'csrf':csrf}

    @app.get('/api/me')
    def me(request:Request,user=Depends(get_user)):
        return {'user':{'id':user.id,'display_name':user.display_name,'role':user.role},'csrf':request.state.csrf}

    @app.post('/api/auth/logout')
    def logout(response:Response, _=Depends(check_csrf)):
        response.delete_cookie('intakeflow_session',path='/')
        return {'status':'signed_out'}

    # Student identity and publication are independent from staff cases. This API
    # never serializes Case, CaseEvent, internal DocumentRequirement or analytics.
    def student_auth(request: Request, session=Depends(get_session)):
        token = request.cookies.get('intakeflow_student_session')
        if not token:
            raise HTTPException(401, 'Student sign in required')
        try:
            payload = app.state.student_signer.loads(token, max_age=8*60*60)
        except (BadSignature, SignatureExpired):
            raise HTTPException(401, 'Student session expired or invalid')
        if not isinstance(payload, dict) or not isinstance(payload.get('uid'), int):
            raise HTTPException(401, 'Invalid student session')
        student = session.get(StudentAccount, payload['uid'])
        if not student:
            raise HTTPException(401, 'Student account is unavailable')
        request.state.student_csrf = payload.get('csrf')
        return student

    def student_csrf(request: Request, student=Depends(student_auth)):
        csrf = request.state.student_csrf
        if not isinstance(csrf, str) or not secrets.compare_digest(request.headers.get('X-CSRF-Token',''), csrf):
            raise HTTPException(403, 'Student CSRF check failed')
        origin = request.headers.get('origin')
        if origin:
            from urllib.parse import urlsplit
            o, t = urlsplit(origin), urlsplit(str(request.base_url))
            if (o.scheme, o.netloc) != (t.scheme, t.netloc):
                raise HTTPException(403, 'Cross-origin write not permitted')
        return student

    def own_publication(session, student, case_id=None):
        # Do not allow a case ID in a request to change the student scope.
        if case_id is not None and case_id != student.case_id:
            raise HTTPException(404, 'Published application unavailable')
        if student.case_id is None:
            return None
        pub = session.scalar(select(StudentPublication).options(
            selectinload(StudentPublication.requirements),
            selectinload(StudentPublication.milestones)).where(
            StudentPublication.case_id == student.case_id,
            StudentPublication.published.is_(True),
            StudentPublication.published_at.is_not(None)))
        if pub is None:
            return None
        return pub

    def public_payload(pub):
        if pub is None:
            return {'published':False,'application':None}
        return {'published':True,'application':make_public_application(pub.reference,public_content(pub),pub.published_at)}

    @app.get('/api/public/registration')
    def registration_mode():
        return {'personal_invitation':settings.invitation_registration_enabled,'demo_code':settings.demo_registration_enabled}

    @app.post('/api/student/register',status_code=201)
    def register_student(body:NewStudentRegistration,request:Request,session=Depends(get_session)):
        if not (settings.invitation_registration_enabled or app.state.demo_registration_enabled):
            raise HTTPException(404,'Registration is not enabled')
        limiter.consume(session,'register_ip',client_ip(request),'Too many registration attempts. Try again later')
        invitation=consume_invitation(session,settings,body.email,body.invitation_code) if settings.invitation_registration_enabled else None
        demo_ok=(invitation is None and app.state.demo_registration_enabled and settings.demo_invitation_code is not None
                 and secrets.compare_digest(body.invitation_code.strip(),settings.demo_invitation_code))
        if invitation is None and not demo_ok:
            raise HTTPException(403,'Invitation code is not valid for this email')
        if session.scalar(select(Staff.id).where(Staff.username==body.email)) or session.scalar(select(StudentAccount.id).where(StudentAccount.username==body.email)):
            raise HTTPException(409,'Unable to create this account. Check the details or sign in')
        account=StudentAccount(username=body.email,display_name=body.display_name,case_id=None,
            password_hash=ph.hash(body.password),service_interest=body.service_interest,
            registration_state='pending_review',registered_at=get_now(),contact_verified=False)
        session.add(account)
        try:
            session.flush()
            if invitation is not None:
                invitation.used_at=get_now(); invitation.account_id=account.id
            session.commit()
        except IntegrityError:
            session.rollback()
            raise HTTPException(409,'Unable to create this account. Check the details or sign in')
        audit.info('student_registered invitation=%s',('personal' if invitation else 'demo'))
        return {'created':True,'state':'pending_review','contact_verified':False,'invitation':'personal' if invitation else 'demo',
            'message':('Account created' if invitation else 'Demo account created')+'; no application has been submitted and no email was sent'}

    @app.post('/api/auth/unified-login')
    def unified_login(creds:Credentials,request:Request,response:Response,session=Depends(get_session)):
        found={}
        def lookup():
            found['staff']=session.scalar(select(Staff).where(Staff.username==creds.username))
            found['student']=session.scalar(select(StudentAccount).where(StudentAccount.username==creds.username)) if found['staff'] is None else None
            return found['staff'] or found['student']
        if not guarded_login(session,request,creds.username,creds.password,lookup): raise HTTPException(401,'Incorrect credentials')
        staff,student=found['staff'],found['student']
        csrf=secrets.token_urlsafe(24)
        secure=cookie_secure
        if staff:
            response.delete_cookie('intakeflow_student_session',path='/')
            response.set_cookie('intakeflow_session',app.state.signer.dumps({'uid':staff.id,'csrf':csrf}),
                httponly=True,samesite='strict',secure=secure,max_age=8*60*60,path='/')
            return {'role':'staff','redirect':'/staff','csrf':csrf,'display_name':staff.display_name}
        response.delete_cookie('intakeflow_session',path='/')
        response.set_cookie('intakeflow_student_session',app.state.student_signer.dumps({'uid':student.id,'csrf':csrf}),
            httponly=True,samesite='strict',secure=secure,max_age=8*60*60,path='/')
        return {'role':'student','redirect':'/student','csrf':csrf,'display_name':student.display_name}

    @app.get('/api/auth/session')
    def unified_session(request:Request,session=Depends(get_session)):
        for cookie,signer,model,role,route in (
            ('intakeflow_session',app.state.signer,Staff,'staff','/staff'),
            ('intakeflow_student_session',app.state.student_signer,StudentAccount,'student','/student')):
            token=request.cookies.get(cookie)
            if token:
                try:
                    p=signer.loads(token,max_age=8*60*60)
                    person=session.get(model,p.get('uid'))
                    if person:return {'authenticated':True,'role':role,'redirect':route}
                except (BadSignature,SignatureExpired,AttributeError,TypeError):pass
        return {'authenticated':False}

    @app.get('/api/staff/student-accounts/pending')
    def pending_accounts(user=Depends(get_user),session=Depends(get_session)):
        if user.role!='admin':raise HTTPException(403,'Administrator permission required')
        accounts=session.scalars(select(StudentAccount).where(StudentAccount.case_id.is_(None)).order_by(StudentAccount.id)).all()
        return {'accounts':[{'id':x.id,'display_name':x.display_name,'contact':x.username,
            'service_interest':x.service_interest,'state':x.registration_state,
            'contact_verified':x.contact_verified} for x in accounts]}

    @app.post('/api/staff/student-accounts/{account_id}/link')
    def link_student_to_case(account_id:int,body:VerifiedCaseLink,user=Depends(check_csrf),session=Depends(get_session)):
        if user.role!='admin':raise HTTPException(403,'Administrator permission required')
        if session.get_bind().dialect.name=='sqlite':
            session.connection().exec_driver_sql('BEGIN IMMEDIATE')
        stmt=select(StudentAccount).where(StudentAccount.id==account_id)
        if session.get_bind().dialect.name=='postgresql':stmt=stmt.with_for_update()
        account=session.scalar(stmt)
        if not account or account.case_id is not None:
            raise HTTPException(409,'Account is unavailable for linking')
        case=session.scalar(select(Case).where(Case.code==body.case_code))
        if not case:raise HTTPException(404,'Case not found')
        if session.scalar(select(StudentAccount.id).where(StudentAccount.case_id==case.id)):
            raise HTTPException(409,'Case already belongs to a student account')
        account.case_id=case.id
        account.registration_state='linked'
        session.add(StudentAccountLink(account_id=account.id,case_id=case.id,staff_id=user.id,
            evidence_note=body.evidence_note,linked_at=get_now()))
        try:session.commit()
        except IntegrityError:
            session.rollback();raise HTTPException(409,'Account or case was linked concurrently')
        return {'linked':True,'case_code':case.code}

    @app.post('/api/student/auth/login')
    def student_login(creds: Credentials, request: Request, response: Response, session=Depends(get_session)):
        student = guarded_login(session,request,creds.username,creds.password,lambda:session.scalar(select(StudentAccount).where(StudentAccount.username==creds.username)))
        if not student:
            raise HTTPException(401,'Incorrect student credentials')
        csrf = secrets.token_urlsafe(24)
        token = app.state.student_signer.dumps({'uid':student.id,'csrf':csrf})
        secure = cookie_secure
        response.set_cookie('intakeflow_student_session',token,httponly=True,samesite='strict',secure=secure,max_age=8*60*60,path='/')
        return {'student':{'display_name':student.display_name},'csrf':csrf}

    @app.get('/api/student/me')
    def student_me(request: Request, student=Depends(student_auth)):
        return {'student':{'display_name':student.display_name},'csrf':request.state.student_csrf}

    @app.get('/api/student/overview')
    def student_overview(student=Depends(student_auth),session=Depends(get_session)):
        pub=own_publication(session,student)
        result=public_payload(pub)
        if student.case_id is None:
            return {**result,'onboarding':{'state':'pending_review','service_interest':student.service_interest,
                'contact_verified':student.contact_verified,'application_submitted':False}}
        record=head_record(session,student.case_id)
        if record and record.kind=='withdrawn' and pub is None:
            return {**result,'withdrawn':True,'withdrawn_at':record.occurred_at.isoformat()+'Z'}
        if record and record.kind=='corrected' and pub is not None:
            return {**result,'corrected':True}
        return result

    @app.get('/api/student/cases/{case_id}')
    def student_case(case_id:int, student=Depends(student_auth),session=Depends(get_session)):
        pub=own_publication(session,student,case_id)
        if pub is None:
            raise HTTPException(404,'Published application unavailable')
        return public_payload(pub)

    @app.post('/api/student/auth/logout')
    def student_logout(response: Response, _=Depends(student_csrf)):
        response.delete_cookie('intakeflow_student_session',path='/')
        return {'status':'signed_out'}

    # Publication Desk: authorized staff edits an isolated, private candidate.
    # No Case/CaseEvent/DocumentRequirement data is serialized to students.
    def publication_access(session,case_id,user,lock=False):
        case=authorized_case(session,case_id,user,lock=lock)
        account=session.scalar(select(StudentAccount).where(StudentAccount.case_id==case_id))
        if account is None:
            raise HTTPException(409,'No student demo account exists for this case')
        return case,account

    def desk_result(session,case,account):
        draft=session.scalar(select(PublicationDraft).where(PublicationDraft.case_id==case.id))
        head=head_record(session,case.id)
        pub=existing_publication(session,case.id)
        records=list(session.scalars(select(PublicationRecord).where(
            PublicationRecord.case_id==case.id).order_by(PublicationRecord.version.desc())))
        return {'case_code':case.code,'student_display_name':account.display_name,
            'head_version':head.version if head else 0,
            'last_kind':head.kind if head else None,
            'current':public_payload(pub) if pub and pub.published and pub.published_at else public_payload(None),
            'draft':{'revision':draft.revision,'base_head_version':draft.base_head_version,
                     'content':json.loads(draft.content_json),'updated_at':draft.updated_at.isoformat()+'Z'} if draft else None,
            'history':[history_item(r) for r in records]}

    @app.get('/api/cases/{case_id}/publication')
    def publication_desk(case_id:int,user=Depends(get_user),session=Depends(get_session)):
        case,account=publication_access(session,case_id,user)
        return desk_result(session,case,account)

    @app.put('/api/cases/{case_id}/publication/draft')
    def save_publication_draft(case_id:int,body:DraftSave,user=Depends(check_csrf),session=Depends(get_session)):
        case,account=publication_access(session,case_id,user,lock=True)
        draft=session.scalar(select(PublicationDraft).where(PublicationDraft.case_id==case.id))
        head=head_record(session,case.id)
        version=head.version if head else 0
        if version!=body.expected_head_version or (draft.revision if draft else 0)!=body.expected_draft_revision:
            raise HTTPException(409,'Publication desk changed. Reload before saving to avoid overwriting another update')
        now=get_now()
        if draft is None:
            draft=PublicationDraft(case_id=case.id,revision=1,base_head_version=version,
                content_json=body.content.model_dump_json(),updated_by_id=user.id,updated_at=now)
            session.add(draft)
        else:
            draft.revision+=1
            draft.base_head_version=version
            draft.content_json=body.content.model_dump_json()
            draft.updated_by_id=user.id
            draft.updated_at=now
        session.commit()
        return {'saved':True,'draft_revision':draft.revision,'head_version':version}

    @app.get('/api/cases/{case_id}/publication/preview')
    def preview_publication(case_id:int,user=Depends(get_user),session=Depends(get_session)):
        case,account=publication_access(session,case_id,user)
        draft=session.scalar(select(PublicationDraft).where(PublicationDraft.case_id==case.id))
        if draft is None: raise HTTPException(404,'Save a private draft before previewing')
        head=head_record(session,case.id)
        if draft.base_head_version!=(head.version if head else 0):
            raise HTTPException(409,'Draft is based on an earlier release; review it before publishing')
        content=PublicationContent.model_validate_json(draft.content_json)
        return {'published':True,'application':make_public_application(case.code,content.model_dump(mode='json')),
            'preview':True,'draft_revision':draft.revision,'student':{'display_name':account.display_name}}

    @app.post('/api/cases/{case_id}/publication/publish')
    def publish_publication(case_id:int,body:PublishRequest,user=Depends(check_csrf),session=Depends(get_session)):
        case,account=publication_access(session,case_id,user,lock=True)
        draft=session.scalar(select(PublicationDraft).where(PublicationDraft.case_id==case.id))
        if draft is None: raise HTTPException(409,'There is no saved draft to publish')
        head=head_record(session,case.id)
        version=head.version if head else 0
        if version!=body.expected_head_version or draft.base_head_version!=version or draft.revision!=body.expected_draft_revision:
            raise HTTPException(409,'The draft or publication changed. Reload before publishing')
        content=PublicationContent.model_validate_json(draft.content_json)
        now=get_now()
        pub=existing_publication(session,case.id)
        write_public_snapshot(session,pub,case.id,case.code,content,now)
        kind='corrected' if head and head.kind!='withdrawn' else 'published'
        session.add(PublicationRecord(case_id=case.id,version=version+1,kind=kind,actor_id=user.id,
            occurred_at=now,content_json=content.model_dump_json(),reason=None))
        session.delete(draft)
        session.commit()
        return {'published':True,'version':version+1,'kind':kind,'published_at':now.isoformat()+'Z'}

    @app.post('/api/cases/{case_id}/publication/withdraw')
    def withdraw_publication(case_id:int,body:WithdrawRequest,user=Depends(check_csrf),session=Depends(get_session)):
        case,account=publication_access(session,case_id,user,lock=True)
        head=head_record(session,case.id)
        pub=existing_publication(session,case.id)
        if not head or head.version!=body.expected_head_version:
            raise HTTPException(409,'Publication version changed. Reload before withdrawal')
        if pub is None or not pub.published or pub.published_at is None:
            raise HTTPException(409,'There is no active publication to withdraw')
        content=public_content(pub)
        now=get_now()
        pub.published=False
        pub.published_at=None
        session.add(PublicationRecord(case_id=case.id,version=head.version+1,kind='withdrawn',
            actor_id=user.id,occurred_at=now,content_json=json.dumps(content,ensure_ascii=False),reason=body.reason))
        stale_draft=session.scalar(select(PublicationDraft).where(PublicationDraft.case_id==case.id))
        if stale_draft: session.delete(stale_draft)
        session.commit()
        return {'withdrawn':True,'version':head.version+1}

    @app.get('/api/stages')
    def stages(user=Depends(get_user),session=Depends(get_session)):
        return [{'id':s.id,'name':s.name,'sequence':s.sequence} for s in session.scalars(select(Stage).order_by(Stage.sequence))]

    @app.get('/api/briefing')
    def briefing(user=Depends(get_user),session=Depends(get_session)):
        today,now=get_today(),get_now()
        cases=all_visible_cases(session,user)
        results=[serialize_case(c,today,now) for c in cases]
        results.sort(key=lambda c:(0 if any(a['severity']=='urgent' for a in c['alerts']) else 1 if c['alerts'] else 2, c['days_to_intake'] if c['days_to_intake'] is not None else 100000,c['code']))
        return {'date':today.isoformat(),'timezone':'Asia/Kuala_Lumpur','synthetic':True,
          'user':{'display_name':user.display_name,'role':user.role},
          'cases':results, 'requires_attention':sum(bool(c['alerts']) for c in results),
          'overdue_followups':sum(1 for c in cases for t in c.tasks if not t.completed_at and t.due_date<today),
          'new_enquiries':session.scalar(select(func.count(Enquiry.id)).where(Enquiry.status=='new')) or 0}

    @app.get('/api/cases/{case_id}')
    def case_details(case_id:int,user=Depends(get_user),session=Depends(get_session)):
        return serialize_case(authorized_case(session,case_id,user),get_today(),get_now(),True)

    @app.post('/api/cases/{case_id}/documents/{document_id}')
    def update_document(case_id:int,document_id:int,body:DocumentUpdate,user=Depends(check_csrf),session=Depends(get_session)):
        case=authorized_case(session,case_id,user,lock=True)
        doc=next((x for x in case.documents if x.id==document_id),None)
        if not doc: raise HTTPException(404,'Document requirement not found for case')
        if body.status not in DOC_STATUSES: raise HTTPException(422,'Invalid document status')
        if body.status=='correction' and body.correction_reason not in REASONS:
            raise HTTPException(422,'An allowed correction reason is required')
        reason=body.correction_reason if body.status=='correction' else None
        if doc.status==body.status and doc.correction_reason==reason:
            return {'changed':False,'case':serialize_case(case,get_today(),get_now(),True)}
        previous=doc.status
        now=get_now()
        doc.status=body.status; doc.correction_reason=reason; doc.updated_at=now
        event=CaseEvent(case_id=case.id,actor_id=user.id,event_type='document_status_changed',message=f'{doc.label}: {previous} → {doc.status}',payload_json=json.dumps({'document_id':doc.id,'document':doc.label,'old_status':previous,'new_status':doc.status,'correction_reason':reason}),happened_at=now)
        session.add(event); session.commit(); session.expire_all()
        return {'changed':True,'case':serialize_case(authorized_case(session,case_id,user),get_today(),get_now(),True)}

    @app.post('/api/cases/{case_id}/stage')
    def update_stage(case_id:int,body:StageUpdate,user=Depends(check_csrf),session=Depends(get_session)):
        case=authorized_case(session,case_id,user,lock=True)
        new_stage=session.get(Stage,body.stage_id)
        if not new_stage: raise HTTPException(422,'Unknown stage')
        if new_stage.id==case.stage_id: raise HTTPException(409,'Case is already in that stage')
        if abs(new_stage.sequence - case.stage.sequence)!=1:
            raise HTTPException(422,'Stage changes must be adjacent; request reassessment for skipped stages')
        old_stage=case.stage.name
        now=get_now()
        elapsed_seconds=(now-case.stage_started_at).total_seconds()
        if elapsed_seconds < 0:
            raise HTTPException(409,'Stage entry timestamp is in the future; verify history before transition')
        elapsed_days=elapsed_seconds/86400
        event=CaseEvent(case_id=case.id,actor_id=user.id,event_type='stage_changed',message=f'{old_stage} → {new_stage.name}',payload_json=json.dumps({'from_stage':old_stage,'to_stage':new_stage.name,'from_stage_id':case.stage_id,'to_stage_id':new_stage.id,'stage_started_at_utc':case.stage_started_at.isoformat()+'Z','elapsed_seconds':elapsed_seconds,'elapsed_days':elapsed_days,'reason':body.reason}),happened_at=now)
        case.stage=new_stage; case.stage_started_at=now
        session.add(event); session.commit(); session.expire_all()
        return {'changed':True,'case':serialize_case(authorized_case(session,case_id,user),get_today(),get_now(),True)}

    @app.post('/api/cases/{case_id}/tasks/{task_id}')
    def update_task(case_id:int,task_id:int,body:TaskUpdate,user=Depends(check_csrf),session=Depends(get_session)):
        case=authorized_case(session,case_id,user,lock=True)
        task=next((t for t in case.tasks if t.id==task_id),None)
        if not task: raise HTTPException(404,'Follow-up task not found for case')
        if (task.completed_at is not None)==body.completed:
            return {'changed':False,'case':serialize_case(case,get_today(),get_now(),True)}
        now=get_now()
        task.completed_at=now if body.completed else None
        label='Completed' if body.completed else 'Reopened'
        session.add(CaseEvent(case_id=case.id,actor_id=user.id,event_type='task_status_changed',message=f'{label}: {task.title}',payload_json=json.dumps({'task_id':task.id,'completed':body.completed}),happened_at=now))
        session.commit(); session.expire_all()
        return {'changed':True,'case':serialize_case(authorized_case(session,case_id,user),get_today(),get_now(),True)}

    @app.get('/api/analytics/overview')
    def analytics_overview(user=Depends(get_user),session=Depends(get_session)):
        cases=all_visible_cases(session,user)
        ids=[c.id for c in cases]
        events=list(session.scalars(select(CaseEvent).where(CaseEvent.case_id.in_(ids)).order_by(CaseEvent.happened_at))) if ids else []
        scoped_staff = list(session.scalars(select(Staff).order_by(Staff.id))) if user.role == 'admin' else [user]
        return overview(cases,events,get_today(),get_now(),staff=scoped_staff)

    @app.get('/api/analytics/events.csv')
    def analytics_events(user=Depends(get_user),session=Depends(get_session)):
        cases=all_visible_cases(session,user); ids=[c.id for c in cases]
        code={c.id:c.code for c in cases}
        events=list(session.scalars(select(CaseEvent).where(CaseEvent.case_id.in_(ids)).order_by(CaseEvent.id))) if ids else []
        buf=io.StringIO()
        w=csv.writer(buf)
        w.writerow(['event_id','case_code','event_type','occurred_at_utc','from_stage','to_stage','elapsed_stage_days','old_doc_status','new_doc_status','correction_reason'])
        for e in events:
            p=json.loads(e.payload_json)
            w.writerow([e.id, code[e.case_id],e.event_type,e.happened_at.isoformat()+'Z',p.get('from_stage',''),p.get('to_stage',''),p.get('elapsed_days',''),p.get('old_status',''),p.get('new_status',''),p.get('correction_reason','')])
        return Response(buf.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename="intakeflow_synthetic_events.csv"','Cache-Control':'no-store'})

    register_m10_routes(app,settings,get_session,get_user,check_csrf,limiter)
    from . import documents as _documents
    _documents.register(app,settings,get_session,get_user,check_csrf,student_auth,student_csrf)
    from . import admin_setup as _admin_setup
    _admin_setup.register(app,get_session,limiter)
    from . import accounts as _accounts
    _accounts.register(app,settings,get_session,get_user,student_auth,student_csrf,limiter)
    from . import journey as _journey
    _journey.register(app,get_session,get_user,check_csrf,student_auth,student_csrf)

    # ---------------------------------------------------------------- M10 public website (static, whitelisted)
    FRONT=ROOT/'frontend'
    PAGES={'/setup':'setup.html','/verify-email':'verify-email.html','/reset-password':'reset-password.html','/universities':'universities.html','/directory':'directory.html','/programmes':'programmes.html','/compare':'compare.html','/fees':'fees.html','/intakes':'intakes.html','/scholarships':'scholarships.html','/eligibility':'eligibility.html','/saved':'saved.html','/programs':'programs.html','/english':'english.html','/services':'services.html',
           '/guide':'guide.html','/faq':'faq.html','/contact':'contact.html','/privacy':'privacy.html'}
    def page_route(path,file):
        def handler(): return FileResponse(FRONT/file,media_type='text/html')
        app.add_api_route(path,handler,methods=['GET'],include_in_schema=False,name='page_'+file.split('.')[0])
    for _path,_file in PAGES.items(): page_route(_path,_file)

    @app.get('/universities/{slug}',include_in_schema=False)
    def institution_page(slug:str):
        from . import catalog as _catalog
        if not re.fullmatch(r'[a-z0-9-]{2,80}',slug) or _catalog.get_institution(slug) is None:
            return FileResponse(FRONT/'not-found.html',status_code=404,media_type='text/html')
        return FileResponse(FRONT/'institution.html',media_type='text/html')

    from starlette.exceptions import HTTPException as StarletteHTTPException
    from fastapi.exception_handlers import http_exception_handler as _default_http_handler

    @app.exception_handler(StarletteHTTPException)
    async def html_not_found(request: Request, exc: StarletteHTTPException):
        # Browsers asking for an unknown page get the branded bilingual 404; API and asset paths keep JSON.
        path = request.url.path
        if (exc.status_code == 404 and request.method == 'GET' and not path.startswith(('/api/', '/assets/'))
                and 'text/html' in request.headers.get('accept', '')):
            return FileResponse(FRONT/'not-found.html', status_code=404, media_type='text/html')
        return await _default_http_handler(request, exc)

    STATIC_TYPES={'.css':'text/css','.js':'text/javascript','.woff2':'font/woff2','.webp':'image/webp','.jpg':'image/jpeg','.svg':'image/svg+xml','.json':'application/json','.txt':'text/plain'}
    def static_file(folder,name):
        if not re.fullmatch(r'[A-Za-z0-9._-]{1,120}',name) or name.startswith('.'): raise HTTPException(404,'Not found')
        path=(FRONT/folder/name).resolve()
        if path.parent!=(FRONT/folder).resolve() or not path.is_file() or path.suffix not in STATIC_TYPES: raise HTTPException(404,'Not found')
        return FileResponse(path,media_type=STATIC_TYPES[path.suffix],headers={'Cache-Control':'public, max-age=86400'})

    @app.get('/assets/site/{name}',include_in_schema=False)
    def site_asset(name:str): return static_file('site',name)
    @app.get('/assets/fonts/{name}',include_in_schema=False)
    def font_asset(name:str): return static_file('fonts',name)
    @app.get('/assets/photos/{name}',include_in_schema=False)
    def photo_asset(name:str): return static_file('photos',name)

    @app.get('/robots.txt',include_in_schema=False)
    def robots(request:Request):
        base=settings.public_base_url or str(request.base_url).rstrip('/')
        if settings.staging_notice:  # staging and demo hosts must never be indexed
            return PlainTextResponse('User-agent: *\nDisallow: /\n')
        return PlainTextResponse(f'User-agent: *\nDisallow: /api/\nDisallow: /staff\nDisallow: /student\nDisallow: /login\nDisallow: /register\nDisallow: /setup\nDisallow: /verify-email\nDisallow: /reset-password\nDisallow: /saved\nSitemap: {base}/sitemap.xml\n')

    @app.get('/sitemap.xml',include_in_schema=False)
    def sitemap(request:Request):
        from . import catalog as _catalog
        base=settings.public_base_url or str(request.base_url).rstrip('/')
        urls=['/',*PAGES.keys()]+[f"/universities/{i['slug']}" for i in _catalog.load()['institutions']]
        private={'/privacy','/setup','/verify-email','/reset-password','/saved'}
        body=''.join(f'<url><loc>{base}{u}</loc></url>' for u in urls if u not in private)
        return Response(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>',media_type='application/xml')

    @app.get('/staff/publication-preview')
    def staff_preview_page(user=Depends(get_user)):
        return FileResponse(ROOT/'frontend'/'publication-preview.html',headers={'Cache-Control':'no-store'})

    @app.get('/assets/student-view.js')
    def student_view_js(): return FileResponse(ROOT/'frontend'/'student-view.js')

    @app.get('/assets/publication-desk.js')
    def publication_desk_js(): return FileResponse(ROOT/'frontend'/'publication-desk.js')

    @app.get('/assets/publication-desk-i18n.js')
    def publication_desk_i18n_js(): return FileResponse(ROOT/'frontend'/'publication-desk-i18n.js')

    @app.get('/assets/publication-preview.js')
    def publication_preview_js(): return FileResponse(ROOT/'frontend'/'publication-preview.js')

    @app.get('/assets/publication-preview.css')
    def publication_preview_css(): return FileResponse(ROOT/'frontend'/'publication-preview.css')

    @app.get('/login')
    def unified_login_page(): return FileResponse(ROOT/'frontend'/'unidex-login.html',headers={'Cache-Control':'no-store'})

    @app.get('/register')
    def register_page(): return FileResponse(ROOT/'frontend'/'unidex-register.html',headers={'Cache-Control':'no-store'})

    @app.get('/assets/unidex.css')
    def unidex_styles(): return FileResponse(ROOT/'frontend'/'unidex.css',media_type='text/css')

    @app.get('/assets/unidex.js')
    def unidex_script(): return FileResponse(ROOT/'frontend'/'unidex.js',media_type='text/javascript')

    @app.get('/assets/unidex-staff.css')
    def staff_brand_styles(): return FileResponse(ROOT/'frontend'/'unidex-staff.css',media_type='text/css')

    @app.get('/assets/staff-inbox.js')
    def staff_inbox_js(): return FileResponse(ROOT/'frontend'/'staff-inbox.js',media_type='text/javascript')

    @app.get('/assets/unidex-student.css')
    def student_brand_styles(): return FileResponse(ROOT/'frontend'/'unidex-student.css',media_type='text/css')

    @app.get('/assets/brand/{asset_name}')
    def brand_asset(asset_name:str):
        if asset_name not in ('UNidex_official_logo_user_supplied.jpg','UNidex_mascot_user_supplied.jpg'):
            raise HTTPException(404,'Asset not found')
        return FileResponse(ROOT/'frontend'/'brand'/asset_name)

    @app.get('/staff')
    def staff_index(): return FileResponse(ROOT/'frontend'/'index.html',headers={'Cache-Control':'no-store'})

    @app.get('/student')
    def student_index(): return FileResponse(ROOT/'frontend'/'student.html',headers={'Cache-Control':'no-store'})
    @app.get('/assets/student.css')
    def student_css(): return FileResponse(ROOT/'frontend'/'student.css',media_type='text/css')
    @app.get('/assets/student-i18n.js')
    def student_i18n_js(): return FileResponse(ROOT/'frontend'/'student-i18n.js',media_type='text/javascript')
    @app.get('/assets/student.js')
    def student_js(): return FileResponse(ROOT/'frontend'/'student.js',media_type='text/javascript')
    @app.get('/assets/student-journey.js')
    def student_journey_js(): return FileResponse(ROOT/'frontend'/'student-journey.js',media_type='text/javascript')
    @app.get('/')
    def index(): return FileResponse(ROOT/'frontend'/'unidex-welcome.html',headers={'Cache-Control':'no-store'})
    @app.get('/assets/styles.css')
    def css(): return FileResponse(ROOT/'frontend'/'styles.css',media_type='text/css')
    @app.get('/assets/i18n.js')
    def i18n_js(): return FileResponse(ROOT/'frontend'/'i18n.js',media_type='text/javascript')

    @app.get('/assets/app.js')
    def js(): return FileResponse(ROOT/'frontend'/'app.js',media_type='text/javascript')
    return app

app=create_app()
