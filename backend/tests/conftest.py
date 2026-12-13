import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pytest
from fastapi.testclient import TestClient
from intakeflow.main import create_app
from alembic import command
from alembic.config import Config

ROOT = Path(__file__).resolve().parents[2]

def migrate_test_sqlite(url: str):
    config = Config(str(ROOT / 'alembic.ini'))
    config.set_main_option('script_location', str(ROOT / 'migrations'))
    config.set_main_option('sqlalchemy.url', url)
    command.upgrade(config, 'head')


@pytest.fixture
def client(tmp_path):
    url=f'sqlite:///{tmp_path / "test.db"}'
    migrate_test_sqlite(url)
    app=create_app(url,seed_demo=True)
    with TestClient(app) as c:
        yield c

@pytest.fixture
def signed_in(client):
    r=client.post('/api/auth/login',json={'username':'demo.admin','password':'<redacted-M09-demo-password>'})
    assert r.status_code==200,r.text
    return client,r.json()['csrf']
