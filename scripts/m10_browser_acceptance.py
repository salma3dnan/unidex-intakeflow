"""M10 real-browser acceptance (Playwright) against a DISPOSABLE demo server.

It changes data (creates an enquiry, an invitation, a student account and publishes case 1),
so only run it against a fresh demo database:

    DEMO_MODE=true + migrated fresh SQLite, server running, then:
    INTAKEFLOW_BASE_URL=http://127.0.0.1:8008 INTAKEFLOW_DISPOSABLE_BROWSER_DB=1 \
    DEMO_PASSWORD=... DEMO_STUDENT_PASSWORD=... python scripts/m10_browser_acceptance.py

Optional: INTAKEFLOW_CHROME=<path to chrome>, INTAKEFLOW_AXE=<path to axe.min.js> (accessibility audit),
INTAKEFLOW_SCREENSHOT_DIR=<folder>. Prints a JSON summary; exits non-zero on any failure.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

BASE = os.environ['INTAKEFLOW_BASE_URL'].rstrip('/')
if os.getenv('INTAKEFLOW_DISPOSABLE_BROWSER_DB') != '1':
    sys.exit('Refusing to run: set INTAKEFLOW_DISPOSABLE_BROWSER_DB=1 to confirm the server uses a disposable demo database.')
ADMIN_PW = os.environ['DEMO_PASSWORD']
STUDENT_PW = os.environ['DEMO_STUDENT_PASSWORD']
OUT = Path(os.getenv('INTAKEFLOW_SCREENSHOT_DIR', 'm10-screenshots'))
OUT.mkdir(parents=True, exist_ok=True)
AXE = os.getenv('INTAKEFLOW_AXE')
PAGES = ['/', '/universities', '/universities/utm', '/programs', '/english', '/services', '/guide', '/faq', '/contact', '/privacy', '/login', '/register']
WIDTHS = [360, 390, 768, 1366]
results: list[dict] = []
page_errors: list[str] = []
missing: list[str] = []


def check(name: str, fn):
    start = time.time()
    try:
        detail = fn()
        results.append({'check': name, 'ok': True, 'seconds': round(time.time() - start, 2), 'detail': detail})
    except Exception as exc:  # report and continue so one failure does not hide the rest
        results.append({'check': name, 'ok': False, 'seconds': round(time.time() - start, 2), 'detail': f'{type(exc).__name__}: {exc}'[:400]})


def new_page(browser, width=1366, lang='ar', bypass_csp=False):
    # bypass_csp is used only for the axe audit, which injects its own script.
    ctx = browser.new_context(viewport={'width': width, 'height': 900}, bypass_csp=bypass_csp)
    ctx.add_init_script(f"try{{localStorage.setItem('intakeflow.locale','{lang}')}}catch(e){{}}")
    page = ctx.new_page()
    page.on('pageerror', lambda e: page_errors.append(f'{page.url}: {e}'))
    page.on('dialog', lambda d: d.accept())  # Publication Desk asks for explicit confirmation
    page.on('response', lambda r: missing.append(r.url) if r.status == 404 and '/assets/' in r.url else None)
    return ctx, page


def main():
    with sync_playwright() as p:
        kw = {'headless': True}
        if os.getenv('INTAKEFLOW_CHROME'):
            kw['executable_path'] = os.environ['INTAKEFLOW_CHROME']
        if os.name != 'nt':
            kw['args'] = ['--no-sandbox']
        browser = p.chromium.launch(**kw)

        # ------------------------------------------------------------ A. pages x languages x widths
        def responsive():
            checked = 0
            for lang in ('ar', 'en'):
                for width in WIDTHS:
                    ctx, page = new_page(browser, width, lang)
                    for path in PAGES:
                        page.goto(BASE + path, wait_until='networkidle')
                        assert page.locator('html').get_attribute('dir') == ('rtl' if lang == 'ar' else 'ltr'), (path, lang)
                        assert page.locator('h1').count() >= 1, path
                        overflow = page.evaluate('document.documentElement.scrollWidth - window.innerWidth')
                        assert overflow <= 1, f'{path} {lang} {width}px overflows by {overflow}px'
                        broken = page.evaluate("[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.src)")
                        assert not broken, f'broken images on {path}: {broken}'
                        if width in (390, 1366):
                            page.screenshot(path=str(OUT / f"{lang}-{width}-{path.strip('/').replace('/', '_') or 'home'}.png"), full_page=True)
                        checked += 1
                    ctx.close()
            return f'{checked} page renders, no horizontal overflow or broken images'
        check('Public pages render in Arabic RTL and English LTR at 360/390/768/1366', responsive)

        # ------------------------------------------------------------ B. keyboard and mobile navigation
        def keyboard():
            ctx, page = new_page(browser, 390)
            page.goto(BASE + '/', wait_until='networkidle')
            page.keyboard.press('Tab')
            assert page.evaluate('document.activeElement.classList.contains("skip")'), 'first Tab should reach the skip link'
            page.keyboard.press('Enter')
            assert page.evaluate('document.activeElement.id') == 'main'
            menu = page.locator('.menu-btn')
            assert menu.get_attribute('aria-expanded') == 'false'
            menu.click()
            assert menu.get_attribute('aria-expanded') == 'true' and page.locator('#main-nav').is_visible()
            page.keyboard.press('Escape')
            assert menu.get_attribute('aria-expanded') == 'false'
            outline = page.evaluate("(()=>{const b=document.querySelector('.lang-btn');b.focus();return getComputedStyle(b).outlineStyle})()")
            ctx.close()
            return f'skip link, menu toggle/Escape OK; focus outline style={outline}'
        check('Keyboard: skip link, mobile menu, visible focus', keyboard)

        # ------------------------------------------------------------ C. discovery and comparison
        def discovery():
            ctx, page = new_page(browser, 1366)
            page.goto(BASE + '/universities', wait_until='networkidle')
            expect(page.locator('#result-count')).to_contain_text('15')
            page.select_option('#u-type', 'public')
            expect(page.locator('#result-count')).to_contain_text('6')
            assert 'type=public' in page.url
            page.select_option('#u-type', '')
            page.locator('#results input[data-slug]').nth(0).check()
            page.locator('#results input[data-slug]').nth(1).check()
            page.click('#compare-open')
            expect(page.locator('table.compare')).to_be_visible()
            page.locator('.lang-btn').click()
            expect(page.locator('table.compare')).to_contain_text('Official website')
            page.screenshot(path=str(OUT / 'compare-en.png'), full_page=True)
            page.goto(BASE + '/programs?field=computing&level=master', wait_until='networkidle')
            assert page.locator('.option-row').count() > 0
            ctx.close()
            return 'filters update count and URL; comparison table bilingual; study options filter'
        check('University discovery, filters, comparison, study options', discovery)

        # ------------------------------------------------------------ D. enquiry form
        state = {}

        def enquiry():
            ctx, page = new_page(browser, 390)
            page.goto(BASE + '/contact?service=university&institution=utm', wait_until='networkidle')
            page.click('#enquiry-submit')
            assert page.evaluate('document.activeElement.id') == 'error-summary', 'error summary should receive focus'
            assert page.locator('#e-email').is_visible() and page.locator('#f-email').get_attribute('aria-invalid') == 'true'
            page.fill('#f-name', 'سارة اختبار')
            page.fill('#f-email', 'sara.acceptance@example.test')
            page.fill('#f-message', 'أرغب في دراسة الهندسة في ماليزيا العام القادم.')
            page.check('#f-consent')
            page.click('#enquiry-submit')
            expect(page.locator('#enquiry-success')).to_be_visible()
            state['ref'] = page.text_content('#enquiry-ref')
            assert state['ref'].startswith('ENQ-')
            page.screenshot(path=str(OUT / 'enquiry-success-390.png'), full_page=True)
            ctx.close()
            return f"validation focus OK; reference {state['ref']}"
        check('Enquiry form validation and submission (mobile)', enquiry)

        # ------------------------------------------------------------ E. staff triage + invitation
        def staff():
            ctx, page = new_page(browser, 1366)
            page.goto(BASE + '/login', wait_until='networkidle')
            page.fill('#login-identity', 'demo.admin'); page.fill('#login-pass', ADMIN_PW); page.click('#login-submit')
            page.wait_for_url(BASE + '/staff')
            page.locator('.metric-link').click()
            expect(page.locator('.inbox-table')).to_contain_text(state.get('ref', 'ENQ-'))
            page.locator('.inbox-table tbody button').first.click()
            page.select_option('#enq-status', 'contacted'); page.fill('#enq-note', 'Emailed options.')
            page.locator('.enq-actions button[type=submit]').click()
            expect(page.locator('.inbox-flash')).to_be_visible()
            page.fill('#case-program', 'Bachelor of Engineering (to confirm)')
            page.click('#open-case')
            expect(page.locator('.inbox-flash')).to_contain_text('UN-')
            page.click('#issue-invite')
            state['code'] = page.locator('.invite-code').text_content().strip()
            assert state['code'].startswith('UNX-')
            page.screenshot(path=str(OUT / 'staff-invitation.png'), full_page=True)
            state['staff_ctx'] = ctx; state['staff_page'] = page
            return 'enquiry visible, status saved with note, follow-up case opened, personal invitation issued'
        check('Staff enquiry triage and personal invitation', staff)

        # ------------------------------------------------------------ F. invitation registration and pending portal
        def registration():
            ctx, page = new_page(browser, 390)
            page.goto(BASE + '/register', wait_until='networkidle')
            assert page.input_value('#reg-code') == '', 'no shared code may be pre-filled'
            page.fill('#reg-name', 'Sara Acceptance'); page.fill('#reg-email', 'sara.acceptance@example.test')
            page.select_option('#reg-service', 'university')
            page.fill('#reg-password', 'StrongPassw0rdQA'); page.fill('#reg-confirm', 'StrongPassw0rdQA'); page.fill('#reg-code', state['code'])
            page.click('#register-submit'); expect(page.locator('#registration-success')).to_be_visible()
            page.goto(BASE + '/login'); page.fill('#login-identity', 'sara.acceptance@example.test'); page.fill('#login-pass', 'StrongPassw0rdQA'); page.click('#login-submit')
            page.wait_for_url(BASE + '/student')
            expect(page.locator('.journey-status')).to_contain_text('قيد المراجعة')
            for path in ('/api/staff/enquiries', '/api/briefing', '/api/cases/1'):
                assert page.request.get(BASE + path).status == 401, path
            page.screenshot(path=str(OUT / 'student-pending-390.png'), full_page=True)
            ctx.close()
            return 'invitation consumed; pending status shown; staff APIs refused for student session'
        check('Invitation registration, pending student portal, role separation', registration)

        # ------------------------------------------------------------ G. M09 publication workflow
        def publication():
            page = state['staff_page']
            page.goto(BASE + '/staff', wait_until='networkidle')
            page.locator('button[data-route=cases]').first.click()
            page.locator('button[data-case-id="1"]').first.click()
            page.locator('[data-publication-case-id="1"]').click()
            page.locator('#publication-form [name="summary_ar"]').fill('الطلب قيد المتابعة. يرجى تقديم نسخة أوضح من السجل الأكاديمي.')
            page.locator('#publication-form [name="summary_en"]').fill('Your application is being reviewed. A clearer transcript is needed.')
            page.locator('#pub-save').click()
            expect(page.locator('#pub-preview')).to_be_enabled(timeout=15000)
            assert page.locator('#pub-publish').is_disabled()
            page.locator('#pub-preview').click()
            page.frame_locator('#pub-preview-frame').locator('.main-status').wait_for(state='visible')
            page.wait_for_function("!document.querySelector('#pub-reviewed').disabled", timeout=10000)
            page.locator('#pub-reviewed').check(); page.locator('#pub-publish').click()
            page.get_by_text('نُشر التحديث للطالب وسُجّل الإصدار.').wait_for()
            state['staff_ctx'].close()
            ctx, s = new_page(browser, 1366)
            s.goto(BASE + '/login'); s.fill('#login-identity', 'demo.student1'); s.fill('#login-pass', STUDENT_PW); s.click('#login-submit')
            s.wait_for_url(BASE + '/student')
            expect(s.locator('#student-content')).to_contain_text('يرجى تقديم نسخة أوضح')
            expect(s.locator('.journey-status')).to_contain_text('بانتظار معلومات منك')
            s.screenshot(path=str(OUT / 'student-published.png'), full_page=True)
            ctx.close()
            return 'draft → exact preview → review tick → publish; student sees released update'
        check('M09 publication desk workflow end to end', publication)

        # ------------------------------------------------------------ H. accessibility audit (axe-core)
        if AXE and Path(AXE).is_file():
            source = Path(AXE).read_text(encoding='utf-8')

            def axe():
                summary = {}
                serious = []
                for lang in ('ar', 'en'):
                    ctx, page = new_page(browser, 1366, lang, bypass_csp=True)
                    for path in PAGES:
                        page.goto(BASE + path, wait_until='networkidle')
                        page.add_script_tag(content=source)
                        res = page.evaluate("async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}});return r.violations.map(v=>({id:v.id,impact:v.impact,n:v.nodes.length}))}")
                        summary[f'{lang}{path}'] = res
                        serious += [f'{lang}{path}:{v["id"]}({v["impact"]})' for v in res if v['impact'] in ('serious', 'critical')]
                    ctx.close()
                (OUT / 'axe-results.json').write_text(json.dumps(summary, indent=1), encoding='utf-8')
                assert not serious, 'serious/critical violations: ' + ', '.join(serious)
                minor = sum(len(v) for v in summary.values())
                return f'{len(summary)} page audits, no serious or critical WCAG 2.1 A/AA violations ({minor} minor/moderate rule hits; see axe-results.json)'
            check('Automated accessibility audit (axe-core, WCAG 2.1 A/AA)', axe)
        else:
            results.append({'check': 'Automated accessibility audit (axe-core)', 'ok': None, 'detail': 'NOT RUN: set INTAKEFLOW_AXE to axe.min.js'})

        browser.close()
    results.append({'check': 'No uncaught JavaScript errors', 'ok': not page_errors, 'detail': page_errors[:10]})
    results.append({'check': 'No missing static assets', 'ok': not missing, 'detail': sorted(set(missing))[:10]})
    print(json.dumps(results, ensure_ascii=False, indent=1))
    (OUT / 'acceptance-results.json').write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding='utf-8')
    failed = [r for r in results if r['ok'] is False]
    print(f"\n{sum(1 for r in results if r['ok'])} passed, {len(failed)} failed, {sum(1 for r in results if r['ok'] is None)} not run")
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
