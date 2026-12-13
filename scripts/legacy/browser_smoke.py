"""Genuine Playwright staff-workspace acceptance; run only with a live synthetic app.

Captures REAL screenshots only after Chromium successfully renders the application.
Requires fresh demo data because it updates IF-0001. Uses both language modes and mobile.
"""
import os  # demo credentials come from the same environment as the server (.env); none are hard-coded
import re
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
BASE=os.environ['INTAKEFLOW_BASE_URL']


def run():
    out=ROOT/'screenshots'
    out.mkdir(exist_ok=True)
    errors=[]
    with sync_playwright() as p:
        exe=os.getenv('INTAKEFLOW_CHROMIUM') or shutil.which('chromium') or None
        options={'headless':True}
        if exe:
            options['executable_path']=exe
        if os.name!='nt':
            options['args']=['--no-sandbox']
        browser=p.chromium.launch(**options)
        context=browser.new_context(viewport={'width':1366,'height':800},accept_downloads=True)
        page=context.new_page()
        page.on('pageerror',lambda err:errors.append(str(err)))
        page.on('console',lambda msg:errors.append('console: '+msg.text) if msg.type=='error' and not ('401' in msg.text or 'Unauthorized' in msg.text) else None)
        page.goto(BASE,wait_until='networkidle')
        assert page.locator('html').get_attribute('lang')=='ar'
        assert page.locator('html').get_attribute('dir')=='rtl'
        assert page.get_by_role('heading',name='أهلًا بك في مساحة العمل').is_visible()
        page.screenshot(path=str(out/'01-login-ar.png'),full_page=True)

        page.locator('#password').fill('invalid-password')
        page.get_by_role('button',name='الدخول إلى مساحة العمل').click()
        assert page.get_by_text('اسم المستخدم أو كلمة المرور غير صحيحة.').is_visible()
        assert page.locator('#username').input_value()=='demo.admin'
        page.locator('#password').fill(os.environ['DEMO_PASSWORD'])
        page.get_by_role('button',name='الدخول إلى مساحة العمل').click()
        page.get_by_role('heading',name=re.compile('ما يحتاج إلى')).wait_for(timeout=10000)
        assert page.get_by_role('heading',name='الأولوية الآن').is_visible()
        page.screenshot(path=str(out/'02-briefing-ar.png'),full_page=True)

        page.locator('[data-case-id="1"]:not([data-task-id])').first.click()
        dialog=page.get_by_role('dialog')
        dialog.wait_for()
        assert dialog.get_by_role('heading',name='سجل مراحل الطلب').is_visible()
        assert dialog.get_by_text('مستند يحتاج إلى تصحيح').count()>0
        assert page.locator('#close-dialog').evaluate('(el)=>document.activeElement===el')
        page.keyboard.press('Shift+Tab')
        assert dialog.evaluate('(el)=>el.contains(document.activeElement)')
        page.keyboard.press('Tab')
        assert page.locator('#close-dialog').evaluate('(el)=>document.activeElement===el')
        page.screenshot(path=str(out/'03-case-story-ar.png'))

        form=dialog.locator('form.document-row').filter(has_text='السجل الأكاديمي')
        form.locator('select[name="status"]').select_option('correction')
        form.locator('select[name="reason"]').select_option('')
        form.get_by_role('button',name='حفظ الحالة').click()
        assert dialog.get_by_text('عند اختيار «يحتاج تصحيحًا»، يجب تحديد سبب التصحيح.').is_visible()
        assert form.locator('select[name="status"]').input_value()=='correction'
        form.locator('select[name="status"]').select_option('verified')
        form.get_by_role('button',name='حفظ الحالة').click()
        dialog.get_by_text('مستند يحتاج إلى تصحيح').wait_for(state='hidden',timeout=10000)
        assert dialog.get_by_text(re.compile('تغيرت حالة.*السجل الأكاديمي')).count()>0
        stage=dialog.locator('#stage-form')
        stage.locator('#new-stage').select_option(label='انتظار خطاب القبول')
        stage.locator('#stage-reason').fill('أكدت المؤسسة وصول الطلب للمراجعة')
        stage.get_by_role('button',name=re.compile('تسجيل تغيير المرحلة')).click()
        assert dialog.get_by_text('المرحلة الحالية: انتظار خطاب القبول',exact=False).is_visible()
        assert dialog.get_by_text('أكدت المؤسسة وصول الطلب للمراجعة').count()>0
        page.screenshot(path=str(out/'04-case-after-ar.png'))
        page.keyboard.press('Escape')
        assert dialog.is_hidden()
        assert page.locator(':focus').get_attribute('data-case-id')=='1'

        page.get_by_role('button',name=re.compile('سجل التحليلات')).click()
        assert page.get_by_role('heading',name='ترتيب المراجعة المقترح').is_visible()
        assert page.get_by_role('heading',name='حالات المستندات حسب النوع').is_visible()
        page.screenshot(path=str(out/'05-ledger-ar.png'),full_page=True)
        with page.expect_download() as item:
            page.get_by_role('button',name=re.compile('تصدير سجل الأحداث CSV')).click()
        assert item.value.suggested_filename=='intakeflow_synthetic_events.csv'

        page.locator('#app-shell [data-language-toggle]').click()
        assert page.locator('html').get_attribute('dir')=='ltr'
        assert page.get_by_role('heading',name=re.compile('Measure the work')).is_visible()
        page.screenshot(path=str(out/'06-ledger-en.png'),full_page=True)
        page.get_by_role('button',name='Sign out').click()
        assert page.get_by_role('heading',name='Welcome to your desk.').is_visible()
        page.screenshot(path=str(out/'07-login-en.png'),full_page=True)
        assert not errors,errors
        print('PASS desktop browser: Arabic default/login/errors → briefing → case/update/history/stage → analytics/export → English switch/logout')

        mobile=browser.new_context(viewport={'width':390,'height':844})
        phone=mobile.new_page()
        phone.on('pageerror',lambda err:errors.append('mobile page error: '+str(err)))
        phone.goto(BASE,wait_until='networkidle')
        assert phone.locator('html').get_attribute('dir')=='rtl'
        assert not phone.evaluate('document.documentElement.scrollWidth > innerWidth + 2'), 'mobile login horizontal overflow'
        phone.locator('#password').fill(os.environ['DEMO_PASSWORD'])
        phone.get_by_role('button',name='الدخول إلى مساحة العمل').click()
        phone.get_by_role('heading',name=re.compile('ما يحتاج إلى')).wait_for(timeout=10000)
        assert not phone.evaluate('document.documentElement.scrollWidth > innerWidth + 2'), 'mobile briefing horizontal overflow'
        phone.screenshot(path=str(out/'08-mobile-briefing-ar.png'),full_page=True)
        phone.locator('[data-case-id="1"]:not([data-task-id])').first.click()
        assert phone.get_by_role('dialog').is_visible()
        assert not phone.evaluate('document.documentElement.scrollWidth > innerWidth + 2'), 'mobile dialog horizontal overflow'
        phone.screenshot(path=str(out/'09-mobile-case-ar.png'))
        phone.locator('#close-dialog').click()
        phone.locator('#app-shell [data-language-toggle]').click()
        assert phone.locator('html').get_attribute('dir')=='ltr'
        assert not phone.evaluate('document.documentElement.scrollWidth > innerWidth + 2'), 'mobile English horizontal overflow'
        assert not errors,errors
        print('PASS mobile 390px: Arabic default, RTL, dialog, no horizontal viewport overflow, English LTR')
        browser.close()


if __name__=='__main__':
    run()
