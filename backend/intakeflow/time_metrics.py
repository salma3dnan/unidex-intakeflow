"""Shared exact elapsed-time calculations used by API, alerts and analytical tests."""
from datetime import datetime
import math

def elapsed_stage_days(started_at: datetime, now: datetime) -> int | None:
    """Completed UTC 24-hour periods. A future/unknown start is *unknown*, not 0."""
    if started_at is None or now is None:
        return None
    if started_at.tzinfo != now.tzinfo:
        raise ValueError('Both timestamps must use the same timezone representation')
    seconds = (now - started_at).total_seconds()
    return math.floor(seconds / 86400) if seconds >= 0 else None

