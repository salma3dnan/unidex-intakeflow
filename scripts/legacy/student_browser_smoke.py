"""Genuine student Chrome verification against a disposable synthetic server.
Creates screenshots ONLY after real Chromium navigation/clicks succeed.
Run with a fresh demo DB to avoid changing any existing local records.
"""
import os  # demo credentials come from the same environment as the server (.env); none are hard-coded
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
BASE=os.environ['INTAKEFLOW_BASE_URL']


def run():
    out=ROOT/'screenshots'/'m04-student'
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.getenv('INTAKEFLOW_CHROMIUM') or shutil.which('chromium') or None,args=['--no-sandbox'] if os.name!='nt' else [])
        desktop=browser.new_context(viewport={'width':1366,'height':800})
        page=desktop.new_page()
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(BASE+'/student',wait_until='networkidle')
        assert page.locator('html').get_attribute('lang')=='ar'
        assert page.locator('html').get_attribute('dir')=='rtl'
        assert page.get_by_role('heading',name='تسجيل دخول الطالب').is_visible()
        page.screenshot(path=str(out/'01-login-ar.png'),full_page=True)
        page.locator('#student-password').fill('wrong-password')
        page.locator('#student-login-button').click()
        assert page.get_by_text('اسم المستخدم أو كلمة المرور غير صحيحين.').is_visible()
        assert page.locator('#student-username').input_value()=='demo.student1'
        page.locator('#student-password').fill(os.environ['DEMO_STUDENT_PASSWORD'])
        page.locator('#student-login-button').click()
        page.get_by_role('heading',name='مراجعة مستندات الطلب').wait_for(timeout=10000)
        assert page.get_by_text('مطلوب منك إجراء').is_visible()
        assert page.get_by_role('heading',name='ما الخطوة التالية؟').is_visible()
        assert page.get_by_role('heading',name='ما الذي حدث حتى الآن؟').is_visible()
        assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
        page.screenshot(path=str(out/'02-overview-ar.png'),full_page=True)
        page.locator('#language-button').click()
        assert page.locator('html').get_attribute('dir')=='ltr'
        assert page.get_by_role('heading',name='Reviewing application documents').is_visible()
        assert page.get_by_role('heading',name='What happens next?').is_visible()
        page.screenshot(path=str(out/'03-overview-en.png'),full_page=True)
        page.reload(wait_until='networkidle')
        assert page.locator('html').get_attribute('dir')=='ltr'
        assert page.get_by_role('heading',name='Reviewing application documents').is_visible()
        page.get_by_role('button',name='Sign out').click()
        assert page.get_by_role('heading',name='Student sign in').is_visible()
        assert not errors,errors
        print('PASS student desktop: Arabic login/invalid error/published view, English switch/persistence/logout')
        phone=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
        mobile=phone.new_page()
        mobile.on('pageerror',lambda e:errors.append('mobile: '+str(e)))
        mobile.goto(BASE+'/student',wait_until='networkidle')
        assert mobile.locator('html').get_attribute('dir')=='rtl'
        assert not mobile.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
        mobile.locator('#student-password').fill(os.environ['DEMO_STUDENT_PASSWORD'])
        mobile.locator('#student-login-button').click()
        mobile.get_by_role('heading',name='مراجعة مستندات الطلب').wait_for(timeout=10000)
        assert not mobile.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
        mobile.screenshot(path=str(out/'04-mobile-ar.png'),full_page=True)
        mobile.locator('#language-button').click()
        assert mobile.locator('html').get_attribute('dir')=='ltr'
        assert not mobile.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
        mobile.screenshot(path=str(out/'05-mobile-en.png'),full_page=True)
        assert not errors, errors
        print('PASS student mobile 390px: Arabic/English layouts with no viewport overflow')
        browser.close()


if __name__=='__main__':
    run()
