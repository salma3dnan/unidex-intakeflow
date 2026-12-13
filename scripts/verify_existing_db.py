"""Fail closed on an unversioned pre-M02 local SQLite demo before running Alembic.

No database is modified by this preflight. It does not delete or reset files.
"""
from pathlib import Path
from urllib.parse import unquote
import os
import sqlite3
import sys

root = Path(__file__).resolve().parents[1]
url = os.getenv('DATABASE_URL') or f'sqlite:///{root / "backend" / "intakeflow_demo.db"}'
if not url.startswith('sqlite:///'):
    print('Database preflight: PostgreSQL is configured; Alembic will run separately.')
    sys.exit(0)
raw_path = unquote(url.removeprefix('sqlite:///'))
path = Path(raw_path)
if not path.is_absolute():
    path = root / path
if not path.is_file() or path.stat().st_size == 0:
    print(f'Fresh SQLite target: {path}')
    sys.exit(0)
try:
    # Read-only mode prevents accidental changes even during inspection.
    with sqlite3.connect(f'file:{path.as_posix()}?mode=ro', uri=True) as db:
        tables = {name for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
        if not tables:
            sys.exit(0)
        if 'alembic_version' not in tables:
            sys.exit('BLOCKED: existing IntakeFlow SQLite database has no Alembic revision. '
                     'Back up this isolated demo database and use the documented review procedure; '
                     'do not automatically stamp or overwrite it.')
        versions = db.execute('SELECT version_num FROM alembic_version').fetchall()
        known_revisions = {'594880aa8db5', '8bd5912c0220'}
        if len(versions) != 1 or versions[0][0] not in known_revisions:
            sys.exit('BLOCKED: existing database revision is not a recognized IntakeFlow revision.')
        expected_tables = {'alembic_version', 'staff', 'partners', 'stages', 'cases',
                           'case_events', 'document_requirements', 'followup_tasks'}
        if tables != expected_tables:
            sys.exit('BLOCKED: versioned database has unexpected tables; inspect manually before upgrading.')
        for table, required in {
            'staff': {'id', 'username', 'role'},
            'cases': {'id', 'code', 'stage_id', 'stage_started_at'},
            'case_events': {'id', 'case_id', 'payload_json'},
            'document_requirements': {'id', 'case_id', 'status', 'correction_reason'},
        }.items():
            columns = {col[1] for col in db.execute(f'PRAGMA table_info({table})')}
            if not required.issubset(columns):
                sys.exit(f'BLOCKED: versioned database table {table} has incompatible columns.')
        print(f'Versioned SQLite database: {path}; revision: {versions[0][0]}')
except sqlite3.Error as exc:
    sys.exit(f'BLOCKED: SQLite database inspection failed: {exc}')
