"""M10: public catalogue, enquiries, staff triage, personal invitations, public pages."""
from datetime import timedelta
import json

from sqlalchemy import select

from intakeflow.models import Enquiry, EnquiryEvent, StudentInvitation, DeletionLog, utc_now

ENQ = {'full_name': 'سارة محمد', 'email': 'sara.test@example.test', 'service': 'university', 'study_level': 'bachelor',
       'institution_slug': 'utm', 'message': 'أرغب في معرفة خيارات الهندسة في ماليزيا.', 'preferred_language': 'ar',
       'consent': True}


def staff_login(client, user='demo.admin', password='Test-Admin-Only-1A'):
    r = client.post('/api/auth/login', json={'username': user, 'password': password})
    assert r.status_code == 200, r.text
    return r.json()['csrf']


# ---------------------------------------------------------------- catalogue
def test_catalogue_facets_and_filters(client):
    f = client.get('/api/public/catalog/facets').json()
    assert f['counts']['institutions'] >= 10 and f['counts']['language_centres'] >= 3
    assert {x['key'] for x in f['types']} == {'public', 'private', 'branch'}
    all_items = client.get('/api/public/institutions').json()
    assert all_items['count'] == f['counts']['institutions']
    public = client.get('/api/public/institutions', params={'type': 'public'}).json()['items']
    assert public and all(i['type'] == 'public' for i in public)
    penang = client.get('/api/public/institutions', params={'state': 'penang'}).json()['items']
    assert [i['slug'] for i in penang] == ['usm']
    found = client.get('/api/public/institutions', params={'level': 'foundation', 'field': 'engineering'}).json()['items']
    assert found and all('foundation' in i['levels'] and 'engineering' in i['fields'] for i in found)
    assert client.get('/api/public/institutions', params={'q': 'مالايا'}).json()['items'][0]['slug'] == 'universiti-malaya'
    assert client.get('/api/public/institutions', params={'q': 'monash'}).json()['items'][0]['slug'] == 'monash-malaysia'
    assert client.get('/api/public/institutions', params={'q': 'no such place'}).json()['count'] == 0


def test_catalogue_never_publishes_fees_or_unverified_claims(client):
    payload = json.dumps(client.get('/api/public/institutions').json()) + json.dumps(client.get('/api/public/language-centres').json())
    for word in ('tuition', 'fee', 'MYR', 'RM ', 'ranking', 'partner'):
        assert word.lower() not in payload.lower(), word
    for item in client.get('/api/public/institutions').json()['items']:
        assert item['website'].startswith('https://') and item['last_checked']


def test_institution_detail_and_study_options(client):
    assert client.get('/api/public/institutions/utm').json()['name_en'].startswith('Universiti Teknologi')
    assert client.get('/api/public/institutions/not-real').status_code == 404
    rows = client.get('/api/public/study-options', params={'field': 'computing', 'level': 'master'}).json()['items']
    assert rows and all(r['field']['key'] == 'computing' and [lv['key'] for lv in r['levels']] == ['master'] for r in rows)
    assert all(r['levels'][0]['duration_en'] == '1–2 years' for r in rows)
    centres = client.get('/api/public/language-centres', params={'state': 'penang'}).json()['items']
    assert {c['slug'] for c in centres} == {'els-malaysia', 'british-council-malaysia'}


# ---------------------------------------------------------------- enquiries
def test_public_enquiry_is_stored_and_visible_only_to_staff(client):
    r = client.post('/api/public/enquiries', json=ENQ)
    assert r.status_code == 201 and r.json()['reference'].startswith('ENQ-')
    ref = r.json()['reference']
    with client.app.state.Session() as s:
        e = s.scalar(select(Enquiry).where(Enquiry.reference == ref))
        assert e.status == 'new' and e.email == ENQ['email'] and e.consent_at is not None
        assert s.scalar(select(EnquiryEvent).where(EnquiryEvent.enquiry_id == e.id)).event_type == 'received'
    assert client.get('/api/staff/enquiries').status_code == 401
    client.post('/api/auth/unified-login', json={'username': 'demo.student1', 'password': 'Test-Student-Only-3C'})
    assert client.get('/api/staff/enquiries').status_code == 401
    staff_login(client, 'demo.staff', 'Test-Staff-Only-2B')
    listing = client.get('/api/staff/enquiries').json()
    assert listing['counts']['new'] == 1 and listing['items'][0]['institution']['slug'] == 'utm'
    assert client.get('/api/briefing').json()['new_enquiries'] == 1


def test_enquiry_validation(client):
    bad = [{'consent': False}, {'email': 'not-an-email'}, {'message': 'short'}, {'institution_slug': 'fake-uni'},
           {'service': 'payments'}, {'full_name': '   '}, {'phone': 'call me maybe'}, {'message': 'hello\x00there friend'}]
    for change in bad:
        assert client.post('/api/public/enquiries', json={**ENQ, **change}).status_code == 422, change
    body = dict(ENQ); body.pop('consent')
    assert client.post('/api/public/enquiries', json=body).status_code == 422


