"""Milestone 03: explicit-migration startup and workload scope regressions."""
from datetime import datetime
import sqlite3

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text

from conftest import migrate_test_sqlite
from intakeflow.main import create_app, ph
from intakeflow.startup_policy import expected_revision
from intakeflow.models import Case, CaseEvent, Staff, Stage


def test_fresh_database_requires_explicit_migrations_and_creates_no_schema(tmp_path):
    target = tmp_path / 'brand_new.db'
    app = create_app(f'sqlite:///{target}', seed_demo=True)
    with pytest.raises(RuntimeError, match='Uninitialized database'):
        with TestClient(app):
            pass
    if target.exists():
        with sqlite3.connect(target) as con:
            assert con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall() == []
    url = f'sqlite:///{target}'
    migrate_test_sqlite(url)
    with TestClient(create_app(url, seed_demo=True)) as client:
        assert client.get('/api/health').json()['status'] == 'ok'
        assert client.post('/api/auth/login', json={'username': 'demo.admin', 'password': '<redacted-M09-demo-password>'}).status_code == 200


def test_repeated_startup_does_not_reseed_or_change_schema(tmp_path):
    target = tmp_path / 'versioned.db'
    url = f'sqlite:///{target}'
    migrate_test_sqlite(url)
    app = create_app(url, seed_demo=True)
    with TestClient(app):
        with app.state.Session() as session:
            original_case_count = session.execute(text('SELECT count(*) FROM cases')).scalar_one()
            original_event_count = session.execute(text('SELECT count(*) FROM case_events')).scalar_one()
            session.execute(text("UPDATE cases SET program='Preserved custom value' WHERE code='IF-0001'"))
            session.commit()
    with TestClient(create_app(url, seed_demo=True)) as client:
        assert client.get('/api/health').status_code == 200
        with client.app.state.Session() as session:
            assert session.execute(text('SELECT count(*) FROM cases')).scalar_one() == original_case_count == 7
            assert session.execute(text('SELECT count(*) FROM case_events')).scalar_one() == original_event_count
            assert session.execute(text("SELECT program FROM cases WHERE code='IF-0001'")).scalar_one() == 'Preserved custom value'
            assert session.execute(text('SELECT version_num FROM alembic_version')).scalar_one() == expected_revision()


def test_unknown_unversioned_schema_and_rows_are_not_modified(tmp_path):
    target = tmp_path / 'unknown.db'
    with sqlite3.connect(target) as con:
        con.execute('CREATE TABLE cases (id INTEGER PRIMARY KEY, note TEXT NOT NULL)')
        con.execute("INSERT INTO cases(id, note) VALUES (13, 'important existing case')")
    before = target.read_bytes()
    with pytest.raises(RuntimeError, match='Unversioned database'):
        with TestClient(create_app(f'sqlite:///{target}')):
            pass
    assert target.read_bytes() == before


def test_falsely_versioned_unknown_schema_fails_closed(tmp_path):
    target = tmp_path / 'fake_version.db'
    with sqlite3.connect(target) as con:
        con.execute('CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL)')
        con.execute("INSERT INTO alembic_version VALUES ('8bd5912c0220')")
        con.execute('CREATE TABLE cases (id INTEGER PRIMARY KEY)')
    before = target.read_bytes()
    with pytest.raises(RuntimeError, match='Unexpected database schema'):
        with TestClient(create_app(f'sqlite:///{target}')):
            pass
    assert target.read_bytes() == before


def test_old_revision_refuses_app_start_and_preserves_records(tmp_path):
    target = tmp_path / 'old_revision.db'
    url = f'sqlite:///{target}'
    migrate_test_sqlite(url)
    with sqlite3.connect(target) as con:
        con.execute("UPDATE alembic_version SET version_num='594880aa8db5'")
    before = target.read_bytes()
    with pytest.raises(RuntimeError, match='not current'):
        with TestClient(create_app(url, seed_demo=True)):
            pass
    assert target.read_bytes() == before


