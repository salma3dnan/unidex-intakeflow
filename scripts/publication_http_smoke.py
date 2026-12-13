"""Run against a DISPOSABLE synthetic IntakeFlow server; edits its demo case 1.
Set INTAKEFLOW_BASE_URL (default http://127.0.0.1:8008). Uses no real data.
"""
import os  # demo credentials come from the same environment as the server (.env); none are hard-coded
import httpx

BASE=os.environ['INTAKEFLOW_BASE_URL']

def ok(response, expected=200):
    assert response.status_code==expected,(response.status_code,response.text[:400])
    return response.json() if 'application/json' in response.headers.get('content-type','') else response.text

def run():
    with httpx.Client(base_url=BASE,timeout=20) as staff, httpx.Client(base_url=BASE,timeout=20) as student:
        ok(staff.get('/api/health'))
        login=ok(staff.post('/api/auth/login',json={'username':'demo.admin','password':os.environ['DEMO_PASSWORD']}))
        headers={'X-CSRF-Token':login['csrf']}
        ok(student.post('/api/student/auth/login',json={'username':'demo.student1','password':os.environ['DEMO_STUDENT_PASSWORD']}))
        original=ok(student.get('/api/student/overview'))
        c=ok(staff.get('/api/cases/1'))
        doc=next(d for d in c['documents'] if d['status']=='correction')
        ok(staff.post(f"/api/cases/1/documents/{doc['id']}",json={'status':'missing'},headers=headers))
        assert ok(student.get('/api/student/overview'))==original,'Internal update was leaked to student'
        metrics=ok(staff.get('/api/analytics/overview'))
        events=ok(staff.get('/api/analytics/events.csv'))
        desk=ok(staff.get('/api/cases/1/publication'))
        app=desk['current']['application']
        content={'program_ar':app['program']['ar'],'program_en':app['program']['en'],
            'stage_ar':app['stage']['ar'],'stage_en':app['stage']['en'],
            'summary_ar':'تمت مراجعة الملف، وما زلنا نحتاج إلى نسخة أوضح من السجل الأكاديمي.',
            'summary_en':'The file was reviewed; a clearer transcript is still needed.',
            'next_step_ar':'يرجى إرسال نسخة واضحة عبر مسؤول المتابعة.',
            'next_step_en':'Please provide a clearer copy through your coordinator.',
            'action_required':True,
            'requirements':[{'label_ar':'السجل الأكاديمي','label_en':'Academic transcript','status':'needed',
                'instruction_ar':'نسخة واضحة مطلوبة.','instruction_en':'A clear copy is needed.'}],
            'milestones':[]}
        saved=ok(staff.put('/api/cases/1/publication/draft',headers=headers,json={
            'expected_draft_revision':0,'expected_head_version':desk['head_version'],'content':content}))
        assert saved['draft_revision']==1
        assert ok(student.get('/api/student/overview'))==original
        preview=ok(staff.get('/api/cases/1/publication/preview'))
        assert preview['preview'] and preview['application']['summary']['ar']==content['summary_ar']
        released=ok(staff.post('/api/cases/1/publication/publish',headers=headers,json={
            'expected_head_version':desk['head_version'],'expected_draft_revision':saved['draft_revision']}))
        assert released['published']
        result=ok(student.get('/api/student/overview'))
        assert result['published'] and result['application']['summary']['ar']==content['summary_ar']
        assert result['application']['requirements']==preview['application']['requirements']
        assert ok(staff.get('/api/analytics/overview'))==metrics
        assert ok(staff.get('/api/analytics/events.csv'))==events
        assert ok(staff.get('/api/cases/1/publication'))['history'][0]['version']==released['version']
        ok(staff.post('/api/auth/logout',headers=headers))
        assert staff.get('/api/cases/1/publication').status_code==401
        print('PASS live HTTP: staff login → internal update (not leaked) → private draft → exact preview DTO → release → student sees update → analytics unchanged → audit → staff logout')

if __name__=='__main__':run()