def test_enquiry_honeypot_is_not_stored(client):
    r = client.post('/api/public/enquiries', json={**ENQ, 'website': 'http://spam.example'})
    assert r.status_code == 201
    with client.app.state.Session() as s:
        assert s.scalar(select(Enquiry)) is None


def test_enquiry_rate_limits(client):
    for i in range(3):
        assert client.post('/api/public/enquiries', json=ENQ).status_code == 201
    assert client.post('/api/public/enquiries', json=ENQ).status_code == 429  # 3 per email per day
    codes = [client.post('/api/public/enquiries', json={**ENQ, 'email': f'p{i}@example.test'}).status_code for i in range(4)]
    assert codes[:2] == [201, 201] and 429 in codes  # 6 per connection per hour


def test_staff_triage_requires_csrf_and_respects_roles(client):
    ref = client.post('/api/public/enquiries', json=ENQ).json()['reference']
    csrf = staff_login(client, 'demo.staff', 'Test-Staff-Only-2B')
    eid = client.get('/api/staff/enquiries').json()['items'][0]['id']
    assert client.post(f'/api/staff/enquiries/{eid}', json={'status': 'contacted'}).status_code == 403
    assert client.post(f'/api/staff/enquiries/{eid}', json={'status': 'contacted'},
                       headers={'X-CSRF-Token': csrf, 'Origin': 'https://evil.example'}).status_code == 403
    r = client.post(f'/api/staff/enquiries/{eid}', json={'status': 'contacted', 'assign_to_me': True, 'note': 'Called back'},
                    headers={'X-CSRF-Token': csrf})
    assert r.status_code == 200 and r.json()['enquiry']['status'] == 'contacted'
    assert r.json()['enquiry']['assigned_to'] == 'Taylor Lee'
    assert {e['type'] for e in r.json()['enquiry']['events']} >= {'status_changed', 'assigned', 'note', 'received'}
    assert client.post(f'/api/staff/enquiries/{eid}', json={'assigned_staff_id': 1}, headers={'X-CSRF-Token': csrf}).status_code == 403
    assert client.request('DELETE', f'/api/staff/enquiries/{eid}', json={'reason': 'Requested erasure'},
                          headers={'X-CSRF-Token': csrf}).status_code == 403
    assert client.get('/api/staff/enquiries', params={'status': 'bogus'}).status_code == 422
    admin = staff_login(client)
    d = client.request('DELETE', f'/api/staff/enquiries/{eid}', json={'reason': 'Student asked for erasure'}, headers={'X-CSRF-Token': admin})
    assert d.status_code == 200
    with client.app.state.Session() as s:
        assert s.scalar(select(Enquiry)) is None and s.scalar(select(EnquiryEvent)) is None
        log = s.scalar(select(DeletionLog))
        assert log.entity_reference == ref and 'sara' not in (log.reason + log.entity_reference).lower()


# ---------------------------------------------------------------- personal invitations
REG = {'display_name': 'Omar Test', 'email': 'omar.test@example.test', 'password': 'StrongPassword9', 'service_interest': 'university'}


def test_personal_invitation_is_single_use_email_bound_and_hashed(client):
    staff_csrf = staff_login(client, 'demo.staff', 'Test-Staff-Only-2B')
    assert client.post('/api/staff/invitations', json={'email': REG['email']}, headers={'X-CSRF-Token': staff_csrf}).status_code == 403
    admin = staff_login(client)
    r = client.post('/api/staff/invitations', json={'email': REG['email']}, headers={'X-CSRF-Token': admin})
    assert r.status_code == 201
    code = r.json()['code']
    assert code.startswith('UNX-')
    with client.app.state.Session() as s:
        inv = s.scalar(select(StudentInvitation))
        assert code not in inv.code_hash and len(inv.code_hash) == 64
    assert client.post('/api/student/register', json={**REG, 'email': 'other@example.test', 'invitation_code': code}).status_code == 403
    ok = client.post('/api/student/register', json={**REG, 'invitation_code': code.lower()})
    assert ok.status_code == 201 and ok.json()['invitation'] == 'personal' and ok.json()['state'] == 'pending_review'
    assert client.post('/api/student/register', json={**REG, 'email': 'omar2@example.test', 'invitation_code': code}).status_code == 403
    listing = client.get('/api/staff/invitations').json()['items']
    assert listing[0]['state'] == 'used' and 'code' not in listing[0]
    assert client.post('/api/staff/invitations', json={'email': REG['email']}, headers={'X-CSRF-Token': admin}).status_code == 409


