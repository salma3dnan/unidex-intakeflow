"""M05: deliberately adversarial staff-to-student release tests using synthetic cases."""
import copy, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient
from sqlalchemy import text
from intakeflow.main import create_app
from conftest import migrate_test_sqlite
from alembic import command
from alembic.config import Config

ROOT=Path(__file__).resolve().parents[2]
CASE=1

def sign_staff(client, username='demo.admin', password='<redacted-M09-demo-password>'):
    r=client.post('/api/auth/login',json={'username':username,'password':password})
    assert r.status_code==200,r.text
    return {'X-CSRF-Token':r.json()['csrf']}

def sign_student(client, number=1):
    password='<redacted-M09-demo-password>' if number==1 else f'DemoStudent{number}!2026'
    r=client.post('/api/student/auth/login',json={'username':f'demo.student{number}','password':password})
    assert r.status_code==200,r.text
    return {'X-CSRF-Token':r.json()['csrf']}

def content():
    return dict(program_ar='دبلوم إدارة الأعمال',program_en='Business Diploma',
        stage_ar='مراجعة مستندات الطلب',stage_en='Reviewing application documents',
        summary_ar='طلبك قيد المراجعة، ونحتاج إلى نسخة أوضح من السجل الأكاديمي.',
        summary_en='Your application is being reviewed; a clearer transcript is needed.',
        next_step_ar='يرجى تجهيز نسخة واضحة والتواصل مع مسؤول المتابعة.',
        next_step_en='Prepare a clear copy and contact your case coordinator.',
        action_required=True,requirements=[dict(label_ar='السجل الأكاديمي',label_en='Academic transcript',
        status='needed',instruction_ar='يرجى تقديم نسخة واضحة.',instruction_en='Please provide a clear copy.')],
        milestones=[dict(title_ar='مراجعة مستندات الطلب',title_en='Application document review',
        occurred_on='2026-10-15',description_ar='بدأت مراجعة الملفات.',description_en='Document review started.')])

def save(c,h, case=CASE, content_override=None, draft_revision=0, head=1):
    return c.put(f'/api/cases/{case}/publication/draft',headers=h,json={
        'expected_draft_revision':draft_revision,'expected_head_version':head,'content':content_override or content()})

def publish(c,h,case=CASE, draft=1,head=1):
    return c.post(f'/api/cases/{case}/publication/publish',headers=h,json={'expected_draft_revision':draft,'expected_head_version':head})

def test_explicit_draft_preview_publication_and_analytics_are_independent(client):
    staff=sign_staff(client)
    student=sign_student(client)
    before=client.get('/api/student/overview').json()
    metrics=client.get('/api/analytics/overview').json()
    history=client.get('/api/analytics/events.csv').text
    with client.app.state.Session() as s:
        before_events=s.execute(text('SELECT count(*) FROM case_events')).scalar_one()
    first=client.get('/api/cases/1/publication')
    assert first.status_code==200 and first.json()['head_version']==1
    assert first.json()['history'][0]['kind']=='legacy_import'
    assert client.get('/api/cases/1/publication/preview').status_code==404
    saved=save(client,staff)
    assert saved.status_code==200,saved.text
    assert saved.json()['draft_revision']==1
    # The student sees the previous snapshot, never the new private draft.
    assert client.get('/api/student/overview').json()==before
    preview=client.get('/api/cases/1/publication/preview').json()
    assert preview['preview'] and preview['published']
    assert preview['application']['summary']['ar']==content()['summary_ar']
    assert preview['application']['requirements'][0]['status']=='needed'
    assert preview['application']['published_at'] is None  # never claim a future timestamp
    released=publish(client,staff)
    assert released.status_code==200,released.text
    assert released.json()['version']==2 and released.json()['kind']=='corrected'
    after=client.get('/api/student/overview').json()
    assert after['application']['summary']['ar']==preview['application']['summary']['ar']
    assert after['application']['requirements']==preview['application']['requirements']
    assert after['application']['milestones']==preview['application']['milestones']
    assert after['application']['published_at'] is not None
    assert after['corrected'] is True
    assert client.get('/api/analytics/overview').json()==metrics
    assert client.get('/api/analytics/events.csv').text==history
    with client.app.state.Session() as s:
        assert s.execute(text('SELECT count(*) FROM case_events')).scalar_one()==before_events
        rows=s.execute(text('SELECT version,kind,actor_id,content_json FROM publication_records WHERE case_id=1 ORDER BY version')).all()
        assert [(r[0],r[1]) for r in rows]==[(1,'legacy_import'),(2,'corrected')]
        assert rows[1][2] is not None and json.loads(rows[1][3])['summary_ar']==content()['summary_ar']
        assert s.execute(text('SELECT count(*) FROM publication_drafts WHERE case_id=1')).scalar_one()==0


