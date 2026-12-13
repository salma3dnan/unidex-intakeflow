"""M10: fail-closed production configuration, no default credentials, shared rate limits, headers."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, func

from intakeflow.main import create_app
from intakeflow.models import Staff, StudentAccount, RateLimitEvent
from intakeflow.settings import load_settings, ConfigurationError
from conftest import migrate_test_sqlite

PG = 'postgresql+psycopg://u:p@db:5432/x'
GOOD_PROD = {'APP_ENV': 'production', 'SESSION_SECRET': 'x' * 48, 'ALLOWED_HOSTS': 'unidex.example',
             'COOKIE_SECURE': 'true', 'DEMO_MODE': 'false'}


def set_env(monkeypatch, values, clear=('DEMO_INVITATION_CODE',)):
    for k in clear:
        monkeypatch.delenv(k, raising=False)
    for k, v in values.items():
        monkeypatch.setenv(k, v)


def test_valid_production_configuration_loads(monkeypatch):
    set_env(monkeypatch, GOOD_PROD)
    s = load_settings(PG)
    assert s.is_production and s.cookie_secure and not s.demo_mode and not s.demo_registration_enabled


@pytest.mark.parametrize('override,url,fragment', [
    ({'SESSION_SECRET': ''}, PG, 'SESSION_SECRET'),
    ({'SESSION_SECRET': 'short'}, PG, 'SESSION_SECRET'),
    ({'SESSION_SECRET': 'replace-with-at-least-32-random-characters-xx'}, PG, 'placeholder'),
    ({'DEMO_MODE': 'true'}, PG, 'DEMO_MODE'),
    ({'DEMO_INVITATION_CODE': 'SHARED'}, PG, 'Shared demo invitation'),
    ({'COOKIE_SECURE': 'false'}, PG, 'COOKIE_SECURE'),
    ({'ALLOWED_HOSTS': ''}, PG, 'ALLOWED_HOSTS'),
    ({}, 'sqlite:///x.db', 'PostgreSQL'),
])
def test_unsafe_production_configuration_is_refused(monkeypatch, override, url, fragment):
    set_env(monkeypatch, {**GOOD_PROD, **override})
    with pytest.raises(ConfigurationError, match=fragment):
        load_settings(url)


def test_production_app_refuses_demo_seeding(monkeypatch, tmp_path):
    set_env(monkeypatch, {**GOOD_PROD})
    with pytest.raises(ConfigurationError):
        create_app(f'sqlite:///{tmp_path/"p.db"}', seed_demo=True)


def test_demo_mode_is_off_by_default_and_creates_no_accounts(monkeypatch, tmp_path):
    monkeypatch.delenv('DEMO_MODE', raising=False)
    url = f'sqlite:///{tmp_path/"plain.db"}'
    migrate_test_sqlite(url)
    with TestClient(create_app(url)) as c:
        assert c.get('/api/health').json()['demo_mode'] is False
        with c.app.state.Session() as s:
            assert s.scalar(select(func.count(Staff.id))) == 0
            assert s.scalar(select(func.count(StudentAccount.id))) == 0
        assert c.get('/api/public/registration').json() == {'personal_invitation': True, 'demo_code': False}
        r = c.post('/api/student/register', json={'display_name': 'Test Person', 'email': 'a@example.test',
                                                  'password': 'StrongPassword1', 'service_interest': 'english',
                                                  'invitation_code': 'TEST-SHARED-DEMO-CODE'})
        assert r.status_code == 403


def test_demo_registration_needs_an_explicit_code(monkeypatch, tmp_path):
    monkeypatch.delenv('DEMO_INVITATION_CODE', raising=False)
    url = f'sqlite:///{tmp_path/"nocode.db"}'
    migrate_test_sqlite(url)
    with TestClient(create_app(url, seed_demo=True)) as c:
        assert c.get('/api/public/registration').json()['demo_code'] is False
        r = c.post('/api/student/register', json={'display_name': 'Test Person', 'email': 'b@example.test',
                                                  'password': 'StrongPassword1', 'service_interest': 'english',
                                                  'invitation_code': 'UNIDEX-' + 'DEMO-2026'})  # the old M09 shared code must not work
        assert r.status_code == 403


def test_demo_seed_without_passwords_generates_random_ones(monkeypatch, tmp_path, capsys):
    for k in ('DEMO_PASSWORD', 'DEMO_STAFF_PASSWORD', 'DEMO_STUDENT_PASSWORD'):
        monkeypatch.delenv(k, raising=False)
    url = f'sqlite:///{tmp_path/"rand.db"}'
    migrate_test_sqlite(url)
    with TestClient(create_app(url, seed_demo=True)) as c:
        out = capsys.readouterr().out
        assert 'generated password for demo.admin' in out
        for old in ('Demo' + 'Pass!2026', 'Test-Admin-Only-1A'):  # old M09 default must not work
            assert c.post('/api/auth/login', json={'username': 'demo.admin', 'password': old}).status_code == 401


def test_security_headers_on_pages_and_api(client):
    for path in ('/', '/api/health', '/login', '/universities'):
        r = client.get(path)
        assert r.status_code == 200, path
        h = r.headers
        assert "default-src 'self'" in h['Content-Security-Policy'] and "frame-ancestors 'self'" in h['Content-Security-Policy']
        assert h['X-Frame-Options'] == 'SAMEORIGIN' and h['X-Content-Type-Options'] == 'nosniff'
        assert h['Referrer-Policy'] == 'no-referrer' and 'camera=()' in h['Permissions-Policy']
        assert 'X-Request-ID' in h
    assert client.get('/api/health').headers['Cache-Control'] == 'no-store'
    assert client.get('/login').headers['Cache-Control'] == 'no-store'
    assert 'Strict-Transport-Security' not in client.get('/').headers  # only sent when cookies are Secure (HTTPS)


def test_login_failures_are_throttled_per_account_and_shared_in_database(client):
    for _ in range(10):
        assert client.post('/api/auth/unified-login', json={'username': 'demo.admin', 'password': 'wrong'}).status_code == 401
    blocked = client.post('/api/auth/unified-login', json={'username': 'demo.admin', 'password': 'Test-Admin-Only-1A'})
    assert blocked.status_code == 429
    assert client.post('/api/auth/login', json={'username': 'demo.admin', 'password': 'Test-Admin-Only-1A'}).status_code == 429
    with client.app.state.Session() as s:
        rows = s.scalars(select(RateLimitEvent)).all()
        assert rows and all('demo.admin' not in r.key_hash for r in rows)  # identifiers are stored only as keyed hashes
    # other accounts are unaffected
    assert client.post('/api/auth/unified-login', json={'username': 'demo.student1', 'password': 'Test-Student-Only-3C'}).status_code == 200


def test_successful_login_resets_account_failure_counter(client):
    for _ in range(9):
        client.post('/api/student/auth/login', json={'username': 'demo.student1', 'password': 'nope'})
    assert client.post('/api/student/auth/login', json={'username': 'demo.student1', 'password': 'Test-Student-Only-3C'}).status_code == 200
    for _ in range(9):
        assert client.post('/api/student/auth/login', json={'username': 'demo.student1', 'password': 'nope'}).status_code == 401


def test_registration_attempts_are_rate_limited(client):
    body = {'display_name': 'Test Person', 'email': 'c@example.test', 'password': 'StrongPassword1',
            'service_interest': 'english', 'invitation_code': 'wrong-code'}
    codes = [client.post('/api/student/register', json=body).status_code for _ in range(9)]
    assert codes[:8] == [403] * 8 and codes[8] == 429


def test_static_assets_reject_traversal_and_unknown_files(client):
    for path in ('/assets/site/..%2F..%2Fbackend%2Fintakeflow%2Fmain.py', '/assets/site/.hidden', '/assets/fonts/nothing.woff2',
                 '/assets/photos/../../.env', '/assets/brand/other.jpg'):
        assert client.get(path).status_code == 404, path


def test_unhandled_errors_return_generic_message(tmp_path, monkeypatch):
    url = f'sqlite:///{tmp_path/"err.db"}'
    migrate_test_sqlite(url)
    app = create_app(url, seed_demo=True)

    @app.get('/api/boom-for-test')
    def boom():
        raise RuntimeError('secret internal detail')
    with TestClient(app, raise_server_exceptions=False) as c:
        r = c.get('/api/boom-for-test')
        assert r.status_code == 500
        assert 'secret internal detail' not in r.text and r.json()['detail'] == 'Internal server error'


def test_production_health_hides_internal_details(monkeypatch, tmp_path):
    url = f'sqlite:///{tmp_path/"h.db"}'
    migrate_test_sqlite(url)
    app = create_app(url, seed_demo=False)
    object.__setattr__(app.state.settings, 'env', 'production')
    with TestClient(app) as c:
        assert c.get('/api/health').json() == {'status': 'ok'}
        assert c.get('/api/ready').json() == {'status': 'ready'}


def test_registration_mode_reports_closed_state_without_opening_anything(monkeypatch, tmp_path):
    """The register page hides the form only when both routes are off; nothing here enables open sign-up."""
    monkeypatch.setenv('ENABLE_INVITATION_REGISTRATION', 'false')
    monkeypatch.delenv('DEMO_INVITATION_CODE', raising=False)
    url = f'sqlite:///{tmp_path/"closed.db"}'
    migrate_test_sqlite(url)
    with TestClient(create_app(url, seed_demo=True)) as c:
        assert c.get('/api/public/registration').json() == {'personal_invitation': False, 'demo_code': False}
        r = c.post('/api/student/register', json={'display_name': 'Closed Test', 'email': 'closed@example.test', 'password': 'StrongPassword1',
                                                  'service_interest': 'english', 'invitation_code': 'UNX-AAAA-BBBB-CCCC-DDDD'})
        assert r.status_code == 404
        page = c.get('/register').text
        assert 'id="registration-closed"' in page and 'href="/contact"' in page
