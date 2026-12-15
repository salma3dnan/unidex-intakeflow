"""The research dataset must always validate: sources for verified fields, unique ids, no duplicates."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'research'))
from research_lib import validate_all, validate_record  # noqa: E402


def test_dataset_is_valid():
    records, errors = validate_all()
    assert errors == []
    assert len(records) >= 56


def test_every_official_list_entry_has_one_record():
    ids = {r['id'] for r in validate_all()[0]}
    for ref in (ROOT / 'data' / 'research' / 'reference_lists').glob('*.json'):
        for entry in json.loads(ref.read_text(encoding='utf-8')).get('entries', []):
            assert entry['id'] in ids, f'{ref.name}: {entry["id"]} missing from institutions/'


def test_validator_rejects_unsourced_or_unlabelled_values():
    base = {'id': 'my-test-x', 'name': 'X', 'category': 'polytechnic', 'verified_fields': ['name', 'category'], 'unverified_fields': [],
            'sources': [{'id': 's', 'url': 'https://example.gov.my', 'retrieved': '2026-12-15', 'supports': ['name', 'category']}]}
    assert validate_record(base) == []
    assert any('neither verified nor unverified' in e for e in validate_record({**base, 'website': 'https://x.edu.my'}))
    assert any('not supported' in e for e in validate_record({**base, 'website': 'https://x.edu.my', 'verified_fields': ['name', 'category', 'website']}))
    assert any('unknown state' in e for e in validate_record({**base, 'state': 'atlantis', 'unverified_fields': ['state']}))
    assert any('source is required' in e for e in validate_record({**base, 'sources': []}))


def test_private_register_import_keeps_no_personal_contacts():
    reg = json.loads((ROOT / 'research_inputs' / 'jpt_2026-07' / 'register.json').read_text(encoding='utf-8'))
    assert reg and all('c3' not in e for e in reg)          # chief-executive column dropped
    recs = [r for r in validate_all()[0] if r['category'].startswith('private') or r['category'] == 'foreign_branch_campus']
    assert len(recs) == len(reg)
    for r in recs:
        assert not any(k in r for k in ('chief_executive', 'ceo', 'ceo_phone'))
        assert r['registration']['register_edition'] == '2026-07-31'
