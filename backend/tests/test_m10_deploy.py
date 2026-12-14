from intakeflow.db import normalize_database_url


def test_plain_postgres_urls_use_psycopg3_driver():
    assert normalize_database_url('postgres://u:p@h:5432/d') == 'postgresql+psycopg://u:p@h:5432/d'
    assert normalize_database_url('postgresql://u:p@h/d?sslmode=require') == 'postgresql+psycopg://u:p@h/d?sslmode=require'


def test_explicit_drivers_and_sqlite_are_unchanged():
    for url in ('postgresql+psycopg://u:p@h/d', 'sqlite:///./x.db', 'sqlite://'):
        assert normalize_database_url(url) == url


from intakeflow.settings import load_settings  # noqa: E402

PROD = {'APP_ENV': 'production', 'SESSION_SECRET': 'y' * 44, 'COOKIE_SECURE': 'true', 'DEMO_MODE': 'false'}
PG = 'postgresql://u:p@dpg-example/unidex'


def _env(monkeypatch, **values):
    for k in ('ALLOWED_HOSTS', 'PUBLIC_BASE_URL', 'RENDER_EXTERNAL_HOSTNAME', 'RENDER_EXTERNAL_URL', 'DEMO_INVITATION_CODE'):
        monkeypatch.delenv(k, raising=False)
    for k, v in {**PROD, **values}.items():
        monkeypatch.setenv(k, v)


def test_render_hostname_is_used_when_allowed_hosts_is_unset(monkeypatch):
    _env(monkeypatch, RENDER_EXTERNAL_HOSTNAME='unidex-intakeflow.onrender.com',
         RENDER_EXTERNAL_URL='https://unidex-intakeflow.onrender.com')
    s = load_settings(PG)
    assert s.allowed_hosts == ('unidex-intakeflow.onrender.com',)
    assert s.public_base_url == 'https://unidex-intakeflow.onrender.com'


def test_explicit_allowed_hosts_take_precedence_over_render(monkeypatch):
    _env(monkeypatch, ALLOWED_HOSTS='www.unidex.example', RENDER_EXTERNAL_HOSTNAME='x.onrender.com')
    assert load_settings(PG).allowed_hosts == ('www.unidex.example',)


def test_production_without_any_host_is_still_refused(monkeypatch):
    import pytest
    from intakeflow.settings import ConfigurationError
    _env(monkeypatch)
    with pytest.raises(ConfigurationError, match='ALLOWED_HOSTS'):
        load_settings(PG)


def test_staging_notice_is_off_by_default_and_opt_in(monkeypatch):
    _env(monkeypatch, ALLOWED_HOSTS='unidex-intakeflow-staging.onrender.com')
    monkeypatch.delenv('STAGING_NOTICE', raising=False)
    assert load_settings(PG).staging_notice is False
    monkeypatch.setenv('STAGING_NOTICE', 'true')
    s = load_settings(PG)
    assert s.staging_notice is True and s.demo_mode is False and s.is_production


def test_health_reports_the_staging_notice(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient
    from intakeflow.main import create_app
    from conftest import migrate_test_sqlite
    urls = [f'sqlite:///{tmp_path / name}' for name in ('s.db', 't.db')]
    for url in urls:
        migrate_test_sqlite(url)
    monkeypatch.setenv('STAGING_NOTICE', 'true')
    with TestClient(create_app(urls[0], seed_demo=False)) as client:
        assert client.get('/api/health').json()['staging_notice'] is True
    monkeypatch.delenv('STAGING_NOTICE')
    with TestClient(create_app(urls[1], seed_demo=False)) as client:
        assert 'staging_notice' not in client.get('/api/health').json()
