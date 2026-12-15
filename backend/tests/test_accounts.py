"""M11 account lifecycle: email verification, password reset (no enumeration), notifications, consents, deletion."""
import re

from sqlalchemy import create_engine, text


def slogin(c, u, p):
    r = c.post('/api/student/auth/login', json={'username': u, 'password': p}); assert r.status_code == 200, r.text
    return {'X-CSRF-Token': r.json()['csrf']}


def outbox(db_url, template):
    with create_engine(db_url).connect() as c:
        return c.execute(text('select to_address, params from email_outbox where template=:t order by id'), {'t': template}).all()


def token_from(params):
    return re.search(r'#([A-Za-z0-9_-]{20,})', params).group(1)


def test_verify_reset_notify_consent_delete(client, db_url):
    h = slogin(client, 'demo.student1', 'Test-Student-Only-3C')
    st = client.get('/api/student/account').json()
    assert st['email_verified'] is False and st['email_delivery_configured'] is False
    assert client.post('/api/student/verify-email/request', headers=h).status_code == 202
    raw = token_from(outbox(db_url, 'verify_email')[-1][1])
    assert client.post('/api/student/verify-email/confirm', json={'token': 'x' * 30}).status_code == 400
    assert client.post('/api/student/verify-email/confirm', json={'token': raw}).json() == {'verified': True}
    assert client.post('/api/student/verify-email/confirm', json={'token': raw}).status_code == 400          # single use
    assert client.get('/api/student/account').json()['email_verified'] is True
    # forgot password: same answer for unknown and known addresses
    a = client.post('/api/student/password/forgot', json={'email': 'nobody@example.com'})
    b = client.post('/api/student/password/forgot', json={'email': 'demo.student1'})
    assert a.status_code == b.status_code == 202 and a.json() == b.json()
    rows = outbox(db_url, 'reset_password')
    assert len(rows) == 1 and rows[0][0] == 'demo.student1'
    raw = token_from(rows[0][1])
    assert client.post('/api/student/password/reset', json={'token': raw, 'password': 'weakweakweak'}).status_code == 400
    assert client.post('/api/student/password/reset', json={'token': raw, 'password': 'New-Strong-Pass-9'}).json() == {'reset': True}
    assert client.post('/api/student/password/reset', json={'token': raw, 'password': 'New-Strong-Pass-9'}).status_code == 400
    client.cookies.clear()
    assert client.post('/api/student/auth/login', json={'username': 'demo.student1', 'password': 'Test-Student-Only-3C'}).status_code == 401
    h = slogin(client, 'demo.student1', 'New-Strong-Pass-9')
    # consent + application notification to the verified address
    assert client.post('/api/student/consents', json={'privacy_policy': True, 'terms': True, 'email_updates': False}, headers=h).status_code == 201
    assert client.get('/api/student/account').json()['consents']['email_updates']['granted'] is False
    pid = client.get('/api/public/programmes?limit=1').json()['items'][0]['id']
    app_id = client.post('/api/student/applications', json={'programme_id': pid}, headers=h).json()['id']
    client.cookies.clear()
    ht = client.post('/api/auth/login', json={'username': 'demo.admin', 'password': 'Test-Admin-Only-1A'}).json()['csrf']
    client.post(f'/api/staff/applications/{app_id}/status', json={'status': 'under_review'}, headers={'X-CSRF-Token': ht})
    upd = outbox(db_url, 'application_update')
    assert len(upd) == 1 and 'APP-' in upd[0][1] and 'under_review' not in upd[0][1]   # reference + link only
    ob = client.get('/api/staff/email-outbox').json()
    assert all('***' in i['to'] for i in ob['items']) and 'params' not in ob['items'][0]
    # deletion
    client.cookies.clear(); h = slogin(client, 'demo.student1', 'New-Strong-Pass-9')
    assert client.post('/api/student/account/delete', json={'password': 'wrong', 'confirm': 'DELETE'}, headers=h).status_code == 403
    assert client.post('/api/student/account/delete', json={'password': 'New-Strong-Pass-9', 'confirm': 'DELETE'}, headers=h).json() == {'deleted': True}
    assert client.get('/api/student/account').status_code == 401
    with create_engine(db_url).connect() as c:
        assert c.execute(text("select count(*) from student_accounts where username='demo.student1'")).scalar() == 0
        assert c.execute(text("select count(*) from student_applications")).scalar() == 0
        assert c.execute(text("select count(*) from deletion_log where entity='student_account'")).scalar() == 1
