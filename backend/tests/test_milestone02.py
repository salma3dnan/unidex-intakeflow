"""Milestone 02: deterministic analytics, atomicity, and authorization regressions."""
import json
from datetime import date, datetime, timedelta
from statistics import median

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from intakeflow import main
from conftest import migrate_test_sqlite
from intakeflow.analytics import overview
from intakeflow.main import create_app, ph
from intakeflow.models import Staff, Case, CaseEvent, Stage, DocumentRequirement, FollowupTask
from intakeflow.time_metrics import elapsed_stage_days


def _csrf(client, name='demo.admin', password='<redacted-M09-demo-password>'):
    response = client.post('/api/auth/login', json={'username': name, 'password': password})
    assert response.status_code == 200, response.text
    return {'X-CSRF-Token': response.json()['csrf']}


def test_id_tampering_is_blocked_for_nested_resources_and_exports(client):
    admin_headers = _csrf(client)
    other_doc = client.get('/api/cases/1').json()['documents'][0]['id']
    other_task = client.get('/api/cases/1').json()['tasks'][0]['id']
    own_doc = client.get('/api/cases/3').json()['documents'][0]['id']
    own_task = client.get('/api/cases/3').json()['tasks'][0]['id']
    client.post('/api/auth/logout', headers=admin_headers)
    headers = _csrf(client, 'demo.staff', '<redacted-M09-demo-password>')
    for endpoint, body in [
        (f'/api/cases/1/documents/{other_doc}', {'status': 'verified'}),
        (f'/api/cases/1/tasks/{other_task}', {'completed': True}),
    ]:
        assert client.post(endpoint, json=body, headers=headers).status_code == 403
    for endpoint, body in [
        (f'/api/cases/3/documents/{other_doc}', {'status': 'verified'}),
        (f'/api/cases/3/tasks/{other_task}', {'completed': True}),
    ]:
        assert client.post(endpoint, json=body, headers=headers).status_code == 404
    assert client.post(f'/api/cases/3/documents/{own_doc}', json={'status': 'received'}, headers=headers).status_code == 200
    assert client.post(f'/api/cases/3/tasks/{own_task}', json={'completed': True}, headers=headers).status_code == 200
    assert client.get('/api/cases/1').status_code == 403
    briefing = client.get('/api/briefing').json()
    assert {c['code'] for c in briefing['cases']} == {'IF-0003', 'IF-0005', 'IF-0007'}
    analytics = client.get('/api/analytics/overview').json()
    assert analytics['total_cases'] == 3
    assert all(row['case_code'] in {'IF-0003', 'IF-0005', 'IF-0007'} for row in analytics['decision_queue'])
    export = client.get('/api/analytics/events.csv')
    assert export.status_code == 200 and 'IF-0001' not in export.text
    assert export.headers['Cache-Control'] == 'no-store'


@pytest.mark.parametrize('event_type,endpoint,payload', [
    ('document_status_changed', '/api/cases/2/documents/{resource_id}', {'status': 'correction', 'correction_reason': 'unreadable'}),
    ('stage_changed', '/api/cases/1/stage', {'stage_id': 5, 'reason': 'Verified submission received'}),
    ('task_status_changed', '/api/cases/1/tasks/{resource_id}', {'completed': True}),
])
def test_change_and_history_rollback_together(client, event_type, endpoint, payload):
    headers = _csrf(client)
    if '{resource_id}' in endpoint:
        case_id = 2 if event_type == 'document_status_changed' else 1
        resource_key = 'documents' if event_type == 'document_status_changed' else 'tasks'
        resource_id = client.get(f'/api/cases/{case_id}').json()[resource_key][0]['id']
        endpoint = endpoint.format(resource_id=resource_id)
    original_case_id = 2 if event_type == 'document_status_changed' else 1
    before = client.get(f'/api/cases/{original_case_id}').json()

    def simulate_failed_transaction(session, flush_context, instances):
        if any(isinstance(obj, CaseEvent) and obj.event_type == event_type for obj in session.new):
            raise RuntimeError('test-only simulated DB failure before flush')

    event.listen(Session, 'before_flush', simulate_failed_transaction)
    try:
        with pytest.raises(RuntimeError, match='simulated DB failure'):
            client.post(endpoint, json=payload, headers=headers)
    finally:
        event.remove(Session, 'before_flush', simulate_failed_transaction)
    after = client.get(f'/api/cases/{original_case_id}').json()
    assert after['stage'] == before['stage']
    assert after['documents'] == before['documents']
    assert after['tasks'] == before['tasks']
    assert after['events'] == before['events']


