import csv,io
from sqlalchemy import select
from intakeflow.main import create_app
from intakeflow.models import CaseEvent


def test_requires_authentication(client):
    assert client.get('/api/briefing').status_code==401
    assert client.get('/api/cases/1').status_code==401
    assert client.get('/api/analytics/events.csv').status_code==401


def test_wrong_password_does_not_authenticate(client):
    assert client.post('/api/auth/login',json={'username':'demo.admin','password':'incorrect'}).status_code==401
    assert client.get('/api/me').status_code==401


def test_basic_sign_in_and_briefing(signed_in):
    client,csrf=signed_in
    me=client.get('/api/me').json()
    assert me['user']['role']=='admin'
    assert me['csrf']==csrf
    b=client.get('/api/briefing').json()
    assert b['synthetic'] and len(b['cases'])==7
    assert b['overdue_followups']==2
    assert b['requires_attention']>0


def test_document_correction_is_explainable_and_resolves(signed_in):
    client,csrf=signed_in
    case=client.get('/api/cases/1').json()
    assert 'DOCUMENT_CORRECTION' in [x['code'] for x in case['alerts']]
    doc=next(x for x in case['documents'] if x['status']=='correction')
    r=client.post(f"/api/cases/1/documents/{doc['id']}",headers={'X-CSRF-Token':csrf},json={'status':'verified'})
    assert r.status_code==200,r.text
    assert r.json()['changed'] is True
    assert r.json()['case']['documents'][0]['status']=='verified'
    assert 'DOCUMENT_CORRECTION' not in [x['code'] for x in r.json()['case']['alerts']]
    assert r.json()['case']['events'][0]['type']=='document_status_changed'
    assert 'DOCUMENT_CORRECTION' not in [x['code'] for x in client.get('/api/cases/1').json()['alerts']]
    assert client.get('/api/briefing').json()['cases'][0]['code']!='' # full read still works
    csv_body=client.get('/api/analytics/events.csv').text
    assert 'document_status_changed' in csv_body and 'correction,verified' in csv_body


def test_invalid_correction_reason_rejected(signed_in):
    client,csrf=signed_in
    doc=client.get('/api/cases/2').json()['documents'][0]
    r=client.post(f"/api/cases/2/documents/{doc['id']}",headers={'X-CSRF-Token':csrf},json={'status':'correction'})
    assert r.status_code==422
    assert client.get('/api/cases/2').json()['documents'][0]['status']==doc['status']


def test_csrf_required_for_writes(signed_in):
    client,csrf=signed_in
    doc=client.get('/api/cases/1').json()['documents'][0]
    path=f"/api/cases/1/documents/{doc['id']}"
    assert client.post(path,json={'status':'verified'}).status_code==403
    assert client.post(path,json={'status':'verified'},headers={'X-CSRF-Token':'invalid'}).status_code==403
    assert client.post(path,json={'status':'verified'},headers={'X-CSRF-Token':csrf,'Origin':'https://evil.example'}).status_code==403


def test_staff_cannot_access_other_staff_cases(client):
    r=client.post('/api/auth/login',json={'username':'demo.staff','password':'<redacted-M09-demo-password>'})
    assert r.status_code==200
    csrf=r.json()['csrf']
    assert client.get('/api/cases/1').status_code==403
    own=client.get('/api/cases/3')
    assert own.status_code==200
    assert all(c['assigned_staff']=='Taylor Lee' for c in client.get('/api/briefing').json()['cases'])
    assert client.post('/api/cases/1/stage',json={'stage_id':5,'reason':'Moving forward'},headers={'X-CSRF-Token':csrf}).status_code==403
    export=client.get('/api/analytics/events.csv').text
    assert 'IF-0001' not in export and 'IF-0003' in export