def test_unpublished_case_first_release_and_withdrawal_not_silent(client):
    staff=sign_staff(client)
    sign_student(client,3)
    assert client.get('/api/student/overview').json()=={'published':False,'application':None}
    drafted=save(client,staff,case=5,head=0)
    # staff.admin allowed, case 5 has student account but no prior publication
    assert drafted.status_code==200,drafted.text
    assert client.get('/api/student/overview').json()=={'published':False,'application':None}
    publish_result=publish(client,staff,case=5,head=0)
    assert publish_result.status_code==200,publish_result.text
    assert publish_result.json()['kind']=='published'
    assert client.get('/api/student/overview').json()['application']['reference']=='IF-0005'
    withdrawn=client.post('/api/cases/5/publication/withdraw',json={'expected_head_version':1,
        'reason':'Incorrect previous student-visible summary'},headers=staff)
    assert withdrawn.status_code==200,withdrawn.text
    result=client.get('/api/student/overview').json()
    assert result['published'] is False and result['application'] is None
    assert result['withdrawn'] is True and result['withdrawn_at']
    assert client.get('/api/student/cases/5').status_code==404
    with client.app.state.Session() as s:
        records=s.execute(text('SELECT version,kind,actor_id,reason FROM publication_records WHERE case_id=5 ORDER BY version')).all()
        assert [(r[0],r[1]) for r in records]==[(1,'published'),(2,'withdrawn')]
        assert all(r[2] for r in records) and 'Incorrect' in records[-1][3]
    # Corrected release after withdrawal remains explicitly versioned.
    assert save(client,staff,case=5,head=2).status_code==200
    assert publish(client,staff,case=5,head=2).json()['version']==3
    assert client.get('/api/student/overview').json()['published']


def test_student_and_staff_authorization_and_id_tampering(client):
    sign_student(client)
    endpoints=['/api/cases/1/publication','/api/cases/1/publication/preview']
    for url in endpoints: assert client.get(url).status_code==401
    assert save(client,{'X-CSRF-Token':'wrong'}).status_code==401
    assert publish(client,{'X-CSRF-Token':'wrong'}).status_code==401
    staff=sign_staff(client, 'demo.staff','<redacted-M09-demo-password>')
    for case in (1,2,4):
        assert client.get(f'/api/cases/{case}/publication').status_code==403
        assert save(client,staff,case=case).status_code==403
        assert publish(client,staff,case=case).status_code==403
    assert client.get('/api/cases/3/publication').status_code==200
    assert save(client,staff,case=3).status_code==200
    assert client.get('/api/cases/5/publication').status_code==200
    assert save(client,staff,case=5,head=0).status_code==200
    # A staff user cannot read publications belonging to unrelated staff.
    assert client.get('/api/cases/999/publication').status_code==404


def test_csrf_same_origin_and_no_draft_leak_to_student(client):
    staff=sign_staff(client)
    assert save(client,{}).status_code==403
    assert save(client,{'X-CSRF-Token':'bad'}).status_code==403
    assert save(client,{**staff,'Origin':'https://attacker.invalid'}).status_code==403
    assert save(client,staff).status_code==200
    assert publish(client,{}).status_code==403
    assert publish(client,{**staff,'Origin':'https://attacker.invalid'}).status_code==403
    assert client.post('/api/cases/1/publication/withdraw',json={'expected_head_version':1,'reason':'Clear correction reason'}).status_code==403
    sign_student(client)
    body=client.get('/api/student/overview').text
    for hidden in ('publication_drafts','expected_draft_revision','actor_id','correction_reason',
                   'Internal follow up','Taylor Lee','updated_by_id'):
        assert hidden not in body
    assert client.get('/api/student/cases/3').status_code==404


