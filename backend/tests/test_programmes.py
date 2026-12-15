"""M11 Phase 3: programme search, comparison, fee comparison, eligibility pathways, recommendations, scholarships."""
import json
from pathlib import Path

from intakeflow import programmes

ROOT = Path(__file__).resolve().parents[2]


def test_export_contains_only_verified_values():
    pub = {p['id']: p for p in json.loads((ROOT / 'backend/intakeflow/data/programmes.json').read_text())['items']}
    for f in (ROOT / 'data/research/programmes').glob('*.json'):
        for p in json.loads(f.read_text())['programmes']:
            out = pub[p['id']]
            for field in ('fees', 'duration', 'faculty', 'application_fee', 'international_eligible'):
                if field in out:
                    assert field in p['verified_fields'], (p['id'], field)
    # UM rows whose fee was not cross-checked must not publish a fee
    assert 'fees' not in pub['my-ua-um--bachelor-of-music']  # two official UM tables disagree
    assert pub['my-ua-um--bachelor-of-civil-engineering']['fees'][0]['amount'] == 132100  # manually cross-verified
    assert pub['my-ua-um--bachelor-of-medicine-bachelor-of-surgery']['fees'][0]['amount'] == 673200


def test_search_filters_sort_and_validation(client):
    r = client.get('/api/public/programmes', params={'level': 'bachelor', 'has_fee': 'true', 'sort': 'fee_asc', 'limit': 60}).json()
    fees = [p['annual_fee']['international']['amount'] for p in r['items']]
    assert fees == sorted(fees) and r['count'] >= 30
    r = client.get('/api/public/programmes', params={'q': 'monash computer', 'student_type': 'local'}).json()
    assert r['count'] >= 3 and all('Computer' in p['title'] for p in r['items'])
    r = client.get('/api/public/programmes', params={'max_fee': 52000, 'has_fee': 'true'}).json()
    assert all(p['annual_fee']['international']['amount'] <= 52000 for p in r['items'])
    assert client.get('/api/public/programmes', params={'level': 'nope'}).status_code == 400
    assert client.get('/api/public/programmes', params={'limit': 500}).status_code == 422
    assert client.get('/api/public/programmes/my-x--../etc').status_code == 404


def test_annual_fee_is_derived_only_from_published_fee():
    p = programmes.get('my-ua-utm--bachelor-in-software-engineering-with-honours')
    a = p['annual_fee']['international']
    assert a['derived'] and a['amount'] == round(82256 / 4)
    assert p['annual_fee']['local'] is None  # no local fee published -> none shown


def test_compare_and_institution_summary(client):
    r = client.get('/api/public/compare', params={'programme_ids': 'my-bc-monash-university-malaysia--bachelor-of-computer-science,bad id',
                                                  'institution_ids': 'my-bc-monash-university-malaysia,my-ua-um,x'}).json()
    assert [p['id'] for p in r['programmes']] == ['my-bc-monash-university-malaysia--bachelor-of-computer-science']
    assert r['institutions'][0]['programme_summary']['international_annual_min'] == 42240


def test_eligibility_and_recommendations(client):
    r = client.get('/api/public/eligibility', params={'qualification': 'a_level', 'budget': 60000}).json()
    assert r['levels'][0]['key'] == 'bachelor' and all(p['level'] == 'bachelor' for p in r['items'])
    assert 'not an admission decision' in r['note_en']
    assert client.get('/api/public/eligibility', params={'qualification': 'x'}).status_code == 400
    r = client.get('/api/public/recommendations', params={'field': 'computing', 'budget': 60000}).json()
    assert r['items'] and all('field' in x['reasons'] for x in r['items'])
    assert all(x['annual_fee']['international'] is None or x['annual_fee']['international']['amount'] <= 60000 for x in r['items'])


def test_scholarships_and_intakes_and_pages(client):
    s = client.get('/api/public/scholarships').json()
    assert s['count'] >= 1 and all(x['official_url'].startswith('https://') for x in s['items'])
    assert client.get('/api/public/intakes').json()['count'] == 0  # none verified yet; page shows an honest empty state
    for path in ('/programmes', '/compare', '/fees', '/intakes', '/scholarships', '/eligibility', '/saved'):
        assert client.get(path).status_code == 200
