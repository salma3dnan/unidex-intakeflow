"""M10: the complete real-world path on a NON-demo database (no seeded data, no shared codes).

bootstrap admin → public enquiry → staff opens a case → personal invitation → student registers →
admin links account after identity check → staff publishes → student sees only the published update.
"""
import importlib.util
from pathlib import Path

from fastapi.testclient import TestClient

from intakeflow.main import create_app
from conftest import migrate_test_sqlite

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / f'{name}.py')
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def test_full_production_style_journey(tmp_path, monkeypatch):
    monkeypatch.delenv('DEMO_INVITATION_CODE', raising=False)
    url = f'sqlite:///{tmp_path/"prod_like.db"}'
    migrate_test_sqlite(url)
    boot = load('bootstrap_admin')
    assert boot.run(url, 'ops.admin', 'Operations Admin', 'Very-Strong-Admin-2026') == {'stages_created': 8, 'admin': 'created'}
    assert boot.run(url, 'ops.admin', 'Operations Admin', 'Very-Strong-Admin-2026') == {'stages_created': 0, 'admin': 'exists (unchanged)'}
    with TestClient(create_app(url, seed_demo=False)) as c:
        assert c.get('/api/health').json()['demo_mode'] is False
        enq = {'full_name': 'Khalid Test', 'email': 'khalid@example.test', 'service': 'university', 'message': 'I want to study computing in Kuala Lumpur.', 'consent': True}
        assert c.post('/api/public/enquiries', json=enq).status_code == 201
        csrf = c.post('/api/auth/login', json={'username': 'ops.admin', 'password': 'Very-Strong-Admin-2026'}).json()['csrf']
        h = {'X-CSRF-Token': csrf}
        eid = c.get('/api/staff/enquiries').json()['items'][0]['id']
        assert c.post(f'/api/staff/enquiries/{eid}/case', json={'program': 'BSc Computing'}).status_code == 403  # CSRF required
        made = c.post(f'/api/staff/enquiries/{eid}/case', json={'program': 'BSc Computing'}, headers=h)
        assert made.status_code == 201 and made.json()['case_code'] == 'UN-00001'
        assert c.post(f'/api/staff/enquiries/{eid}/case', json={'program': 'Again'}, headers=h).status_code == 409
        case_id = made.json()['case_id']
        assert c.get(f'/api/staff/enquiries/{eid}').json()['status'] == 'in_progress'
        briefing = c.get('/api/briefing').json()
        assert [x['code'] for x in briefing['cases']] == ['UN-00001'] and briefing['cases'][0]['stage'] == 'Inquiry'
        code = c.post('/api/staff/invitations', json={'email': 'khalid@example.test', 'enquiry_id': eid}, headers=h).json()['code']
        c.post('/api/auth/logout', headers=h)
        reg = c.post('/api/student/register', json={'display_name': 'Khalid Test', 'email': 'khalid@example.test', 'password': 'StudentPass2026x',
                                                     'service_interest': 'university', 'invitation_code': code})
        assert reg.status_code == 201
        s_login = c.post('/api/auth/unified-login', json={'username': 'khalid@example.test', 'password': 'StudentPass2026x'})
        assert s_login.json()['role'] == 'student'
        assert c.get('/api/student/overview').json()['onboarding']['state'] == 'pending_review'
        csrf = c.post('/api/auth/login', json={'username': 'ops.admin', 'password': 'Very-Strong-Admin-2026'}).json()['csrf']
        h = {'X-CSRF-Token': csrf}
        acct = c.get('/api/staff/student-accounts/pending').json()['accounts'][0]
        link = c.post(f"/api/staff/student-accounts/{acct['id']}/link", json={'case_code': 'UN-00001', 'identity_confirmed': True,
                      'evidence_note': 'Video call, passport checked by staff'}, headers=h)
        assert link.status_code == 200
        desk = c.get(f'/api/cases/{case_id}/publication').json()
        content = {'program_ar': 'بكالوريوس الحاسوب', 'program_en': 'BSc Computing', 'stage_ar': 'استفسار أولي', 'stage_en': 'First enquiry',
                   'summary_ar': 'نراجع خياراتك ونتواصل معك قريبًا.', 'summary_en': 'We are reviewing your options and will contact you soon.',
                   'next_step_ar': '', 'next_step_en': '', 'action_required': False, 'requirements': [], 'milestones': []}
        d = c.put(f'/api/cases/{case_id}/publication/draft', json={'expected_head_version': desk['head_version'], 'expected_draft_revision': 0, 'content': content}, headers=h)
        assert d.status_code == 200, d.text
        p = c.post(f'/api/cases/{case_id}/publication/publish', json={'expected_head_version': 0, 'expected_draft_revision': d.json()['draft_revision']}, headers=h)
        assert p.status_code == 200, p.text
        c.post('/api/auth/logout', headers=h)
        c.post('/api/auth/unified-login', json={'username': 'khalid@example.test', 'password': 'StudentPass2026x'})
        ov = c.get('/api/student/overview').json()
        assert ov['published'] is True and ov['application']['reference'] == 'UN-00001'
        assert 'Video call' not in str(ov) and 'ops.admin' not in str(ov)


def test_case_creation_guards(tmp_path, client):
    # demo database: stages exist; non-admin may open a case for themselves but not assign a colleague
    enq = {'full_name': 'Guard Test', 'email': 'guard@example.test', 'service': 'english', 'message': 'Need an English course soon.', 'consent': True}
    client.post('/api/public/enquiries', json=enq)
    csrf = client.post('/api/auth/login', json={'username': 'demo.staff', 'password': 'Test-Staff-Only-2B'}).json()['csrf']
    eid = client.get('/api/staff/enquiries').json()['items'][0]['id']
    assert client.post(f'/api/staff/enquiries/{eid}/case', json={'program': 'English', 'assigned_staff_id': 1}, headers={'X-CSRF-Token': csrf}).status_code == 403
    assert client.post(f'/api/staff/enquiries/{eid}/case', json={'program': ' '}, headers={'X-CSRF-Token': csrf}).status_code == 422
    r = client.post(f'/api/staff/enquiries/{eid}/case', json={'program': 'Intensive English'}, headers={'X-CSRF-Token': csrf})
    assert r.status_code == 201 and r.json()['case_code'].startswith('UN-')
    # the new case is visible to its owner, and analytics still work with it
    assert any(cs['code'] == r.json()['case_code'] for cs in client.get('/api/briefing').json()['cases'])
    assert client.get('/api/analytics/overview').status_code == 200
    # empty database without stages refuses to open cases
    url = f'sqlite:///{tmp_path/"nostages.db"}'
    migrate_test_sqlite(url)
    load('bootstrap_admin')  # module loads without side effects
    from intakeflow.models import Staff
    from argon2 import PasswordHasher
    with TestClient(create_app(url, seed_demo=False)) as c:
        with c.app.state.Session() as s:
            s.add(Staff(username='solo', display_name='Solo', role='admin', password_hash=PasswordHasher().hash('Solo-Admin-Pass-2026'))); s.commit()
        c.post('/api/public/enquiries', json=enq)
        h = {'X-CSRF-Token': c.post('/api/auth/login', json={'username': 'solo', 'password': 'Solo-Admin-Pass-2026'}).json()['csrf']}
        eid = c.get('/api/staff/enquiries').json()['items'][0]['id']
        assert c.post(f'/api/staff/enquiries/{eid}/case', json={'program': 'X course'}, headers=h).status_code == 409
