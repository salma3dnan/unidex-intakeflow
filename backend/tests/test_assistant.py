"""Phase 5 assistant: grounded in verified directory data, sources returned, no guessing, no personal data, rate limited."""
import pytest

from intakeflow import assistant


def test_answers_from_verified_data_with_sources():
    r = assistant.ask('ما هو موقع جامعة UTM؟', 'ar')
    assert r['kind'] == 'institutions' and r['items'][0]['id'] == 'my-ua-utm'
    assert 'https://www.utm.my' in r['answer'] and r['sources'] and r['grounded'] and r['provider'] == 'none'
    r = assistant.ask('Where is Universiti Malaya?', 'en')
    assert r['items'][0]['id'] == 'my-ua-um' and 'Kuala Lumpur' in r['answer']


def test_does_not_guess_fees_or_requirements():
    r = assistant.ask('What are the tuition fees and IELTS requirement at UPM?', 'en')
    assert 'not in our verified data' in r['answer']
    assert 'RM' not in r['answer'] and not any(ch.isdigit() for ch in r['answer'].split('https://')[0].replace('UPM', ''))


def test_refuses_personal_data_and_unknowns():
    for q in ('my email is sara@example.com', 'call me on +60 12 345 6789', 'passport A12345678'):
        r = assistant.ask(q, 'en')
        assert r['kind'] == 'personal_data' and not r['items'] and not r['sources']
    assert assistant.ask('zzzz qqqq', 'en')['kind'] == 'no_match'


def test_state_listing_uses_directory_counts():
    r = assistant.ask('universities in Sabah for international students', 'en')
    assert r['kind'] == 'state_list' and '/directory?state=sabah' in r['answer']


def test_unimplemented_provider_fails_closed(monkeypatch):
    monkeypatch.setenv('ASSISTANT_PROVIDER', 'some-llm')
    with pytest.raises(assistant.ProviderNotConfigured):
        assistant.provider()


def test_assistant_endpoint_validation_and_rate_limit(client):
    assert client.post('/api/public/assistant', json={'question': 'UM website', 'lang': 'en'}).status_code == 200
    assert client.post('/api/public/assistant', json={'question': 'x'}).status_code == 422
    assert client.post('/api/public/assistant', json={'question': 'UM website', 'extra': 1}).status_code == 422
    codes = [client.post('/api/public/assistant', json={'question': 'UM website'}).status_code for _ in range(35)]
    assert 429 in codes


def test_programme_fees_answered_from_verified_records():
    r = assistant.ask('What are the fees for computer science at Monash?', 'en')
    assert 'MYR 57,600 per year (international, 2027)' in r['answer']
    assert any('monash.edu.my/study/undergraduate/fees' in s['url'] for s in r['sources'])
    assert 'not yet verified' in r['answer']  # intakes/requirements honesty


def _fake(answer):
    calls = []
    def transport(body, headers):
        calls.append((body, headers))
        return {'content': [{'type': 'text', 'text': answer}]}
    return transport, calls


def test_ai_provider_grounded_answer_with_citations(monkeypatch):
    monkeypatch.setenv('ASSISTANT_PROVIDER', 'anthropic'); monkeypatch.setenv('ANTHROPIC_API_KEY', 'test-key-not-real')
    tr, calls = _fake('Monash University Malaysia lists the Bachelor of Computer Science at RM 57,600 per year for international students [1].')
    r = assistant.ask('fees for computer science at Monash', 'en', transport=tr)
    assert r['mode'] == 'ai_grounded' and r['ai']['status'] == 'ok' and r['citations']
    body, headers = calls[0]
    assert headers['x-api-key'] == 'test-key-not-real' and 'SOURCES:' in body['messages'][0]['content']
    assert '@' not in body['messages'][0]['content']  # no personal data is sent


def test_ai_answer_with_invented_numbers_or_bad_citations_is_rejected(monkeypatch):
    monkeypatch.setenv('ASSISTANT_PROVIDER', 'anthropic'); monkeypatch.setenv('ANTHROPIC_API_KEY', 'test-key-not-real')
    for fake in ('Tuition is RM 12,345 per year [1].', 'It costs RM 57,600 per year [9].', 'It costs RM 57,600 per year.'):
        tr, _ = _fake(fake)
        r = assistant.ask('fees for computer science at Monash', 'en', transport=tr)
        assert r['mode'] == 'retrieval' and r['ai']['status'] == 'rejected_by_guardrails', fake
        assert 'MYR 57,600' in r['answer']  # falls back to the verified deterministic answer


def test_ai_not_called_for_personal_data_or_without_key(monkeypatch):
    monkeypatch.setenv('ASSISTANT_PROVIDER', 'anthropic'); monkeypatch.setenv('ANTHROPIC_API_KEY', 'k')
    tr, calls = _fake('x [1]')
    assert assistant.ask('my passport A12345678 for UM', 'en', transport=tr)['kind'] == 'personal_data' and not calls
    monkeypatch.delenv('ANTHROPIC_API_KEY')
    with pytest.raises(assistant.ProviderNotConfigured):
        assistant.provider()


def test_network_failure_falls_back(monkeypatch):
    monkeypatch.setenv('ASSISTANT_PROVIDER', 'anthropic'); monkeypatch.setenv('ANTHROPIC_API_KEY', 'k')
    def boom(body, headers): raise OSError('down')
    r = assistant.ask('Universiti Malaya website', 'en', transport=boom)
    assert r['ai']['status'] == 'unavailable' and 'https://www.um.edu.my' in r['answer']
