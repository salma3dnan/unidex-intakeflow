"""Export the verified, publishable part of data/research into backend/intakeflow/data/directory.json.

Only values listed in `verified_fields` are exported. Unverified values never reach the public site.
Run after every research batch: python scripts/research/export_directory.py
"""
import json
from research_lib import ROOT, validate_all

PUBLIC = ('name', 'abbr', 'names_alt', 'category', 'status', 'state', 'city', 'address', 'website', 'phone', 'email')


def project(r):
    v = set(r.get('verified_fields', []))
    out = {'id': r['id'], 'category': r['category']}
    for f in PUBLIC:
        if f in v and r.get(f) not in (None, '', []):
            out[f] = r[f]
    if 'name' not in out:
        out['name'] = r['name']
        out['name_needs_review'] = True
    if 'international_students' in v:
        out['international'] = r.get('international_students')
        if r.get('international_approval'):
            out['international_approval'] = r['international_approval']
    if 'registration' in v and r.get('registration'):
        reg = r['registration']
        out['registration'] = {'start': reg.get('start'), 'end': reg.get('end'), 'register_edition': reg.get('register_edition')}
    out['sources'] = [{'title': s.get('title'), 'url': s['url'], 'retrieved': s['retrieved']} for s in r.get('sources', [])]
    out['last_verified'] = r.get('last_verified')
    out['has_unverified'] = bool(r.get('unverified_fields'))
    return out


records, errors = validate_all()
if errors:
    raise SystemExit(f'{len(errors)} validation error(s); fix before exporting')
items = sorted((project(r) for r in records), key=lambda x: x['name'].lower())
dest = ROOT / 'backend' / 'intakeflow' / 'data' / 'directory.json'
dest.write_text(json.dumps({'generated_from': 'data/research', 'count': len(items), 'items': items}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(f'{len(items)} records -> {dest.relative_to(ROOT)} ({dest.stat().st_size // 1024} KB)')
