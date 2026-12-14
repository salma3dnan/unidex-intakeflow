"""Fail closed on an unversioned pre-M02 local SQLite demo before running Alembic.

No database is modified by this preflight. It does not delete or reset files.
"""
from pathlib import Path
from urllib.parse import unquote
import os
import re
import sqlite3
import sys

root = Path(__file__).resolve().parents[1]
# The original M02 revisions, whose exact table layout is checked before upgrading.
LEGACY_REVISIONS = {'594880aa8db5', '8bd5912c0220'}


def project_revisions():
    """Every revision id in this repository's own migrations/versions folder."""
    ids = set()
    for script in (root / 'migrations' / 'versions').glob('*.py'):
        for line in script.read_text(encoding='utf-8').splitlines():
            m = re.match(r"""^revision(?:\s*:\s*str)?\s*=\s*['"]([0-9a-f]+)['"]""", line)
            if m:
                ids.add(m.group(1))
    return ids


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
        if len(versions) != 1 or versions[0][0] not in project_revisions():
            sys.exit('BLOCKED: existing database revision is not a recognized IntakeFlow revision.')
        if versions[0][0] not in LEGACY_REVISIONS:
            # Already managed by this project's migration chain (M03 or later, including M10):
            # Alembic upgrades it in place, or does nothing if it is already at head.
            print(f'Versioned SQLite database: {path}; revision: {versions[0][0]}')
            sys.exit(0)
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
