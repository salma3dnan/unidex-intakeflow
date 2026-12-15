"""M11 security guards: no uploads, research files not served, public site has no file inputs."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_no_upload_routes(client):
    for r in client.app.routes:
        ep = getattr(r, 'endpoint', None)
        if ep is None:
            continue
        ann = ' '.join(str(v) for v in getattr(ep, '__annotations__', {}).values())
        assert 'UploadFile' not in ann, f'upload route found: {r.path}'


def test_research_files_not_web_served(client):
    for path in ('/data/research/progress.json', '/research/progress.json', '/assets/site/../../data/research/progress.json',
                 '/backend/intakeflow/data/directory.json'):
        r = client.get(path)
        assert r.status_code in (404, 400) or 'task_queue' not in r.text


def test_public_pages_have_no_file_inputs():
    for html in (ROOT / 'frontend').glob('*.html'):
        assert 'type="file"' not in html.read_text(encoding='utf-8'), html.name


def test_admin_setup_is_one_time_and_token_gated(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from conftest import migrate_test_sqlite
    from intakeflow.main import create_app
    url = f'sqlite:///{tmp_path}/setup.db'; migrate_test_sqlite(url)
    c = TestClient(create_app(url, seed_demo=False))
    assert c.get('/api/setup/status').json() == {'available': False}           # no token configured
    monkeypatch.setenv('ADMIN_SETUP_TOKEN', 'x' * 40)
    assert c.get('/api/setup/status').json() == {'available': True}
    body = {'token': 'y' * 40, 'username': 'owner.admin', 'display_name': 'Owner', 'password': 'Strong-Passw0rd-Here'}
    assert c.post('/api/setup/admin', json=body).status_code == 403            # wrong token
    assert c.post('/api/setup/admin', json={**body, 'token': 'x' * 40, 'password': 'weakpassword'}).status_code == 422
    assert c.post('/api/setup/admin', json={**body, 'token': 'x' * 40, 'password': 'alllowercase12345'}).status_code == 400
    assert c.post('/api/setup/admin', json={**body, 'token': 'x' * 40}).status_code == 201
    assert c.get('/api/setup/status').json() == {'available': False}           # closed for ever after
    assert c.post('/api/setup/admin', json={**body, 'token': 'x' * 40, 'username': 'second'}).status_code == 404
    r = c.post('/api/auth/login', json={'username': 'owner.admin', 'password': 'Strong-Passw0rd-Here'})
    assert r.status_code == 200


def test_database_url_normalisation_tolerates_pasted_snippets():
    from intakeflow.db import normalize_database_url as n
    want = 'postgresql+psycopg://u:p@h/db?sslmode=require'
    for raw in ('postgresql://u:p@h/db?sslmode=require', " psql 'postgresql://u:p@h/db?sslmode=require' ", '"postgres://u:p@h/db?sslmode=require"\n'):
        assert n(raw) == want
    assert n('sqlite:///x.db') == 'sqlite:///x.db'


def test_staging_is_not_indexable(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from conftest import migrate_test_sqlite
    from intakeflow.main import create_app
    monkeypatch.setenv('STAGING_NOTICE', 'true')
    url = f'sqlite:///{tmp_path}/s.db'; migrate_test_sqlite(url)
    c = TestClient(create_app(url, seed_demo=True))
    assert c.get('/robots.txt').text == 'User-agent: *\nDisallow: /\n'
    assert c.get('/').headers['x-robots-tag'] == 'noindex, nofollow'


def test_sitemap_excludes_private_pages(client):
    body = client.get('/sitemap.xml').text
    assert '/programmes<' in body and all(p + '<' not in body for p in ('/setup', '/reset-password', '/verify-email', '/saved', '/privacy'))


def test_unknown_page_gets_branded_404_but_api_keeps_json(client):
    page = client.get('/no-such-page', headers={'accept': 'text/html'})
    assert page.status_code == 404 and 'text/html' in page.headers['content-type'] and 'lang=' in page.text
    api = client.get('/api/no-such-endpoint', headers={'accept': 'text/html'})
    assert api.status_code == 404 and api.headers['content-type'].startswith('application/json')
