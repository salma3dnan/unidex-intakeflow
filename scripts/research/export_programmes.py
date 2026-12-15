"""Export verified programme values into backend/intakeflow/data/programmes.json (public site data).
Only fields in `verified_fields` are exported; a fee list is exported only when `fees` is verified.
Run after every programme batch: python scripts/research/export_programmes.py"""
import json
from research_lib import ROOT, DATA, validate_all, validate_programmes

PUBLIC = ('title', 'level', 'faculty', 'campus', 'duration', 'study_mode', 'language_of_instruction', 'accreditation_status', 'mqa_ref',
          'fees', 'application_fee', 'intakes', 'application_deadlines', 'entry_requirements', 'english_requirements',
          'international_eligible', 'scholarships', 'application_url')

records, errors = validate_all()
ids = {r['id'] for r in records}
count, perr = validate_programmes(ids)
if errors or perr:
    raise SystemExit(f'{len(errors) + len(perr)} validation error(s); fix before exporting')
items = []
for path in sorted((DATA / 'programmes').glob('*.json')):
    for p in json.loads(path.read_text(encoding='utf-8'))['programmes']:
        v = set(p.get('verified_fields', []))
        out = {'id': p['id'], 'institution_id': p['institution_id'], 'title': p['title'], 'level': p['level'],
               'field_of_study': p.get('field_of_study')}  # UNidex classification, labelled as such in the UI
        for f in PUBLIC:
            if f in v and p.get(f) not in (None, '', []):
                out[f] = p[f]
        out['sources'] = [{'title': s.get('title'), 'url': s['url'], 'retrieved': s['retrieved']} for s in p.get('sources', []) if s.get('supports')]
        out['last_verified'] = p.get('last_verified')
        out['has_unverified'] = bool(p.get('unverified_fields'))
        items.append(out)
dest = ROOT / 'backend' / 'intakeflow' / 'data' / 'programmes.json'
dest.write_text(json.dumps({'generated_from': 'data/research/programmes', 'count': len(items), 'items': items}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(f'{len(items)} programmes -> {dest.relative_to(ROOT)} ({dest.stat().st_size // 1024} KB)')
