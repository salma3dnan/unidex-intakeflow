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
