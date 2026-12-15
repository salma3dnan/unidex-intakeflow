"""M04 privacy and publication contract; all names/data synthetic."""
import json
from pathlib import Path
from datetime import datetime
from fastapi.testclient import TestClient
from sqlalchemy import select, text
from intakeflow.main import create_app
from intakeflow.models import StudentAccount, StudentPublication, StudentPublicMilestone, StudentPublicRequirement, Case, CaseEvent
from intakeflow.startup_policy import expected_revision
from conftest import migrate_test_sqlite

ROOT=Path(__file__).resolve().parents[2]

def student_login(c,number=1):
    res=c.post('/api/student/auth/login',json={'username':f'demo.student{number}', 'password':{1:'Test-Student-Only-3C',2:'Test-Student-Only-4D',3:'Test-Student-Only-5E'}[number]})
    assert res.status_code==200,res.text
    return res.json()['csrf']


def test_student_login_is_a_separate_identity_and_cookie(client):
    assert client.get('/api/student/me').status_code==401
    assert client.get('/api/student/overview').status_code==401
    assert client.post('/api/student/auth/login',json={'username':'demo.admin','password':'Test-Admin-Only-1A'}).status_code==401
    csrf=student_login(client)
    assert len(csrf)>20
    assert client.get('/api/me').status_code==401
    assert client.get('/api/briefing').status_code==401
    assert client.get('/api/analytics/overview').status_code==401
    assert client.get('/api/analytics/events.csv').status_code==401
    assert client.get('/api/cases/1').status_code==401
    assert client.post('/api/cases/1/stage',headers={'X-CSRF-Token':csrf},json={'stage_id':5,'reason':'forbidden'}).status_code==401
    me=client.get('/api/student/me').json()
    assert me['student']['display_name']=='مايا نور'
    assert me['csrf']==csrf


def test_staff_cannot_act_as_student(client):
    r=client.post('/api/auth/login',json={'username':'demo.admin','password':'Test-Admin-Only-1A'})
    assert r.status_code==200
    assert client.get('/api/student/me').status_code==401
    assert client.get('/api/student/overview').status_code==401
    assert client.get('/api/student/cases/1').status_code==401
    assert client.post('/api/student/auth/login',json={'username':'demo.staff','password':'Test-Staff-Only-2B'}).status_code==401


def test_student_login_fails_with_wrong_password(client):
    assert client.post('/api/student/auth/login',json={'username':'demo.student1','password':'wrong'}).status_code==401
    assert client.post('/api/student/auth/login',json={'username':'not.here','password':'wrong'}).status_code==401
    assert client.get('/api/student/overview').status_code==401


def test_student_receives_explicit_published_fields_only(client):
    student_login(client)
    response=client.get('/api/student/overview')
    assert response.status_code==200
    data=response.json()
    assert data['published'] is True
    item=data['application']
    assert set(item)=={'reference','program','stage','summary','next_step','action_required','published_at','requirements','milestones'}
    assert item['reference']=='IF-0001'
    assert item['stage']['ar']=='مراجعة مستندات الطلب'
    assert item['action_required'] is True
    assert len(item['requirements'])==2
    assert item['requirements'][0]['status']=='needed'
    assert item['milestones'][0]['date']<=item['milestones'][-1]['date']
    assert 'student_alias' not in str(data)
    forbidden=['actor_id','assigned_staff','followup','delay_reason','password_hash','case_events','notes','elapsed_days','staff_metrics','internal','Taylor Lee']
    for sensitive in forbidden:
        assert sensitive not in response.text
    assert 'Case opened in demonstration dataset' not in response.text
    assert response.headers['Cache-Control']=='no-store'


def test_student_cannot_enumerate_or_read_other_students(client):
    student_login(client)
    own=client.get('/api/student/cases/1')
    assert own.status_code==200
    assert own.json()==client.get('/api/student/overview').json()
    for case_id in [2,3,4,5,6,7,9999,0,-1]:
        r=client.get(f'/api/student/cases/{case_id}')
        assert r.status_code==404,(case_id,r.text)
        assert 'Hana' not in r.text and 'Dina' not in r.text
    student_login(client,2)
    assert client.get('/api/student/overview').json()['application']['reference']=='IF-0003'
    assert client.get('/api/student/cases/1').status_code==404
    assert client.get('/api/student/cases/3').status_code==200