def test_document_db_constraint_rejects_inconsistent_reason(client):
    with client.app.state.Session() as s:
        doc = s.scalar(select(DocumentRequirement).where(DocumentRequirement.case_id == 2))
        doc.status, doc.correction_reason = 'correction', None
        with pytest.raises(IntegrityError):
            s.commit()
        s.rollback()
    with client.app.state.Session() as s:
        doc = s.scalar(select(DocumentRequirement).where(DocumentRequirement.case_id == 2))
        assert doc.status == 'verified' and doc.correction_reason is None


def test_invalid_stage_reason_is_rejected_without_history(signed_in):
    client, csrf = signed_in
    before = client.get('/api/cases/1').json()
    result = client.post('/api/cases/1/stage', json={'stage_id': 5, 'reason': '     '}, headers={'X-CSRF-Token': csrf})
    assert result.status_code == 422
    after = client.get('/api/cases/1').json()
    assert before['events'] == after['events'] and before['stage'] == after['stage']


def test_elapsed_time_boundary_is_not_calendar_day_count():
    start = datetime(2026, 11, 20, 23, 59, 59)
    assert elapsed_stage_days(start, datetime(2026, 11, 21, 0, 0)) == 0
    assert elapsed_stage_days(start, start + timedelta(seconds=86399)) == 0
    assert elapsed_stage_days(start, start + timedelta(seconds=86400)) == 1
    assert elapsed_stage_days(start, start - timedelta(seconds=1)) is None


def test_future_stage_start_not_reported_as_zero_and_transition_blocked(client):
    headers = _csrf(client)
    with client.app.state.Session() as s:
        case = s.get(Case, 1)
        case.stage_started_at = main.get_now() + timedelta(days=1)
        s.commit()
    details = client.get('/api/cases/1').json()
    assert details['stage_age_days'] is None
    assert any(a['code'] == 'UNKNOWN_STAGE_AGE' for a in details['alerts'])
    response = client.post('/api/cases/1/stage', json={'stage_id': 5, 'reason': 'Advance despite invalid date'}, headers=headers)
    assert response.status_code == 409
    assert client.get('/api/cases/1').json()['stage'] == 'Application review'


def test_reopening_stage_counts_exits_not_unique_cases(signed_in):
    client, csrf = signed_in
    headers = {'X-CSRF-Token': csrf}
    for stage_id in (5, 4, 5):
        response = client.post('/api/cases/1/stage', json={'stage_id': stage_id, 'reason': 'Controlled review and reassessment'}, headers=headers)
        assert response.status_code == 200, response.text
    analytics = client.get('/api/analytics/overview').json()
    exits = {r['stage']: r['transitions_out'] for r in analytics['stage_throughput']}
    assert exits == {'Application review': 2, 'Offer pending': 1}
    assert len([e for e in client.get('/api/cases/1').json()['events'] if e['type'] == 'stage_changed']) == 3


