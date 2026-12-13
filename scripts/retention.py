"""Data-retention job (M10). Dry run by default; add --apply to delete.

* Closed enquiries older than --enquiry-days (default 365) are deleted; each deletion is recorded in
  deletion_log by reference only (no personal data is kept).
* Invitations that are used, revoked or expired for more than --invitation-days (default 180) are deleted.
* Rate-limit counters older than 2 days are deleted.

Run daily, e.g.:  PYTHONPATH=backend python scripts/retention.py --apply
Back up the database before the first --apply run.
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))

from sqlalchemy import select, or_  # noqa: E402

from intakeflow.db import make_session_factory  # noqa: E402
from intakeflow.models import DeletionLog, Enquiry, StudentInvitation, utc_now  # noqa: E402
from intakeflow.security import RateLimiter  # noqa: E402
from intakeflow.startup_policy import assert_migrated  # noqa: E402


def run(database_url: str, enquiry_days: int, invitation_days: int, apply: bool) -> dict:
    engine, Session = make_session_factory(database_url)
    assert_migrated(engine)
    now = utc_now()
    with Session() as s:
        old_enquiries = list(s.scalars(select(Enquiry).where(Enquiry.status == 'closed',
                                                             Enquiry.updated_at < now - timedelta(days=enquiry_days))))
        old_invites = list(s.scalars(select(StudentInvitation).where(
            or_(StudentInvitation.used_at < now - timedelta(days=invitation_days),
                StudentInvitation.revoked_at < now - timedelta(days=invitation_days),
                StudentInvitation.expires_at < now - timedelta(days=invitation_days)))))
        report = {'closed_enquiries': len(old_enquiries), 'old_invitations': len(old_invites), 'applied': apply}
        if apply:
            for e in old_enquiries:
                s.add(DeletionLog(entity='enquiry', entity_reference=e.reference, staff_id=None,
                                  reason=f'Retention policy: closed for more than {enquiry_days} days', deleted_at=now))
                s.delete(e)
            for i in old_invites:
                s.delete(i)
            s.commit()
            report['rate_limit_rows'] = RateLimiter.purge_expired(s)
    engine.dispose()
    return report


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--database-url', default=os.getenv('DATABASE_URL'))
    ap.add_argument('--enquiry-days', type=int, default=365)
    ap.add_argument('--invitation-days', type=int, default=180)
    ap.add_argument('--apply', action='store_true', help='actually delete (default is a dry run)')
    a = ap.parse_args()
    if not a.database_url:
        sys.exit('Set DATABASE_URL or pass --database-url')
    print(run(a.database_url, a.enquiry_days, a.invitation_days, a.apply))
