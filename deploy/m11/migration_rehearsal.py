"""Rehearse the M11 migration on a real PostgreSQL database that holds M10 data.

1. migrate an empty database to the M10 head (a7c3e1d2b410) and load the M10 synthetic demo data;
2. record row counts of every M10 table;
3. upgrade to the M11 head; counts must be unchanged;
4. downgrade to a7c3e1d2b410 (rollback); counts unchanged and M11 tables gone;
5. upgrade to head again.
Usage: DATABASE_URL=postgresql+psycopg://... python deploy/m11/migration_rehearsal.py   (never point it at a live database)"""
import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy import create_engine, inspect, text

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))
URL = os.environ['DATABASE_URL']
assert 'localhost' in URL or '127.0.0.1' in URL or os.environ.get('REHEARSAL_TARGET_CONFIRMED') == 'yes', 'refusing a non-local target'
M10_TABLES = ['partners', 'staff', 'stages', 'cases', 'case_events', 'document_requirements', 'followup_tasks', 'student_accounts',
              'student_account_links', 'student_publications', 'student_public_requirements', 'student_public_milestones',
              'publication_drafts', 'publication_records', 'enquiries', 'enquiry_events', 'student_invitations', 'rate_limit_events', 'deletion_log']
M11_TABLES = ['research_changes', 'audit_events', 'student_documents', 'student_profiles', 'student_applications', 'application_messages', 'account_tokens', 'email_outbox', 'consent_records']


def alembic(*args):
    r = subprocess.run([sys.executable, '-m', 'alembic', *args], cwd=ROOT, env={**os.environ}, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-2000:]); raise SystemExit(f'alembic {args} failed')


def snapshot(engine):
    with engine.connect() as c:
        ver = c.execute(text('select version_num from alembic_version')).scalar()
        counts = {t: c.execute(text(f'select count(*) from {t}')).scalar() for t in M10_TABLES}
    return ver, counts, set(inspect(engine).get_table_names())


engine = create_engine(URL)
alembic('upgrade', 'a7c3e1d2b410')
from intakeflow.seed import seed  # noqa: E402
from intakeflow.student_seed import seed_student_demo  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402
with Session(engine) as s:
    seed(s); s.commit(); seed_student_demo(s); s.commit()
v0, c0, t0 = snapshot(engine)
print('M10 state:', v0, sum(c0.values()), 'rows', {k: v for k, v in c0.items() if v})
assert v0 == 'a7c3e1d2b410' and sum(c0.values()) > 0
alembic('upgrade', 'head')
v1, c1, t1 = snapshot(engine)
print('after upgrade:', v1, 'counts unchanged:', c1 == c0, 'new tables:', sorted(set(M11_TABLES) & t1))
assert c1 == c0 and set(M11_TABLES) <= t1
alembic('downgrade', 'a7c3e1d2b410')
v2, c2, t2 = snapshot(engine)
print('after rollback:', v2, 'counts unchanged:', c2 == c0, 'M11 tables left:', sorted(set(M11_TABLES) & t2))
assert v2 == 'a7c3e1d2b410' and c2 == c0 and not (set(M11_TABLES) & t2)
alembic('upgrade', 'head')
v3, c3, _ = snapshot(engine)
print('re-upgrade:', v3, 'counts unchanged:', c3 == c0)
assert c3 == c0
print('REHEARSAL PASSED')
