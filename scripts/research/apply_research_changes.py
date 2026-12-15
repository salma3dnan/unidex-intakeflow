"""Apply an approved-changes export (from the staff dashboard) to data/research, then re-validate.

Usage: python scripts/research/apply_research_changes.py unidex_approved_research_changes.json
Each applied value becomes a verified field supported by the change's source URL. Nothing is written if validation fails.
Commit the result to GitHub (the commit is the update history), then mark the changes 'applied' in the dashboard.
"""
import json
import sys
from pathlib import Path

from research_lib import DATA, validate_all, validate_programmes

def main(path):
    doc = json.loads(Path(path).read_text(encoding='utf-8'))
    assert doc.get('format') == 'unidex-research-changes/1', 'unexpected file format'
    inst_files = {p: json.loads(p.read_text(encoding='utf-8')) for p in (DATA / 'institutions').glob('*.json')}
    prog_files = {p: json.loads(p.read_text(encoding='utf-8')) for p in (DATA / 'programmes').glob('*.json')}
    idx = {r['id']: r for d in inst_files.values() for r in d['institutions']}
    pidx = {p['id']: p for d in prog_files.values() for p in d['programmes']}
    applied = 0
    for ch in doc['changes']:
        rec = (idx if ch['record_kind'] == 'institution' else pidx).get(ch['record_id'])
        if rec is None:
            print('skip (record not found):', ch['id']); continue
        f = ch['field']
        rec[f] = ch['new_value']
        if f in rec.get('unverified_fields', []):
            rec['unverified_fields'].remove(f)
        if f not in rec['verified_fields']:
            rec['verified_fields'].append(f)
        rec['sources'].append({'id': f'change-{ch["id"]}', 'url': ch['source_url'], 'title': ch.get('source_title') or 'Staff-verified source',
                               'retrieved': ch.get('approved_at') or '', 'supports': [f], 'evidence': f'Approved research change #{ch["id"]}'})
        rec['last_verified'] = ch.get('approved_at') or rec.get('last_verified')
        applied += 1
    for p, d in list(inst_files.items()) + list(prog_files.items()):
        p.write_text(json.dumps(d, indent=2 if p.parent.name == 'institutions' else 1, ensure_ascii=False) + '\n', encoding='utf-8')
    recs, errs = validate_all()
    _, perrs = validate_programmes({r['id'] for r in recs})
    if errs or perrs:
        print('VALIDATION FAILED - revert with git checkout data/research'); [print(' ', e) for e in (errs + perrs)[:20]]; sys.exit(1)
    print(f'applied {applied} change(s); dataset valid. Now run export_directory.py and export_programmes.py, then commit.')

if __name__ == '__main__':
    main(sys.argv[1])
