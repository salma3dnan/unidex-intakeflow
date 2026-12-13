"""Reproducible synthetic-only analytical extracts; not historical snapshot reconstruction.

Every fact has an explicit grain. The export refuses non-demo case IDs and
never emits student aliases, email, contact information, document contents,
password hashes or case notes.
"""
import csv
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import json
import math
from pathlib import Path
import re
from sqlalchemy import select

from .models import Case, Stage, Staff, FollowupTask, DocumentRequirement, CaseEvent
from .startup_policy import assert_migrated
from .analytics import overview

DEMO_CODE = re.compile(r'^IF-\d{4}$')


def _utc(value):
    return value.isoformat(timespec='seconds') + 'Z' if value is not None else ''


def _day(value):
    return value.isoformat() if value is not None else ''


def _safe_csv(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, str) and value.lstrip()[:1] in {'=', '+', '-', '@'}:
        return "'" + value
    return value


def _write(output, name, headers, data):
    with (output / f'{name}.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(headers)
        for row in data:
            assert len(row) == len(headers), (name, row)
            writer.writerow([_safe_csv(value) for value in row])
    return len(data)


def generate_exports(session, output: Path, as_of: datetime) -> dict:
    """Fail on pre-existing output folder: never overwrite a prior report."""
    if as_of.tzinfo is None or as_of.utcoffset() != timedelta(0):
        raise ValueError('--as-of must be an explicit UTC timestamp (+00:00 or Z)')
    as_of = as_of.replace(tzinfo=None)
    assert_migrated(session.get_bind())
    cases = list(session.scalars(select(Case).order_by(Case.id)))
    if not cases or any(not DEMO_CODE.fullmatch(c.code) for c in cases):
        raise ValueError('Export restricted to the seven-series synthetic IF-0001 style demonstration dataset')
    stages = list(session.scalars(select(Stage).order_by(Stage.sequence)))
    staff = list(session.scalars(select(Staff).order_by(Staff.id)))
    followups = list(session.scalars(select(FollowupTask).order_by(FollowupTask.id)))
    requirements = list(session.scalars(select(DocumentRequirement).order_by(DocumentRequirement.id)))
    events = list(session.scalars(select(CaseEvent).order_by(CaseEvent.id)))
    # Never label a snapshot as-of an instant before the most recent known update.
    latest_records = ([c.created_at for c in cases] + [c.stage_started_at for c in cases]
                      + [d.updated_at for d in requirements] + [e.happened_at for e in events]
                      + [t.completed_at for t in followups if t.completed_at is not None])
    if latest_records and max(latest_records) > as_of:
        raise ValueError('Snapshot as-of UTC precedes recorded data; supply a current or later UTC instant')
    by_stage = {s.name: s.id for s in stages}
    dates = [_d for _d in [as_of.date()] if _d is not None]
    for c in cases:
        dates.extend([v for v in (c.intake_date, c.created_at.date(), c.stage_started_at.date()) if v is not None])
    dates += [t.due_date for t in followups]
    dates += [e.happened_at.date() for e in events]
    low, high = min(dates), max(dates)
    if (high - low).days > 3660:
        raise ValueError('Demo dates exceed the 10-year dimension guard')
    if output.exists():
        raise FileExistsError(f'Output already exists; choose another empty location: {output}')
    output.mkdir(parents=True)
    try:
        file_counts = {}
        def emit(name, columns, rows):
            file_counts[name] = _write(output, name, columns, rows)

        emit('dim_case', ['case_id','case_code','program','current_stage_id','assigned_staff_id','partner_id','intended_intake_date','snapshot_as_of_utc'],
             [(c.id, c.code, c.program, c.stage_id, c.assigned_staff_id, c.partner_id, _day(c.intake_date), _utc(as_of)) for c in cases])
        emit('dim_stage', ['stage_id','stage_name','sequence'], [(s.id,s.name,s.sequence) for s in stages])
        emit('dim_staff', ['staff_id','anonymous_staff_key','role'], [(s.id,f'STAFF-{s.id:03}',s.role) for s in staff])
        day_rows = []
        for offset in range((high - low).days + 1):
            day = low + timedelta(days=offset)
            day_rows.append((day.isoformat(),day.year,day.month,day.day,day.isoweekday(),day.isocalendar().week))
        emit('dim_date', ['date','year','month','day','iso_weekday','iso_week'], day_rows)

        transition_rows=[]
        corrections=[]
        for event in events:
            try:
                payload = json.loads(event.payload_json)
            except (ValueError, TypeError):
                payload = None
            if not isinstance(payload, dict):
                payload = {}
            if event.event_type == 'stage_changed':
                seconds = payload.get('elapsed_seconds')
                quality = 'exact_elapsed' if isinstance(seconds,(int,float)) and not isinstance(seconds,bool) else 'legacy_elapsed'
                if quality == 'legacy_elapsed':
                    prior = payload.get('elapsed_days')
                    seconds = prior*86400 if isinstance(prior,(int,float)) and not isinstance(prior,bool) else None
                if seconds is None or not math.isfinite(seconds) or seconds < 0:
                    seconds = None
                    quality = 'unknown_duration'
                start = payload.get('stage_started_at_utc')
                if not isinstance(start,str):
                    start = ''
                transition_rows.append((event.id,event.case_id,by_stage.get(payload.get('from_stage')),
                                        by_stage.get(payload.get('to_stage')),start,_utc(event.happened_at),
                                        round(seconds,3) if seconds is not None else None,
                                        round(seconds/86400,6) if seconds is not None else None,quality))
            if event.event_type == 'document_status_changed' and payload.get('new_status') == 'correction':
                corrections.append((event.id,event.case_id,_utc(event.happened_at),payload.get('document'),payload.get('correction_reason')))

        emit('fact_stage_transition', ['event_id','case_id','from_stage_id','to_stage_id','entry_at_utc_if_recorded','exit_at_utc','elapsed_seconds_if_recorded','elapsed_days_if_recorded','duration_quality'], transition_rows)
        emit('fact_followup_snapshot', ['task_id','case_id','due_date','completed_at_utc','is_completed','snapshot_as_of_utc'],
             [(t.id,t.case_id,_day(t.due_date),_utc(t.completed_at),int(t.completed_at is not None),_utc(as_of)) for t in followups])
        emit('fact_document_snapshot', ['requirement_id','case_id','document_type','current_status','correction_reason','last_recorded_at_utc','snapshot_as_of_utc'],
             [(d.id,d.case_id,d.label,d.status,d.correction_reason,_utc(d.updated_at),_utc(as_of)) for d in requirements])
        emit('fact_document_correction', ['event_id','case_id','occurred_at_utc','document_type','correction_reason'],corrections)
        local_day = as_of.replace(tzinfo=timezone.utc).astimezone(ZoneInfo('Asia/Kuala_Lumpur')).date()
        recommendation = overview(cases, events, local_day, as_of, staff=staff)['decision_queue']
        emit('decision_action_queue',
             ['priority_order','case_code','severity','rule','signal','supporting_evidence','proposed_action','as_of_utc'],
             [(i, row['case_code'], row['severity'], row['rule'], row['signal'],
               row['evidence'], row['suggested_action'], _utc(as_of))
              for i, row in enumerate(recommendation,1)])
        manifest = {
            'synthetic_only': True,
            'as_of_utc': _utc(as_of),
            'source': 'IntakeFlow migrated local synthetic demonstration database',
            'file_row_counts': file_counts,
            'privacy': 'Student aliases, direct contact fields, credentials, document bodies, event messages, and free text notes omitted.',
            'grain_note': 'Case, follow-up and document tables are current-state snapshots. Stage transitions and corrections are event-level facts.',
            'history_limit': 'Stage entry timestamps are unknown for legacy stage-change events without an explicit entry timestamp. Current document state cannot reconstruct historical requirements.',
            'stage_duration_quality': {quality: sum(row[-1]==quality for row in transition_rows) for quality in ('exact_elapsed','legacy_elapsed','unknown_duration')},
            'no_customer_results': True,
        }
        (output / 'EXPORT_MANIFEST.json').write_text(json.dumps(manifest,indent=2), encoding='utf-8')
        return manifest
    except Exception:
        # Only remove the new output folder when this invocation created it;
        # failures never modify an existing output or the input database.
        import shutil
        shutil.rmtree(output)
        raise
