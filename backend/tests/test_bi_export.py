"""Independent SQL checks for the synthetic Power BI star-grain exports."""
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
from sqlalchemy import select, text
import pytest

from intakeflow.bi_export import generate_exports
from intakeflow.models import Case

def _json_field(col, key, session):
    """SQLite json_extract vs PostgreSQL ->> on a text column, so the check runs on both engines."""
    if session.get_bind().dialect.name == 'postgresql':
        return f"({col}::json->>'{key}')"
    return f"json_extract({col}, '$.{key}')"


# M10: the snapshot instant must follow the edits each test makes "now"; a fixed past date failed after 23 Nov 2026.
AS_OF = datetime.now(timezone.utc).replace(microsecond=0) + timedelta(days=1)


def table(directory, name):
    with (directory / f'{name}.csv').open(encoding='utf-8',newline='') as handle:
        return list(csv.DictReader(handle))


def test_reproducible_synthetic_star_exports_and_sql_reconciliation(signed_in, tmp_path):
    client,csrf=signed_in
    first_case=client.get('/api/cases/1').json()
    doc=next(d for d in first_case['documents'] if d['status']=='correction')
    changed=client.post(f'/api/cases/1/documents/{doc["id"]}',json={'status':'verified'},headers={'X-CSRF-Token':csrf})
    assert changed.status_code==200
    stage=next(s for s in client.get('/api/stages').json() if s['name']=='Offer pending')
    changed=client.post('/api/cases/1/stage',json={'stage_id':stage['id'],'reason':'Synthetic partner update recorded'},headers={'X-CSRF-Token':csrf})
    assert changed.status_code==200
    other=client.get('/api/cases/2').json()
    other_doc=other['documents'][0]
    changed=client.post(f'/api/cases/2/documents/{other_doc["id"]}',json={'status':'correction','correction_reason':'mismatch'},headers={'X-CSRF-Token':csrf})
    assert changed.status_code==200

    dest=tmp_path/'sample'
    with client.app.state.Session() as session:
        expected={
            'dim_case':session.execute(text('SELECT count(*) FROM cases')).scalar_one(),
            'dim_stage':session.execute(text('SELECT count(*) FROM stages')).scalar_one(),
            'dim_staff':session.execute(text('SELECT count(*) FROM staff')).scalar_one(),
            'fact_stage_transition':session.execute(text("SELECT count(*) FROM case_events WHERE event_type='stage_changed'")).scalar_one(),
            'fact_followup_snapshot':session.execute(text('SELECT count(*) FROM followup_tasks')).scalar_one(),
            'fact_document_snapshot':session.execute(text('SELECT count(*) FROM document_requirements')).scalar_one(),
            'fact_document_correction':session.execute(text("SELECT count(*) FROM case_events WHERE event_type='document_status_changed' AND "+_json_field('payload_json','new_status',session)+"='correction'")).scalar_one(),
        }
        manifest=generate_exports(session,dest,AS_OF)
    for name,n in expected.items():
        assert len(table(dest,name))==n, name
        assert manifest['file_row_counts'][name]==n
    transitions=table(dest,'fact_stage_transition')
    assert len(transitions)==1 and transitions[0]['duration_quality']=='exact_elapsed'
    assert float(transitions[0]['elapsed_days_if_recorded']) >= 16
    assert transitions[0]['from_stage_id']=='4' and transitions[0]['to_stage_id']=='5'
    assert len(table(dest,'fact_document_correction'))==1
    assert table(dest,'dim_case')[0]['current_stage_id']=='5'
    assert table(dest,'fact_document_snapshot')[0]['current_status']=='verified'
    queue=table(dest,'decision_action_queue')
    assert queue and queue[0]['proposed_action'] and queue[0]['supporting_evidence']
    assert [int(row['priority_order']) for row in queue] == list(range(1,len(queue)+1))
    assert manifest['synthetic_only'] is True and manifest['no_customer_results'] is True
    assert table(dest,'dim_date')
    aggregate='\n'.join(file.read_text() for file in dest.glob('*.csv'))
    for phrase in ('Maya Noor','Lucas Karim','Test-Admin-Only-1A','hash','$argon2'):
        assert phrase not in aggregate
    before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in dest.iterdir()}
    with client.app.state.Session() as session:
        with pytest.raises(FileExistsError):
            generate_exports(session,dest,AS_OF)
    assert before == {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in dest.iterdir()}


def test_export_rejects_unapproved_case_codes_and_naive_as_of(client,tmp_path):
    with client.app.state.Session() as session:
        with pytest.raises(ValueError,match='explicit UTC'):
            generate_exports(session,tmp_path/'naive',datetime(2026,11,20,12))
        session.add(Case(code='CUSTOMER-1',student_alias='must not export',program='Private',stage_id=1,
                         stage_started_at=datetime(2026,11,1),created_at=datetime(2026,11,1)))
        session.commit()
        with pytest.raises(ValueError,match='restricted'):
            generate_exports(session,tmp_path/'rejected',AS_OF)
        assert not (tmp_path/'rejected').exists()


def test_missing_stage_duration_in_event_export_remains_unknown(client, tmp_path):
    from intakeflow.models import CaseEvent
    with client.app.state.Session() as s:
        s.add(CaseEvent(case_id=1, actor_id=1, event_type='stage_changed',
                        message='Legacy synthetic exit without timing',
                        payload_json='{"from_stage":"Document collection","to_stage":"Application submitted"}',
                        happened_at=datetime(2026,11,19,8)))
        s.commit()
        overview = client.get('/api/health')
        assert overview.status_code == 200
        manifest=generate_exports(s,tmp_path/'unknown',AS_OF)
    rows=table(tmp_path/'unknown','fact_stage_transition')
    assert len(rows)==1
    assert rows[0]['elapsed_seconds_if_recorded']==''
    assert rows[0]['elapsed_days_if_recorded']==''
    assert rows[0]['duration_quality']=='unknown_duration'
    assert manifest['stage_duration_quality']['unknown_duration']==1
    login=client.post('/api/auth/login',json={'username':'demo.admin','password':'Test-Admin-Only-1A'})
    assert login.status_code == 200
    report=client.get('/api/analytics/overview').json()
    assert report['stage_throughput']==[{'stage':'Document collection','transitions_out':1}]
    assert report['completed_stage_duration']==[]
