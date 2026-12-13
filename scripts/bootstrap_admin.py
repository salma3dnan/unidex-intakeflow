"""Prepare a new (non-demo) database: create the default case stages and the first administrator.

Idempotent and safe: existing stages and accounts are never changed. Run after `alembic upgrade head`:

    PYTHONPATH=backend DATABASE_URL=... python scripts/bootstrap_admin.py
    (asks for username, display name and password; or set BOOTSTRAP_ADMIN_USERNAME / _DISPLAY_NAME / _PASSWORD)
"""
from __future__ import annotations

import getpass
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))

from argon2 import PasswordHasher  # noqa: E402
from sqlalchemy import select  # noqa: E402

from intakeflow.db import make_session_factory  # noqa: E402
from intakeflow.models import Stage, Staff  # noqa: E402
from intakeflow.seed import STAGE_NAMES  # noqa: E402
from intakeflow.startup_policy import assert_migrated  # noqa: E402


def strong(password: str) -> bool:
    return len(password) >= 14 and all(re.search(p, password) for p in (r'[a-z]', r'[A-Z]', r'[0-9]'))


def run(database_url: str, username: str, display_name: str, password: str) -> dict:
    if not strong(password):
        raise SystemExit('Password must have 14+ characters with upper- and lowercase letters and a digit')
    engine, Session = make_session_factory(database_url)
    assert_migrated(engine)
    report = {}
    with Session() as s:
        if s.scalar(select(Stage.id).limit(1)) is None:
            s.add_all([Stage(name=n, sequence=i) for i, n in enumerate(STAGE_NAMES)])
            report['stages_created'] = len(STAGE_NAMES)
        else:
            report['stages_created'] = 0
        if s.scalar(select(Staff.id).where(Staff.username == username)):
            report['admin'] = 'exists (unchanged)'
        else:
            s.add(Staff(username=username, display_name=display_name, role='admin', password_hash=PasswordHasher().hash(password)))
            report['admin'] = 'created'
        s.commit()
    engine.dispose()
    return report


if __name__ == '__main__':
    url = os.getenv('DATABASE_URL') or sys.exit('Set DATABASE_URL')
    user = os.getenv('BOOTSTRAP_ADMIN_USERNAME') or input('Admin username: ').strip()
    name = os.getenv('BOOTSTRAP_ADMIN_DISPLAY_NAME') or input('Display name: ').strip()
    pw = os.getenv('BOOTSTRAP_ADMIN_PASSWORD') or getpass.getpass('Password (14+ chars): ')
    print(run(url, user, name, pw))
