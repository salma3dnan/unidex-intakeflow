"""Fail-closed startup: only an explicitly Alembic-migrated schema may be used.

The launcher creates/upgrades *known* databases with Alembic. Application startup
NEVER creates tables, stamps a database, upgrades, or discards records.
"""
from pathlib import Path
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import inspect, text
from .models import Base

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def expected_revision() -> str:
    config = Config(str(PROJECT_ROOT / 'alembic.ini'))
    config.set_main_option('script_location', str(PROJECT_ROOT / 'migrations'))
    heads = ScriptDirectory.from_config(config).get_heads()
    if len(heads) != 1:
        raise RuntimeError(f'Exactly one Alembic head expected; found {heads}')
    return heads[0]


def assert_migrated(engine) -> None:
    """Read-only structural checks; never bootstrap an unversioned database."""
    with engine.connect() as connection:
        tables = set(inspect(connection).get_table_names())
        if not tables:
            raise RuntimeError('Uninitialized database. Run `python -m alembic upgrade head` before starting IntakeFlow.')
        if 'alembic_version' not in tables:
            raise RuntimeError('Unversioned database: startup refused; preserve records and investigate before migration.')
        expected = set(Base.metadata.tables) | {'alembic_version'}
        missing = expected - tables
        unexpected = tables - expected
        if missing or unexpected:
            raise RuntimeError(f'Unexpected database schema (missing={sorted(missing)}, extra={sorted(unexpected)}). Startup refused.')
        revisions = connection.execute(text('SELECT version_num FROM alembic_version')).scalars().all()
        if revisions != [expected_revision()]:
            raise RuntimeError(f'Database revision {revisions} is not current. Run Alembic migrations explicitly after backup.')
        # Confirm column names so a manually stamped but incomplete schema fails closed.
        inspector = inspect(connection)
        for table in Base.metadata.sorted_tables:
            expected_columns = {column.name for column in table.columns}
            actual_columns = {column['name'] for column in inspector.get_columns(table.name)}
            if not expected_columns.issubset(actual_columns):
                raise RuntimeError(f'Database table {table.name} lacks expected columns. Startup refused.')
