"""Build programme records from a compact, reviewed batch spec (data/research/batches/<id>.json).

Spec:
{"batch": "P05", "institution_id": "my-ua-ukm", "retrieved": "YYYY-MM-DD",
 "sources": {"fees": {"url": "...", "title": "..."}, "eng": {...}},
 "defaults": {"level": "bachelor", "faculty": null, "duration": {"value": 4, "unit": "years"}, "campus": null,
              "fee_basis": "per_year", "academic_year": "2026/2027", "currency": "MYR",
              "english_requirements": {"ielts": 6.0, "toefl_ibt": 80, "text": "..."}, "intakes": [...], "application_url": "...",
              "application_fee": {"amount": 100, "currency": "MYR"}, "entry_requirements": {...}, "international_eligible": true,
              "fee_note": "..."},
 "field_sources": {"fees": "fees", "english_requirements": "eng", ...},   # which source supports which field
 "programmes": [{"title": "...", "level": "...", "local": 1000, "intl": 2000, ...overrides}],
 "notes": ["..."]}
Every value written is marked verified and tied to its source, because the spec is transcribed from that source.
Values that are not in the spec stay empty - nothing is inferred."""
import json
import re
import sys
from pathlib import Path

from research_lib import DATA

FIELD_MAP = [('Engineering', 'engineering'), ('Computer', 'computing'), ('Computing', 'computing'), ('Software', 'computing'), ('Information', 'computing'),
             ('Artificial Intelligence', 'computing'), ('Data Science', 'computing'), ('Medic', 'medicine_health'), ('Nursing', 'medicine_health'),
             ('Health', 'medicine_health'), ('Dental', 'medicine_health'), ('Pharm', 'medicine_health'), ('Biomedical', 'medicine_health'),
             ('Accounting', 'business'), ('Business', 'business'), ('Finance', 'business'), ('Econom', 'business'), ('Management', 'business'),
             ('Marketing', 'business'), ('Actuarial', 'business'), ('Islamic', 'islamic_studies'), ('Shariah', 'islamic_studies'), ('Syariah', 'islamic_studies'),
             ('Law', 'law'), ('Language', 'languages'), ('English', 'languages'), ('Linguistic', 'languages'), ('Education', 'education'),
             ('Architect', 'built_environment'), ('Surveying', 'built_environment'), ('Planning', 'built_environment'), ('Design', 'arts_design'),
             ('Music', 'arts_design'), ('Art', 'arts_design'), ('Sport', 'sport'), ('Science', 'science'), ('Psycholog', 'social_sciences'),
             ('Communication', 'social_sciences'), ('Social', 'social_sciences'), ('Studies', 'social_sciences')]


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:70]


def field_of(t):
    return next((f for k, f in FIELD_MAP if k.lower() in t.lower()), None)


def build(spec_path):
    spec = json.loads(Path(spec_path).read_text(encoding='utf-8'))
    iid, D = spec['institution_id'], spec['retrieved']
    srcs = {k: {'id': f"{spec['batch'].lower()}-{k}", 'url': v['url'], 'title': v['title'], 'retrieved': v.get('retrieved', D)} for k, v in spec['sources'].items()}
    fs = spec.get('field_sources', {})
    out = []
    for row in spec['programmes']:
        r = {**spec.get('defaults', {}), **row}
        p = {'id': f"{iid}--{slug(r.get('id_suffix') or r['title'])}", 'institution_id': iid, 'title': r['title'], 'level': r['level'],
             'field_of_study': r.get('field') or field_of(r['title']),
             'campus': r.get('campus'), 'faculty': r.get('faculty'), 'duration': r.get('duration'), 'study_mode': r.get('study_mode'),
             'language_of_instruction': r.get('language_of_instruction'), 'accreditation_status': r.get('accreditation_status'), 'mqa_ref': r.get('mqa_ref'),
             'fees': [], 'application_fee': r.get('application_fee'), 'intakes': r.get('intakes', []), 'application_deadlines': r.get('application_deadlines', []),
             'entry_requirements': r.get('entry_requirements'), 'english_requirements': r.get('english_requirements'),
             'international_eligible': r.get('international_eligible'), 'scholarships': r.get('scholarships', []), 'application_url': r.get('application_url'),
             'verified_fields': ['title', 'level'], 'unverified_fields': ['field_of_study'] if (r.get('field') or field_of(r['title'])) else [],
             'sources': [], 'notes': list(spec.get('notes', [])) + list(r.get('notes', [])), 'last_verified': D}
        p['field_of_study'] = r.get('field') or field_of(r['title'])
        if p['field_of_study']:
            p['notes'].append('field_of_study is a UNidex classification of the title.')
        basis = r.get('fee_basis', 'per_year')
        for st, key in (('local', 'local'), ('international', 'intl')):
            if r.get(key) is not None:
                f = {'amount': r[key], 'currency': r.get('currency', 'MYR'), 'basis': r.get(key + '_basis', basis), 'student_type': st, 'academic_year': r.get('academic_year')}
                if r.get('fee_note'): f['note'] = r['fee_note']
                p['fees'].append(f)
        for fld in ('faculty', 'campus', 'duration', 'study_mode', 'language_of_instruction', 'accreditation_status', 'mqa_ref', 'fees', 'application_fee',
                    'intakes', 'application_deadlines', 'entry_requirements', 'english_requirements', 'international_eligible', 'scholarships', 'application_url'):
            if p.get(fld) not in (None, [], ''):
                p['verified_fields'].append(fld)
        supports = {}
        rfs = {**fs, **r.get('field_sources', {})}
        for fld in p['verified_fields']:
            supports.setdefault(rfs.get(fld, r.get('source', 'main' if 'main' in srcs else next(iter(srcs)))), []).append(fld)
        for k, flds in supports.items():
            p['sources'].append({**srcs[k], 'supports': flds})
        out.append(p)
    dest = DATA / 'programmes' / f'{iid}.json'
    existing = json.loads(dest.read_text(encoding='utf-8'))['programmes'] if dest.exists() else []
    keep = [x for x in existing if x['id'] not in {p['id'] for p in out}]
    dest.write_text(json.dumps({'institution_id': iid, 'batch': spec['batch'], 'programmes': keep + out}, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(spec['batch'], iid, len(out), 'programmes (', len(keep), 'kept )')


if __name__ == '__main__':
    for a in sys.argv[1:]:
        build(a)
