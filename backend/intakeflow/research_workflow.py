"""Staff research data workflow (M11, Phase 4): proposals, four-eyes approval, Excel/CSV import-export, history.

The JSON files in data/research remain the source of truth (reviewed in Git). Approved proposals are exported and applied
with scripts/research/apply_research_changes.py, which re-validates the dataset before anything is published.
"""
from __future__ import annotations

import io
import json
import re
from datetime import datetime

from sqlalchemy import select

from . import research_admin
from .models import ResearchChange, Staff, utc_now

INSTITUTION_FIELDS = {'name', 'abbr', 'state', 'city', 'address', 'website', 'phone', 'email', 'status'}
PROGRAMME_FIELDS = {'title', 'level', 'faculty', 'campus', 'duration', 'fees', 'application_fee', 'intakes', 'application_deadlines',
                    'entry_requirements', 'english_requirements', 'international_eligible', 'scholarships', 'application_url', 'accreditation_status', 'mqa_ref'}
MAX_IMPORT_ROWS = 500
MAX_IMPORT_BYTES = 1_000_000
URL = re.compile(r'^https://[^\s<>"]{4,490}$')
EXCEL_COLUMNS = ['record_kind', 'record_id', 'field', 'new_value', 'source_url', 'source_title', 'note']


def _programme_ids() -> set[str]:
    ids = set()
    for p in (research_admin.DATA / 'programmes').glob('*.json'):
        ids |= {x['id'] for x in json.loads(p.read_text(encoding='utf-8'))['programmes']}
    return ids


def validate_proposal(kind: str, record_id: str, field: str, new_value, source_url: str) -> list[str]:
    errs = []
    if kind == 'institution':
        if record_id not in {r['id'] for r in research_admin.load()['records']}: errs.append('unknown institution id')
        if field not in INSTITUTION_FIELDS: errs.append('field not editable')
    elif kind == 'programme':
        if record_id not in _programme_ids(): errs.append('unknown programme id')
        if field not in PROGRAMME_FIELDS: errs.append('field not editable')
    else:
        errs.append('record_kind must be institution or programme')
    if not URL.match(source_url or ''): errs.append('source_url must be an https URL')
    if new_value in (None, ''): errs.append('new_value is required')
    if field == 'fees':
        try:
            fees = new_value if isinstance(new_value, list) else json.loads(new_value)
            for f in fees:
                assert f['basis'] in {'per_year', 'per_semester', 'per_credit', 'total_programme'} and f['student_type'] in {'local', 'international'}
                assert isinstance(f['amount'], (int, float)) and f['amount'] >= 0 and f.get('currency') == 'MYR'
        except Exception:
            errs.append('fees must be a JSON list of {amount, currency:"MYR", basis, student_type}')
    return errs


def propose(session, user, kind, record_id, field, new_value, source_url, source_title=None, note=None, origin='form') -> ResearchChange:
    rc = ResearchChange(record_kind=kind, record_id=record_id, field=field, new_value=json.dumps(new_value, ensure_ascii=False),
                        source_url=source_url, source_title=(source_title or None) and source_title[:200], note=(note or None) and note[:500],
                        status='pending', origin=origin, proposed_by=user.id, proposed_at=utc_now())
    session.add(rc)
    return rc


def review(session, user, change: ResearchChange, decision: str, review_note: str | None) -> None:
    if user.role != 'admin':
        raise PermissionError('Administrator permission required')
    if change.status != 'pending':
        raise ValueError('Only pending changes can be reviewed')
    if change.proposed_by == user.id:
        raise PermissionError('A change must be approved by someone other than its proposer')
    change.status = 'approved' if decision == 'approve' else 'rejected'
    change.reviewed_by, change.reviewed_at, change.review_note = user.id, utc_now(), (review_note or None) and review_note[:300]


def view(rc: ResearchChange, names: dict[int, str]) -> dict:
    return {'id': rc.id, 'record_kind': rc.record_kind, 'record_id': rc.record_id, 'field': rc.field, 'new_value': json.loads(rc.new_value),
            'source_url': rc.source_url, 'source_title': rc.source_title, 'note': rc.note, 'status': rc.status, 'origin': rc.origin,
            'proposed_by': names.get(rc.proposed_by), 'proposed_at': rc.proposed_at.isoformat() if rc.proposed_at else None,
            'reviewed_by': names.get(rc.reviewed_by), 'reviewed_at': rc.reviewed_at.isoformat() if rc.reviewed_at else None, 'review_note': rc.review_note}


