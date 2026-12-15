"""Staff research dashboard: staff-only, read-only, CSV export safe for spreadsheets."""
import csv
import io

from intakeflow import research_admin


def test_research_endpoints_require_staff(client):
    for path in ('/api/staff/research/summary', '/api/staff/research/records', '/api/staff/research/export.csv'):
        assert client.get(path).status_code == 401


def test_research_summary_and_filters(signed_in):
    c, _ = signed_in
    s = c.get('/api/staff/research/summary').json()
    assert s['total'] >= 520 and s['by_category']['public_university'] == 20
    assert any(row['in_dataset'] == 358 for row in s['coverage'])
    assert s['task_queue'] and isinstance(s['blockers'], list)
    r = c.get('/api/staff/research/records', params={'filter': 'review_name', 'limit': 200}).json()
    assert r['count'] == s['names_to_review'] and all('name' in i['unverified_fields'] for i in r['items'])
    r = c.get('/api/staff/research/records', params={'filter': 'missing_website', 'q': 'politeknik'}).json()
    assert all('website' in i['missing'] or 'website' in i['unverified_fields'] for i in r['items'])
    assert c.get('/api/staff/research/records', params={'filter': 'nope'}).status_code == 400


def test_research_csv_export(signed_in):
    c, _ = signed_in
    r = c.get('/api/staff/research/export.csv')
    assert r.status_code == 200 and r.headers['cache-control'] == 'no-store'
    rows = list(csv.reader(io.StringIO(r.text.lstrip('﻿'))))
    assert rows[0][:3] == ['id', 'name', 'category'] and len(rows) - 1 >= 520


def test_csv_cells_are_protected_against_formula_injection():
    assert research_admin._cell('=HYPERLINK("x")') == "'=HYPERLINK(\"x\")"
    assert research_admin._cell('+60 11') == "'+60 11"
    assert research_admin._cell(['a', 'b']) == 'a; b'