def test_unpublished_case_has_no_student_payload(client):
    student_login(client,3)
    assert client.get('/api/student/overview').json()=={'published':False,'application':None}
    assert client.get('/api/student/cases/5').status_code==404
    with client.app.state.Session() as s:
        pub=s.scalar(select(StudentPublication).where(StudentPublication.reference=='IF-0001'))
        pub.published=False
        s.commit()
    student_login(client,1)
    assert client.get('/api/student/overview').json()=={'published':False,'application':None}
    assert client.get('/api/student/cases/1').status_code==404


def test_future_internal_updates_do_not_automatically_publish(client):
    student_login(client,1)
    initial=client.get('/api/student/overview').json()
    # Staff operates in a distinct authorization realm; student projection must not leak changes.
    r=client.post('/api/auth/login',json={'username':'demo.admin','password':'Test-Admin-Only-1A'})
    csrf=r.json()['csrf']
    doc=client.get('/api/cases/1').json()['documents'][0]
    r=client.post(f"/api/cases/1/documents/{doc['id']}",json={'status':'verified'},headers={'X-CSRF-Token':csrf})
    assert r.status_code==200
    assert r.json()['changed']
    stage=client.post('/api/cases/1/stage',json={'stage_id':5,'reason':'Updated internal review decision'},headers={'X-CSRF-Token':csrf})
    assert stage.status_code==200
    assert client.get('/api/student/overview').json()==initial
    assert 'Updated internal review decision' not in json.dumps(initial)


def test_student_logout_has_csrf_and_origin_controls(client):
    csrf=student_login(client)
    assert client.post('/api/student/auth/logout').status_code==403
    assert client.post('/api/student/auth/logout',headers={'X-CSRF-Token':'wrong'}).status_code==403
    assert client.post('/api/student/auth/logout',headers={'X-CSRF-Token':csrf,'Origin':'https://external.invalid'}).status_code==403
    assert client.get('/api/student/overview').status_code==200
    assert client.post('/api/student/auth/logout',headers={'X-CSRF-Token':csrf}).status_code==200
    assert client.get('/api/student/me').status_code==401
    assert client.get('/api/student/overview').status_code==401


def test_missing_and_unknown_are_not_converted_to_confirmed(client):
    student_login(client,2)
    app=client.get('/api/student/overview').json()['application']
    assert {r['status'] for r in app['requirements']}=={'needed','unknown'}
    assert app['requirements'][1]['instruction']['ar'].startswith('الحالة قيد التحقق')
    with client.app.state.Session() as s:
        pub=s.scalar(select(StudentPublication).where(StudentPublication.reference=='IF-0003'))
        pub.stage_ar=None;pub.stage_en=None
        pub.next_step_ar=None;pub.next_step_en=None
        s.add(StudentPublicMilestone(publication_id=pub.id,title_ar='حدث بتاريخ غير محدد',title_en='Undated milestone',occurred_on=None))
        s.commit()
    app=client.get('/api/student/overview').json()['application']
    assert app['stage']=={'ar':None,'en':None}
    assert app['next_step']=={'ar':None,'en':None}
    assert app['milestones'][-1]['date'] is None


