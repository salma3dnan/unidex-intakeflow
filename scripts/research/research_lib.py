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


# ---------------------------------------------------------------- programmes
LEVELS = {'foundation', 'certificate', 'diploma', 'advanced_diploma', 'bachelor', 'postgraduate_certificate',
          'postgraduate_diploma', 'master', 'doctorate', 'professional', 'language', 'short_course', 'tvet'}
FEE_BASIS = {'per_year', 'per_semester', 'per_credit', 'total_programme'}
STUDENT_TYPES = {'local', 'international'}
PROGRAMME_FIELDS = ('title', 'level', 'field_of_study', 'campus', 'faculty', 'duration', 'study_mode', 'language_of_instruction',
                    'accreditation_status', 'mqa_ref', 'fees', 'application_fee', 'intakes', 'application_deadlines',
                    'entry_requirements', 'english_requirements', 'international_eligible', 'scholarships', 'application_url')


def validate_programme(p: dict, institution_ids: set) -> list[str]:
    pid = p.get('id', '?'); errs = []
    if not re.fullmatch(r'my-[a-z0-9-]+--[a-z0-9-]+', p.get('id', '')):
        errs.append(f'{pid}: id must look like <institution-id>--<slug>')
    if p.get('institution_id') not in institution_ids:
        errs.append(f'{pid}: unknown institution_id {p.get("institution_id")!r}')
    if p.get('level') not in LEVELS:
        errs.append(f'{pid}: unknown level {p.get("level")!r}')
    for fee in p.get('fees') or []:
        if fee.get('basis') not in FEE_BASIS:
            errs.append(f'{pid}: fee basis must be one of {sorted(FEE_BASIS)} (never guess annual vs total)')
        if fee.get('student_type') not in STUDENT_TYPES:
            errs.append(f'{pid}: fee student_type must be local or international')
        if not isinstance(fee.get('amount'), (int, float)) or fee['amount'] <= 0 or not fee.get('currency'):
            errs.append(f'{pid}: fee needs a positive amount and a currency')
    d = p.get('duration')
    if d is not None and (not isinstance(d, dict) or d.get('unit') not in ('years', 'semesters', 'months', 'weeks')):
        errs.append(f'{pid}: duration must be {{"value": n, "unit": years|semesters|months|weeks}}')
    sources = {s.get('id'): s for s in p.get('sources', [])}
    if not sources:
        errs.append(f'{pid}: at least one source is required')
    verified, unverified = set(p.get('verified_fields', [])), set(p.get('unverified_fields', []))
    for f in PROGRAMME_FIELDS:
        if p.get(f) not in (None, [], '') and f not in verified | unverified:
            errs.append(f'{pid}: field {f} has a value but is neither verified nor unverified')
    for f in verified:
        if not any(f in s.get('supports', []) for s in sources.values()):
            errs.append(f'{pid}: verified field {f} is not supported by any source')
    return errs


def validate_programmes(institution_ids: set):
    errors, seen, count = [], set(), 0
    for path in sorted((DATA / 'programmes').glob('*.json')):
        doc = json.loads(path.read_text(encoding='utf-8'))
        for p in doc.get('programmes', []):
            count += 1
            errors += [f'{path.name}: {e}' for e in validate_programme(p, institution_ids)]
            if p.get('id') in seen:
                errors.append(f'{path.name}: duplicate programme id {p.get("id")}')
            seen.add(p.get('id'))
    return count, errors
