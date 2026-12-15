"""M11 student journey with synthetic accounts: profile -> recommendations -> apply -> staff review -> messages -> tracking."""
from intakeflow import programmes


def slogin(c, u, p):
    r = c.post('/api/student/auth/login', json={'username': u, 'password': p}); assert r.status_code == 200
    return {'X-CSRF-Token': r.json()['csrf']}


def tlogin(c, u, p):
    r = c.post('/api/auth/login', json={'username': u, 'password': p}); assert r.status_code == 200
    return {'X-CSRF-Token': r.json()['csrf']}


def test_three_state_assessment():
    p = dict(programmes.load()['items'][0]); p['level'] = 'bachelor'
    assert programmes.assess(p, {})['status'] == 'insufficient_information'
    assert programmes.assess(p, {'qualification': 'spm'})['status'] == 'not_typical_pathway'
    base = {**p, 'entry_requirements': None, 'english_requirements': None}
    assert programmes.assess(base, {'qualification': 'a_level'})['status'] == 'insufficient_information'
    en = {**base, 'english_requirements': {'ielts': 6.0}}
    assert programmes.assess(en, {'qualification': 'a_level', 'english_test': 'ielts', 'english_score': 6.5})['status'] == 'possible'
    both = {**en, 'entry_requirements': {'accepted_qualifications': ['a_level', 'ib']}}
    assert programmes.assess(both, {'qualification': 'a_level', 'english_test': 'ielts', 'english_score': 6.5})['status'] == 'confirmed'
    r = programmes.assess(both, {'qualification': 'a_level', 'english_test': 'ielts', 'english_score': 5.0})
    assert r['status'] == 'possible' and 'english_below_minimum' in r['reasons']
    assert programmes.assess(both, {'qualification': 'stpm', 'english_test': 'ielts', 'english_score': 7})['status'] == 'not_typical_pathway'


def test_full_journey(client):
    h = slogin(client, 'demo.student1', 'Test-Student-Only-3C')
    assert client.put('/api/student/profile', json={'qualification': 'a_level'}).status_code == 403
    assert client.put('/api/student/profile', json={'qualification': 'a_level', 'preferred_field': 'nope'}, headers=h).status_code == 400
    prof = client.put('/api/student/profile', json={'qualification': 'a_level', 'english_test': 'ielts', 'english_score': 6.5,
                                                    'budget_myr': 60000, 'preferred_field': 'computing'}, headers=h).json()
    assert prof['budget_myr'] == 60000
    rec = client.get('/api/student/recommendations').json()
    assert set(rec['counts']) == {'confirmed', 'possible', 'insufficient_information'}
    pid = (rec['possible'] + rec['insufficient_information'] + rec['confirmed'])[0]['id']
    a = client.post('/api/student/applications', json={'programme_id': pid, 'message': 'Synthetic test request'}, headers=h).json()
    assert a['reference'].startswith('APP-') and a['status'] == 'submitted'
    assert client.post('/api/student/applications', json={'programme_id': pid}, headers=h).status_code == 409
    assert client.post('/api/student/applications', json={'programme_id': 'my-x--nope'}, headers=h).status_code == 404
    # another student cannot see it
    client.cookies.clear(); h2 = slogin(client, 'demo.student2', 'Test-Student-Only-4D')
    assert client.get('/api/student/applications').json()['items'] == []
    assert client.post(f"/api/student/applications/{a['id']}/messages", json={'body': 'x'}, headers=h2).status_code == 404
    # staff review and communication
    client.cookies.clear(); ht = tlogin(client, 'demo.staff', 'Test-Staff-Only-2B')
    lst = client.get('/api/staff/applications').json()
    assert lst['counts']['submitted'] == 1 and lst['items'][0]['profile']['qualification'] == 'a_level'
    r = client.post(f"/api/staff/applications/{a['id']}/status", json={'status': 'info_requested', 'message': 'Please confirm your expected A-Level grades.'}, headers=ht)
    assert r.json()['status'] == 'info_requested'
    # student sees status and message, replies, then withdraws
    client.cookies.clear(); h = slogin(client, 'demo.student1', 'Test-Student-Only-3C')
    mine = client.get('/api/student/applications').json()['items'][0]
    assert mine['status'] == 'info_requested' and mine['messages'][-1]['from'] == 'staff'
    assert client.post(f"/api/student/applications/{a['id']}/messages", json={'body': 'Expected AAB.'}, headers=h).status_code == 201
    assert client.post(f"/api/student/applications/{a['id']}/withdraw", headers=h).json()['status'] == 'withdrawn'
    client.cookies.clear(); ht = tlogin(client, 'demo.staff', 'Test-Staff-Only-2B')
    assert client.post(f"/api/staff/applications/{a['id']}/status", json={'status': 'under_review'}, headers=ht).status_code == 409


def test_journey_analytics_admin_only_and_masked(client):
    h = slogin(client, 'demo.student1', 'Test-Student-Only-3C')
    pid = client.get('/api/public/programmes?limit=1').json()['items'][0]['id']
    client.post('/api/student/applications', json={'programme_id': pid}, headers=h)
    client.cookies.clear(); tlogin(client, 'demo.staff', 'Test-Staff-Only-2B')
    assert client.get('/api/staff/analytics/journey').status_code == 403
    client.cookies.clear(); tlogin(client, 'demo.admin', 'Test-Admin-Only-1A')
    a = client.get('/api/staff/analytics/journey').json()
    assert a['applications_total'] == 1 and a['by_status']['submitted'] == '<3' and a['top_institutions'][0]['requests'] == '<3'
