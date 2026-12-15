import os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pytest
from fastapi.testclient import TestClient
from intakeflow.main import create_app
from alembic import command
from alembic.config import Config

ROOT = Path(__file__).resolve().parents[2]

# Test-only fixture credentials. They exist only inside disposable test databases;
# the application itself has no default passwords or shared invitation codes.
TEST_ENV = {
    'APP_ENV': 'test',
    'DEMO_PASSWORD': 'Test-Admin-Only-1A',
    'DEMO_STAFF_PASSWORD': 'Test-Staff-Only-2B',
    'DEMO_STUDENT_PASSWORD': 'Test-Student-Only-3C',
    'DEMO_STUDENT2_PASSWORD': 'Test-Student-Only-4D',
    'DEMO_STUDENT3_PASSWORD': 'Test-Student-Only-5E',
    'DEMO_INVITATION_CODE': 'TEST-SHARED-DEMO-CODE',
    'SESSION_SECRET': 'test-only-session-secret-with-more-than-32-characters',
}
for _k, _v in TEST_ENV.items():
    os.environ[_k] = _v
for _k in ('DATABASE_URL', 'DEMO_MODE', 'COOKIE_SECURE', 'ALLOWED_HOSTS', 'ENABLE_DEMO_REGISTRATION', 'ENABLE_INVITATION_REGISTRATION'):
    os.environ.pop(_k, None)

def migrate_test_sqlite(url: str):
    config = Config(str(ROOT / 'alembic.ini'))
    config.set_main_option('script_location', str(ROOT / 'migrations'))
    config.set_main_option('sqlalchemy.url', url)
    command.upgrade(config, 'head')


def fresh_url(tmp_path):
    """SQLite by default; set TEST_PG_URL (a disposable local PostgreSQL database) to run the suite on PostgreSQL."""
    pg = os.getenv('TEST_PG_URL')
    if not pg:
        return f'sqlite:///{tmp_path / "test.db"}'
    from sqlalchemy import create_engine, text
    eng = create_engine(pg)
    with eng.begin() as c:
        c.execute(text('DROP SCHEMA public CASCADE')); c.execute(text('CREATE SCHEMA public'))
    eng.dispose()
    return pg


@pytest.fixture
def client(tmp_path):
    url=fresh_url(tmp_path)
    migrate_test_sqlite(url)
    app=create_app(url,seed_demo=True)
    with TestClient(app) as c:
        yield c

@pytest.fixture
def signed_in(client):
    r=client.post('/api/auth/login',json={'username':'demo.admin','password':'Test-Admin-Only-1A'})
    assert r.status_code==200,r.text
    return client,r.json()['csrf']


@pytest.fixture
def db_url(tmp_path):
    return os.getenv('TEST_PG_URL') or f'sqlite:///{tmp_path / "test.db"}'