def _admin_headers(client):
    login = client.post('/api/auth/login', json={'username':'demo.admin','password':'<redacted-M09-demo-password>'})
    assert login.status_code == 200
    return {'X-CSRF-Token':login.json()['csrf']}


def test_workload_zero_case_unassigned_same_names_completed_and_missing_event_data(client):
    """Compare API to SQL grouped by stable staff IDs, including zeros and unassigned."""
    _admin_headers(client)
    with client.app.state.Session() as s:
        completed = s.scalar(select(Stage).where(Stage.name == 'Completed'))
        collection = s.scalar(select(Stage).where(Stage.name == 'Document collection'))
        owner = s.scalar(select(Staff).where(Staff.username == 'demo.admin'))
        same_name = Staff(username='demo.same', display_name=owner.display_name, password_hash=ph.hash('dummy-password'), role='staff')
        zero_staff = Staff(username='demo.zero', display_name='Zero Cases', password_hash=ph.hash('dummy-password'), role='staff')
        s.add_all([same_name, zero_staff]); s.flush()
        s.add_all([
            Case(code='TEST-U', student_alias='Private synthetic', program='Example', stage=collection, assigned_staff_id=None,
                 stage_started_at=datetime(2026, 11, 1), created_at=datetime(2026, 11, 1)),
            Case(code='TEST-C', student_alias='Private synthetic', program='Example', stage=completed, assigned_staff_id=same_name.id,
                 stage_started_at=datetime(2026, 11, 1), created_at=datetime(2026, 11, 1)),
        ]); s.flush()
        s.add(CaseEvent(case_id=s.scalar(select(Case.id).where(Case.code=='TEST-U')), actor_id=owner.id,
                        event_type='stage_changed', message='Old event with no duration',
                        payload_json='{"from_stage":"Document collection","to_stage":"Application submitted"}',
                        happened_at=datetime(2026, 11, 2)))
        s.commit()
        sql_rows = s.execute(text('''SELECT st.id, count(c.id) AS active_cases FROM staff st
                                   LEFT JOIN cases c ON c.assigned_staff_id=st.id
                                   AND c.stage_id IN (SELECT id FROM stages WHERE name <> 'Completed')
                                   GROUP BY st.id''')).all()
        unassigned_count = s.execute(text('''SELECT count(*) FROM cases c JOIN stages st ON st.id=c.stage_id
                                             WHERE c.assigned_staff_id IS NULL AND st.name <> 'Completed' ''')).scalar_one()
        expected = {staff_id: count for staff_id, count in sql_rows}
        expected[None] = unassigned_count
    report = client.get('/api/analytics/overview')
    assert report.status_code == 200, report.text
    rows = report.json()['workload_by_staff']
    assert {row['staff_id']: row['cases'] for row in rows} == expected
    assert next(r for r in rows if r['staff'] == 'Zero Cases')['cases'] == 0
    assert next(r for r in rows if r['staff'] == 'Unassigned')['cases'] == 1
    assert len([r for r in rows if 'Alex Morgan (ID ' in r['staff']]) == 2
    assert next(r for r in rows if r['staff_id'] == same_name.id)['cases'] == 0
    assert report.json()['stage_throughput'][-1]['transitions_out'] >= 1
    assert report.json()['completed_stage_duration'] == []


def test_staff_scope_reports_zero_only_for_signed_in_staff(client):
    with client.app.state.Session() as s:
        employee = s.scalar(select(Staff).where(Staff.username == 'demo.staff'))
        for case in s.scalars(select(Case).where(Case.assigned_staff_id == employee.id)):
            case.assigned_staff_id = None
        s.commit()
    login = client.post('/api/auth/login', json={'username':'demo.staff','password':'<redacted-M09-demo-password>'})
    assert login.status_code == 200
    workload = client.get('/api/analytics/overview').json()['workload_by_staff']
    assert workload == [{'staff_id': 2, 'staff': 'Taylor Lee', 'cases': 0}]
    assert client.get('/api/analytics/overview').json()['total_cases'] == 0
