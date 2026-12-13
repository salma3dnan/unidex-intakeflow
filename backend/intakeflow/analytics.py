"""Auditable, deliberately descriptive measures for the synthetic IntakeFlow casebook.

Case, requirement and task metrics are *snapshots*. Event counts and completed
stage durations are historical *flows*. Do not mix their denominators.
"""
from collections import Counter, defaultdict
from datetime import date, datetime
from statistics import median
import json
import math
from .time_metrics import elapsed_stage_days

from .attention import evaluate_case, STAGE_STALE_DAYS



def _duration_days(data):
    """Prefer full-precision UTC seconds in M02 events; accept M01 event payloads."""
    seconds = data.get('elapsed_seconds')
    value = seconds / 86400 if isinstance(seconds, (int, float)) and not isinstance(seconds, bool) else data.get('elapsed_days')
    if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0:
        return value
    return None


def overview(cases, events, today: date, now: datetime, staff=None):
    """Deterministic snapshot+event metrics. All case scopes are applied by caller."""
    by_stage = Counter(c.stage.name for c in cases)
    active = [c for c in cases if c.stage.name != 'Completed']
    overdue = sum(t.completed_at is None and t.due_date < today for c in cases for t in c.tasks)
    # Contract: ALL staff in the authorized scope, including zero active cases,
    # plus an Unassigned bucket ONLY if an active unassigned case is visible.
    people = list(staff) if staff is not None else [c.assigned_staff for c in cases if c.assigned_staff]
    staff_names = {person.id: person.display_name for person in people if person is not None}
    counts = Counter(c.assigned_staff_id for c in active)
    for staff_id in staff_names:
        counts.setdefault(staff_id, 0)
    if counts.get(None, 0) == 0:
        counts.pop(None, None)
    name_duplicates = Counter(staff_names.values())
    def staff_name(staff_id):
        if staff_id is None:
            return 'Unassigned'
        name = staff_names.get(staff_id, f'Staff {staff_id}')
        return f'{name} (ID {staff_id})' if name_duplicates[name] > 1 else name
    workload = counts
    alerts_by_case = [(c, evaluate_case(c, today, now)) for c in cases]
    open_alerts = sum(len(alerts) for _, alerts in alerts_by_case)
    alerting = [(c, a) for c, alerts in alerts_by_case for a in alerts]
    severity_order = {'urgent': 0, 'watch': 1, 'info': 2}
    alerting.sort(key=lambda pair: (severity_order[pair[1]['severity']],
                                     (pair[0].intake_date - today).days if pair[0].intake_date else 100000,
                                     pair[0].code, pair[1]['code']))
    decision_queue = []
    queued_cases = set()
    for c, alert in alerting:
        if c.id in queued_cases:
            continue
        queued_cases.add(c.id)
        decision_queue.append({
            'case_code': c.code, 'stage': c.stage.name, 'signal': alert['title'],
            'severity': alert['severity'], 'evidence': alert['evidence'],
            'suggested_action': alert['action'], 'rule': alert['code'],
            'additional_signals': max(len(next(a for case, a in alerts_by_case if case.id == c.id)) - 1, 0)
        })
        if len(decision_queue) == 4:
            break
    documents = [d for c in cases for d in c.documents]
    document_statuses = Counter(d.status for d in documents)
    document_frequency = defaultdict(Counter)
    for d in documents:
        document_frequency[d.label][d.status] += 1
    document_frequency_rows = [
        {'document': label, 'requirements': sum(statuses.values()),
         'missing': statuses['missing'], 'received': statuses['received'],
         'correction': statuses['correction'], 'verified': statuses['verified']}
        for label, statuses in sorted(document_frequency.items())
    ]
    age_review = Counter()
    unknown_stage_ages = 0
    for c in active:
        age = elapsed_stage_days(c.stage_started_at, now)
        if age is None:
            unknown_stage_ages += 1
        elif age > STAGE_STALE_DAYS:   # proposed threshold only; not a verified delay
            age_review[c.stage.name] += 1

    correction_reasons = Counter()
    durations = defaultdict(list)
    transitions = Counter()
    invalid_payloads = 0
    # Defensive duplicate event-object suppression by primary key. Different event IDs
    # represent real repeated entries/reopenings; never merge those merely by stage.
    seen_event_ids = set()
    for event in events:
        if event.id in seen_event_ids:
            continue
        seen_event_ids.add(event.id)
        try:
            data = json.loads(event.payload_json)
            if not isinstance(data, dict):
                raise ValueError('event payload must be an object')
        except (ValueError, TypeError):
            invalid_payloads += 1
            continue
        if event.event_type == 'document_status_changed' and data.get('new_status') == 'correction' and data.get('correction_reason'):
            correction_reasons[data['correction_reason']] += 1
        if event.event_type == 'stage_changed':
            previous = data.get('from_stage')
            if not isinstance(previous, str) or not previous:
                invalid_payloads += 1
                continue
            transitions[previous] += 1
            duration = _duration_days(data)
            if duration is not None:
                durations[previous].append(duration)
    completed_durations = [
        {'stage': stage, 'observations': len(values),
         'median_days': round(median(values), 3),
         'min_days': round(min(values), 3), 'max_days': round(max(values), 3)}
        for stage, values in sorted(durations.items())
    ]
    return {
        'as_of': today.isoformat(), 'scope': 'Synthetic case portfolio; not actual UNidex operations',
        'active_cases': len(active), 'total_cases': len(cases), 'overdue_followups': overdue,
        'open_alerts': open_alerts, 'unknown_stage_start_count': unknown_stage_ages,
        'cases_by_stage': [{'stage': stage, 'cases': value} for stage, value in sorted(by_stage.items())],
        'workload_by_staff': [{'staff_id': staff_id, 'staff': staff_name(staff_id), 'cases': value}
                              for staff_id, value in sorted(workload.items(), key=lambda p: (staff_name(p[0]).casefold(), -1 if p[0] is None else p[0]))],
        'stage_throughput': [{'stage': name, 'transitions_out': value} for name, value in sorted(transitions.items())],
        'completed_stage_duration': completed_durations,
        'correction_reasons': [{'reason': name, 'events': value} for name, value in sorted(correction_reasons.items())],
        'document_status_counts': {key: document_statuses[key] for key in ['missing', 'received', 'correction', 'verified']},
        'document_frequency': document_frequency_rows,
        'stage_review_flags': [{'stage': stage, 'cases_above_14_days': count} for stage, count in sorted(age_review.items())],
        'delay_reason_counts': [], 'invalid_event_payloads': invalid_payloads,
        'decision_queue': decision_queue,
        'metric_notes': [
            'Stage age = completed UTC 24-hour periods (floor); date-only intake/task deadlines use Asia/Kuala_Lumpur.',
            'Workload includes zero-case staff within the authorized scope plus active Unassigned cases; it is not effort or performance.',
            'Stage exits are counted as events: re-opened cases may contribute multiple exits; initial entries do not count.',
            'Completed durations use elapsed seconds for new events and historical elapsed_days for legacy events.',
            'Document frequency counts requirement rows by current status, not unique students; no row is unknown coverage.',
            'Long stage-age flags are proposals for review, not verified bottlenecks or causes of delay.',
            'No delay causes are classified; partner ranking and significance tests are intentionally withheld.'
        ]
    }