def test_seed_and_publications_are_idempotent_on_repeated_startup(tmp_path):
    url=f'sqlite:///{tmp_path / "repeat.db"}'
    migrate_test_sqlite(url)
    for attempt in range(2):
        app=create_app(url,seed_demo=True)
        with TestClient(app) as c:
            assert c.get('/api/health').status_code==200
            with app.state.Session() as s:
                assert s.execute(text('SELECT count(*) FROM student_accounts')).scalar_one()==3
                assert s.execute(text('SELECT count(*) FROM student_publications')).scalar_one()==2
                assert s.execute(text('SELECT count(*) FROM case_events')).scalar_one()==28
                assert s.execute(text('SELECT version_num FROM alembic_version')).scalar_one()==expected_revision()
                if attempt==0:
                    s.execute(text("UPDATE student_publications SET summary_en='Custom approved summary' WHERE reference='IF-0001'"))
                    s.commit()
                else:
                    assert s.execute(text("SELECT summary_en FROM student_publications WHERE reference='IF-0001'")).scalar_one()=='Custom approved summary'


def test_student_browser_assets_and_arabic_default(client):
    r=client.get('/student')
    assert r.status_code==200 and r.headers['Cache-Control']=='no-store'
    assert '<html lang="ar" dir="rtl">' in r.text
    assert 'رحلتك الدراسية' in r.text
    for path in ['student.css','student-i18n.js','student.js','i18n.js']:
        assert client.get('/assets/'+path).status_code==200
    js=client.get('/assets/student-i18n.js').text
    assert "ar:{" in js and 'en:{' in js
    assert 'setLocale' in js


def test_publication_foreign_key_and_status_constraint(client):
    with client.app.state.Session() as s:
        if s.get_bind().dialect.name == 'sqlite':  # PostgreSQL always enforces foreign keys
            assert s.execute(text('PRAGMA foreign_keys')).scalar_one()==1
        rows=s.execute(text("SELECT status FROM student_public_requirements")).scalars().all()
        assert 'unknown' in rows and 'needed' in rows
        from sqlalchemy.exc import IntegrityError
        s.add(StudentPublicRequirement(publication_id=1,label_ar='تجريبي',label_en='Synthetic',status='approved'))
        try:
            s.commit()
        except IntegrityError:
            s.rollback()
        else:
            assert False,'invalid status bypassed database check'


def test_additive_migration_preserves_existing_m03_cases_and_history(tmp_path):
    """A versioned M03 database with edits must survive the additive M04 upgrade."""
    from alembic import command
    from alembic.config import Config
    from intakeflow.db import make_session_factory
    from intakeflow.seed import seed
    url=f'sqlite:///{tmp_path / "prior_m03.db"}'
    cfg=Config(str(ROOT/'alembic.ini'))
    cfg.set_main_option('script_location',str(ROOT/'migrations'))
    cfg.set_main_option('sqlalchemy.url',url)
    command.upgrade(cfg,'8bd5912c0220')
    engine,Session=make_session_factory(url)
    with Session() as s:
        assert seed(s)
        s.execute(text("UPDATE cases SET program='Custom synthetic approved staff value' WHERE code='IF-0001'"))
        original_case_count=s.execute(text('SELECT count(*) FROM cases')).scalar_one()
        original_event_count=s.execute(text('SELECT count(*) FROM case_events')).scalar_one()
        s.commit()
    engine.dispose()
    command.upgrade(cfg,'head')
    with TestClient(create_app(url,seed_demo=True)) as api:
        assert api.get('/api/health').status_code==200
        with api.app.state.Session() as s:
            assert s.execute(text('SELECT count(*) FROM cases')).scalar_one()==original_case_count==7
            assert s.execute(text('SELECT count(*) FROM case_events')).scalar_one()==original_event_count==28
            assert s.execute(text("SELECT program FROM cases WHERE code='IF-0001'")).scalar_one()=='Custom synthetic approved staff value'
            assert s.execute(text('SELECT count(*) FROM student_accounts')).scalar_one()==3
            assert s.execute(text('SELECT version_num FROM alembic_version')).scalar_one()==expected_revision()


def test_publication_requires_explicit_publish_timestamp(client):
    with client.app.state.Session() as s:
        p=s.scalar(select(StudentPublication).where(StudentPublication.reference=='IF-0001'))
        p.published_at=None
        s.commit()
    student_login(client)
    assert client.get('/api/student/overview').json()=={'published':False,'application':None}
    assert client.get('/api/student/cases/1').status_code==404
