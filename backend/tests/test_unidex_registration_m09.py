"""M09: real account creation, role boundaries, explicit linking, safe onboarding."""
from sqlalchemy import text, select
from intakeflow.models import StudentAccount

VALID={'display_name':'ليلى أحمد','email':'layla.demo@example.test',
       'password':'UniqueStrong42Pass','service_interest':'english',
       'invitation_code':'<redacted-M09-shared-code>'}


def register(client,**changes):
    return client.post('/api/student/register',json={**VALID,**changes})


def test_registration_creates_unlinked_pending_account_not_application(client):
    r=register(client)
    assert r.status_code==201,r.text
    assert r.json()['state']=='pending_review'
    assert r.json()['contact_verified'] is False
    assert 'no email was sent' in r.json()['message']
    with client.app.state.Session() as s:
        row=s.scalar(select(StudentAccount).where(StudentAccount.username==VALID['email']))
        assert row.case_id is None and row.registration_state=='pending_review' and row.service_interest=='english'
        assert row.password_hash!=VALID['password'] and row.contact_verified is False
        assert s.execute(text('select count(*) from cases')).scalar_one()==7
    sign=client.post('/api/auth/unified-login',json={'username':VALID['email'],'password':VALID['password']})
    assert sign.status_code==200 and sign.json()['role']=='student' and sign.json()['redirect']=='/student'
    me=client.get('/api/student/me')
    assert me.status_code==200
    overview=client.get('/api/student/overview')
    assert overview.status_code==200 and overview.json()['published'] is False
    assert overview.json()['onboarding']['application_submitted'] is False
    assert overview.json()['application'] is None
    text_body=overview.text
    for sensitive in ('staff','assigned_staff','password_hash','case_events','delay_reason','IF-0001','Maya Noor'):
        assert sensitive not in text_body
    assert client.get('/api/student/cases/1').status_code==404
    assert client.get('/api/briefing').status_code==401
    assert client.get('/api/cases/1').status_code==401


def test_existing_student_and_staff_unified_role_routing(client):
    staff=client.post('/api/auth/unified-login',json={'username':'demo.admin','password':'<redacted-M09-demo-password>'})
    assert staff.status_code==200 and staff.json()['redirect']=='/staff'
    assert client.get('/api/briefing').status_code==200
    assert client.get('/api/student/overview').status_code==401
    student=client.post('/api/auth/unified-login',json={'username':'demo.student1','password':'<redacted-M09-demo-password>'})
    assert student.status_code==200 and student.json()['redirect']=='/student'
    assert client.get('/api/briefing').status_code==401
    assert client.get('/api/student/overview').json()['published'] is True
    assert client.post('/api/auth/unified-login',json={'username':'demo.admin','password':'wrong'}).status_code==401


def test_duplicate_invalid_code_and_validation(client):
    assert register(client,invitation_code='wrong').status_code==403
    assert register(client,email='invalid-email').status_code==422
    assert register(client,password='short').status_code==422
    assert register(client,display_name=' ').status_code==422
    assert register(client).status_code==201
    assert register(client,email='LAYLA.DEMO@EXAMPLE.TEST').status_code==409
    with client.app.state.Session() as s:
        assert s.execute(text('select count(*) from student_accounts where username = :email'),{'email':VALID['email']}).scalar_one()==1


def test_rate_limit_for_demo_registration(client):
    responses=[register(client,invitation_code='wrong').status_code for _ in range(9)]
    assert responses[:8]==[403]*8
    assert responses[8]==429


def test_staff_linking_requires_admin_csrf_and_explicit_evidence(client):
    registered=register(client)
    assert registered.status_code==201
    student=client.post('/api/auth/unified-login',json={'username':VALID['email'],'password':VALID['password']})
    assert student.status_code==200
    with client.app.state.Session() as s:
        account=s.scalar(select(StudentAccount).where(StudentAccount.username==VALID['email']))
        account_id=account.id
    body={'case_code':'IF-0002','identity_confirmed':True,'evidence_note':'Synthetic in-person identity confirmation for QA'}
    url=f'/api/staff/student-accounts/{account_id}/link'
    assert client.post(url,json=body,headers={'X-CSRF-Token':student.json()['csrf']}).status_code==401
    staff=client.post('/api/auth/unified-login',json={'username':'demo.staff','password':'<redacted-M09-demo-password>'})
    assert staff.status_code==200
    assert client.post(url,json=body,headers={'X-CSRF-Token':staff.json()['csrf']}).status_code==403
    admin=client.post('/api/auth/unified-login',json={'username':'demo.admin','password':'<redacted-M09-demo-password>'})
    assert admin.status_code==200
    csrf={'X-CSRF-Token':admin.json()['csrf']}
    assert client.post(url,json=body).status_code==403
    assert client.post(url,json={**body,'identity_confirmed':False},headers=csrf).status_code==422
    assert client.post(url,json={**body,'evidence_note':'too short'},headers=csrf).status_code==422
    assert client.post(url,json={**body,'case_code':'IF-0001'},headers=csrf).status_code==409
    assert client.post(url,json=body,headers=csrf).status_code==200
    assert client.post(url,json=body,headers=csrf).status_code==409
    with client.app.state.Session() as s:
        assert s.execute(text('select count(*) from student_account_links where account_id=:a'),{'a':account_id}).scalar_one()==1
        row=s.get(StudentAccount,account_id)
        assert row.case_id==2 and row.registration_state=='linked'
    student=client.post('/api/auth/unified-login',json={'username':VALID['email'],'password':VALID['password']})
    assert student.status_code==200
    assert client.get('/api/student/overview').json()['published'] is False
    assert client.get('/api/student/cases/1').status_code==404
    assert client.get('/api/student/cases/2').status_code==404  # no student-approved publication


def test_public_website_and_original_staff_student_assets(client):
    for path in ['/','/register','/login','/staff','/student','/assets/unidex.css','/assets/unidex.js','/assets/unidex-staff.css','/assets/unidex-student.css','/assets/brand/UNidex_official_logo_user_supplied.jpg','/assets/brand/UNidex_mascot_user_supplied.jpg']:
        assert client.get(path).status_code==200,path
    assert 'ابدأ رحلتك مع UNidex' in client.get('/').text
    assert 'UNidex_official_logo_user_supplied.jpg' in client.get('/staff').text
    assert client.get('/assets/brand/dontknow.jpg').status_code==404
