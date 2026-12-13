"""Nonbreaking API and delivery contracts for the Arabic-first staff workspace.

Not browser layout tests; actual RTL UI acceptance remains Playwright/manual.
"""


def test_arabic_first_asset_delivery(signed_in):
    client, _ = signed_in
    page = client.get('/staff')
    assert page.status_code == 200
    assert '<html lang="ar" dir="rtl">' in page.text
    assert 'UNidex_official_logo_user_supplied.jpg' in page.text
    assert client.get('/').status_code==200
    assert 'ابدأ رحلتك مع UNidex' in client.get('/').text
    assert 'data-language-toggle' in page.text
    assert '/assets/i18n.js' in page.text
    asset = client.get('/assets/i18n.js')
    assert asset.status_code == 200
    assert 'application/json' not in asset.headers['content-type']
    assert 'IntakeFlowI18n' in asset.text
    assert 'ruleOverdueTitle' in asset.text
    assert 'ruleIntakeTitle' in asset.text


def test_explainable_rules_have_structured_localization_evidence(signed_in):
    client, _ = signed_in
    first = client.get('/api/cases/1').json()
    overdue = next(alert for alert in first['alerts'] if alert['code'] == 'OVERDUE_FOLLOWUP')
    assert overdue['evidence']['task_title'] == 'Request corrected transcript'
    assert overdue['evidence']['due_date']
    correction = next(alert for alert in first['alerts'] if alert['code'] == 'DOCUMENT_CORRECTION')
    assert correction['evidence']['document_label'] == 'Academic transcript'
    assert correction['evidence']['correction_reason'] == 'unreadable'
    upcoming = next(alert for alert in first['alerts'] if alert['code'] == 'INTAKE_DEPENDENCY')
    assert upcoming['evidence']['days_to_intake'] == first['days_to_intake']
    assert upcoming['evidence']['unverified_documents']
    stage = next(alert for alert in first['alerts'] if alert['code'] == 'STAGE_AGE')
    assert stage['evidence']['stage_age_days'] == first['stage_age_days']
    assert stage['evidence']['review_threshold_days'] == 14


def test_localization_does_not_change_backend_case_or_export_contract(signed_in):
    client, csrf = signed_in
    before = client.get('/api/cases/1').json()
    document = next(doc for doc in before['documents'] if doc['status'] == 'correction')
    update = client.post(
        f"/api/cases/1/documents/{document['id']}",
        json={'status': 'verified'},
        headers={'X-CSRF-Token': csrf},
    )
    assert update.status_code == 200
    after = update.json()['case']
    assert after['events'][0]['type'] == 'document_status_changed'
    assert after['events'][0]['evidence']['new_status'] == 'verified'
    assert after['code'] == before['code']
    assert client.get('/api/analytics/overview').status_code == 200
    export = client.get('/api/analytics/events.csv')
    assert export.status_code == 200
    assert 'document_status_changed' in export.text
    assert 'Maya Noor' not in export.text
