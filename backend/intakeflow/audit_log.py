"""Persistent audit trail (M11). Callers pass identifiers only - never names, emails, document contents or secrets."""
from __future__ import annotations

from .models import AuditEvent, utc_now


def record(session, actor_type: str, actor_id: int | None, action: str, entity: str | None = None, ref: str | None = None,
           outcome: str = 'ok', detail: str | None = None, commit: bool = True) -> None:
    session.add(AuditEvent(actor_type=actor_type, actor_id=actor_id, action=action[:60], entity=entity, entity_ref=(ref or None) and str(ref)[:180],
                           outcome=outcome, detail=(detail or None) and detail[:300], created_at=utc_now()))
    if commit:
        session.commit()
