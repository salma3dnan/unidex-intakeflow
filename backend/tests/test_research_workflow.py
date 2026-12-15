"""M11 Phase 4: proposals, four-eyes approval, Excel export/import, approved export, audit trail."""
import io
import json

from openpyxl import Workbook, load_workbook

STAFF = {'username': 'demo.staff', 'password': 'Test-Staff-Only-2B'}
ADMIN = {'username': 'demo.admin', 'password': 'Test-Admin-Only-1A'}


def login(c, creds):
    r = c.post('/api/auth/login', json=creds); assert r.status_code == 200
    return {'X-CSRF-Token': r.json()['csrf']}


def test_propose_and_four_eyes_approval(client):
    h = login(client, STAFF)
    body = {'record_kind': 'institution', 'record_id': 'my-ua-um', 'field': 'phone', 'new_value': '+603-7967 7022',
            'source_url': 'https://www.um.edu.my/contact-us', 'note': 'synthetic test'}
    r = client.post('/api/staff/research/changes', json={**body, 'source_url': 'http://example.org/page'}, headers=h); assert r.status_code == 400, r.text
    assert client.post('/api/staff/research/changes', json={**body, 'field': 'password'}, headers=h).status_code == 400
    assert client.post('/api/staff/research/changes', json={**body, 'record_id': 'my-ua-nope'}, headers=h).status_code == 400
    assert client.post('/api/staff/research/changes', json=body).status_code in (401, 403)  # no CSRF
    cid = client.post('/api/staff/research/changes', json=body, headers=h).json()['id']
    assert client.post(f'/api/staff/research/changes/{cid}/review', json={'decision': 'approve'}, headers=h).status_code == 403  # staff
    assert client.get('/api/staff/research/changes/approved.json').status_code == 403
    h = login(client, ADMIN)
    own = client.post('/api/staff/research/changes', json={**body, 'field': 'website', 'new_value': 'https://www.um.edu.my'}, headers=h).json()['id']
    assert client.post(f'/api/staff/research/changes/{own}/review', json={'decision': 'approve'}, headers=h).status_code == 403  # self
    assert client.post(f'/api/staff/research/changes/{cid}/review', json={'decision': 'approve'}, headers=h).json()['status'] == 'approved'
    assert client.post(f'/api/staff/research/changes/{cid}/review', json={'decision': 'reject'}, headers=h).status_code == 409
    exp = client.get('/api/staff/research/changes/approved.json').json()
    assert exp['format'] == 'unidex-research-changes/1' and [c['id'] for c in exp['changes']] == [cid]
    hist = client.get('/api/staff/research/changes').json()['items']
    assert {c['status'] for c in hist} == {'approved', 'pending'}
    actions = [a['action'] for a in client.get('/api/staff/audit').json()['items']]
    assert 'research_change_approved' in actions and 'research_change_proposed' in actions and 'login_success' in actions
    assert any(a['outcome'] == 'denied' for a in client.get('/api/staff/audit').json()['items'])


def test_excel_export_and_import(client):
    h = login(client, STAFF)
    r = client.get('/api/staff/research/export.xlsx')
    assert r.status_code == 200 and r.content[:2] == b'PK'
    wb = load_workbook(io.BytesIO(r.content), read_only=True)
    assert wb.sheetnames == ['institutions', 'programmes', 'proposals_template']
    assert wb['institutions'].max_row >= 521
    up = Workbook(); ws = up.active; ws.title = 'proposals_template'
    ws.append(['record_kind', 'record_id', 'field', 'new_value', 'source_url', 'source_title', 'note'])
    ws.append(['institution', 'my-ua-um', 'phone', '"+603-7967 7022"', 'https://www.um.edu.my/contact-us', 'UM contact', ''])
    ws.append(['programme', 'my-bc-monash-university-malaysia--bachelor-of-science', 'fees',
               json.dumps([{'amount': 1, 'currency': 'MYR', 'basis': 'per_year', 'student_type': 'local'}]), 'https://www.monash.edu.my/x', '', ''])
    buf = io.BytesIO(); up.save(buf)
    hdr = {**h, 'Content-Type': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}
    assert client.post('/api/staff/research/import.xlsx', content=buf.getvalue(), headers=hdr).json() == {'created': 2, 'errors': []}
    bad = Workbook(); b = bad.active; b.append(['record_kind', 'record_id', 'field', 'new_value', 'source_url', 'source_title', 'note'])
    b.append(['institution', 'my-ua-um', 'email', 'x@y.z', 'ftp://bad', '', '']); buf = io.BytesIO(); bad.save(buf)
    res = client.post('/api/staff/research/import.xlsx', content=buf.getvalue(), headers=hdr).json()
    assert res['created'] == 0 and 'https' in res['errors'][0]
    assert client.post('/api/staff/research/import.xlsx', content=b'not a workbook', headers=hdr).json()['errors'] == ['not an .xlsx file']


def test_apply_script_marks_value_verified_and_revalidates(tmp_path, monkeypatch):
    import shutil, sys
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    shutil.copytree(root / 'data/research', tmp_path / 'research')
    sys.path.insert(0, str(root / 'scripts/research'))
    import research_lib, apply_research_changes as ap
    monkeypatch.setattr(research_lib, 'DATA', tmp_path / 'research'); monkeypatch.setattr(ap, 'DATA', tmp_path / 'research')
    exp = tmp_path / 'approved.json'
    exp.write_text(json.dumps({'format': 'unidex-research-changes/1', 'changes': [
        {'id': 7, 'record_kind': 'institution', 'record_id': 'my-pu-universiti-mahsa', 'field': 'website', 'new_value': 'https://mahsa.edu.my',
         'source_url': 'https://mahsa.edu.my', 'source_title': 'MAHSA homepage', 'approved_at': '2026-12-15'}]}))
    ap.main(str(exp))
    recs = {r['id']: r for r in research_lib.load_institutions()} if hasattr(research_lib, 'load_institutions') else None
    data = json.loads((tmp_path / 'research/institutions/private_universities.json').read_text())
    r = next(x for x in data['institutions'] if x['id'] == 'my-pu-universiti-mahsa')
    assert r['website'] == 'https://mahsa.edu.my' and 'website' in r['verified_fields'] and 'website' not in r['unverified_fields']
    assert any(s.get('evidence') == 'Approved research change #7' and s['supports'] == ['website'] for s in r['sources'])
    # the real dataset is untouched
    real = json.loads((root / 'data/research/institutions/private_universities.json').read_text())
    assert 'website' not in next(x for x in real['institutions'] if x['id'] == 'my-pu-universiti-mahsa')['verified_fields']