def test_expired_and_revoked_invitations_fail(client):
    admin = staff_login(client)
    first = client.post('/api/staff/invitations', json={'email': 'late@example.test'}, headers={'X-CSRF-Token': admin}).json()
    with client.app.state.Session() as s:
        inv = s.get(StudentInvitation, first['id']); inv.expires_at = utc_now() - timedelta(minutes=1); s.commit()
    assert client.post('/api/student/register', json={**REG, 'email': 'late@example.test', 'invitation_code': first['code']}).status_code == 403
    second = client.post('/api/staff/invitations', json={'email': 'gone@example.test'}, headers={'X-CSRF-Token': admin}).json()
    assert client.post(f"/api/staff/invitations/{second['id']}/revoke", headers={'X-CSRF-Token': admin}).status_code == 200
    assert client.post('/api/student/register', json={**REG, 'email': 'gone@example.test', 'invitation_code': second['code']}).status_code == 403
    # reissuing revokes the previous active code
    a = client.post('/api/staff/invitations', json={'email': 'twice@example.test'}, headers={'X-CSRF-Token': admin}).json()
    b = client.post('/api/staff/invitations', json={'email': 'twice@example.test'}, headers={'X-CSRF-Token': admin}).json()
    assert client.post('/api/student/register', json={**REG, 'email': 'twice@example.test', 'invitation_code': a['code']}).status_code == 403
    assert client.post('/api/student/register', json={**REG, 'email': 'twice@example.test', 'invitation_code': b['code']}).status_code == 201


def test_invitation_from_enquiry_is_logged_on_the_enquiry(client):
    client.post('/api/public/enquiries', json=ENQ)
    admin = staff_login(client)
    eid = client.get('/api/staff/enquiries').json()['items'][0]['id']
    assert client.post('/api/staff/invitations', json={'email': ENQ['email'], 'enquiry_id': eid}, headers={'X-CSRF-Token': admin}).status_code == 201
    assert any(e['type'] == 'invited' for e in client.get(f'/api/staff/enquiries/{eid}').json()['events'])


# ---------------------------------------------------------------- pages, SEO
PAGES = ['/', '/universities', '/programs', '/english', '/services', '/guide', '/faq', '/contact', '/privacy', '/login', '/register',
         '/universities/utm']


def test_public_pages_are_bilingual_html_with_metadata(client):
    for path in PAGES:
        r = client.get(path)
        assert r.status_code == 200 and r.headers['content-type'].startswith('text/html'), path
        html = r.text
        assert '<html lang="ar" dir="rtl">' in html and '<meta name="description"' in html, path
        assert 'fonts.googleapis.com' not in html, path
        for secret in ('DemoPass', 'DemoStudent', 'UNIDEX-DEMO', 'Test-Admin'):
            assert secret not in html, (path, secret)
    assert client.get('/universities/not-real').status_code == 404


def test_robots_and_sitemap(client):
    robots = client.get('/robots.txt').text
    assert 'Disallow: /api/' in robots and 'Disallow: /staff' in robots and 'Sitemap:' in robots
    sitemap = client.get('/sitemap.xml').text
    assert '/universities/utm</loc>' in sitemap and '/staff' not in sitemap and '/student' not in sitemap


# ---------------------------------------------------------------- retention job
def test_retention_job_dry_run_then_apply(client, tmp_path):
    import importlib.util, sys
    from pathlib import Path
    spec = importlib.util.spec_from_file_location('retention', Path(__file__).resolve().parents[2] / 'scripts' / 'retention.py')
    retention = importlib.util.module_from_spec(spec); spec.loader.exec_module(retention)
    client.post('/api/public/enquiries', json=ENQ)
    client.post('/api/public/enquiries', json={**ENQ, 'email': 'keep@example.test'})
    with client.app.state.Session() as s:
        old, keep = s.scalars(select(Enquiry).order_by(Enquiry.id)).all()
        old.status = 'closed'; old.updated_at = utc_now() - timedelta(days=400)
        keep.status = 'closed'; keep.updated_at = utc_now() - timedelta(days=10)
        ref = old.reference; s.commit()
    url = client.app.state.db_url
    assert retention.run(url, 365, 180, apply=False)['closed_enquiries'] == 1
    with client.app.state.Session() as s:
        assert s.scalar(select(Enquiry).where(Enquiry.reference == ref)) is not None  # dry run deletes nothing
    report = retention.run(url, 365, 180, apply=True)
    assert report['closed_enquiries'] == 1 and report['applied']
    with client.app.state.Session() as s:
        assert s.scalar(select(Enquiry).where(Enquiry.reference == ref)) is None
        assert len(s.scalars(select(Enquiry)).all()) == 1
        assert s.scalar(select(DeletionLog).where(DeletionLog.entity_reference == ref)).staff_id is None
