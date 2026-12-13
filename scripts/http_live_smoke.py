"""Real network HTTP smoke against a disposable running local synthetic backend.

Not a browser test. Example: python scripts/http_live_smoke.py --base http://127.0.0.1:8009
"""
import os  # demo credentials come from the same environment as the server (.env); none are hard-coded
import argparse
import csv
import io

import httpx


def run(base):
    with httpx.Client(base_url=base, timeout=10.0, follow_redirects=False) as client:
        health = client.get('/api/health')
        assert health.status_code == 200 and health.json()['status'] == 'ok', health.text
        login = client.post('/api/auth/login', json={'username':'demo.admin','password':os.environ['DEMO_PASSWORD']})
        assert login.status_code == 200, login.text
        csrf = {'X-CSRF-Token': login.json()['csrf']}
        before = client.get('/api/cases/1')
        assert before.status_code == 200, before.text
        case = before.json()
        assert any(alert['code']=='DOCUMENT_CORRECTION' for alert in case['alerts'])
        correction = next(doc for doc in case['documents'] if doc['status']=='correction')
        briefing = client.get('/api/briefing').json()
        assert any(item['code'] == case['code'] for item in briefing['cases'])
        response = client.post(f"/api/cases/1/documents/{correction['id']}", json={'status':'verified'}, headers=csrf)
        assert response.status_code == 200, response.text
        updated = response.json()['case']
        assert not any(alert['code']=='DOCUMENT_CORRECTION' for alert in updated['alerts'])
        assert updated['events'][0]['type']=='document_status_changed'
        analytics = client.get('/api/analytics/overview')
        assert analytics.status_code == 200 and analytics.json()['document_status_counts']['correction']==0
        csv_response = client.get('/api/analytics/events.csv')
        assert csv_response.status_code == 200 and csv_response.headers.get('Cache-Control') == 'no-store'
        rows = list(csv.DictReader(io.StringIO(csv_response.text)))
        assert any(row['event_type']=='document_status_changed' and row['case_code']=='IF-0001' for row in rows)
        assert 'Maya Noor' not in csv_response.text
        logout = client.post('/api/auth/logout',headers=csrf)
        assert logout.status_code == 200
        assert client.get('/api/briefing').status_code == 401
        print('PASS HTTP: health → login → briefing → case → status change → new event → analytics → CSV → logout')
        print('PASS HTTP: private export contains no student alias; no-store headers present')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--base',default='http://127.0.0.1:8009')
    args=p.parse_args();run(args.base)
