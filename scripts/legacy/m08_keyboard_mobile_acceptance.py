import os  # demo credentials come from the same environment as the server (.env); none are hard-coded
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
BASE='http://127.0.0.1:8010'
OUT=Path(r'<portfolio folder>\05-IntakeFlow-M08-UX\IntakeFlow\screenshots\m08-accessibility')
OUT.mkdir(parents=True,exist_ok=True)
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    desktop=browser.new_context(viewport={'width':1366,'height':850})
    page=desktop.new_page()
    page.on('pageerror',lambda e: errors.append('staff: '+str(e)))
    page.goto(BASE)
    assert page.locator('html').get_attribute('dir')=='rtl'
    page.locator('#password').fill('incorrect-example')
    page.locator('#login-form button[type=submit]').click()
    expect(page.locator('#login-error')).not_to_be_empty(timeout=10000)
    assert page.locator('#username').input_value()=='demo.admin'
    assert page.locator('#password').input_value()=='incorrect-example'
    page.screenshot(path=str(OUT/'01-invalid-staff-login-ar.png'),full_page=True)
    page.locator('#password').fill(os.environ['DEMO_PASSWORD'])
    page.locator('#login-form button[type=submit]').click()
    expect(page.locator('#app-shell')).to_be_visible(timeout=15000)
    page.locator('button[data-route=cases]').first.click()
    item=page.locator('button[data-case-id="2"]').first
    item.click()
    expect(page.locator('#dialog-backdrop')).to_be_visible()
    assert page.evaluate("document.activeElement?.id")=='close-dialog'
    for _ in range(15):
        page.keyboard.press('Tab')
        assert page.evaluate("document.querySelector('#case-dialog').contains(document.activeElement)")
    page.keyboard.press('Escape')
    expect(page.locator('#dialog-backdrop')).to_be_hidden()
    assert page.evaluate("document.activeElement?.getAttribute('data-case-id')")=='2'
    page.locator('[data-language-toggle]').last.click()
    assert page.locator('html').get_attribute('dir')=='ltr'
    page.locator('[data-language-toggle]').last.click()
    assert page.locator('html').get_attribute('dir')=='rtl'
    page.set_viewport_size({'width':768,'height':850})
    assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 2"),'staff overflow at 768'
    page.set_viewport_size({'width':360,'height':800})
    assert not page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 2"),'staff overflow at 360'
    page.screenshot(path=str(OUT/'02-staff-360px-ar.png'),full_page=True)
    mobile=browser.new_context(viewport={'width':360,'height':800},is_mobile=True,has_touch=True)
    student=mobile.new_page()
    student.on('pageerror',lambda e: errors.append('student: '+str(e)))
    student.goto(BASE+'/student')
    student.locator('#student-password').fill('wrong-password')
    student.locator('#student-login-button').click()
    expect(student.locator('#student-login-error')).not_to_be_empty(timeout=10000)
    student.screenshot(path=str(OUT/'03-invalid-student-login-ar.png'),full_page=True)
    student.locator('#student-password').fill(os.environ['DEMO_STUDENT_PASSWORD'])
    student.locator('#student-login-button').click()
    expect(student.locator('main')).to_contain_text('آخر تحديث',timeout=15000)
    assert student.locator('html').get_attribute('dir')=='rtl'
    assert not student.evaluate('document.documentElement.scrollWidth > innerWidth + 2'),'student overflow 360 Arabic'
    student.screenshot(path=str(OUT/'04-student-360px-ar.png'),full_page=True)
    student.locator('#language-button').click()
    assert student.locator('html').get_attribute('dir')=='ltr'
    assert not student.evaluate('document.documentElement.scrollWidth > innerWidth + 2'),'student overflow 360 English'
    student.screenshot(path=str(OUT/'05-student-360px-en.png'),full_page=True)
    assert not errors,errors
    print('PASS keyboard focus trap and return, invalid Arabic logins, staff/student 360px and 768px no horizontal overflow, RTL/LTR, zero JS pageerrors')
    browser.close()