def history(session, status: str = '') -> list[dict]:
    names = {s.id: s.display_name for s in session.scalars(select(Staff))}
    q = select(ResearchChange).order_by(ResearchChange.proposed_at.desc()).limit(300)
    if status:
        q = q.where(ResearchChange.status == status)
    return [view(rc, names) for rc in session.scalars(q)]


def approved_export(session) -> dict:
    rows = session.scalars(select(ResearchChange).where(ResearchChange.status == 'approved').order_by(ResearchChange.id)).all()
    return {'format': 'unidex-research-changes/1', 'exported_at': datetime.utcnow().isoformat(timespec='seconds') + 'Z',
            'changes': [{'id': r.id, 'record_kind': r.record_kind, 'record_id': r.record_id, 'field': r.field, 'new_value': json.loads(r.new_value),
                         'source_url': r.source_url, 'source_title': r.source_title,
                         'approved_at': r.reviewed_at.date().isoformat() if r.reviewed_at else None} for r in rows]}


# ---------------------------------------------------------------- Excel (openpyxl)
def _safe(v):
    s = '' if v is None else (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else str(v))
    return "'" + s if s[:1] in ('=', '+', '-', '@', '\t', '\r') else s


def export_xlsx() -> bytes:
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active; ws.title = 'institutions'
    cols = ['id', 'name', 'category', 'status', 'state', 'city', 'address', 'website', 'phone', 'email', 'international_students',
            'verified_fields', 'unverified_fields', 'last_verified', 'source_urls']
    ws.append(cols)
    for r in research_admin.load()['records']:
        ws.append([_safe('; '.join(r.get(c) or []) if c.endswith('_fields') else r.get(c)) for c in cols[:-1]] + [_safe('; '.join(s['url'] for s in r.get('sources', [])))])
    wp = wb.create_sheet('programmes')
    pcols = ['id', 'institution_id', 'title', 'level', 'faculty', 'duration', 'fees', 'international_eligible', 'verified_fields', 'unverified_fields', 'last_verified', 'source_urls']
    wp.append(pcols)
    for path in sorted((research_admin.DATA / 'programmes').glob('*.json')):
        for p in json.loads(path.read_text(encoding='utf-8'))['programmes']:
            wp.append([_safe(p.get(c)) if not c.endswith('_fields') else '; '.join(p.get(c, [])) for c in pcols[:-1]] + [_safe('; '.join(s['url'] for s in p.get('sources', [])))])
    wt = wb.create_sheet('proposals_template')
    wt.append(EXCEL_COLUMNS)
    wt.append(['institution', 'my-ua-um', 'phone', '"+603-7967 7022"', 'https://www.um.edu.my/contact', 'UM contact page', 'example row - delete before importing'])
    for sheet in (ws, wp, wt):
        sheet.freeze_panes = 'A2'
    buf = io.BytesIO(); wb.save(buf)
    return buf.getvalue()


def parse_import(data: bytes) -> tuple[list[dict], list[str]]:
    """Parse a proposals workbook (sheet 'proposals_template' or the first sheet). Returns (valid rows, errors)."""
    if len(data) > MAX_IMPORT_BYTES:
        return [], ['file larger than 1 MB']
    if not data.startswith(b'PK'):
        return [], ['not an .xlsx file']
    from openpyxl import load_workbook
    try:
        wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    except Exception:
        return [], ['could not read workbook']
    ws = wb['proposals_template'] if 'proposals_template' in wb.sheetnames else wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    if not rows or [str(c or '').strip() for c in rows[0][:len(EXCEL_COLUMNS)]] != EXCEL_COLUMNS:
        return [], ['header must be: ' + ', '.join(EXCEL_COLUMNS)]
    out, errs = [], []
    for n, row in enumerate(rows[1:MAX_IMPORT_ROWS + 2], start=2):
        if n > MAX_IMPORT_ROWS + 1:
            errs.append(f'more than {MAX_IMPORT_ROWS} rows'); break
        cells = [('' if c is None else str(c).strip()) for c in (list(row) + [None] * 7)[:7]]
        if not any(cells):
            continue
        if 'example row' in cells[6]:
            continue
        kind, rid, field, raw, url, title, note = cells
        try:
            value = json.loads(raw)
        except Exception:
            value = raw
        e = validate_proposal(kind, rid, field, value, url)
        if e:
            errs.append(f'row {n}: ' + '; '.join(e))
        else:
            out.append({'kind': kind, 'record_id': rid, 'field': field, 'new_value': value, 'source_url': url, 'source_title': title or None, 'note': note or None})
    return out, errs
