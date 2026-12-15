"""The local SQLite preflight must allow restarts of a database it already migrated, and still fail closed."""
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'scripts' / 'verify_existing_db.py'


def run_preflight(db_path):
    env = {**os.environ, 'DATABASE_URL': f'sqlite:///{db_path.as_posix()}'}
    return subprocess.run([sys.executable, str(SCRIPT)], env=env, capture_output=True, text=True)


def migrate(db_path):
    env = {**os.environ, 'DATABASE_URL': f'sqlite:///{db_path.as_posix()}',
           'PYTHONPATH': str(ROOT / 'backend')}
    subprocess.run([sys.executable, '-m', 'alembic', 'upgrade', 'head'], cwd=ROOT, env=env,
                   check=True, capture_output=True)


def test_restart_on_a_database_already_at_m10_head_is_allowed(tmp_path):
    db = tmp_path / 'review.db'
    assert run_preflight(db).returncode == 0          # fresh file
    migrate(db)
    result = run_preflight(db)                         # second start: used to be BLOCKED
    assert result.returncode == 0, result.stderr
    assert 'revision: b81e4c2d9a10' in result.stdout  # current head (M11)


def test_unknown_revision_is_still_blocked(tmp_path):
    db = tmp_path / 'foreign.db'
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE alembic_version (version_num VARCHAR(32))')
        con.execute("INSERT INTO alembic_version VALUES ('deadbeef0000')")
    result = run_preflight(db)
    assert result.returncode != 0
    assert 'not a recognized IntakeFlow revision' in result.stderr


def test_unversioned_database_is_still_blocked_and_untouched(tmp_path):
    db = tmp_path / 'legacy.db'
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE cases (id INTEGER PRIMARY KEY)')
    before = db.read_bytes()
    result = run_preflight(db)
    assert result.returncode != 0
    assert 'no Alembic revision' in result.stderr
    assert db.read_bytes() == before