def test_stage_transition_updates_metrics_and_history(signed_in):
    client,csrf=signed_in
    case=client.get('/api/cases/1').json()
    initial_metrics=client.get('/api/analytics/overview').json()
    assert initial_metrics['completed_stage_duration']==[]
    target=next(s for s in client.get('/api/stages').json() if s['name']=='Offer pending')
    r=client.post('/api/cases/1/stage',headers={'X-CSRF-Token':csrf},json={'stage_id':target['id'],'reason':'Review completed in synthetic walkthrough'})
    assert r.status_code==200,r.text
    updated=r.json()['case']
    assert updated['stage']=='Offer pending'
    assert updated['events'][0]['type']=='stage_changed'
    metrics=client.get('/api/analytics/overview').json()
    assert any(x['stage']=='Application review' and x['transitions_out']==1 for x in metrics['stage_throughput'])
    assert any(x['stage']=='Application review' and x['observations']==1 and x['median_days']>=15 for x in metrics['completed_stage_duration'])
    assert client.get('/api/cases/1').json()['stage']=='Offer pending'


def test_cannot_skip_stages(signed_in):
    client,csrf=signed_in
    target=next(s for s in client.get('/api/stages').json() if s['name']=='Arrival preparation')
    r=client.post('/api/cases/1/stage',headers={'X-CSRF-Token':csrf},json={'stage_id':target['id'],'reason':'Skip many stages'})
    assert r.status_code==422
    assert client.get('/api/cases/1').json()['stage']=='Application review'


def test_mark_followup_done_recalculates_alert(signed_in):
    client,csrf=signed_in
    before=client.get('/api/briefing').json()['overdue_followups']
    task=client.get('/api/cases/1').json()['tasks'][0]
    r=client.post(f"/api/cases/1/tasks/{task['id']}",headers={'X-CSRF-Token':csrf},json={'completed':True})
    assert r.status_code==200,r.text
    assert r.json()['case']['tasks'][0]['completed']
    assert 'OVERDUE_FOLLOWUP' not in [x['code'] for x in r.json()['case']['alerts']]
    assert client.get('/api/briefing').json()['overdue_followups']==before-1


def test_missing_intake_is_unknown_not_zero(signed_in):
    client,csrf=signed_in
    case=client.get('/api/cases/5').json()
    assert case['days_to_intake'] is None
    alert=next(a for a in case['alerts'] if a['code']=='UNKNOWN_INTAKE')
    assert 'intake_date' in alert['missing_data']


def test_export_contains_no_student_names(signed_in):
    client,_=signed_in
    r=client.get('/api/analytics/events.csv')
    assert r.status_code==200
    rows=list(csv.DictReader(io.StringIO(r.text)))
    assert rows and set(rows[0])=={'event_id','case_code','event_type','occurred_at_utc','from_stage','to_stage','elapsed_stage_days','old_doc_status','new_doc_status','correction_reason'}
    assert 'Maya Noor' not in r.text


def test_sign_out_invalidates_cookie(signed_in):
    client,csrf=signed_in
    assert client.post('/api/auth/logout',headers={'X-CSRF-Token':csrf}).status_code==200
    assert client.get('/api/me').status_code==401


def test_browser_assets_are_served(signed_in):
    client,_=signed_in
    assert client.get('/').status_code==200
    assert '<html lang="ar" dir="rtl">' in client.get('/').text
    assert 'ابدأ رحلتك مع UNidex' in client.get('/').text
    assert 'ملخص اليوم' in client.get('/staff').text
    assert client.get('/assets/styles.css').status_code==200
    assert client.get('/assets/app.js').status_code==200
    assert client.get('/assets/i18n.js').status_code==200


def test_document_update_is_idempotent_without_new_event(signed_in):
    client,csrf=signed_in
    case=client.get('/api/cases/2').json()
    doc=case['documents'][0]
    before=len(case['events'])
    res=client.post(f"/api/cases/2/documents/{doc['id']}",headers={'X-CSRF-Token':csrf},json={'status':doc['status']})
    assert res.status_code==200
    assert res.json()['changed'] is False
    assert len(res.json()['case']['events'])==before