def test_deterministic_metrics_match_manual_and_sql_results(tmp_path, monkeypatch):
    """Metrics independently reconciled to SQL, with known timestamp/NULL examples."""
    frozen_today = date(2026, 11, 21)  # Malaysia local date at the frozen instant
    frozen_now = datetime(2026, 11, 21, 0, 30)  # UTC-naive; 08:30 MYT
    monkeypatch.setattr(main, 'get_today', lambda: frozen_today)
    monkeypatch.setattr(main, 'get_now', lambda: frozen_now)
    metrics_url = f'sqlite:///{tmp_path / "metrics.db"}'
    migrate_test_sqlite(metrics_url)
    app = create_app(metrics_url, seed_demo=False)
    with TestClient(app) as client:
        with app.state.Session() as s:
            alex = Staff(username='alex', display_name='Alex', password_hash=ph.hash('secret-pass'), role='admin')
            taylor = Staff(username='taylor', display_name='Taylor', password_hash=ph.hash('secret-pass'), role='staff')
            collection = Stage(name='Document collection', sequence=1)
            submission = Stage(name='Application submitted', sequence=2)
            completed = Stage(name='Completed', sequence=3)
            s.add_all([alex, taylor, collection, submission, completed]); s.flush()
            a = Case(code='TEST-A', student_alias='Synthetic A', program='Example', stage=submission,
                     assigned_staff=alex, intake_date=date(2026, 11, 30),
                     stage_started_at=datetime(2026, 11, 20, 0, 30), created_at=datetime(2026, 11, 1))
            b = Case(code='TEST-B', student_alias='Synthetic B', program='Example', stage=collection,
                     assigned_staff=taylor, intake_date=None,
                     stage_started_at=datetime(2026, 11, 20, 1), created_at=datetime(2026, 11, 1))
            c = Case(code='TEST-C', student_alias='Synthetic C', program='Example', stage=completed,
                     assigned_staff=alex, intake_date=date(2026, 11, 1),
                     stage_started_at=datetime(2026, 11, 10, 0, 30), created_at=datetime(2026, 11, 1))
            s.add_all([a, b, c]); s.flush()
            s.add_all([
                DocumentRequirement(case_id=a.id, label='Transcript', status='missing', updated_at=frozen_now),
                DocumentRequirement(case_id=a.id, label='Passport', status='received', updated_at=frozen_now),
                DocumentRequirement(case_id=b.id, label='Transcript', status='verified', updated_at=frozen_now),
                DocumentRequirement(case_id=c.id, label='Passport', status='verified', updated_at=frozen_now),
                FollowupTask(case_id=a.id, title='One overdue', due_date=date(2026, 11, 20)),
                FollowupTask(case_id=b.id, title='Due today', due_date=frozen_today),
                FollowupTask(case_id=c.id, title='Already done', due_date=date(2026, 11, 19), completed_at=frozen_now),
            ])
            for case_id, from_stage, to_stage, seconds in [
                (a.id, 'Document collection', 'Application submitted', 2 * 86400),
                (a.id, 'Application submitted', 'Document collection', 43200),
                (a.id, 'Document collection', 'Application submitted', 4 * 86400),
            ]:
                s.add(CaseEvent(case_id=case_id, actor_id=alex.id, event_type='stage_changed',
                                message='Synthetic transition', happened_at=frozen_now,
                                payload_json=json.dumps({'from_stage': from_stage, 'to_stage': to_stage, 'elapsed_seconds': seconds})))
            for _ in range(2):
                s.add(CaseEvent(case_id=a.id, actor_id=alex.id, event_type='document_status_changed',
                                message='Synthetic correction', happened_at=frozen_now,
                                payload_json=json.dumps({'new_status': 'correction', 'correction_reason': 'unreadable'})))
            s.commit()
        headers = _csrf(client, 'alex', 'secret-pass')
        case_a = client.get('/api/cases/1').json()
        case_b = client.get('/api/cases/2').json()
        assert case_a['stage_age_days'] == 1 and case_b['stage_age_days'] == 0
        assert case_b['intake_date'] is None and case_b['days_to_intake'] is None
        metrics = client.get('/api/analytics/overview').json()
        assert (metrics['total_cases'], metrics['active_cases'], metrics['overdue_followups']) == (3, 2, 1)
        assert metrics['document_status_counts'] == {'missing': 1, 'received': 1, 'correction': 0, 'verified': 2}
        assert {d['document']: d for d in metrics['document_frequency']} == {
            'Passport': {'document': 'Passport', 'requirements': 2, 'missing': 0, 'received': 1, 'correction': 0, 'verified': 1},
            'Transcript': {'document': 'Transcript', 'requirements': 2, 'missing': 1, 'received': 0, 'correction': 0, 'verified': 1},
        }
        assert [{k: r[k] for k in ('staff','cases')} for r in metrics['workload_by_staff']] == [{'staff': 'Alex', 'cases': 1}, {'staff': 'Taylor', 'cases': 1}]
        assert metrics['stage_throughput'] == [
            {'stage': 'Application submitted', 'transitions_out': 1},
            {'stage': 'Document collection', 'transitions_out': 2}]
        assert metrics['completed_stage_duration'] == [
            {'stage': 'Application submitted', 'observations': 1, 'median_days': 0.5, 'min_days': 0.5, 'max_days': 0.5},
            {'stage': 'Document collection', 'observations': 2, 'median_days': 3, 'min_days': 2, 'max_days': 4},
        ]
        assert metrics['correction_reasons'] == [{'reason': 'unreadable', 'events': 2}]
        assert metrics['delay_reason_counts'] == []
        assert metrics['decision_queue'] and metrics['decision_queue'][0]['case_code'] == 'TEST-A'
        with app.state.Session() as s:
            count = s.execute(text("SELECT count(*) FROM cases")).scalar_one()
            overdue = s.execute(text("SELECT count(*) FROM followup_tasks WHERE completed_at IS NULL AND due_date < :today"), {'today': frozen_today.isoformat()}).scalar_one()
            statuses = dict(s.execute(text("SELECT status, count(*) FROM document_requirements GROUP BY status")).all())
            workload = dict(s.execute(text("SELECT staff.display_name, count(*) FROM cases JOIN staff ON staff.id=cases.assigned_staff_id JOIN stages ON stages.id=cases.stage_id WHERE stages.name != 'Completed' GROUP BY staff.display_name")).all())
            exits = dict(s.execute(text("SELECT json_extract(payload_json,'$.from_stage'), count(*) FROM case_events WHERE event_type='stage_changed' GROUP BY json_extract(payload_json,'$.from_stage')")).all())
            duration_rows = s.execute(text("SELECT json_extract(payload_json,'$.from_stage') AS stage, json_extract(payload_json,'$.elapsed_seconds')/86400.0 AS days FROM case_events WHERE event_type='stage_changed' ORDER BY id")).all()
        assert count == metrics['total_cases']
        assert overdue == metrics['overdue_followups']
        assert sum(statuses.values()) == sum(metrics['document_status_counts'].values())
        assert all(statuses.get(k, 0) == n for k, n in metrics['document_status_counts'].items())
        assert workload == {r['staff']: r['cases'] for r in metrics['workload_by_staff']}
        assert exits == {r['stage']: r['transitions_out'] for r in metrics['stage_throughput']}
        for stage in exits:
            stage_days = [row.days for row in duration_rows if row.stage == stage]
            assert round(median(stage_days), 3) == next(r['median_days'] for r in metrics['completed_stage_duration'] if r['stage'] == stage)


def test_overview_ignores_repeated_same_event_object(client):
    with client.app.state.Session() as s:
        cases = list(s.scalars(select(Case)).all())
        # relationship lazy loads while session remains open
        events = list(s.scalars(select(CaseEvent).where(CaseEvent.case_id == 1)))
        example = next(e for e in events if e.event_type == 'document_recorded')
        output = overview(cases, [example, example], date(2026, 11, 21), datetime(2026, 11, 21, 0, 30))
        assert output['invalid_event_payloads'] == 0
        assert output['completed_stage_duration'] == []


def test_same_display_name_is_not_merged_into_one_staff_workload(client):
    with client.app.state.Session() as s:
        first = s.get(Staff, 1)
        second = s.get(Staff, 2)
        second.display_name = first.display_name
        s.commit()
    headers = _csrf(client)
    data = client.get('/api/analytics/overview').json()
    rows = data['workload_by_staff']
    assert len(rows) == 2
    assert {r['staff_id'] for r in rows} == {1, 2}
    assert all('(ID ' in r['staff'] for r in rows)
    assert sum(r['cases'] for r in rows) == 7
