"""Shared helpers for the UNidex education research dataset (data/research).

Rules enforced here (see data/research/README.md):
* every institution has a stable id, a category and at least one source;
* a field may hold a value only if it is listed in `verified_fields` (backed by a source that
  names the field in `supports`) or in `unverified_fields` (shown to staff, never published as fact);
* ids are unique across the whole dataset; names are compared case/space-insensitively for duplicates.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data' / 'research'
CATEGORIES = {
    'public_university', 'private_university', 'private_university_college', 'foreign_branch_campus',
    'private_college', 'polytechnic', 'community_college', 'public_college', 'language_centre', 'tvet_provider',
}
STATES = {
    'johor', 'kedah', 'kelantan', 'melaka', 'negeri-sembilan', 'pahang', 'penang', 'perak', 'perlis', 'sabah',
    'sarawak', 'selangor', 'terengganu', 'kuala-lumpur', 'putrajaya', 'labuan',
}
DATA_FIELDS = ('name', 'abbr', 'names_alt', 'category', 'status', 'state', 'city', 'address', 'registration', 'website', 'admissions_url',
               'phone', 'email', 'international_students', 'levels', 'fields_of_study')


def norm_name(name: str) -> str:
    return re.sub(r'[^a-z0-9]+', ' ', name.lower()).strip()


def load_institution_files():
    for path in sorted((DATA / 'institutions').glob('*.json')):
        doc = json.loads(path.read_text(encoding='utf-8'))
        yield path, doc


def load_reference_lists():
    return {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in sorted((DATA / 'reference_lists').glob('*.json'))}


def validate_record(rec: dict) -> list[str]:
    errs = []
    rid = rec.get('id', '?')
    if not re.fullmatch(r'my-[a-z0-9-]+', rec.get('id', '')):
        errs.append(f'{rid}: id must look like my-<slug>')
    if rec.get('category') not in CATEGORIES:
        errs.append(f'{rid}: unknown category {rec.get("category")!r}')
    if rec.get('state') is not None and rec['state'] not in STATES:
        errs.append(f'{rid}: unknown state {rec["state"]!r}')
    sources = {s.get('id'): s for s in rec.get('sources', [])}
    if not sources:
        errs.append(f'{rid}: at least one source is required')
    for s in sources.values():
        if not str(s.get('url', '')).startswith('https://') or not s.get('retrieved'):
            errs.append(f'{rid}: source {s.get("id")} needs an https url and a retrieved date')
    verified = set(rec.get('verified_fields', []))
    unverified = set(rec.get('unverified_fields', []))
    if verified & unverified:
        errs.append(f'{rid}: fields both verified and unverified: {sorted(verified & unverified)}')
    for f in DATA_FIELDS:
        v = rec.get(f)
        if v in (None, [], ''):
            continue
        if f not in verified and f not in unverified:
            errs.append(f'{rid}: field {f} has a value but is neither verified nor unverified')
    for f in verified:
        if not any(f in s.get('supports', []) for s in sources.values()):
            errs.append(f'{rid}: verified field {f} is not supported by any source')
    if rec.get('website') and not str(rec['website']).startswith('https://'):
        errs.append(f'{rid}: website must be https')
    return errs


def validate_all():
    errors, seen_ids, seen_names, records = [], {}, {}, []
    for path, doc in load_institution_files():
        for rec in doc.get('institutions', []):
            errors += [f'{path.name}: {e}' for e in validate_record(rec)]
            rid = rec.get('id')
            if rid in seen_ids:
                errors.append(f'{path.name}: duplicate id {rid} (also in {seen_ids[rid]})')
            seen_ids[rid] = path.name
            key = norm_name(rec.get('name', '')) + '|' + str(rec.get('campus') or '')
            if key in seen_names:
                errors.append(f'{path.name}: possible duplicate institution {rec.get("name")!r} ({seen_names[key]} / {rid})')
            seen_names[key] = rid
            records.append(rec)
    return records, errors