def test_stale_edits_and_double_publish_rejected(client):
    staff=sign_staff(client)
    assert save(client,staff).status_code==200
    assert save(client,staff).status_code==409
    assert publish(client,staff,draft=4).status_code==409
    assert publish(client,staff,head=0).status_code==409
    assert save(client,staff,draft_revision=1).json()['draft_revision']==2
    assert publish(client,staff,draft=1).status_code==409
    assert publish(client,staff,draft=2).status_code==200
    assert publish(client,staff,draft=2,head=2).status_code==409
    assert save(client,staff,head=1).status_code==409


def test_invalid_payload_prevents_false_reassurance_and_bad_dates(client):
    staff=sign_staff(client)
    bad=content();bad['action_required']=False
    assert save(client,staff,content_override=bad).status_code==422
    bad=content();bad['next_step_en']=None
    assert save(client,staff,content_override=bad).status_code==422
    bad=content();bad['stage_en']=None
    assert save(client,staff,content_override=bad).status_code==422
    bad=content();bad['milestones'][0]['occurred_on']='not-a-date'
    assert save(client,staff,content_override=bad).status_code==422
    with client.app.state.Session() as s:
        assert s.execute(text('SELECT count(*) FROM publication_drafts')).scalar_one()==0


def test_failed_database_commit_rolls_back_snapshot_and_audit(client, monkeypatch):
    from sqlalchemy.orm import Session
    staff=sign_staff(client)
    assert save(client,staff).status_code==200
    original=client.get('/api/student/overview') if False else None
    # Use a separate student cookie so staff session cannot be mistaken for student.
    sign_student(client)
    before=client.get('/api/student/overview').json()
    original_commit=Session.commit
    def explode(self): raise RuntimeError('simulated disk failure')
    monkeypatch.setattr(Session,'commit',explode)
    try:
        try: publish(client,staff)
        except RuntimeError: pass
        else: assert False,'Commit should fail'
    finally: monkeypatch.setattr(Session,'commit',original_commit)
    assert client.get('/api/student/overview').json()==before
    desk=client.get('/api/cases/1/publication').json()
    assert desk['draft']['revision']==1 and desk['head_version']==1


def test_upgrade_preserves_legacy_m04_publications_and_events(tmp_path):
    url=f'sqlite:///{tmp_path / "old_m04.db"}'
    cfg=Config(str(ROOT/'alembic.ini'))
    cfg.set_main_option('script_location',str(ROOT/'migrations'))
    cfg.set_main_option('sqlalchemy.url',url)
    command.upgrade(cfg,'c43f0a20d4e1')
    # Seed only M04-compatible tables; the M05 app correctly refuses old schemas.
    from intakeflow.db import make_session_factory
    from intakeflow.seed import seed
    from intakeflow.models import StudentAccount, StudentPublication, StudentPublicRequirement
    from argon2 import PasswordHasher
    engine, Session=make_session_factory(url)
    with Session() as s:
        seed(s)
        # Historical schema fixture: use exact M04 columns, not the M09 ORM.
        s.execute(text('''INSERT INTO student_accounts(case_id,username,display_name,password_hash)
            VALUES (:case_id,:username,:name,:password)'''),
            {'case_id':1,'username':'demo.student1','name':'مايا نور',
             'password':PasswordHasher().hash('<redacted-M09-demo-password>')})
        pub=StudentPublication(case_id=1,reference='IF-0001',program_ar='برنامج تجريبي',program_en='Demo program',
            stage_ar='مراجعة',stage_en='Review',summary_ar='ملخص تم اعتماده سابقًا',summary_en='Previously published summary',
            next_step_ar=None,next_step_en=None,action_required=False,published=True,published_at=__import__('datetime').datetime(2026,11,1))
        pub.requirements=[StudentPublicRequirement(label_ar='مستند',label_en='Document',status='received')]
        s.add(pub);s.commit()
        events=s.execute(text('SELECT count(*) FROM case_events')).scalar_one()
        pubs=s.execute(text('SELECT count(*) FROM student_publications')).scalar_one()
    engine.dispose()
    command.upgrade(cfg,'head')
    with TestClient(create_app(url,seed_demo=True)) as new:
        sign_student(new)
        assert new.get('/api/student/overview').json()['application']['summary']['en']=='Previously published summary'
        with new.app.state.Session() as s:
            assert s.execute(text('SELECT count(*) FROM case_events')).scalar_one()==events==28
            assert s.execute(text('SELECT count(*) FROM student_publications')).scalar_one()==pubs==1
            recs=s.execute(text('SELECT case_id,version,kind,actor_id FROM publication_records ORDER BY case_id')).all()
            assert [(r[0],r[1],r[2],r[3]) for r in recs]==[(1,1,'legacy_import',None)]


