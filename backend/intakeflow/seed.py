"""SYNTHETIC staff and case records; no UNidex operational facts are implied."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import json
import os
from argon2 import PasswordHasher
from sqlalchemy import select
from .models import Staff, Partner, Stage, Case, DocumentRequirement, FollowupTask, CaseEvent

def demo_password(env_name: str, username: str) -> str:
    """Demo passwords come from the environment. If unset, a random one is generated and
    printed once to the local console (DEMO_MODE is refused in production)."""
    value = os.getenv(env_name)
    if value:
        return value
    import secrets
    value = secrets.token_urlsafe(12) + 'Aa1'
    print(f'[UNidex demo] {env_name} not set; generated password for {username}: {value}', flush=True)
    return value


STAGE_NAMES = ['Inquiry', 'Document collection', 'Application submitted', 'Application review', 'Offer pending', 'Visa preparation', 'Arrival preparation', 'Completed']


def seed(session):
    if session.scalar(select(Staff.id).limit(1)):
        return False
    tz = ZoneInfo('Asia/Kuala_Lumpur')
    day = datetime.now(tz).date()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    ph = PasswordHasher()
    admin = Staff(username='demo.admin', display_name='Alex Morgan', role='admin', password_hash=ph.hash(demo_password('DEMO_PASSWORD','demo.admin')))
    colleague = Staff(username='demo.staff', display_name='Taylor Lee', role='staff', password_hash=ph.hash(demo_password('DEMO_STAFF_PASSWORD','demo.staff')))
    session.add_all([admin,colleague])
    partners = [Partner(name='North Campus College (fictional)'), Partner(name='Bayview Institute (fictional)'), Partner(name='Riverstone Academy (fictional)')]
    stages = [Stage(name=name, sequence=i) for i,name in enumerate(STAGE_NAMES)]
    session.add_all(partners+stages)
    session.flush()
    by_stage={s.name:s for s in stages}
    # alias, program, partner index, stage, intake offset, stage age, assigned, docs, tasks
    rows = [
      ('Maya Noor','Business Diploma',0,'Application review',22,16,admin,[('Academic transcript','correction','unreadable'),('Passport copy','verified',None)], [('Request corrected transcript',-3,False)]),
      ('Lucas Karim','Computer Science',1,'Offer pending',18,19,admin,[('Passport copy','verified',None),('Academic transcript','verified',None)], [('Confirm institutional decision',2,False)]),
      ('Hana Idris','English preparation',0,'Document collection',58,6,colleague,[('Academic transcript','missing',None),('Passport copy','received',None)], [('Review received passport',2,False)]),
      ('Sami Faris','Engineering Diploma',2,'Visa preparation',12,8,admin,[('Funding evidence','missing',None),('Offer letter','verified',None)], [('Clarify funding document checklist',-1,False)]),
      ('Dina Ayoub','General enquiry',None,'Inquiry',None,3,colleague,[('Programme preference','missing',None)], [('Ask intended intake month',4,False)]),
      ('Amir Saeed','Digital Marketing',1,'Application submitted',90,4,admin,[('Passport copy','verified',None),('Academic transcript','received',None)], [('Follow up on submission',6,False)]),
      ('Noor Adnan','English preparation',2,'Arrival preparation',6,5,colleague,[('Offer letter','verified',None),('Arrival checklist','verified',None)], [('Confirm airport pickup arrangements',-2,True)])
    ]
    for index,(alias, program, partner_index, stage_name, intake_offset, days_stage, assignee, docs, tasks) in enumerate(rows,1):
        case = Case(code=f'IF-{index:04}', student_alias=alias, program=program, partner=partners[partner_index] if partner_index is not None else None, stage=by_stage[stage_name], assigned_staff=assignee, intake_date=day+timedelta(days=intake_offset) if intake_offset is not None else None, stage_started_at=now-timedelta(days=days_stage), created_at=now-timedelta(days=days_stage+5))
        session.add(case)
        session.flush()
        session.add(CaseEvent(case_id=case.id, actor_id=assignee.id, event_type='case_created',message='Case opened in demonstration dataset',payload_json=json.dumps({'stage':stage_name}),happened_at=case.created_at))
        session.add(CaseEvent(case_id=case.id, actor_id=assignee.id, event_type='stage_entered',message=f'Entered {stage_name}',payload_json=json.dumps({'to_stage':stage_name}),happened_at=case.stage_started_at))
        for label,status,reason in docs:
            session.add(DocumentRequirement(case_id=case.id,label=label,status=status,correction_reason=reason,updated_at=now-timedelta(days=2)))
            session.add(CaseEvent(case_id=case.id,actor_id=assignee.id,event_type='document_recorded',message=f'{label}: {status}',payload_json=json.dumps({'document':label,'new_status':status,'correction_reason':reason}),happened_at=now-timedelta(days=2)))
        for title,due_offset,done in tasks:
            task=FollowupTask(case_id=case.id,title=title,due_date=day+timedelta(days=due_offset),completed_at=now-timedelta(days=1) if done else None)
            session.add(task)
            if done:
                session.add(CaseEvent(case_id=case.id,actor_id=assignee.id,event_type='task_completed',message=f'Completed: {title}',payload_json='{}',happened_at=task.completed_at))
    session.commit()
    return True
