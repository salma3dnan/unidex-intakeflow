"""Staff research dashboard: read-only view of data/research (coverage, unverified and missing values, sources,
possible duplicates, task queue) and a CSV export. Staff authentication is enforced by the routes."""
from __future__ import annotations

import csv
import io
import json
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data' / 'research'
KEY_FIELDS = ('website', 'state', 'address', 'phone', 'email')
FILTERS = {'all', 'unverified', 'review_name', 'missing_website', 'missing_state', 'missing_address', 'expired', 'intl_approved', 'duplicates'}


@lru_cache(maxsize=1)
def load() -> dict:
    records, refs = [], {}
    for p in sorted((DATA / 'institutions').glob('*.json')):
        records += json.loads(p.read_text(encoding='utf-8'))['institutions']
    for p in sorted((DATA / 'reference_lists').glob('*.json')):
        refs[p.stem] = json.loads(p.read_text(encoding='utf-8'))
    progress = json.loads((DATA / 'progress.json').read_text(encoding='utf-8'))
    norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', (s or '').lower()).strip()
    by_name = Counter(norm(r['name']) for r in records)
    by_site = Counter(re.sub(r'^https?://(www\.)?', '', r['website']).rstrip('/') for r in records if r.get('website'))
    for r in records:
        site = re.sub(r'^https?://(www\.)?', '', r['website']).rstrip('/') if r.get('website') else None
        r['_dup'] = by_name[norm(r['name'])] > 1 or (site is not None and by_site[site] > 1 and not site.endswith('mypolycc.edu.my'))
    return {'records': records, 'refs': refs, 'progress': progress}


def summary() -> dict:
    d = load(); recs = d['records']
    verified = lambda f: sum(1 for r in recs if f in r.get('verified_fields', []))
    coverage = []
    ids = {r['id'] for r in recs}
    for lid, ref in d['refs'].items():
        entries = ref.get('entries', [])
        if not entries and lid.startswith('kdn'):
            continue
        coverage.append({'list': ref.get('title'), 'url': ref.get('url'), 'status': ref.get('status', 'retrieved'),
                         'expected': ref.get('expected_count'), 'listed': len(entries), 'in_dataset': sum(1 for e in entries if e['id'] in ids),
                         'retrieved': ref.get('retrieved')})
    return {'total': len(recs),
            'by_category': dict(Counter(r['category'] for r in recs)),
            'verified': {f: verified(f) for f in ('name',) + KEY_FIELDS},
            'with_unverified_fields': sum(1 for r in recs if r.get('unverified_fields')),
            'names_to_review': sum(1 for r in recs if 'name' in r.get('unverified_fields', [])),
            'registration_expired': sum(1 for r in recs if r.get('status') == 'registration_expired'),
            'international_approved': sum(1 for r in recs if r.get('international_students') == 'approved'),
            'possible_duplicates': sum(1 for r in recs if r['_dup']),
            'last_verified': max((r.get('last_verified') or '') for r in recs),
            'coverage': coverage,
            'blockers': d['progress'].get('blockers', []),
            'task_queue': d['progress'].get('task_queue', []),
            'updated': d['progress'].get('updated')}


def _match(r, flt):
    v = set(r.get('verified_fields', []))
    return {'all': True, 'unverified': bool(r.get('unverified_fields')), 'review_name': 'name' in r.get('unverified_fields', []),
            'missing_website': 'website' not in v, 'missing_state': 'state' not in v, 'missing_address': 'address' not in v,
            'expired': r.get('status') == 'registration_expired', 'intl_approved': r.get('international_students') == 'approved',
            'duplicates': r['_dup']}[flt]


def view(r) -> dict:
    return {'id': r['id'], 'name': r['name'], 'category': r['category'], 'state': r.get('state'), 'website': r.get('website'),
            'status': r.get('status'), 'international': r.get('international_students'),
            'verified_fields': r.get('verified_fields', []), 'unverified_fields': r.get('unverified_fields', []),
            'missing': [f for f in KEY_FIELDS if f not in r.get('verified_fields', []) and f not in r.get('unverified_fields', [])],
            'notes': r.get('notes', []), 'last_verified': r.get('last_verified'), 'possible_duplicate': r['_dup'],
            'sources': [{'title': s.get('title'), 'url': s['url'], 'retrieved': s['retrieved'], 'supports': s.get('supports', [])} for s in r.get('sources', [])]}


def records(flt='all', category='', q='', limit=50, offset=0) -> dict:
    if flt not in FILTERS:
        raise ValueError('unknown filter')
    terms = [t for t in (q or '').lower().split() if t][:6]
    hits = [r for r in load()['records'] if _match(r, flt) and (not category or r['category'] == category)
            and all(t in (r['name'] + ' ' + r['id']).lower() for t in terms)]
    return {'count': len(hits), 'items': [view(r) for r in hits[offset:offset + limit]]}


def _cell(v) -> str:
    s = '; '.join(map(str, v)) if isinstance(v, list) else ('' if v is None else str(v))
    return "'" + s if s[:1] in ('=', '+', '-', '@', '\t', '\r') else s   # CSV/Excel formula injection guard


def export_csv() -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    cols = ['id', 'name', 'category', 'status', 'state', 'city', 'address', 'website', 'phone', 'email', 'international_students',
            'verified_fields', 'unverified_fields', 'last_verified', 'source_urls', 'notes']
    w.writerow(cols)
    for r in load()['records']:
        row = {**r, 'source_urls': [s['url'] for s in r.get('sources', [])]}
        w.writerow([_cell(row.get(c)) for c in cols])
    return '﻿' + buf.getvalue()   # BOM so Excel opens UTF-8 (Arabic/Malay) correctly
