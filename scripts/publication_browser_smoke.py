"""Genuine Playwright acceptance against a DISPOSABLE synthetic demo database.
Does not fabricate screenshots. Only saves images after real interactions succeed.
Set INTAKEFLOW_BASE_URL, optionally INTAKEFLOW_CHROMIUM; run after fresh migration.
"""
import os, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE=os.getenv('INTAKEFLOW_BASE_URL','http://127.0.0.1:8008')
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'screenshots'/'m06-real-browser'

def run():
    errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.getenv('INTAKEFLOW_CHROMIUM') or shutil.which('chromium') or None,args=['--no-sandbox'] if os.name!='nt' else [])
        try:
            staff=browser.new_context(viewport={'width':1366,'height':850})
            page=staff.new_page()
            page.on('pageerror',lambda err: errors.append('staff: '+str(err)))
            page.on('dialog',lambda dialog: dialog.accept())
            # If blocked, this raises before any screenshots are written.
            page.goto(BASE+'/',wait_until='networkidle',timeout=15000)
            OUT.mkdir(parents=True,exist_ok=True)
            page.screenshot(path=str(OUT/'00-staff-login-ar.png'),full_page=True)
            assert page.locator('html').get_attribute('dir')=='rtl'
            page.locator('#password').fill('<redacted-M09-demo-password>')
            page.locator('#login-form button[type=submit]').click()
            page.locator('button[data-route=cases]').first.wait_for(state='visible')
            page.screenshot(path=str(OUT/'01-briefing-ar.png'),full_page=True)
            page.locator('button[data-route=cases]').first.click()
            page.locator('button[data-case-id="1"]').first.click()
            page.locator('[data-publication-case-id="1"]').wait_for(state='visible')
            page.screenshot(path=str(OUT/'02-case-story-ar.png'),full_page=True)
            page.locator('[data-publication-case-id="1"]').click()
            page.locator('#publication-form [name="summary_ar"]').wait_for(state='visible')
            assert page.get_by_text('للموظفين فقط').is_visible()
            assert page.locator('#pub-publish').is_disabled()
            page.locator('#publication-form [name="summary_ar"]').fill('الطلب قيد المتابعة. يرجى تقديم نسخة أوضح من السجل الأكاديمي.')
            page.locator('#publication-form [name="summary_en"]').fill('Your application is being reviewed. A clearer transcript is needed.')
            page.locator('#pub-save').click()
            page.locator('#pub-preview').wait_for(state='visible')
            expect(page.locator('#pub-preview')).to_be_enabled(timeout=15000)
            assert page.locator('#pub-publish').is_disabled()
            page.locator('#pub-preview').click()
            frame=page.frame_locator('#pub-preview-frame')
            frame.locator('.main-status').wait_for(state='visible')
            page.locator('#pub-reviewed').wait_for(state='visible')
            page.wait_for_function("!document.querySelector('#pub-reviewed').disabled",timeout=10000)
            assert page.locator('#pub-reviewed').is_enabled()
            assert page.locator('#pub-publish').is_disabled()
            assert 'يرجى تقديم نسخة أوضح' in frame.locator('.main-status').inner_text()
            assert frame.locator('html').get_attribute('dir')=='rtl'
            page.screenshot(path=str(OUT/'04-publication-preview-ar.png'),full_page=True)
            page.locator('#pub-reviewed').check()
            assert page.locator('#pub-publish').is_enabled()
            page.locator('#pub-publish').click()
            page.get_by_text('نُشر التحديث للطالب وسُجّل الإصدار.').wait_for()
            page.screenshot(path=str(OUT/'05-published-staff-ar.png'),full_page=True)
            page.locator('[data-language-toggle]').last.click()
            assert page.locator('html').get_attribute('dir')=='ltr'
            assert page.get_by_text('Publication Desk').first.is_visible()
            page.screenshot(path=str(OUT/'06-staff-en.png'),full_page=True)
            assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
            student=browser.new_context(viewport={'width':1366,'height':850})
            s=student.new_page();s.on('pageerror',lambda e:errors.append('student: '+str(e)))
            s.goto(BASE+'/student',wait_until='networkidle')
            s.screenshot(path=str(OUT/'03-student-login-ar.png'),full_page=True)
            assert s.locator('html').get_attribute('dir')=='rtl'
            s.locator('#student-password').fill('<redacted-M09-demo-password>')
            s.locator('#student-login-button').click()
            s.get_by_text('الطلب قيد المتابعة. يرجى تقديم نسخة أوضح من السجل الأكاديمي.').wait_for()
            assert s.get_by_role('heading',name='ما الخطوة التالية؟').is_visible()
            assert not s.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
            s.screenshot(path=str(OUT/'07-student-update-ar.png'),full_page=True)
            s.locator('#language-button').click()
            assert s.locator('html').get_attribute('dir')=='ltr'
            assert s.get_by_text('Your application is being reviewed. A clearer transcript is needed.').is_visible()
            s.screenshot(path=str(OUT/'08-student-update-en.png'),full_page=True)
            s.get_by_role('button',name='Sign out').click()
            expect(s.get_by_role('heading',name='Student sign in')).to_be_visible(timeout=10000)
            mobile=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
            m=mobile.new_page();m.on('pageerror',lambda e:errors.append('mobile: '+str(e)))
            m.goto(BASE+'/student',wait_until='networkidle')
            m.locator('#student-password').fill('<redacted-M09-demo-password>');m.locator('#student-login-button').click()
            m.locator('.main-status').wait_for(state='visible')
            assert m.locator('html').get_attribute('dir')=='rtl'
            assert not m.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
            m.screenshot(path=str(OUT/'09-student-mobile-ar.png'),full_page=True)
            m.locator('#language-button').click()
            assert m.locator('html').get_attribute('dir')=='ltr'
            assert not m.evaluate('document.documentElement.scrollWidth > innerWidth + 2')
            m.screenshot(path=str(OUT/'10-student-mobile-en.png'),full_page=True)
            assert not errors,errors
            print('PASS REAL Chrome: staff Arabic login, draft, preview, publish, student Arabic/English, logout, mobile 390px, no JS exceptions/overflow')
        finally: browser.close()

if __name__=='__main__':run()
