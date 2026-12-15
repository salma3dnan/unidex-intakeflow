"""Data-retention job (M10). Dry run by default; add --apply to delete.

* Closed enquiries older than --enquiry-days (default 365) are deleted; each deletion is recorded in
  deletion_log by reference only (no personal data is kept).
* Invitations that are used, revoked or expired for more than --invitation-days (default 180) are deleted.
* Rate-limit counters older than 2 days are deleted.
* (M11) Sent/discarded outbox emails older than 30 days, used or expired account tokens older than 7 days,
  and audit events older than --audit-days (default 365) are deleted.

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
from sqlalchemy import delete  # noqa: E402
from intakeflow.models import AccountToken, AuditEvent, DeletionLog, EmailOutbox, Enquiry, StudentInvitation, utc_now  # noqa: E402
from intakeflow.security import RateLimiter  # noqa: E402
from intakeflow.startup_policy import assert_migrated  # noqa: E402


def run(database_url: str, enquiry_days: int, invitation_days: int, apply: bool, audit_days: int = 365) -> dict:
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
            report['outbox_rows'] = s.execute(delete(EmailOutbox).where(EmailOutbox.status.in_(('sent', 'discarded')), EmailOutbox.created_at < now - timedelta(days=30))).rowcount
            report['token_rows'] = s.execute(delete(AccountToken).where(or_(AccountToken.used_at < now - timedelta(days=7), AccountToken.expires_at < now - timedelta(days=7)))).rowcount
            report['audit_rows'] = s.execute(delete(AuditEvent).where(AuditEvent.created_at < now - timedelta(days=audit_days))).rowcount
            s.commit()
    engine.dispose()
    return report


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--database-url', default=os.getenv('DATABASE_URL'))
    ap.add_argument('--enquiry-days', type=int, default=365)
    ap.add_argument('--invitation-days', type=int, default=180)
    ap.add_argument('--audit-days', type=int, default=365)
    ap.add_argument('--apply', action='store_true', help='actually delete (default is a dry run)')
    a = ap.parse_args()
    if not a.database_url:
        sys.exit('Set DATABASE_URL or pass --database-url')
    print(run(a.database_url, a.enquiry_days, a.invitation_days, a.apply, a.audit_days))
