"""Local HTTP integration; only synthetic users and loopback service."""
import os
import httpx

BASE=os.getenv('INTAKEFLOW_BASE_URL','http://127.0.0.1:8008')

def run():
    with httpx.Client(base_url=BASE,timeout=15) as student:
        assert student.get('/student').status_code==200
        assert student.get('/api/student/overview').status_code==401
        assert student.post('/api/student/auth/login',json={'username':'demo.student1','password':'wrong'}).status_code==401
        r=student.post('/api/student/auth/login',json={'username':'demo.student1','password':os.getenv('DEMO_STUDENT_PASSWORD','<redacted-M09-demo-password>')})
        assert r.status_code==200,r.text
        assert 'httponly' in r.headers['set-cookie'].lower()
        csrf=r.json()['csrf']
        p=student.get('/api/student/overview')
        assert p.status_code==200 and p.json()['application']['reference']=='IF-0001'
        assert p.json()['application']['stage']['ar']=='مراجعة مستندات الطلب'
        assert p.json()['application']['stage']['en']=='Reviewing application documents'
        assert student.get('/api/student/cases/3').status_code==404
        assert student.get('/api/briefing').status_code==401
        assert student.get('/api/cases/1').status_code==401
        assert student.get('/api/analytics/events.csv').status_code==401
        assert student.post('/api/student/auth/logout').status_code==403
        assert student.post('/api/student/auth/logout',headers={'X-CSRF-Token':csrf}).status_code==200
        assert student.get('/api/student/overview').status_code==401
    with httpx.Client(base_url=BASE,timeout=15) as other:
        assert other.post('/api/student/auth/login',json={'username':'demo.student2','password':os.getenv('DEMO_STUDENT2_PASSWORD','<redacted-M09-demo-password>')}).status_code==200
        payload=other.get('/api/student/overview').json()['application']
        assert payload['reference']=='IF-0003' and payload['requirements'][1]['status']=='unknown'
        assert other.get('/api/student/cases/1').status_code==404
    with httpx.Client(base_url=BASE,timeout=15) as no_publication:
        assert no_publication.post('/api/student/auth/login',json={'username':'demo.student3','password':os.getenv('DEMO_STUDENT3_PASSWORD','<redacted-M09-demo-password>')}).status_code==200
        assert no_publication.get('/api/student/overview').json()=={'published':False,'application':None}
    with httpx.Client(base_url=BASE,timeout=15) as staff:
        assert staff.post('/api/auth/login',json={'username':'demo.admin','password':os.getenv('DEMO_PASSWORD','<redacted-M09-demo-password>')}).status_code==200
        assert staff.get('/api/student/overview').status_code==401
        assert staff.get('/api/briefing').status_code==200
    print('PASS real HTTP: published student1 AR/EN, student2 unknown status, unpublished student3, cross-case denial, separate staff/student auth, CSRF logout')

if __name__=='__main__':run()