def test_repeat_restart_does_not_add_history(tmp_path):
    url=f'sqlite:///{tmp_path / "restart.db"}'
    migrate_test_sqlite(url)
    for attempt in range(2):
        with TestClient(create_app(url,seed_demo=True)) as c:
            with c.app.state.Session() as s:
                assert s.execute(text('SELECT count(*) FROM publication_records')).scalar_one()==2
                assert s.execute(text('SELECT count(*) FROM publication_drafts')).scalar_one()==0


def test_parallel_staff_draft_creation_has_single_winner(tmp_path):
    """Two real HTTP clients race using the same stale version on file-backed SQLite."""
    url=f'sqlite:///{tmp_path / "parallel.db"}'
    migrate_test_sqlite(url)
    app=create_app(url,seed_demo=True)
    import threading
    with TestClient(app) as boot:
        pass
    barrier=threading.Barrier(2)
    def worker():
        with TestClient(create_app(url,seed_demo=False)) as client:
            header=sign_staff(client)
            barrier.wait(timeout=10)
            return save(client,header).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda _:worker(),range(2)))
    assert sorted(results)==[200,409],results
    with TestClient(create_app(url,seed_demo=False)) as c:
        with c.app.state.Session() as s:
            assert s.execute(text('SELECT count(*) FROM publication_drafts WHERE case_id=1')).scalar_one()==1


def test_parallel_publish_creates_one_audited_version(tmp_path):
    url=f'sqlite:///{tmp_path / "publish_race.db"}'
    migrate_test_sqlite(url)
    import threading
    with TestClient(create_app(url,seed_demo=True)) as initial:
        staff=sign_staff(initial)
        assert save(initial,staff).status_code==200
    barrier=threading.Barrier(2)
    def worker():
        with TestClient(create_app(url,seed_demo=False)) as cli:
            staff=sign_staff(cli)
            barrier.wait(timeout=10)
            return publish(cli,staff).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda _:worker(),range(2)))
    assert sorted(results)==[200,409],results
    with TestClient(create_app(url,seed_demo=False)) as cli:
        with cli.app.state.Session() as s:
            assert s.execute(text("SELECT count(*) FROM publication_records WHERE case_id=1")).scalar_one()==2
            assert s.execute(text("SELECT version FROM publication_records WHERE case_id=1 ORDER BY version DESC LIMIT 1")).scalar_one()==2
            assert s.execute(text("SELECT count(*) FROM publication_drafts WHERE case_id=1")).scalar_one()==0


def test_preview_route_and_shared_student_view_are_staff_scoped(client):
    assert client.get('/staff/publication-preview?case_id=1').status_code==401
    assert client.get('/api/cases/1/publication/preview').status_code==401
    sign_student(client)
    assert client.get('/staff/publication-preview?case_id=1').status_code==401
    assert client.get('/api/cases/1/publication/preview').status_code==401
    h=sign_staff(client)
    html=client.get('/staff/publication-preview?case_id=1')
    assert html.status_code==200 and 'student-view.js' in html.text
    assert html.headers['Cache-Control']=='no-store'
    for asset in ['student-view.js','publication-desk.js','publication-desk-i18n.js',
                  'publication-preview.js','publication-preview.css']:
        assert client.get('/assets/'+asset).status_code==200
    assert save(client,h).status_code==200
    student_preview=client.get('/api/cases/1/publication/preview')
    assert student_preview.status_code==200
    assert 'case_events' not in student_preview.text
    assert 'followup' not in student_preview.text
    assert 'staff' not in student_preview.text
    assert 'draft_version' not in student_preview.text
