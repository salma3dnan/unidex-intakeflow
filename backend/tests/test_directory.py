"""Public institution directory built from the research dataset."""
import json
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parents[1] / 'intakeflow' / 'data' / 'directory.json'


def test_directory_api_search_filters_and_detail(client):
    f = client.get('/api/public/directory/facets').json()
    assert f['total'] >= 500
    assert {c['key'] for c in f['categories']} >= {'public_university', 'private_university', 'polytechnic', 'community_college'}
    r = client.get('/api/public/directory', params={'category': 'public_university'}).json()
    assert r['count'] == 20 and all(i['category'] == 'public_university' for i in r['items'])
    r = client.get('/api/public/directory', params={'q': 'Universiti Malaya'}).json()
    assert any(i['id'] == 'my-ua-um' for i in r['items'])
    um = client.get('/api/public/directory/my-ua-um').json()
    assert um['website'] == 'https://www.um.edu.my' and um['state'] == 'kuala-lumpur' and um['sources']
    assert um['category_label']['ar'] == 'جامعة حكومية'
    r = client.get('/api/public/directory', params={'international': 'approved', 'limit': 60}).json()
    assert r['count'] > 50 and all(i['international'] == 'approved' for i in r['items'])
    page2 = client.get('/api/public/directory', params={'limit': 30, 'offset': 30}).json()
    assert len(page2['items']) == 30 and page2['offset'] == 30


def test_directory_rejects_bad_input(client):
    assert client.get('/api/public/directory', params={'category': 'nope'}).status_code == 400
    assert client.get('/api/public/directory', params={'limit': 1000}).status_code == 422
    assert client.get('/api/public/directory/..%2f..%2fetc').status_code == 404
    assert client.get('/api/public/directory/my-does-not-exist').status_code == 404


def test_directory_page_is_served(client):
    r = client.get('/directory')
    assert r.status_code == 200 and 'data-page="directory"' in r.text


def test_exported_directory_has_only_verified_public_values():
    data = json.loads(DIR.read_text(encoding='utf-8'))
    research = {}
    for p in (DIR.parents[3] / 'data' / 'research' / 'institutions').glob('*.json'):
        for r in json.loads(p.read_text(encoding='utf-8'))['institutions']:
            research[r['id']] = r
    assert data['count'] == len(research)
    for item in data['items']:
        src = research[item['id']]
        for field in ('website', 'state', 'city', 'address', 'phone', 'email'):
            if field in item:
                assert field in src['verified_fields'], (item['id'], field)
        assert 'unverified_fields' not in item and 'notes' not in item
        assert not any(k in item for k in ('ceo', 'chief_executive'))


def test_official_contact_details_on_public_pages(client):
    for path in ('/', '/contact', '/directory', '/universities'):
        html = client.get(path).text
        assert 'mailto:unidexadmissions@gmail.com' in html
        assert 'tel:+601128861340' in html
        assert 'https://wa.me/601128861340?text=' in html and 'class="wa-float"' in html
    # prefilled message carries no personal data placeholders
    assert 'passport' not in client.get('/').text.split('wa.me/601128861340?text=')[1][:200].lower()


def test_student_portal_has_contact_panel():
    from pathlib import Path
    html = (Path(__file__).resolve().parents[2] / 'frontend' / 'student.html').read_text(encoding='utf-8')
    assert 'mailto:unidexadmissions@gmail.com' in html and 'tel:+601128861340' in html and 'https://wa.me/601128861340' in html
