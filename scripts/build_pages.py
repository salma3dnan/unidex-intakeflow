#!/usr/bin/env python3
"""Generate the UNidex public pages (M10).

Every visible string is written once as t(key, arabic, english). The script writes:
  * frontend/<page>.html  - Arabic-first HTML (works without JavaScript; good for SEO)
  * frontend/site/strings.js - the English dictionary used by site.js for the language switch

Run from the project root after editing copy:  python scripts/build_pages.py
"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONT = ROOT / 'frontend'
EN: dict[str, str] = {}
AR: dict[str, str] = {}
LOGO = '/assets/brand/UNidex_official_logo_user_supplied.jpg'
MASCOT = '/assets/brand/UNidex_mascot_user_supplied.jpg'


def t(key: str, ar: str, en: str, tag: str = 'span', attrs: str = '') -> str:
    if key in EN and (EN[key] != en or AR[key] != ar):
        raise SystemExit(f'Duplicate key with different text: {key}')
    EN[key], AR[key] = en, ar
    return f'<{tag} data-i18n="{key}"{(" " + attrs) if attrs else ""}>{html.escape(ar)}</{tag}>'


def s(key: str, ar: str, en: str) -> str:
    """Register a string for attributes / JS without emitting markup; returns escaped Arabic."""
    if key in EN and (EN[key] != en or AR[key] != ar):
        raise SystemExit(f'Duplicate key with different text: {key}')
    EN[key], AR[key] = en, ar
    return html.escape(ar)


NAV = [
    ('/universities', 'navUni', 'الجامعات', 'Universities'),
    ('/programmes', 'navPrograms', 'البرامج والرسوم', 'Programmes & fees'),
    ('/eligibility', 'navElig', 'ماذا يناسبني؟', 'What fits me?'),
    ('/english', 'navEnglish', 'معاهد اللغة', 'English courses'),
    ('/services', 'navServices', 'خدماتنا', 'Services'),
    ('/guide', 'navGuide', 'الدراسة في ماليزيا', 'Study in Malaysia'),
    ('/faq', 'navFaq', 'الأسئلة الشائعة', 'FAQ'),
]


def header(active: str) -> str:
    items = ''.join(
        f'<li><a href="{href}"{" aria-current=\"page\"" if href == active else ""}>{t(k, ar, en)}</a></li>' for href, k, ar, en in NAV)
    return f'''<a class="skip" href="#main">{t("skip", "تجاوز إلى المحتوى", "Skip to content")}</a>
<div class="env-banner" id="env-banner" hidden>{t("envBanner", "بيئة عرض تجريبية: البيانات وهمية، فلا ترسل معلومات حقيقية.", "Demonstration environment: data is fictional, so please do not submit real information.")}</div>
<header class="site-header"><div class="wrap">
<a class="brand" href="/" aria-label="{s("homeLabel", "UNidex – الصفحة الرئيسية", "UNidex – home")}" data-i18n-attr="aria-label:homeLabel"><img src="{LOGO}" alt="UNidex" width="828" height="478"></a>
<nav class="main-nav" id="main-nav" aria-label="{s("navLabel", "القائمة الرئيسية", "Main menu")}" data-i18n-attr="aria-label:navLabel"><ul>{items}<li class="nav-contact"><a href="/contact"{" aria-current=\"page\"" if active == "/contact" else ""}>{t("navContact", "تواصل معنا", "Contact")}</a></li></ul></nav>
<div class="head-actions"><a class="signin-link" href="/login">{t("signIn", "تسجيل الدخول", "Sign in")}</a><button class="lang-btn" type="button" data-lang-switch lang="en">English</button><button class="menu-btn" type="button" aria-expanded="false" aria-controls="main-nav"><span class="bars" aria-hidden="true"></span>{t("menu", "القائمة", "Menu")}</button></div>
</div></header>'''


CONTACT_EMAIL = 'unidexadmissions@gmail.com'
CONTACT_PHONE = '+60 11-2886 1340'
CONTACT_TEL = '+601128861340'
WA_BASE = 'https://wa.me/601128861340'
WA_AR = 'مرحبًا UNidex، أود الاستفسار عن الدراسة في ماليزيا.'
WA_EN = "Hello UNidex, I'd like to ask about studying in Malaysia."
WA_ICON = '<svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3Z"/></svg>'


def wa_link(cls: str, inner: str, label_key: str, label_ar: str, label_en: str) -> str:
    from urllib.parse import quote
    return (f'<a class="{cls}" data-wa href="{WA_BASE}?text={quote(WA_AR)}" target="_blank" rel="noopener" '
            f'aria-label="{s(label_key, label_ar, label_en)}" data-i18n-attr="aria-label:{label_key}">{inner}</a>')


def contact_list() -> str:
    return (f'<ul class="contact-list">'
            f'<li><span class="k">{t("cEmailL", "البريد الإلكتروني", "Email")}</span> <a class="ltr" href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></li>'
            f'<li><span class="k">{t("cPhoneL", "الهاتف", "Phone")}</span> <a class="ltr" href="tel:{CONTACT_TEL}">{CONTACT_PHONE}</a></li>'
            f'<li><span class="k">{t("cWaL", "واتساب", "WhatsApp")}</span> {wa_link("wa-inline ltr", CONTACT_PHONE, "waAria", "راسل فريق القبول في UNidex عبر واتساب", "Message the UNidex admissions team on WhatsApp")}</li></ul>')


def footer() -> str:
    col = lambda key, ar, en, links: f'<div><h2>{t(key, ar, en)}</h2><ul>' + ''.join(f'<li><a href="{h}">{t(k, a, e)}</a></li>' for h, k, a, e in links) + '</ul></div>'
    return f'''<footer class="site-footer"><div class="wrap"><div class="foot-grid">
<div class="foot-brand"><img src="{LOGO}" alt="UNidex" width="828" height="478" loading="lazy">{t("footAbout", "UNidex استشارات تعليمية للطلاب من السعودية ودول الخليج الراغبين في الدراسة في ماليزيا.", "UNidex is an education consultancy for students from Saudi Arabia and the Gulf who want to study in Malaysia.", "p")}</div>
{col("footExplore", "استكشف", "Explore", [("/directory", "fDirectory", "دليل المؤسسات", "Institution directory"), ("/universities", "fUni", "الجامعات", "Universities"), ("/programmes", "fPrograms", "البرامج والرسوم", "Programmes & fees"), ("/compare", "fCompare", "المقارنة", "Compare"), ("/fees", "fFees", "مقارنة الرسوم", "Tuition comparison"), ("/intakes", "fIntakes", "مواعيد القبول", "Intake calendar"), ("/scholarships", "fSchol", "المنح", "Scholarships"), ("/saved", "fSaved", "المحفوظات", "Saved"), ("/english", "fEnglish", "معاهد اللغة الإنجليزية", "English courses")])}
{col("footHelp", "المساعدة", "Help", [("/services", "fServices", "خدماتنا", "Our services"), ("/guide", "fGuide", "دليل الدراسة في ماليزيا", "Study in Malaysia guide"), ("/faq", "fFaq", "الأسئلة الشائعة", "FAQ"), ("/contact", "fContact", "أرسل استفسارًا", "Send an enquiry")])}
<div><h2>{t("footContact", "تواصل معنا", "Contact us")}</h2>{contact_list()}</div>
{col("footAccount", "حسابك", "Your account", [("/login", "fLogin", "تسجيل الدخول", "Sign in"), ("/register", "fRegister", "إنشاء حساب بدعوة", "Create an account (by invitation)"), ("/privacy", "fPrivacy", "إشعار الخصوصية", "Privacy notice")])}
</div><div class="foot-legal">{t("footDisclaimer", "UNidex تقدم الإرشاد. قرارات القبول تتخذها المؤسسات التعليمية، وقرارات التأشيرة تتخذها الجهات الماليزية المختصة.", "UNidex provides guidance. Admission decisions are made by institutions; visa decisions are made by the Malaysian authorities.")}<span>© <span data-year>2026</span> UNidex</span></div></div></footer>'''


def page(path: str, file: str, title_key: str, title_ar: str, title_en: str, desc_key: str, desc_ar: str, desc_en: str,
         body: str, active: str = '', body_attr: str = '', extra_head: str = '') -> None:
    s(title_key, title_ar, title_en)
    s(desc_key, desc_ar, desc_en)
    doc = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title data-i18n-title="{title_key}">{html.escape(title_ar)}</title>
<meta name="description" content="{html.escape(desc_ar)}" data-i18n-attr="content:{desc_key}">
<meta name="theme-color" content="#00468B">
<meta property="og:title" content="{html.escape(title_ar)}">
<meta property="og:description" content="{html.escape(desc_ar)}">
<meta property="og:type" content="website">
<meta property="og:image" content="{LOGO}">
<link rel="icon" href="{LOGO}">
<link rel="preload" href="/assets/fonts/tajawal-arabic-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site/site.css">{extra_head}
<script src="/assets/site/strings.js" defer></script>
<script src="/assets/site/site.js" defer></script>
</head>
<body{body_attr}>
{header(active)}
<main id="main" tabindex="-1">
{body}
</main>
{footer()}
{wa_link("wa-float", WA_ICON + '<span class="wa-text">' + t("waFloat", "واتساب", "WhatsApp") + '</span>', "waAria", "راسل فريق القبول في UNidex عبر واتساب", "Message the UNidex admissions team on WhatsApp")}
</body>
</html>
'''
    (FRONT / file).write_text(doc, encoding='utf-8')


def ask_cta() -> str:
    return f'''<section class="section blue"><div class="wrap cta-band"><div>{t("ctaTitle", "أخبرنا ماذا تريد أن تدرس.", "Tell us what you want to study.", "h2")}{t("ctaText", "أرسل استفسارك وسيتواصل معك فريق UNidex عبر البريد الإلكتروني لتحديد الخطوة التالية.", "Send an enquiry and the UNidex team will contact you by email to agree your next step.", "p")}</div><a class="btn btn-gold" href="/contact">{t("ctaBtn", "أرسل استفسارك", "Send an enquiry")}</a></div></section>'''


SERVICES = [
    ('university', 'svcUni', 'اختيار الجامعة والتخصص', 'University and programme choice',
     'نساعدك على مقارنة الجامعات والتخصصات المناسبة لهدفك ومؤهلك.', 'We help you compare universities and study options that fit your goal and qualifications.'),
    ('english', 'svcEng', 'معاهد اللغة الإنجليزية', 'English language courses',
     'إذا احتجت لتطوير لغتك قبل الجامعة، نوضح خيارات المعاهد ومتطلباتها.', 'If you need stronger English before university, we explain institute options and requirements.'),
    ('summer', 'svcSummer', 'البرامج الصيفية', 'Summer programmes',
     'برامج قصيرة للغة أو الاستكشاف، بحسب ما يتوفر لدى المؤسسات.', 'Short language or discovery programmes, depending on what institutions offer.'),
    ('application', 'svcApply', 'تجهيز طلب القبول', 'Application preparation',
     'قائمة واضحة بالمستندات، ومراجعة اكتمالها قبل تقديمها للمؤسسة.', 'A clear document checklist and a completeness check before you submit to the institution.'),
    ('visa', 'svcVisa', 'الإرشاد في إجراءات التأشيرة', 'Visa-process guidance',
     'نشرح خطوات تصريح الطالب ومتطلباته. القرار للجهات الماليزية.', 'We explain student-pass steps and requirements. The decision is made by the Malaysian authorities.'),
    ('arrival', 'svcArrival', 'الاستقبال والسكن', 'Airport reception and accommodation',
     'ترتيب الاستقبال في المطار والمساعدة في إيجاد سكن مناسب.', 'Arranging airport reception and helping you find suitable accommodation.'),
]


def build_home():
    tiles = ''.join(f'<a class="service-tile" href="/services#{sid}"><span class="num ltr">0{i}</span>{t(k + "T", at, et, "h3")}{t(k + "D", ad, ed, "p")}</a>'
                    for i, (sid, k, at, et, ad, ed) in enumerate(SERVICES, 1))
    steps = [('jAsk', 'اسأل', 'Ask', 'أرسل استفسارك وأخبرنا بهدفك ومؤهلك.', 'Send an enquiry with your goal and qualifications.'),
             ('jPlan', 'خطّط', 'Plan', 'نقترح خيارات مناسبة ونتفق معك على الخطوات.', 'We suggest suitable options and agree the steps with you.'),
             ('jApply', 'جهّز طلبك', 'Prepare', 'نراجع مستنداتك قبل تقديمها للمؤسسة.', 'We check your documents before you submit to the institution.'),
             ('jVisa', 'استعد للسفر', 'Get ready', 'نرشدك في إجراءات التأشيرة وما قبل السفر.', 'We guide you through visa steps and pre-departure.'),
             ('jArrive', 'الوصول', 'Arrive', 'استقبال في المطار ومساعدة في السكن والبداية.', 'Airport reception, accommodation and a smooth start.')]
    journey = ''.join(f'<li><span class="step ltr">0{i}</span>{t(k, a, e, "h3")}{t(k + "D", ad, ed, "p")}</li>' for i, (k, a, e, ad, ed) in enumerate(steps, 1))
    body = f'''<section class="hero"><div class="wrap">
<div class="hero-copy">{t("heroEyebrow", "للطلاب من السعودية ودول الخليج", "For students from Saudi Arabia and the Gulf", "span", 'class="eyebrow"')}
{t("heroTitle", "ادرس في ماليزيا بخطة واضحة، من أول سؤال حتى وصولك.", "Study in Malaysia with a clear plan, from your first question to your arrival.", "h1")}
{t("heroLead", "تساعدك UNidex على اختيار الجامعة أو معهد اللغة المناسب في ماليزيا، وتجهيز طلبك، والاستعداد للسفر والوصول.", "UNidex helps you choose the right university or English course in Malaysia, prepare your application, and get ready to travel and arrive.", "p", 'class="lead"')}
<div class="hero-actions"><a class="btn btn-primary" href="/contact">{t("heroAsk", "ابدأ رحلتك مع UNidex", "Start your journey with UNidex")}</a><a class="btn btn-secondary" href="/universities">{t("heroExplore", "تصفّح الجامعات", "Explore universities")}</a></div>
<form class="hero-search" action="/universities" method="get" role="search"><label class="visually-hidden" for="hero-q">{t("heroSearchLabel", "ابحث عن جامعة أو مدينة", "Search for a university or city")}</label><input id="hero-q" name="q" type="search" maxlength="80" placeholder="{s("heroSearchPh", "ابحث عن جامعة أو مدينة، مثل: كوالالمبور", "Search a university or city, e.g. Kuala Lumpur")}" data-i18n-attr="placeholder:heroSearchPh"><button type="submit">{t("heroSearchBtn", "بحث", "Search")}</button></form>
{t("heroNote", "إرسال استفسار لا يعني تقديم طلب إلى جامعة أو جهة تأشيرات.", "Sending an enquiry does not submit an application to a university or visa authority.", "p", 'class="hero-note"')}
</div><div class="hero-mascot"><img src="{MASCOT}" alt="" width="720" height="862"></div></div></section>
<figure class="city-band" data-photo="hero">{t("cityCaption", "كوالالمبور، ماليزيا", "Kuala Lumpur, Malaysia", "figcaption")}</figure>
<section class="section"><div class="wrap"><div class="section-head"><div>{t("svcEyebrow", "كيف نساعدك", "How we help", "span", 'class="eyebrow"')}{t("svcTitle", "خدمات تغطي رحلتك الدراسية كاملة", "Support for every step of your study journey", "h2")}</div>{t("svcIntro", "اختر ما تحتاجه الآن؛ يمكنك البدء بخدمة واحدة والإضافة لاحقًا.", "Choose what you need now; start with one service and add more later.", "p")}</div>
<div class="grid grid-3">{tiles}</div><p style="margin-top:22px"><a class="text-link" href="/services">{t("svcAll", "تفاصيل كل خدمة", "Details of every service")}</a></p></div></section>
<section class="section tint"><div class="wrap"><div class="section-head"><div>{t("exEyebrow", "ابدأ البحث", "Start exploring", "span", 'class="eyebrow"')}{t("exTitle", "اعثر على خيارك المناسب", "Find the option that fits you", "h2")}</div></div>
<div class="grid grid-3">
<a class="entry-card" href="/universities"><div class="photo-slot" data-photo="campus"></div><div class="body">{t("exUniT", "الجامعات", "Universities", "h3")}<span class="count-pill ltr" data-count="institutions" hidden></span>{t("exUniD", "جامعات حكومية وخاصة وفروع لجامعات دولية، مع مقارنة سهلة.", "Public, private and international branch campuses, with easy comparison.", "p")}</div><div class="foot">{t("exUniF", "تصفّح الجامعات", "Browse universities")}</div></a>
<a class="entry-card" href="/programs"><div class="photo-slot" data-photo="classroom"></div><div class="body">{t("exProgT", "التخصصات", "Study options", "h3")}{t("exProgD", "ابحث حسب مجال الدراسة والمستوى والمدينة.", "Search by study area, level and city.", "p")}</div><div class="foot">{t("exProgF", "ابحث في التخصصات", "Search study options")}</div></a>
<a class="entry-card" href="/english"><div class="photo-slot" data-photo="language"></div><div class="body">{t("exEngT", "معاهد اللغة الإنجليزية", "English language centres", "h3")}<span class="count-pill ltr" data-count="language_centres" hidden></span>{t("exEngD", "ابدأ بتقوية لغتك قبل الجامعة إذا احتجت لذلك.", "Strengthen your English before university if you need to.", "p")}</div><div class="foot">{t("exEngF", "تصفّح المعاهد", "Browse English centres")}</div></a>
</div></div></section>
<section class="section"><div class="wrap"><div class="section-head"><div>{t("jEyebrow", "رحلتك", "Your journey", "span", 'class="eyebrow"')}{t("jTitle", "خمس خطوات واضحة", "Five clear steps", "h2")}</div><a class="text-link" href="/guide">{t("jGuide", "اقرأ الدليل الكامل", "Read the full guide")}</a></div><ol class="journey">{journey}</ol></div></section>
<section class="section tint"><div class="wrap split"><div>{t("trustEyebrow", "بوضوح", "Clear about our role", "span", 'class="eyebrow"')}{t("trustTitle", "ما الذي تقوم به UNidex، وما الذي لا تقوم به", "What UNidex does, and what it does not do", "h2")}{t("trustLead", "نريدك أن تعرف من يتخذ كل قرار في رحلتك.", "We want you to know who makes each decision in your journey.", "p", 'class="lead"')}</div>
<div><ul class="checklist">{t("tDo1", "نشرح الخيارات المتاحة ونساعدك على المقارنة بينها.", "We explain your options and help you compare them.", "li")}{t("tDo2", "نراجع اكتمال مستنداتك قبل التقديم.", "We check your documents are complete before you apply.", "li")}{t("tDo3", "نوضح لك حالة ملفك وما المطلوب منك في بوابة الطالب.", "We show your file status and what you need to do in the student portal.", "li")}</ul>
<ul class="checklist cross">{t("tDont1", "لا نتخذ قرارات القبول؛ هذه قرارات الجامعات والمعاهد.", "We do not make admission decisions; institutions do.", "li")}{t("tDont2", "لا نصدر التأشيرات؛ هذا قرار الجهات الماليزية المختصة.", "We do not issue visas; the Malaysian authorities do.", "li")}{t("tDont3", "لا نطلب مستندات شخصية عبر نموذج الاستفسار العام.", "We never ask for personal documents through the public enquiry form.", "li")}</ul></div></div></section>
{ask_cta()}'''
    page('/', 'unidex-welcome.html', 'tHome', 'UNidex | الدراسة في ماليزيا بخطة واضحة', 'UNidex | Study in Malaysia with a clear plan',
         'dHome', 'UNidex تساعد طلاب السعودية والخليج على اختيار الجامعة أو معهد اللغة في ماليزيا وتجهيز الطلب والاستعداد للوصول.',
         'UNidex helps students from Saudi Arabia and the Gulf choose a university or English course in Malaysia, prepare applications and get ready to arrive.',
         body, '/', ' data-page="home"')


def filter_bar(prefix: str, with_type=True, with_level=True, with_field=True, course=False) -> str:
    parts = [f'<div class="search"><label for="{prefix}-q">{t("fSearch", "بحث", "Search")}</label><input id="{prefix}-q" name="q" type="search" maxlength="80" autocomplete="off" placeholder="{s("fSearchPh", "اسم المؤسسة أو المدينة", "Institution or city name")}" data-i18n-attr="placeholder:fSearchPh"></div>']
    if with_type:
        parts.append(f'<div><label for="{prefix}-type">{t("fType", "نوع المؤسسة", "Institution type")}</label><select id="{prefix}-type" name="type" data-facet="types">{t("fAny", "الكل", "Any", "option", 'value=""')}</select></div>')
    parts.append(f'<div><label for="{prefix}-state">{t("fState", "الولاية / المدينة", "State / city")}</label><select id="{prefix}-state" name="state" data-facet="states">{t("fAny", "الكل", "Any", "option", 'value=""')}</select></div>')
    if with_level:
        parts.append(f'<div><label for="{prefix}-level">{t("fLevel", "المستوى الدراسي", "Study level")}</label><select id="{prefix}-level" name="level" data-facet="levels">{t("fAny", "الكل", "Any", "option", 'value=""')}</select></div>')
    if with_field:
        parts.append(f'<div><label for="{prefix}-field">{t("fField", "مجال الدراسة", "Study area")}</label><select id="{prefix}-field" name="field" data-facet="fields">{t("fAny", "الكل", "Any", "option", 'value=""')}</select></div>')
    if course:
        parts.append(f'<div><label for="{prefix}-course">{t("fCourse", "نوع الدورة", "Course type")}</label><select id="{prefix}-course" name="course_type" data-facet="course_types">{t("fAny", "الكل", "Any", "option", 'value=""')}</select></div>')
    parts.append(f'<div><button type="reset" class="btn btn-secondary btn-small reset">{t("fReset", "مسح الفلاتر", "Clear filters")}</button></div>')
    return f'<form class="filters" id="filters" role="search" aria-label="{s("fLabel", "تصفية النتائج", "Filter results")}" data-i18n-attr="aria-label:fLabel">' + ''.join(parts) + '</form>'


def results_shell(empty_key, empty_ar, empty_en):
    return f'''<div class="result-bar"><p class="result-count" id="result-count" role="status" aria-live="polite"></p><p class="catalog-note" id="catalog-note"></p></div>
<div id="results" aria-busy="true"><div class="loading-state">{t("loading", "جارٍ التحميل…", "Loading…")}</div></div>
<template id="empty-tpl"><div class="empty-state">{t(empty_key, empty_ar, empty_en, "p")}<button type="button" class="btn btn-secondary btn-small" data-reset>{t("fReset2", "مسح الفلاتر", "Clear filters")}</button></div></template>
<template id="error-tpl"><div class="error-state">{t("loadError", "تعذّر تحميل النتائج. تحقق من اتصالك وحاول مرة أخرى.", "Results could not be loaded. Check your connection and try again.", "p")}<button type="button" class="btn btn-secondary btn-small" data-retry>{t("retry", "إعادة المحاولة", "Try again")}</button></div></template>'''


def build_universities():
    body = f'''<section class="page-hero"><div class="wrap">{t("uEyebrow", "اكتشف", "Discover", "span", 'class="eyebrow"')}{t("uTitle", "الجامعات في ماليزيا", "Universities in Malaysia", "h1")}{t("uLead", "قارن بين الجامعات الحكومية والخاصة وفروع الجامعات الدولية حسب المدينة والمستوى ومجال الدراسة.", "Compare public, private and international branch campuses by city, level and study area.", "p", 'class="lead"')}<p><a class="btn btn-secondary btn-small" href="/directory">{t("uDirLink", "الدليل الكامل لجميع المؤسسات المسجلة", "Full directory of all registered institutions")}</a></p></div></section>
<section class="section" style="padding-top:0"><div class="wrap">{filter_bar("u")}{results_shell("uEmpty", "لا توجد جامعات تطابق هذه الفلاتر.", "No universities match these filters.")}
<section id="compare-section" hidden aria-labelledby="compare-title"><h2 id="compare-title" tabindex="-1">{t("cmpTitle", "مقارنة الجامعات", "University comparison")}</h2><div class="compare-table-wrap" id="compare-table"></div></section>
</div></section>
<div class="compare-tray" id="compare-tray" hidden><div class="wrap"><span id="compare-status" role="status" aria-live="polite"></span><span><button type="button" class="btn btn-gold btn-small" id="compare-open">{t("cmpOpen", "اعرض المقارنة", "Show comparison")}</button> <button type="button" class="btn btn-secondary btn-small" id="compare-clear">{t("cmpClear", "إلغاء الاختيار", "Clear selection")}</button></span></div></div>
{ask_cta()}'''
    page('/universities', 'universities.html', 'tUni', 'الجامعات في ماليزيا | UNidex', 'Universities in Malaysia | UNidex', 'dUni',
         'ابحث وقارن بين جامعات ماليزيا الحكومية والخاصة وفروع الجامعات الدولية حسب المدينة والمستوى والتخصص.',
         'Search and compare Malaysian public and private universities and international branch campuses by city, level and study area.',
         body, '/universities', ' data-page="universities"')


def build_directory():
    body = f'''<section class="page-hero"><div class="wrap">{t("dEyebrow", "دليل رسمي", "Official directory", "span", 'class="eyebrow"')}{t("dTitle", "دليل مؤسسات التعليم العالي في ماليزيا", "Directory of Malaysian higher-education institutions", "h1")}{t("dLead", "الجامعات الحكومية والخاصة وفروع الجامعات الأجنبية والكليات والبوليتكنك وكليات المجتمع، من القوائم الرسمية مع مصدر وتاريخ تحقق لكل مؤسسة.", "Public and private universities, foreign branch campuses, colleges, polytechnics and community colleges, taken from official lists with a source and verification date for every institution.", "p", 'class="lead"')}</div></section>
<section class="section" style="padding-top:0"><div class="wrap">
<div class="ask-box" id="ask-box">{t("askT", "اسأل عن مؤسسة", "Ask about an institution", "h2")}{t("askD", "مساعد يجيب فقط من البيانات المؤكدة في هذا الدليل، مع المصادر. لا تكتب بيانات شخصية.", "An assistant that answers only from the verified data in this directory, with sources. Do not include personal details.", "p", 'class="meta"')}
<form id="ask-form" class="ask-form"><label for="ask-q" class="visually-hidden">{t("askLabel", "سؤالك", "Your question")}</label><input id="ask-q" name="q" type="text" minlength="3" maxlength="300" required autocomplete="off" placeholder="{s("askPh", "مثال: ما الموقع الرسمي لجامعة UTM؟", "e.g. What is UTM's official website?")}" data-i18n-attr="placeholder:askPh"><button type="submit" class="btn btn-primary btn-small">{t("askBtn", "اسأل", "Ask")}</button></form>
<div id="ask-out" aria-live="polite"></div></div>
<form class="filters" id="filters" role="search" aria-label="{s("fLabel", "تصفية النتائج", "Filter results")}" data-i18n-attr="aria-label:fLabel">
<div class="search"><label for="d-q">{t("fSearch", "بحث", "Search")}</label><input id="d-q" name="q" type="search" maxlength="80" autocomplete="off" placeholder="{s("dSearchPh", "اسم المؤسسة أو المدينة", "Institution or city name")}" data-i18n-attr="placeholder:dSearchPh"></div>
<div><label for="d-category">{t("dCategory", "نوع المؤسسة", "Institution type")}</label><select id="d-category" name="category" data-facet="categories">{t("fAny", "الكل", "Any", "option", 'value=""')}</select></div>
<div><label for="d-state">{t("dState", "الولاية", "State")}</label><select id="d-state" name="state" data-facet="states">{t("fAny", "الكل", "Any", "option", 'value=""')}</select></div>
<div><label for="d-intl">{t("dIntl", "قبول الطلاب الدوليين", "International students")}</label><select id="d-intl" name="international" data-facet="international">{t("fAny", "الكل", "Any", "option", 'value=""')}</select></div>
<div><button type="reset" class="btn btn-secondary btn-small reset">{t("fReset", "مسح الفلاتر", "Clear filters")}</button></div></form>
{results_shell("dEmpty", "لا توجد مؤسسات تطابق هذه الفلاتر.", "No institutions match these filters.")}
<p class="dir-more"><button type="button" class="btn btn-secondary" id="dir-more" hidden>{t("dirMore2", "عرض المزيد", "Show more")}</button></p>
</div></section>
{ask_cta()}'''
    page('/directory', 'directory.html', 'tDir', 'دليل مؤسسات التعليم العالي في ماليزيا | UNidex', 'Malaysian higher-education directory | UNidex', 'dDir',
         'دليل رسمي للجامعات والكليات والبوليتكنك وكليات المجتمع في ماليزيا، مع مصدر وتاريخ تحقق لكل مؤسسة.',
         'Official directory of Malaysian universities, colleges, polytechnics and community colleges, with a source and verification date for each.',
         body, '/directory', ' data-page="directory"')


def tools_strip() -> str:
    links = [("/programmes", "tsProg", "البحث في البرامج", "Programme search"), ("/compare", "tsCmp", "المقارنة", "Compare"),
             ("/fees", "tsFees", "مقارنة الرسوم", "Tuition comparison"), ("/intakes", "tsInt", "مواعيد القبول", "Intake calendar"),
             ("/scholarships", "tsSch", "المنح", "Scholarships"), ("/eligibility", "tsElig", "ماذا يناسبني؟", "What fits me?"),
             ("/saved", "tsSaved", "المحفوظات", "Saved")]
    return '<nav class="tools-strip" aria-label="' + s("tsLabel", "أدوات الدراسة", "Study tools") + '" data-i18n-attr="aria-label:tsLabel">' + ''.join(
        f'<a href="{h}">{t(k, a, e)}</a>' for h, k, a, e in links) + '</nav>'


def hero(eyebrow, title, lead, keys):
    keys = ['hx_' + k for k in keys]
    return ('<section class="page-hero"><div class="wrap">' + t(keys[0], eyebrow[0], eyebrow[1], "span", 'class="eyebrow"')
            + t(keys[1], title[0], title[1], "h1") + t(keys[2], lead[0], lead[1], "p", 'class="lead"') + tools_strip() + '</div></section>')


def st_select(idk):
    return (f'<div><label for="{idk}">' + t("pgSt", "أنا طالب", "I am a") + f'</label><select id="{idk}" name="student_type">'
            + t("stIntl", "دولي", "International student", "option", 'value="international"') + t("stLocal", "ماليزي", "Malaysian student", "option", 'value="local"') + '</select></div>')


def facet_select(idk, name, key, ar, en):
    return f'<div><label for="{idk}">' + t(key, ar, en) + f'</label><select id="{idk}" name="{name}" data-facet="{name}s">' + t("fAny", "الكل", "Any", "option", 'value=""') + '</select></div>'


def build_programmes():
    body = hero(("البرامج", "Programmes"), ("البرامج الدراسية والرسوم", "Programmes and tuition fees"),
                ("ابحث في البرامج المنقولة من صفحات ووثائق المؤسسات الرسمية. كل رسم يظهر بأساسه (سنوي، فصلي، إجمالي) ونوع الطالب، مع المصدر وتاريخ التحقق.",
                 "Search programmes taken from official institution pages and documents. Every fee shows its basis (annual, per semester, total) and student type, with the source and verification date."),
                ("pgEy", "pgTitle", "pgLead"))
    body += ('<section class="section" style="padding-top:0"><div class="wrap"><form class="filters" id="filters" role="search" aria-label="' + s("fLabel", "تصفية النتائج", "Filter results")
             + '" data-i18n-attr="aria-label:fLabel"><div class="search"><label for="p-q">' + t("fSearch", "بحث", "Search")
             + '</label><input id="p-q" name="q" type="search" maxlength="80" autocomplete="off" placeholder="' + s("pgPh", "اسم البرنامج أو الجامعة", "Programme or university name") + '" data-i18n-attr="placeholder:pgPh"></div>'
             + facet_select("p-level", "level", "pgLevel", "المستوى", "Level") + facet_select("p-field", "field", "pgField", "المجال", "Field")
             + '<div><label for="p-inst">' + t("pgInst", "المؤسسة", "Institution") + '</label><select id="p-inst" name="institution" data-facet="institutions">' + t("fAny", "الكل", "Any", "option", 'value=""') + '</select></div>'
             + st_select("p-st")
             + '<div><label for="p-max">' + t("pgMax", "أقصى رسوم سنوية (رنغيت)", "Max yearly fee (RM)") + '</label><input id="p-max" name="max_fee" type="number" min="0" step="1000" inputmode="numeric"></div>'
             + '<div><label for="p-sort">' + t("pgSort", "الترتيب", "Sort") + '</label><select id="p-sort" name="sort">' + t("sortTitle", "الاسم", "Name", "option", 'value="title"')
             + t("sortFeeAsc", "الأقل رسومًا", "Lowest fee", "option", 'value="fee_asc"') + t("sortFeeDesc", "الأعلى رسومًا", "Highest fee", "option", 'value="fee_desc"') + '</select></div>'
             + '<div><button type="reset" class="btn btn-secondary btn-small reset">' + t("fReset", "مسح الفلاتر", "Clear filters") + '</button></div></form>'
             + results_shell("pgEmpty", "لا توجد برامج تطابق هذه الفلاتر.", "No programmes match these filters.")
             + '<p class="dir-more"><button type="button" class="btn btn-secondary" id="pg-more" hidden>' + t("dirMore2", "عرض المزيد", "Show more") + '</button></p></div></section>'
             + '<div class="compare-tray" id="cmp-tray" hidden><div class="wrap"><span id="cmp-status" role="status" aria-live="polite"></span><a class="btn btn-gold btn-small" href="/compare">'
             + t("cmpOpen", "اعرض المقارنة", "Show comparison") + '</a></div></div>' + ask_cta())
    page('/programmes', 'programmes.html', 'tPg', 'البرامج الدراسية والرسوم في ماليزيا | UNidex', 'Programmes and tuition fees in Malaysia | UNidex', 'dPg',
         'ابحث في برامج الجامعات الماليزية ورسومها من المصادر الرسمية، وقارن واحفظ ما يناسبك.',
         'Search Malaysian university programmes and fees from official sources, then compare and save what suits you.',
         body, '/programmes', ' data-page="programmes"')


def build_compare():
    body = hero(("مقارنة", "Compare"), ("مقارنة جنبًا إلى جنب", "Side-by-side comparison"),
                ("اختر حتى أربعة برامج أو أربع مؤسسات من صفحات البحث أو من المحفوظات، ثم قارن بينها هنا.",
                 "Pick up to four programmes or four institutions from the search pages or your saved list, then compare them here."), ("cEy", "cTitle", "cLead"))
    body += ('<section class="section" style="padding-top:0"><div class="wrap"><h2>' + t("cProgH", "البرامج", "Programmes") + '</h2><div class="compare-table-wrap" id="cmp-programmes" aria-live="polite"></div><h2>'
             + t("cInstH", "المؤسسات", "Institutions") + '</h2><div class="compare-table-wrap" id="cmp-institutions" aria-live="polite"></div><p><button type="button" class="btn btn-secondary btn-small" id="cmp-clear">'
             + t("cmpClear", "إلغاء الاختيار", "Clear selection") + '</button></p></div></section>')
    page('/compare', 'compare.html', 'tCmp', 'مقارنة البرامج والجامعات | UNidex', 'Compare programmes and universities | UNidex', 'dCmp',
         'قارن البرامج والجامعات الماليزية جنبًا إلى جنب: المستوى والمدة والرسوم والمصادر.', 'Compare Malaysian programmes and universities side by side: level, duration, fees and sources.',
         body, '/programmes', ' data-page="compare"')


def build_fees():
    body = hero(("الرسوم", "Fees"), ("مقارنة الرسوم الدراسية", "Tuition fee comparison"),
                ("رسوم سنوية تقديرية للمقارنة فقط، محسوبة من الرسم الرسمي المنشور: السنوي كما هو، والفصلي × 2، والإجمالي ÷ مدة البرنامج إن كانت معروفة.",
                 "Indicative yearly fees for comparison only, derived from the official published fee: annual as is, per semester × 2, total ÷ programme length when known."), ("fEy", "fTitle", "fLead"))
    body += ('<section class="section" style="padding-top:0"><div class="wrap"><form class="filters" id="fee-filters">' + facet_select("f-level", "level", "pgLevel", "المستوى", "Level")
             + facet_select("f-field", "field", "pgField", "المجال", "Field") + st_select("f-st") + '</form><div id="fee-chart" class="fee-chart" aria-live="polite"></div></div></section>')
    page('/fees', 'fees.html', 'tFees', 'مقارنة الرسوم الدراسية في ماليزيا | UNidex', 'Tuition fee comparison in Malaysia | UNidex', 'dFees',
         'قارن الرسوم السنوية التقديرية للبرامج من المصادر الرسمية.', 'Compare indicative yearly programme fees from official sources.', body, '/programmes', ' data-page="fees"')


def build_intakes():
    body = hero(("التقويم", "Calendar"), ("تقويم مواعيد القبول", "Intake calendar"),
                ("مواعيد بدء الدراسة والتقديم كما تنشرها المؤسسات. لا نعرض موعدًا لم نتحقق منه.", "Study start and application dates as published by institutions. We do not show a date we have not verified."),
                ("iEy", "iTitle", "iLead"))
    body += ('<section class="section" style="padding-top:0"><div class="wrap"><div id="intake-list" aria-live="polite"></div><template id="intake-empty"><div class="empty-state">'
             + t("iEmpty", "لم نتحقق بعد من مواعيد قبول منشورة للبرامج الموجودة في قاعدة البيانات. تواصل معنا لنؤكد لك موعد البرنامج الذي يهمك.", "We have not yet verified published intake dates for the programmes in our database. Contact us and we will confirm the intake for the programme you want.", "p")
             + '<a class="btn btn-primary btn-small" href="/contact">' + t("instAskBtn", "أرسل استفسارًا", "Send an enquiry") + '</a></div></template></div></section>')
    page('/intakes', 'intakes.html', 'tInt', 'مواعيد القبول في الجامعات الماليزية | UNidex', 'Malaysian university intake calendar | UNidex', 'dInt',
         'مواعيد بدء الدراسة والتقديم المؤكدة من المؤسسات.', 'Verified study start and application dates from institutions.', body, '/programmes', ' data-page="intakes"')


def build_scholarships():
    body = hero(("المنح", "Scholarships"), ("دليل المنح والإعانات", "Scholarships and bursaries"),
                ("منح وإعانات منشورة على صفحات المؤسسات الرسمية. التفاصيل والشروط الكاملة في الرابط الرسمي لكل منحة.", "Scholarships and bursaries published on official institution pages. Full details and conditions are at each official link."),
                ("sEy", "sTitle", "sLead")) + '<section class="section" style="padding-top:0"><div class="wrap"><div id="sch-list" class="dir-list" aria-live="polite"></div></div></section>'
    page('/scholarships', 'scholarships.html', 'tSch', 'المنح الدراسية في ماليزيا | UNidex', 'Scholarships in Malaysia | UNidex', 'dSch',
         'منح وإعانات من صفحات الجامعات الماليزية الرسمية.', 'Scholarships and bursaries from official Malaysian university pages.', body, '/programmes', ' data-page="scholarships"')


QUALS = [("secondary_gcc", "q_secondary_gcc", "ثانوية عامة خليجية", "GCC secondary certificate"), ("spm", "q_spm", "SPM (ماليزيا)", "SPM (Malaysia)"),
         ("igcse_olevel", "q_igcse", "IGCSE / O-Level", "IGCSE / O-Level"), ("stpm", "q_stpm", "STPM", "STPM"), ("a_level", "q_alevel", "A-Level", "A-Level"),
         ("ib", "q_ib", "البكالوريا الدولية IB", "International Baccalaureate"), ("foundation", "q_found", "فاونديشن", "Foundation"), ("diploma", "q_dip", "دبلوم", "Diploma"),
         ("bachelor", "q_bach", "بكالوريوس", "Bachelor's degree"), ("master", "q_master", "ماجستير", "Master's degree")]


def build_eligibility():
    body = hero(("ماذا يناسبني؟", "What fits me?"), ("مسارك الدراسي وتوصيات مخصصة", "Your study pathway and personal suggestions"),
                ("أدخل مؤهلك وميزانيتك ومجال اهتمامك. نعرض لك المستويات المعتادة لمؤهلك والبرامج المناسبة من بياناتنا المؤكدة، مع سبب كل اقتراح. هذا ليس قرار قبول.",
                 "Enter your qualification, budget and interest. We show the usual levels for your qualification and matching programmes from our verified data, with the reason for each suggestion. This is not an admission decision."),
                ("eEy", "eTitle", "eLead"))
    opts = ''.join(t(k, a, e, "option", f'value="{v}"') for v, k, a, e in QUALS)
    body += ('<section class="section" style="padding-top:0"><div class="wrap"><form class="filters" id="elig-form"><div><label for="e-q">' + t("eQual", "آخر مؤهل لديك", "Your latest qualification")
             + '</label><select id="e-q" name="qualification" required>' + opts + '</select></div>' + st_select("e-st") + facet_select("e-field", "field", "pgField", "المجال", "Field")
             + '<div><label for="e-budget">' + t("eBudget", "ميزانيتك السنوية للرسوم (رنغيت)", "Yearly tuition budget (RM)") + '</label><input id="e-budget" name="budget" type="number" min="0" step="1000" inputmode="numeric"></div>'
             + '<div><button type="submit" class="btn btn-primary btn-small">' + t("eGo", "اعرض ما يناسبني", "Show what fits me") + '</button></div></form>'
             + '<div id="elig-out" aria-live="polite"></div><div id="rec-out" aria-live="polite"></div></div></section>' + ask_cta())
    page('/eligibility', 'eligibility.html', 'tElig', 'ماذا يناسبني؟ المسار الدراسي والتوصيات | UNidex', 'What fits me? Pathways and suggestions | UNidex', 'dElig',
         'اعرف المستويات الدراسية المناسبة لمؤهلك وبرامج تناسب ميزانيتك واهتمامك.', 'See study levels that suit your qualification and programmes that fit your budget and interest.',
         body, '/eligibility', ' data-page="eligibility"')


def build_saved():
    body = hero(("محفوظاتك", "Your list"), ("الجامعات والبرامج المحفوظة", "Saved universities and programmes"),
                ("تُحفظ القائمة في هذا المتصفح فقط ولا تُرسل إلينا. يمكنك مقارنتها أو إرسالها لنا في استفسار.", "Your list is kept in this browser only and is not sent to us. You can compare it or include it in an enquiry."),
                ("svEy", "svTitle", "svLead"))
    body += ('<section class="section" style="padding-top:0"><div class="wrap"><div id="saved-list" aria-live="polite"></div><p><a class="btn btn-gold btn-small" href="/compare">'
             + t("cmpOpen", "اعرض المقارنة", "Show comparison") + '</a> <button type="button" class="btn btn-secondary btn-small" id="saved-clear">' + t("svClear", "مسح القائمة", "Clear list") + '</button></p></div></section>' + ask_cta())
    page('/saved', 'saved.html', 'tSaved', 'المحفوظات | UNidex', 'Saved | UNidex', 'dSaved', 'قائمتك المحفوظة من الجامعات والبرامج.', 'Your saved universities and programmes.',
         body, '/programmes', ' data-page="saved"')


def build_institution():
    body = f'''<section class="page-hero"><div class="wrap"><nav class="crumbs" aria-label="{s("crumbLabel", "مسار التنقل", "Breadcrumb")}" data-i18n-attr="aria-label:crumbLabel"><a href="/">{t("crumbHome", "الرئيسية", "Home")}</a> / <a href="/universities">{t("crumbUni", "الجامعات", "Universities")}</a></nav>
<h1 id="inst-name">{t("loading2", "جارٍ التحميل…", "Loading…")}</h1><p class="meta" id="inst-meta"></p></div></section>
<section class="section"><div class="wrap profile"><div id="inst-body" aria-live="polite"></div>
<aside class="aside-box">{t("instAskT", "اسأل عن هذه الجامعة", "Ask about this university", "h2")}{t("instAskD", "نؤكد لك الرسوم ومواعيد القبول وشروط الالتحاق الحالية للتخصص الذي تريده.", "We confirm current fees, intakes and entry requirements for the programme you want.", "p")}<a class="btn btn-primary" id="inst-ask" href="/contact">{t("instAskBtn", "أرسل استفسارًا", "Send an enquiry")}</a></aside></div></section>'''
    page('/universities/{slug}', 'institution.html', 'tInst', 'ملف الجامعة | UNidex', 'University profile | UNidex', 'dInst',
         'معلومات أساسية موثقة عن الجامعة ومستويات الدراسة ومجالاتها، مع رابط الموقع الرسمي.',
         'Verified basic information about the university, its study levels and areas, with a link to its official website.',
         body, '/universities', ' data-page="institution"')


def build_programs():
    body = f'''<section class="page-hero"><div class="wrap">{t("pEyebrow", "التخصصات", "Study options", "span", 'class="eyebrow"')}{t("pTitle", "ابحث حسب مجال الدراسة والمستوى", "Search by study area and level", "h1")}{t("pLead", "كل نتيجة تجمع مجال دراسة ومؤسسة والمستويات المتاحة فيها، مع مدة تقريبية لكل مستوى.", "Each result combines a study area, an institution and the levels available there, with an indicative duration for each level.", "p", 'class="lead"')}</div></section>
<section class="section" style="padding-top:0"><div class="wrap">{filter_bar("p")}{results_shell("pEmpty", "لا توجد نتائج تطابق هذه الفلاتر.", "No study options match these filters.")}
<div class="note blue" style="margin-top:24px">{t("pNote", "المدد تقريبية ومعتادة في التعليم العالي الماليزي، وتختلف حسب البرنامج. نؤكد معك اسم البرنامج الدقيق ورسومه ومواعيده قبل أي خطوة.", "Durations are indicative ranges typical in Malaysian higher education and vary by programme. We confirm the exact programme name, fees and dates with you before any step.", "p")}</div>
<div class="pager"><button type="button" class="btn btn-secondary" id="load-more" hidden>{t("loadMore", "عرض المزيد", "Show more")}</button></div>
</div></section>{ask_cta()}'''
    page('/programs', 'programs.html', 'tProg', 'التخصصات الدراسية في ماليزيا | UNidex', 'Study options in Malaysia | UNidex', 'dProg',
         'ابحث عن مجالات الدراسة والمستويات المتاحة في الجامعات الماليزية مع المدد التقريبية.',
         'Find study areas and levels available at Malaysian universities, with indicative durations.',
         body, '/programs', ' data-page="programs"')


def build_english():
    body = f'''<section class="page-hero"><div class="wrap">{t("eEyebrow", "اللغة الإنجليزية", "English language", "span", 'class="eyebrow"')}{t("eTitle", "معاهد اللغة الإنجليزية في ماليزيا", "English language centres in Malaysia", "h1")}{t("eLead", "كثير من الجامعات تطلب مستوى محددًا في اللغة الإنجليزية. يمكنك تقوية لغتك أولًا في معهد معتمد ثم الانتقال إلى الجامعة.", "Many universities require a set level of English. You can build your English first at a recognised centre, then move on to university.", "p", 'class="lead"')}</div></section>
<section class="section" style="padding-top:0"><div class="wrap">{filter_bar("e", with_type=False, with_level=False, with_field=False, course=True)}{results_shell("eEmpty", "لا توجد معاهد تطابق هذه الفلاتر.", "No English centres match these filters.")}
<div class="grid grid-2" style="margin-top:28px"><div class="note">{t("eAgeT", "شرط العمر لتصريح الطالب", "Student pass age requirement", "h3")}{t("eAgeD", "بحسب Education Malaysia Global Services (EMGS)، يُشترط لتصريح الطالب في معاهد اللغة أن يكون عمر الطالب بين 18 و35 سنة. تحقق من الشروط الحالية قبل التقديم.", "According to Education Malaysia Global Services (EMGS), student passes for language centres are limited to students aged 18 to 35. Check the current rules before applying.", "p")}<p><a href="https://educationmalaysia.gov.my/malaysia-higher-education-in-brief" rel="noopener" target="_blank">{t("eAgeLink", "المصدر: EMGS", "Source: EMGS")}</a></p></div>
<div class="note blue">{t("eHowT", "كيف نختار المعهد معك", "How we choose a centre with you", "h3")}{t("eHowD", "ننظر إلى مستواك الحالي، والجامعة التي تستهدفها، والمدينة التي تفضلها، ومدة الدورة المناسبة لك.", "We look at your current level, the university you are aiming for, the city you prefer and a course length that suits you.", "p")}</div></div>
</div></section>{ask_cta()}'''
    page('/english', 'english.html', 'tEng', 'معاهد اللغة الإنجليزية في ماليزيا | UNidex', 'English language centres in Malaysia | UNidex', 'dEng',
         'تعرّف على معاهد اللغة الإنجليزية في ماليزيا وأنواع الدورات والمدن، وأرسل استفسارك إلى UNidex.',
         'Find English language centres in Malaysia by course type and city, and send your enquiry to UNidex.',
         body, '/english', ' data-page="english"')


SERVICE_DETAILS = {
    'university': (['مقارنة الجامعات والتخصصات حسب هدفك ومؤهلك وميزانيتك', 'شرح الفرق بين الجامعات الحكومية والخاصة وفروع الجامعات الدولية', 'قائمة قصيرة مقترحة تناقشها معنا'],
                   ['Comparing universities and programmes against your goal, qualifications and budget', 'Explaining public, private and international branch campuses', 'A suggested shortlist to discuss with us'],
                   'الطلاب الذين أنهوا الثانوية أو الدبلوم أو البكالوريوس ويريدون الدراسة في ماليزيا.', 'Students finishing secondary school, a diploma or a degree who want to study in Malaysia.',
                   'ترسل استفسارك، ثم نتواصل معك لنعرف مؤهلك وتفضيلاتك، ونرسل لك خيارات مناسبة.', 'You send an enquiry; we contact you to understand your qualifications and preferences, then share suitable options.'),
    'english': (['اقتراح معاهد مناسبة لمستواك والجامعة التي تستهدفها', 'شرح أنواع الدورات: عامة، مكثفة، أكاديمية، تحضير IELTS', 'توضيح متطلبات تصريح الطالب لمعاهد اللغة'],
                ['Suggesting centres that fit your level and target university', 'Explaining course types: general, intensive, academic, IELTS preparation', 'Explaining student-pass rules for language centres'],
                'الطلاب الذين يحتاجون إلى رفع مستواهم في الإنجليزية قبل الجامعة أو لأهداف مهنية.', 'Students who need stronger English before university or for their career.',
                'نحدد معك مستواك الحالي وهدفك، ثم نقارن المعاهد والمدد المتاحة.', 'We agree your current level and goal, then compare centres and course lengths.'),
    'summer': (['توضيح البرامج الصيفية المتاحة عند طلبك', 'المساعدة في اختيار برنامج يناسب العمر والهدف', 'الإرشاد في الترتيبات العملية للرحلة'],
               ['Explaining the summer programmes available when you ask', 'Helping you pick a programme that suits your age and goal', 'Guidance on the practical arrangements for the trip'],
               'من يريد تجربة قصيرة للدراسة أو اللغة في ماليزيا قبل قرار طويل.', 'Anyone who wants a short study or language experience in Malaysia before a longer decision.',
               'تتغير البرامج الصيفية كل عام؛ أرسل استفسارك وسنخبرك بما هو متاح في وقته.', 'Summer programmes change every year; send an enquiry and we will tell you what is available at the time.'),
    'application': (['قائمة المستندات المطلوبة للتخصص الذي اخترته', 'مراجعة اكتمال المستندات ووضوحها قبل التقديم', 'متابعة حالة ملفك وإظهار التحديثات المعتمدة في بوابة الطالب'],
                    ['A document checklist for the programme you chose', 'Checking your documents are complete and legible before you apply', 'Following your file and showing approved updates in the student portal'],
                    'الطلاب الذين اختاروا جامعة أو معهدًا ويريدون تقديم طلب مكتمل.', 'Students who have chosen an institution and want to submit a complete application.',
                    'بعد الاتفاق، يرسل لك الفريق دعوة شخصية لإنشاء حساب في بوابة الطالب لمتابعة التحديثات.', 'Once agreed, the team sends you a personal invitation to create a student-portal account and follow updates.'),
    'visa': (['شرح خطوات تصريح الطالب في ماليزيا', 'قائمة بالمستندات المعتادة وتوضيح ما يطلبه كل طرف', 'التذكير بالمواعيد المهمة قبل السفر'],
             ['Explaining the steps of the Malaysian student pass', 'A checklist of usual documents and who asks for what', 'Reminders of key dates before you travel'],
             'الطلاب الذين حصلوا على قبول أو على وشك الحصول عليه.', 'Students who have, or are about to receive, an offer.',
             'نرشدك في الخطوات، لكن القرار والإجراءات الرسمية تتم لدى الجهات الماليزية المختصة مثل EMGS ودائرة الهجرة.', 'We guide you through the steps; the decision and official procedures sit with the Malaysian authorities such as EMGS and the Immigration Department.'),
    'arrival': (['ترتيب الاستقبال في المطار عند وصولك', 'المساعدة في البحث عن سكن مناسب قرب الجامعة', 'نصائح للأيام الأولى: الاتصال، المواصلات، التسجيل'],
                ['Arranging airport reception when you land', 'Help finding suitable accommodation near your institution', 'Tips for your first days: phone, transport, registration'],
                'الطلاب القادمون إلى ماليزيا لأول مرة وعائلاتهم.', 'Students coming to Malaysia for the first time, and their families.',
                'أخبرنا بموعد رحلتك ومكان دراستك، ونتفق معك على ترتيبات الوصول والسكن قبل السفر.', 'Tell us your flight date and where you will study, and we agree arrival and accommodation arrangements before you travel.'),
}


def build_services():
    blocks = []
    for sid, k, at, et, ad, ed in SERVICES:
        inc_ar, inc_en, who_ar, who_en, how_ar, how_en = SERVICE_DETAILS[sid]
        inc = ''.join(t(f'{k}Inc{i}', a, e, 'li') for i, (a, e) in enumerate(zip(inc_ar, inc_en)))
        blocks.append(f'''<article class="service-block" id="{sid}"><div>{t(k + "T", at, et, "h2")}{t(k + "D", ad, ed, "p")}</div><div class="facets">
<div>{t("incl", "ماذا تشمل", "What it includes", "h3")}<ul>{inc}</ul></div>
<div>{t("forWho", "لمن هي", "Who it is for", "h3")}{t(k + "Who", who_ar, who_en, "p")}</div>
<div>{t("howWorks", "كيف تتم", "How it works", "h3")}{t(k + "How", how_ar, how_en, "p")}</div>
<div>{t("nextStep", "خطوتك التالية", "Your next step", "h3")}<p><a class="btn btn-primary btn-small" href="/contact?service={sid}">{t("askThis", "اسأل عن هذه الخدمة", "Ask about this service")}</a></p></div>
</div></article>''')
    body = f'''<section class="page-hero"><div class="wrap">{t("sEyebrow", "خدماتنا", "Our services", "span", 'class="eyebrow"')}{t("sTitle", "دعم واضح في كل مرحلة", "Clear support at every stage", "h1")}{t("sLead", "لكل خدمة: ماذا تشمل، ولمن هي، وكيف تتم، وما خطوتك التالية. لا تعرض هذه الصفحة أسعارًا؛ اسألنا عن التكلفة قبل أن تقرر.", "For each service: what it includes, who it is for, how it works and your next step. This page does not list prices; ask us about costs before you decide.", "p", 'class="lead"')}</div></section>
<section class="section"><div class="wrap">{"".join(blocks)}</div></section>{ask_cta()}'''
    page('/services', 'services.html', 'tSvc', 'خدمات UNidex للدراسة في ماليزيا', 'UNidex services for studying in Malaysia', 'dSvc',
         'اختيار الجامعة، معاهد اللغة، البرامج الصيفية، تجهيز الطلب، الإرشاد في التأشيرة، الاستقبال والسكن.',
         'University choice, English courses, summer programmes, application preparation, visa guidance, airport reception and accommodation.',
         body, '/services', ' data-page="services"')


GUIDE = [
    ('choose-institution', 'gInst', 'اختيار المؤسسة', 'Choosing an institution',
     'قارن بين الجامعات الحكومية والخاصة وفروع الجامعات الدولية من حيث المدينة والتخصصات ولغة الدراسة والتكلفة.', 'Compare public, private and international branch campuses by city, programmes, teaching language and cost.',
     'نقترح قائمة قصيرة تناسب هدفك.', 'We suggest a shortlist that fits your goal.', 'أنت من يختار.', 'You decide.'),
    ('choose-programme', 'gProg', 'اختيار التخصص', 'Choosing a programme',
     'تأكد من مستوى البرنامج ومدته ومتطلباته، ومن مناسبته لخططك المهنية واعتراف بلدك بالشهادة.', 'Check the programme level, length and requirements, and that it fits your career plans and is recognised at home.',
     'نوضح الفروق بين البرامج المتاحة ونجمع الأسئلة التي يجب طرحها.', 'We explain differences between programmes and list the questions to ask.', 'أنت، بعد الاطلاع على معلومات المؤسسة الرسمية.', 'You, using the institution\'s official information.'),
    ('application', 'gApp', 'تجهيز الطلب', 'Preparing your application',
     'جهّز الشهادات وكشوف الدرجات وجواز السفر وإثبات اللغة حسب متطلبات البرنامج.', 'Prepare certificates, transcripts, passport and English evidence as the programme requires.',
     'نعطيك قائمة مستندات ونراجع اكتمالها ووضوحها.', 'We give you a checklist and check completeness and legibility.', 'المؤسسة تحدد المستندات المطلوبة.', 'The institution decides which documents it requires.'),
    ('admission', 'gAdm', 'القبول', 'Admission',
     'تقيّم المؤسسة طلبك وتصدر قرارها، وقد يكون القبول مشروطًا بمستندات أو مستوى لغة.', 'The institution assesses your application and decides; offers can be conditional on documents or English level.',
     'نتابع معك ونوضح ما يعنيه خطاب القبول وشروطه.', 'We follow up and explain what the offer and its conditions mean.', 'المؤسسة التعليمية وحدها.', 'The institution alone.'),
    ('visa', 'gVisa', 'تصريح الطالب والتأشيرة', 'Student pass and visa',
     'للدراسة في ماليزيا يحتاج الطالب الدولي إلى تصريح طالب. في كثير من المؤسسات الخاصة تتم الإجراءات عبر Education Malaysia Global Services (EMGS).', 'International students need a student pass to study in Malaysia. For many private institutions, the process runs through Education Malaysia Global Services (EMGS).',
     'نشرح الخطوات والمستندات والمواعيد.', 'We explain the steps, documents and timelines.', 'الجهات الماليزية المختصة.', 'The Malaysian authorities.'),
    ('pre-arrival', 'gPre', 'قبل السفر', 'Before you travel',
     'احجز رحلتك بعد اكتمال الإجراءات، وجهّز نسخًا من مستنداتك، وتأمينك الصحي، وميزانية الأسابيع الأولى.', 'Book travel once procedures are complete; prepare copies of documents, health insurance and a budget for the first weeks.',
     'نرسل لك قائمة استعداد للسفر.', 'We send you a pre-departure checklist.', 'أنت والمؤسسة حسب تعليماتها.', 'You, following the institution\'s instructions.'),
    ('airport', 'gAir', 'الاستقبال في المطار', 'Airport reception',
     'الوصول إلى بلد جديد أسهل عندما يكون هناك من ينتظرك ويعرف وجهتك.', 'Arriving in a new country is easier when someone is waiting and knows where you are going.',
     'نرتب الاستقبال حسب موعد رحلتك.', 'We arrange reception for your flight time.', 'يتم الترتيب مسبقًا بالاتفاق معك.', 'Arranged in advance with your agreement.'),
    ('accommodation', 'gAcc', 'السكن', 'Accommodation',
     'اختر بين سكن الجامعة والسكن الخاص بحسب الميزانية والقرب من الحرم الجامعي.', 'Choose between campus and private accommodation by budget and distance to campus.',
     'نساعدك في البحث ونوضح ما يجب التحقق منه قبل الدفع.', 'We help you search and explain what to check before paying.', 'أنت، بالاتفاق مع جهة السكن.', 'You, with the accommodation provider.'),
    ('arrival', 'gArr', 'الوصول والبداية', 'Arrival and first weeks',
     'التسجيل في المؤسسة، والفحص الطبي إن طُلب، وفتح خط اتصال، والتعرف على المواصلات.', 'Registering at your institution, any required medical check, getting a phone line and learning the transport.',
     'نبقى على تواصل في الأسابيع الأولى للإجابة عن أسئلتك.', 'We stay in touch in the first weeks to answer your questions.', 'المؤسسة تحدد إجراءات التسجيل.', 'The institution sets registration procedures.'),
]


def build_guide():
    toc = ''.join(f'<li><a href="#{gid}">{t(k + "Toc", at, et)}</a></li>' for gid, k, at, et, *_ in GUIDE)
    stages = []
    for i, (gid, k, at, et, wa, we, ua, ue, da, de) in enumerate(GUIDE, 1):
        stages.append(f'''<section class="guide-stage" id="{gid}" aria-labelledby="{gid}-h"><span class="stage-num ltr">{i:02d}</span>{t(k + "H", at, et, "h2", f'id="{gid}-h"')}{t(k + "W", wa, we, "p")}
<div class="who"><div>{t("gUnidex", "دور UNidex", "UNidex's role", "strong")}{t(k + "U", ua, ue)}</div><div>{t("gDecides", "من يقرر", "Who decides", "strong")}{t(k + "D", da, de)}</div></div></section>''')
    body = f'''<section class="page-hero"><div class="wrap">{t("gEyebrow", "دليل الطالب", "Student guide", "span", 'class="eyebrow"')}{t("gTitle", "الدراسة في ماليزيا خطوة بخطوة", "Studying in Malaysia, step by step", "h1")}{t("gLead", "تسع مراحل من اختيار الجامعة حتى أسابيعك الأولى، مع توضيح دور UNidex ومن يتخذ القرار الرسمي في كل مرحلة.", "Nine stages from choosing a university to your first weeks, showing UNidex's role and who makes the official decision at each stage.", "p", 'class="lead"')}</div></section>
<section class="section"><div class="wrap guide-layout"><nav class="toc" aria-label="{s("tocLabel", "محتويات الدليل", "Guide contents")}" data-i18n-attr="aria-label:tocLabel">{t("tocTitle", "المحتويات", "Contents", "strong")}<ol>{toc}</ol></nav>
<div>{"".join(stages)}<div class="note" style="margin-top:12px">{t("gOfficial", "هذا الدليل إرشاد عام. اعتمد دائمًا على المعلومات الرسمية من المؤسسة التعليمية ومن EMGS ودائرة الهجرة الماليزية؛ فالمتطلبات قد تتغير.", "This guide is general guidance. Always rely on official information from the institution, EMGS and the Malaysian Immigration Department; requirements can change.", "p")}<p><a href="https://educationmalaysia.gov.my/" rel="noopener" target="_blank">educationmalaysia.gov.my</a></p></div></div></div></section>{ask_cta()}'''
    page('/guide', 'guide.html', 'tGuide', 'دليل الدراسة في ماليزيا | UNidex', 'Study in Malaysia guide | UNidex', 'dGuide',
         'دليل من تسع مراحل للدراسة في ماليزيا: اختيار الجامعة والتخصص، الطلب، القبول، التأشيرة، السفر، الاستقبال، السكن والوصول.',
         'A nine-stage guide to studying in Malaysia: choosing, applying, admission, student pass, travel, reception, accommodation and arrival.',
         body, '/guide', ' data-page="guide"')


FAQ = [
    ('q1', 'هل إرسال الاستفسار يعني أنني قدمت طلبًا للجامعة؟', 'Does sending an enquiry mean I have applied to a university?',
     'لا. الاستفسار طريقة للتواصل مع فريق UNidex فقط. لا يُقدَّم أي طلب لأي مؤسسة إلا بعد الاتفاق معك.', 'No. An enquiry only starts a conversation with the UNidex team. Nothing is submitted to any institution until we agree it with you.'),
    ('q2', 'هل تضمن UNidex القبول أو التأشيرة؟', 'Does UNidex guarantee admission or a visa?',
     'لا. قرارات القبول تتخذها المؤسسات التعليمية، وقرارات تصريح الطالب تتخذها الجهات الماليزية المختصة. دورنا الإرشاد والتجهيز والمتابعة.', 'No. Institutions make admission decisions and the Malaysian authorities make student-pass decisions. Our role is guidance, preparation and follow-up.'),
    ('q3', 'لماذا لا تعرضون الرسوم الدراسية؟', 'Why don\'t you show tuition fees?',
     'لأن الرسوم تتغير حسب البرنامج والسنة. نفضّل أن نؤكدها لك من مصدرها الرسمي عند الاستشارة بدلًا من عرض أرقام قد تكون قديمة.', 'Fees change by programme and year. We prefer to confirm them from the official source during your consultation rather than show figures that may be out of date.'),
    ('q4', 'كيف أنشئ حسابًا في بوابة الطالب؟', 'How do I create a student-portal account?',
     'بعد أن نتواصل معك ونتفق على متابعة ملفك، يرسل لك الفريق رمز دعوة شخصيًا مرتبطًا ببريدك الإلكتروني. تستخدمه مرة واحدة لإنشاء حسابك.', 'Once we have spoken and agreed to follow your file, the team sends you a personal invitation code linked to your email. You use it once to create your account.'),
    ('q5', 'هل أرسل مستنداتي عبر الموقع؟', 'Should I send my documents through the website?',
     'لا ترسل مستندات شخصية عبر نموذج الاستفسار. سيخبرك الفريق بالطريقة الآمنة المعتمدة عند الحاجة.', 'Do not send personal documents through the enquiry form. The team will tell you the approved secure method when it is needed.'),
    ('q6', 'هل أحتاج إلى اختبار IELTS؟', 'Do I need IELTS?',
     'يعتمد ذلك على البرنامج والمؤسسة. بعض البرامج تقبل اختبارات أخرى أو دراسة اللغة في معهد معتمد. نوضح لك المتطلبات الخاصة بخيارك.', 'It depends on the programme and institution. Some accept other tests or study at a recognised language centre. We explain the requirements for your choice.'),
    ('q7', 'هل يمكن أن أبدأ بمعهد لغة ثم أنتقل للجامعة؟', 'Can I start at an English centre and then move to university?',
     'نعم، هذا مسار شائع. انتبه إلى أن تصريح الطالب لمعاهد اللغة له شروط خاصة، منها العمر من 18 إلى 35 سنة بحسب EMGS.', 'Yes, this is a common route. Note that student passes for language centres have specific rules, including an age range of 18 to 35 according to EMGS.'),
    ('q8', 'كيف أتابع حالة ملفي؟', 'How do I follow my file?',
     'بعد ربط حسابك بملفك، تعرض بوابة الطالب حالتك الحالية والخطوة التالية والتحديثات التي اعتمدها الفريق للنشر.', 'Once your account is linked to your file, the student portal shows your current status, your next step and updates the team has approved for publication.'),
    ('q9', 'ماذا تفعلون ببياناتي؟', 'What do you do with my data?',
     'نستخدم بيانات الاستفسار للتواصل معك بشأن طلبك فقط. التفاصيل في إشعار الخصوصية.', 'We use enquiry details only to contact you about your request. See the privacy notice for details.'),
]


def build_faq():
    items = ''.join(f'<details>{t(k + "Q", qa, qe, "summary")}{t(k + "A", aa, ae, "p")}</details>' for k, qa, qe, aa, ae in FAQ)
    body = f'''<section class="page-hero"><div class="wrap">{t("faqEyebrow", "أسئلة وأجوبة", "Questions and answers", "span", 'class="eyebrow"')}{t("faqTitle", "الأسئلة الشائعة", "Frequently asked questions", "h1")}{t("faqLead", "إجابات مختصرة عن أكثر ما يسأل عنه الطلاب وأسرهم.", "Short answers to what students and families ask most.", "p", 'class="lead"')}</div></section>
<section class="section"><div class="wrap faq">{items}<p style="margin-top:26px"><a class="text-link" href="/privacy">{t("faqPrivacy", "اقرأ إشعار الخصوصية", "Read the privacy notice")}</a></p></div></section>{ask_cta()}'''
    page('/faq', 'faq.html', 'tFaq', 'الأسئلة الشائعة | UNidex', 'FAQ | UNidex', 'dFaq',
         'إجابات عن القبول والتأشيرة والرسوم والمستندات وبوابة الطالب عند الدراسة في ماليزيا مع UNidex.',
         'Answers about admission, visas, fees, documents and the student portal when studying in Malaysia with UNidex.',
         body, '/faq', ' data-page="faq"')


def build_contact():
    svc_opts = ''.join(t("opt_" + sid, at, et, "option", f'value="{sid}"') for sid, k, at, et, *_ in SERVICES)
    svc_opts += t("opt_other", "أخرى", "Other", "option", 'value="other"')
    levels = [('bachelor', 'البكالوريوس', "Bachelor's"), ('master', 'الماجستير', "Master's"), ('doctorate', 'الدكتوراه', 'Doctorate (PhD)'),
              ('foundation', 'السنة التأسيسية', 'Foundation'), ('diploma', 'الدبلوم', 'Diploma'), ('english', 'دورة لغة إنجليزية', 'English course'),
              ('not_sure', 'لم أقرر بعد', 'Not sure yet')]
    lvl_opts = ''.join(t("lvl_" + v, a, e, "option", f'value="{v}"') for v, a, e in levels)
    req = s('required', 'مطلوب', 'required')
    body = f'''<section class="page-hero"><div class="wrap">{t("cEyebrow", "تواصل معنا", "Contact", "span", 'class="eyebrow"')}{t("cTitle", "أرسل استفسارك إلى UNidex", "Send your enquiry to UNidex", "h1")}{t("cLead", "أخبرنا بما تبحث عنه. سيتواصل معك الفريق عبر البريد الإلكتروني.", "Tell us what you are looking for. The team will contact you by email.", "p", 'class="lead"')}</div></section>
<section class="section"><div class="wrap form-layout"><div>
<div class="form-panel" id="enquiry-panel"><div class="error-summary" id="error-summary" role="alert" tabindex="-1" hidden>{t("errSummaryT", "يرجى تصحيح ما يلي:", "Please correct the following:", "h2")}<ul id="error-list"></ul></div>
<form id="enquiry-form" novalidate>
<div class="row-2"><div class="field" data-field="full_name"><label for="f-name">{t("lName", "الاسم الكامل", "Full name")}</label><input id="f-name" name="full_name" autocomplete="name" maxlength="100" required aria-describedby="e-full_name"><span class="err" id="e-full_name" hidden></span></div>
<div class="field" data-field="email"><label for="f-email">{t("lEmail", "البريد الإلكتروني", "Email")}</label><input id="f-email" name="email" type="email" dir="ltr" inputmode="email" autocomplete="email" maxlength="120" required aria-describedby="e-email"><span class="err" id="e-email" hidden></span></div></div>
<div class="row-2"><div class="field" data-field="phone"><label for="f-phone">{t("lPhone", "رقم الجوال", "Mobile number")} <span class="opt">{t("optional", "(اختياري)", "(optional)")}</span></label><input id="f-phone" name="phone" type="tel" dir="ltr" inputmode="tel" autocomplete="tel" maxlength="32" aria-describedby="e-phone"><span class="err" id="e-phone" hidden></span></div>
<div class="field" data-field="country"><label for="f-country">{t("lCountry", "بلد الإقامة", "Country of residence")} <span class="opt">{t("optional2", "(اختياري)", "(optional)")}</span></label><input id="f-country" name="country" autocomplete="country-name" maxlength="60" aria-describedby="e-country"><span class="err" id="e-country" hidden></span></div></div>
<div class="row-2"><div class="field" data-field="service"><label for="f-service">{t("lService", "الخدمة التي تحتاجها", "Service you need")}</label><select id="f-service" name="service" required aria-describedby="e-service">{t("chooseOne", "اختر", "Choose", "option", 'value=""')}{svc_opts}</select><span class="err" id="e-service" hidden></span></div>
<div class="field" data-field="study_level"><label for="f-level">{t("lLevel", "المستوى الدراسي", "Study level")} <span class="opt">{t("optional3", "(اختياري)", "(optional)")}</span></label><select id="f-level" name="study_level">{t("chooseOne", "اختر", "Choose", "option", 'value=""')}{lvl_opts}</select></div></div>
<div class="field" data-field="institution_slug"><label for="f-inst">{t("lInst", "جامعة أو معهد محدد", "A specific university or centre")} <span class="opt">{t("optional4", "(اختياري)", "(optional)")}</span></label><select id="f-inst" name="institution_slug">{t("noneYet", "لا يوجد بعد", "None yet", "option", 'value=""')}</select></div>
<div class="field" data-field="message"><label for="f-message">{t("lMessage", "كيف يمكننا مساعدتك؟", "How can we help?")}</label><textarea id="f-message" name="message" maxlength="2000" required aria-describedby="h-message e-message"></textarea>{t("hMessage", "اذكر مؤهلك الحالي والتخصص أو الدورة التي تفكر بها، وموعد البدء المتوقع. لا ترسل أرقام جوازات أو مستندات شخصية.", "Mention your current qualification, the programme or course you are considering and when you hope to start. Do not include passport numbers or personal documents.", "p", 'class="hint" id="h-message"')}<span class="err" id="e-message" hidden></span></div>
<fieldset class="field"><legend>{t("lLang", "لغة التواصل المفضلة", "Preferred language for our reply")}</legend><div class="radio-row"><label><input type="radio" name="preferred_language" value="ar" checked>{t("langAr", "العربية", "Arabic")}</label><label><input type="radio" name="preferred_language" value="en">{t("langEn", "الإنجليزية", "English")}</label></div></fieldset>
<div class="hp" aria-hidden="true"><label for="f-website">Website</label><input id="f-website" name="website" tabindex="-1" autocomplete="off"></div>
<div class="field consent" data-field="consent"><label><input type="checkbox" id="f-consent" name="consent" required aria-describedby="e-consent"><span>{t("lConsent", "أوافق على أن تستخدم UNidex هذه البيانات للتواصل معي بشأن استفساري، وفق إشعار الخصوصية.", "I agree that UNidex may use these details to contact me about my enquiry, as described in the privacy notice.")} <a href="/privacy" target="_blank">{t("privacyLink", "إشعار الخصوصية", "Privacy notice")}</a></span></label><span class="err" id="e-consent" hidden></span></div>
<button class="btn btn-primary" type="submit" id="enquiry-submit">{t("send", "إرسال الاستفسار", "Send enquiry")}</button>
</form></div>
<div class="success-panel" id="enquiry-success" role="status" tabindex="-1" hidden>{t("okTitle", "تم استلام استفسارك", "Your enquiry has been received", "h2")}{t("okRef", "رقمك المرجعي:", "Your reference:", "p")}<p class="ref" id="enquiry-ref"></p>{t("okNext", "سيتواصل معك فريق UNidex عبر البريد الإلكتروني. احتفظ بالرقم المرجعي لتذكره عند المراسلة.", "The UNidex team will contact you by email. Keep this reference to quote when you write to us.", "p")}<a class="btn btn-secondary" href="/guide">{t("okGuide", "اقرأ دليل الدراسة أثناء الانتظار", "Read the study guide while you wait")}</a></div>
</div>
<aside><div class="note" style="margin-bottom:16px">{t("directT", "تواصل مباشر مع فريق القبول", "Contact the admissions team directly", "h3")}{contact_list()}{t("directNote", "لا ترسل أرقام جوازات أو مستندات عبر واتساب أو البريد قبل أن يطلب الفريق ذلك بطريقة آمنة.", "Do not send passport numbers or documents by WhatsApp or email unless the team asks for them through a secure channel.", "p")}</div><div class="note blue">{t("nextT", "ماذا يحدث بعد الإرسال؟", "What happens next?", "h3")}<ol style="margin:0;padding-inline-start:20px">{t("next1", "يصل استفسارك إلى فريق UNidex ويُراجَع.", "Your enquiry reaches the UNidex team for review.", "li")}{t("next2", "يتواصل معك أحد أعضاء الفريق عبر البريد الإلكتروني.", "A team member contacts you by email.", "li")}{t("next3", "إذا اتفقنا على متابعة ملفك، نرسل لك دعوة شخصية لبوابة الطالب.", "If we agree to follow your file, we send you a personal student-portal invitation.", "li")}</ol></div>
<div class="note" style="margin-top:16px">{t("noDocsT", "حماية بياناتك", "Protecting your data", "h3")}{t("noDocsD", "لا يطلب هذا النموذج أي مستندات. لا ترسل صور جوازات أو شهادات عبره.", "This form never asks for documents. Do not send passport or certificate images through it.", "p")}</div></aside>
</div></section>'''
    s('errName', 'اكتب اسمك الكامل.', 'Enter your full name.')
    s('errEmail', 'اكتب بريدًا إلكترونيًا صحيحًا، مثل name@example.com.', 'Enter a valid email address, like name@example.com.')
    s('errPhone', 'استخدم الأرقام فقط مع رمز الدولة، مثل ‎+966 5x xxx xxxx.', 'Use digits with a country code, like +966 5x xxx xxxx.')
    s('errService', 'اختر الخدمة التي تحتاجها.', 'Choose the service you need.')
    s('errMessage', 'اكتب رسالتك في 10 أحرف على الأقل.', 'Write at least 10 characters about what you need.')
    s('errConsent', 'يجب الموافقة على استخدام البيانات للتواصل معك.', 'You need to agree so we can contact you.')
    s('errTooMany', 'أرسلت عدة استفسارات مؤخرًا. سنرد على استفسارك السابق قريبًا.', 'You have sent several enquiries recently. We will reply to the earlier one soon.')
    s('errNetwork', 'تعذّر الإرسال. تحقق من اتصالك وحاول مرة أخرى.', 'Could not send. Check your connection and try again.')
    s('sending', 'جارٍ الإرسال…', 'Sending…')
    page('/contact', 'contact.html', 'tContact', 'تواصل مع UNidex | أرسل استفسارك', 'Contact UNidex | Send an enquiry', 'dContact',
         'أرسل استفسارك عن الدراسة في ماليزيا، وسيتواصل معك فريق UNidex عبر البريد الإلكتروني.',
         'Send your enquiry about studying in Malaysia and the UNidex team will contact you by email.',
         body, '/contact', ' data-page="contact"')


def build_privacy():
    sections = [
        ('pv1', 'ما البيانات التي نجمعها', 'What we collect',
         'عند إرسال استفسار: الاسم، البريد الإلكتروني، ورقم الجوال وبلد الإقامة إن أدخلتهما، والخدمة والمستوى الدراسي والمؤسسة التي تهمك، ونص رسالتك، ولغة التواصل، ووقت موافقتك. عند إنشاء حساب: الاسم والبريد الإلكتروني وكلمة مرور مخزنة بشكل مشفّر غير قابل للاسترجاع.',
         'With an enquiry: your name, email, and phone and country if you give them; the service, study level and institution you are interested in; your message; your preferred language; and when you consented. With an account: your name, email and a password stored only as a one-way hash.'),
        ('pv2', 'لماذا نستخدمها', 'Why we use it',
         'للتواصل معك بشأن استفسارك، ومتابعة ملفك إذا اتفقنا على ذلك، وعرض التحديثات التي يعتمدها الفريق في بوابة الطالب. لا نبيع بياناتك ولا نستخدمها للإعلانات.',
         'To contact you about your enquiry, to follow your file if we agree to, and to show team-approved updates in the student portal. We do not sell your data or use it for advertising.'),
        ('pv3', 'من يستطيع رؤيتها', 'Who can see it',
         'أعضاء فريق UNidex المخوّلون فقط. الطلاب الآخرون لا يرون بياناتك، ولا ترى أنت ملاحظات الفريق الداخلية.',
         'Only authorised UNidex team members. Other students cannot see your data, and internal staff notes are not shown in the portal.'),
        ('pv4', 'المستندات', 'Documents',
         'لا يقبل هذا الموقع رفع المستندات. لا ترسل صور الجوازات أو الشهادات عبر نموذج الاستفسار.',
         'This website does not accept document uploads. Do not send passport or certificate images through the enquiry form.'),
        ('pv5', 'مدة الاحتفاظ', 'How long we keep it',
         'نحذف الاستفسارات المغلقة بعد فترة احتفاظ محددة (افتراضيًا 12 شهرًا) ما لم تتحول إلى ملف متابعة.',
         'Closed enquiries are deleted after a set retention period (12 months by default) unless they become a followed file.'),
        ('pv6', 'حقوقك', 'Your choices',
         'يمكنك طلب الاطلاع على بياناتك أو تصحيحها أو حذفها بإرسال استفسار تذكر فيه رقمك المرجعي. يُسجَّل الحذف دون الاحتفاظ ببياناتك الشخصية.',
         'You can ask to see, correct or delete your data by sending an enquiry with your reference. Deletions are logged without keeping your personal data.'),
        ('pv7', 'الأمان', 'Security',
         'يُنقل الموقع عبر اتصال مشفّر في بيئة التشغيل، وتُحمى الحسابات بكلمات مرور مشفّرة وتقييد لمحاولات الدخول المتكررة.',
         'In production the site is served over an encrypted connection; accounts are protected by hashed passwords and limits on repeated sign-in attempts.'),
    ]
    body_secs = ''.join(f'<section style="margin-bottom:26px">{t(k + "T", at, et, "h2")}{t(k + "D", ad, ed, "p")}</section>' for k, at, et, ad, ed in sections)
    body = f'''<section class="page-hero"><div class="wrap">{t("pvEyebrow", "الخصوصية", "Privacy", "span", 'class="eyebrow"')}{t("pvTitle", "إشعار الخصوصية", "Privacy notice", "h1")}{t("pvLead", "كيف تتعامل UNidex مع البيانات التي ترسلها عبر هذا الموقع.", "How UNidex handles the information you send through this website.", "p", 'class="lead"')}<p class="meta">{t("pvUpdated", "آخر تحديث: 13 ديسمبر 2026", "Last updated: 13 December 2026")}</p></div></section>
<section class="section"><div class="wrap" style="max-width:820px">{body_secs}</div></section>'''
    page('/privacy', 'privacy.html', 'tPrivacy', 'إشعار الخصوصية | UNidex', 'Privacy notice | UNidex', 'dPrivacy',
         'كيف تجمع UNidex بيانات الاستفسارات والحسابات وتستخدمها وتحميها.',
         'How UNidex collects, uses and protects enquiry and account information.',
         body, '', ' data-page="privacy"')


def build_not_found():
    body = f'''<section class="section"><div class="wrap" style="max-width:720px">{t("nfTitle", "لم نجد هذه الصفحة", "We could not find this page", "h1")}{t("nfLead", "ربما تغيّر الرابط. جرّب البحث في الجامعات أو ارجع إلى الصفحة الرئيسية.", "The link may have changed. Try searching universities or return to the home page.", "p", 'class="lead"')}<p><a class="btn btn-primary" href="/universities">{t("nfUni", "تصفّح الجامعات", "Browse universities")}</a> <a class="btn btn-secondary" href="/">{t("nfHome", "الصفحة الرئيسية", "Home page")}</a></p></div></section>'''
    page('', 'not-found.html', 'tNf', 'الصفحة غير موجودة | UNidex', 'Page not found | UNidex', 'dNf',
         'الصفحة المطلوبة غير موجودة.', 'The requested page does not exist.', body, '', ' data-page="not-found"')


DYNAMIC = {  # strings used only by site.js when rendering results
    'resultsN': ('{n} نتيجة', '{n} results'), 'results1': ('نتيجة واحدة', '1 result'), 'results0': ('لا توجد نتائج', 'No results'),
    'dirSources': ('المصادر الرسمية', 'Official sources'), 'dirVerified': ('آخر تحقق', 'Last verified'),
    'dirRegistration': ('فترة التسجيل لدى وزارة التعليم العالي', 'MOHE registration period'), 'dirPhone': ('الهاتف', 'Phone'),
    'dirEmail': ('البريد', 'Email'), 'dirAddress': ('العنوان', 'Address'), 'dirReview': ('بعض البيانات قيد المراجعة', 'Some details are under review'),
    'dirExpired': ('انتهت فترة التسجيل في سجل يوليو 2026', 'Registration period ended in the July 2026 register'),
    'pgShowing': ('عرض {a} من {n} برنامج', 'Showing {a} of {n} programmes'),
    'basis_per_year': ('سنويًا', 'per year'), 'basis_per_semester': ('لكل فصل', 'per semester'), 'basis_total_programme': ('إجمالي البرنامج', 'whole programme'), 'basis_per_credit': ('لكل ساعة معتمدة', 'per credit'),
    'st_international': ('دولي', 'international'), 'st_local': ('ماليزي', 'Malaysian'), 'feeNone': ('الرسوم غير مؤكدة بعد', 'Fee not yet verified'),
    'derivedFee': ('محسوب من الرسم المنشور', 'derived from the published fee'), 'save': ('احفظ', 'Save'), 'saved': ('محفوظ', 'Saved'),
    'addCompare': ('أضف للمقارنة', 'Add to compare'), 'inCompare': ('في المقارنة', 'In comparison'), 'cmpCount': ('{n} في المقارنة (حتى 4)', '{n} selected to compare (up to 4)'),
    'cmpEmpty': ('لم تختر شيئًا للمقارنة بعد.', 'Nothing selected to compare yet.'), 'duration': ('المدة', 'Duration'), 'level': ('المستوى', 'Level'),
    'faculty': ('الكلية', 'Faculty'), 'fees': ('الرسوم', 'Fees'), 'yearly': ('سنوي تقريبي', 'Yearly (indicative)'), 'institution': ('المؤسسة', 'Institution'),
    'state': ('الولاية', 'State'), 'website': ('الموقع الرسمي', 'Official website'), 'programmesN': ('البرامج في قاعدتنا', 'Programmes in our data'),
    'feeRange': ('نطاق الرسوم السنوية للدوليين', 'International yearly fee range'), 'u_years': ('سنوات', 'years'), 'u_semesters': ('فصول', 'semesters'), 'u_weeks': ('أسابيع', 'weeks'), 'u_months': ('أشهر', 'months'),
    'appFee': ('رسوم التقديم', 'Application fee'), 'fieldNote': ('تصنيف المجال من UNidex', 'Field grouping by UNidex'), 'remove': ('إزالة', 'Remove'),
    'savedEmpty': ('لا توجد عناصر محفوظة بعد. احفظ برامج أو جامعات من صفحات البحث.', 'Nothing saved yet. Save programmes or universities from the search pages.'),
    'eLevels': ('المستويات المعتادة لمؤهلك', 'Usual levels for your qualification'), 'eMatches': ('{n} برنامج مناسب في بياناتنا', '{n} matching programmes in our data'),
    'recTitle': ('اقتراحات مرتبة لك', 'Suggestions ranked for you'), 'why': ('لماذا؟', 'Why?'),
    'r_field': ('المجال يطابق اهتمامك', 'matches your field'), 'r_level': ('المستوى مناسب', 'suitable level'), 'r_within_budget': ('ضمن ميزانيتك', 'within your budget'),
    'r_fee_unknown': ('الرسوم غير مؤكدة', 'fee not verified'), 'r_state': ('في الولاية المفضلة', 'in your preferred state'),
    'r_institution_international': ('المؤسسة مسموح لها بالطلاب الدوليين', 'institution approved for international students'), 'r_verified_fee': ('رسوم منشورة مؤكدة', 'verified published fee'),
    'schWho': ('مؤهل', 'Open to'), 'nat_malaysian_or_international': ('الماليزيين والدوليين', 'Malaysian and international students'),
    'schValidity': ('الصلاحية', 'Validity'), 'schOfficial': ('التفاصيل الرسمية', 'Official details'), 'needsConfirm': ('يحتاج إلى تأكيد من المؤسسة', 'Confirmation required from the institution'), 'noFeeData': ('لا توجد رسوم مؤكدة لهذه الفلاتر.', 'No verified fees for these filters.'),
    'saveInst': ('احفظ الجامعة', 'Save university'), 'appWindow': ('فترة التقديم', 'Application window'),
    'm_january': ('يناير', 'January'), 'm_february': ('فبراير', 'February'), 'm_march': ('مارس', 'March'), 'm_april': ('أبريل', 'April'), 'm_may': ('مايو', 'May'), 'm_june': ('يونيو', 'June'),
    'm_july': ('يوليو', 'July'), 'm_august': ('أغسطس', 'August'), 'm_september': ('سبتمبر', 'September'), 'm_october': ('أكتوبر', 'October'), 'm_november': ('نوفمبر', 'November'), 'm_december': ('ديسمبر', 'December'), 'm_—': ('غير محدد', 'Not specified'), 'applyVia': ('اطلب مساعدة UNidex في التقديم', 'Ask UNidex to help you apply'),
    'askSources': ('المصادر', 'Sources'), 'askError': ('تعذّر الحصول على إجابة الآن. حاول لاحقًا أو تواصل معنا.', 'Could not get an answer right now. Try later or contact us.'),
    'askBusy': ('جارٍ البحث…', 'Searching…'),
    'dirShowing': ('عرض {a} من {n}', 'Showing {a} of {n}'), 'dirMore': ('عرض المزيد', 'Show more'),
    'dirIntlPeriod': ('فترة الموافقة', 'Approval period'),
    'waMsg': ('مرحبًا UNidex، أود الاستفسار عن الدراسة في ماليزيا.', "Hello UNidex, I'd like to ask about studying in Malaysia."),
    'viewProfile': ('عرض الملف', 'View profile'), 'ask': ('اسأل UNidex', 'Ask UNidex'), 'compare': ('قارن', 'Compare'),
    'levelsLabel': ('المستويات', 'Study levels'), 'areasLabel': ('أمثلة على مجالات الدراسة', 'Example study areas'),
    'moreN': ('+{n} أخرى', '+{n} more'), 'officialSite': ('الموقع الرسمي', 'Official website'),
    'cmpSelected': ('تم اختيار {n} من 3', '{n} of 3 selected'), 'cmpMax': ('يمكنك مقارنة 3 جامعات كحد أقصى.', 'You can compare up to 3 universities.'),
    'cmpNeed2': ('اختر جامعتين على الأقل للمقارنة.', 'Choose at least two universities to compare.'),
    'rowType': ('النوع', 'Type'), 'rowLocation': ('الموقع', 'Location'), 'rowLevels': ('المستويات', 'Study levels'),
    'rowAreas': ('مجالات الدراسة (أمثلة)', 'Study areas (examples)'), 'rowWebsite': ('الموقع الرسمي', 'Official website'),
    'rowChecked': ('آخر تحقق', 'Last checked'), 'factsTitle': ('معلومات أساسية', 'Key facts'),
    'confirmTitle': ('ما نؤكده معك', 'What we confirm with you'),
    'confirmText': ('الرسوم الدراسية، ومواعيد القبول، وشروط الالتحاق، واسم البرنامج الدقيق تتغير باستمرار، لذلك نؤكدها لك من مصدرها الرسمي عند الاستشارة.',
                    'Tuition fees, intakes, entry requirements and exact programme names change often, so we confirm them from the official source during your consultation.'),
    'optionsAt': ('التخصصات في هذه الجامعة', 'Study options at this university'), 'seeOptions': ('ابحث في تخصصاتها', 'Search its study options'),
    'locations': ('المواقع', 'Locations'), 'courses': ('أنواع الدورات', 'Course types'), 'notFound': ('لم نجد هذه الجامعة.', 'We could not find this university.'),
    'askAbout': ('اسأل عن هذا', 'Ask about this'), 'indicative': ('مدة تقريبية', 'Indicative duration'),
}


def write_strings():
    for k, (a, e) in DYNAMIC.items():
        s(k, a, e)
    js = '/* Generated by scripts/build_pages.py — do not edit by hand. */\nwindow.UNIDEX_STRINGS=' + json.dumps({'ar': AR, 'en': EN}, ensure_ascii=False, separators=(',', ':')) + ';\n'
    (FRONT / 'site' / 'strings.js').write_text(js, encoding='utf-8')


def build_auth():
    login_body = '''<div class="auth-main"><div class="auth-aside"><span class="eyebrow" data-i18n="loginSideKicker">حساب واحد. مكان واضح للمتابعة.</span><h1 data-i18n="loginSideTitle">أهلًا بعودتك إلى UNidex.</h1><p data-i18n="loginSideDesc">سجّل الدخول للاطلاع على التحديثات المنشورة لك. ويستخدم فريق UNidex المسار نفسه للوصول إلى مساحة العمل.</p><div class="auth-aside-rule"><span aria-hidden="true">✓</span><span data-i18n="loginSideNote">الطلاب لا يرون الملاحظات الداخلية للموظفين.</span></div></div>
<section class="auth-form-panel" aria-labelledby="login-title"><span class="eyebrow" data-i18n="loginKicker">دخول الحساب</span><h2 id="login-title" data-i18n="loginTitle">تسجيل الدخول</h2><p class="auth-caption" data-i18n="loginHelper">استخدم بريدك الإلكتروني، أو اسم المستخدم الخاص بالفريق.</p>
<form id="unidex-login-form" novalidate><label for="login-identity" data-i18n="loginIdentity">البريد الإلكتروني أو اسم المستخدم</label><input id="login-identity" name="identity" dir="ltr" autocomplete="username" required maxlength="80"><label for="login-pass" data-i18n="password">كلمة المرور</label><input id="login-pass" type="password" autocomplete="current-password" required maxlength="200"><p class="form-error" id="login-error-unified" role="alert" tabindex="-1" hidden></p><button class="btn-primary full" type="submit" id="login-submit" data-i18n="loginButton">دخول</button><p class="form-hint"><a href="/reset-password" data-i18n="forgotPw">نسيت كلمة المرور؟</a></p></form>
<div class="under-form"><span data-i18n="noAccount">ليس لديك حساب؟</span> <a href="/contact" data-i18n="createNow">أرسل استفسارًا أولًا</a></div><p class="demo-credentials" id="demo-login-note" hidden data-i18n="demoLoginNote">بيئة عرض: كلمات مرور الحسابات التجريبية تُضبط في ملف ‎.env المحلي، أو تظهر في نافذة الخادم عند أول تشغيل.</p></section></div>'''
    page('/login', 'unidex-login.html', 'tLogin', 'UNidex | تسجيل الدخول', 'UNidex | Sign in', 'dLogin',
         'تسجيل الدخول إلى بوابة طلاب UNidex أو مساحة عمل الفريق.', 'Sign in to the UNidex student portal or team workspace.',
         login_body, '', ' data-page="login"', '\n<link rel="stylesheet" href="/assets/unidex.css">\n<script src="/assets/unidex.js" defer></script>')
    reg_body = '''<div class="register-main"><div class="register-intro"><span class="eyebrow" data-i18n="registerKicker">بدعوة من فريق UNidex</span><h1 data-i18n="registerTitle">أنشئ حسابك مع UNidex</h1><p data-i18n="registerDesc">يرسل لك فريق UNidex رمز دعوة شخصيًا بعد التواصل معك. استخدمه هنا مع البريد الإلكتروني نفسه. بعد التسجيل يظهر حسابك بانتظار مراجعة الفريق، وليس كطلب جامعي مقدم.</p></div>
<section class="registration-panel" aria-labelledby="register-form-title"><div id="registration-closed" class="registration-closed" role="status" hidden><h2 data-i18n="closedTitle">إنشاء الحسابات متاح حاليًا بدعوة من الفريق فقط</h2><p data-i18n="closedDesc">لا يمكن إنشاء حساب جديد من هذه الصفحة الآن. أرسل استفسارك وسيتواصل معك فريق UNidex، وإذا اتفقنا على متابعة ملفك نرسل لك دعوة شخصية عند فتح التسجيل.</p><div class="closed-actions"><a class="btn-primary" href="/contact" data-i18n="closedEnquiry">أرسل استفسارًا</a><a class="btn-secondary" href="/login" data-i18n="closedSignIn">لدي حساب، تسجيل الدخول</a></div></div><h2 id="register-form-title" data-i18n="yourDetails">بيانات الحساب</h2><form id="unidex-register-form" novalidate><label for="reg-name" data-i18n="fullName">اسمك الكامل</label><input id="reg-name" name="full_name" autocomplete="name" required maxlength="100"><label for="reg-email" data-i18n="contactEmail">البريد الإلكتروني الذي وصلت إليه الدعوة</label><input id="reg-email" name="email" type="email" dir="ltr" inputmode="email" autocomplete="email" required maxlength="80"><p class="field-hint" data-i18n="noEmailSent">يجب أن يطابق البريد الإلكتروني الذي أرسل إليه الفريق رمز الدعوة.</p><label for="reg-service" data-i18n="interest">ما نوع المساعدة التي تبحث عنها؟</label><select id="reg-service" name="service" required><option value="" data-i18n="chooseService">اختر الخدمة</option><option value="university" data-i18n="university">القبول الجامعي</option><option value="english" data-i18n="englishCourse">معهد لغة إنجليزية</option><option value="other" data-i18n="otherService">استشارة دراسية أخرى</option></select><label for="reg-password" data-i18n="createPassword">أنشئ كلمة مرور</label><input id="reg-password" type="password" autocomplete="new-password" required maxlength="128" minlength="12"><p class="field-hint" data-i18n="passwordRules">12 حرفًا على الأقل، مع حروف إنجليزية كبيرة وصغيرة ورقم.</p><label for="reg-confirm" data-i18n="confirmPassword">أعد كتابة كلمة المرور</label><input id="reg-confirm" type="password" autocomplete="new-password" required maxlength="128"><div class="demo-invitation"><label for="reg-code" data-i18n="invitation">رمز الدعوة الشخصي</label><input id="reg-code" autocomplete="one-time-code" dir="ltr" required maxlength="80" placeholder="UNX-XXXX-XXXX-XXXX-XXXX"><p data-i18n="demoCodeNote">الرمز صالح لمرة واحدة ولمدة 7 أيام، ومرتبط ببريدك الإلكتروني. ليس لديك رمز؟ أرسل استفسارًا وسيتواصل معك الفريق.</p><p id="demo-code-note" hidden data-i18n="demoCodeAllowed">بيئة عرض: يقبل هذا الخادم أيضًا رمز العرض الذي يضبطه المسؤول في ملف ‎.env.</p></div><p class="form-error" id="register-error" role="alert" tabindex="-1" hidden></p><button class="btn-primary full" type="submit" id="register-submit" data-i18n="registerButton">إنشاء الحساب</button></form><div id="registration-success" class="registration-success" role="status" tabindex="-1" hidden><h2 data-i18n="createdTitle">تم إنشاء حسابك!</h2><p data-i18n="createdDesc">يمكنك الآن تسجيل الدخول. حسابك بانتظار مراجعة الفريق، ولم يُقدَّم طلب إلى أي جامعة أو جهة تأشيرات.</p><a class="btn-primary" href="/login" data-i18n="goToLogin">انتقل إلى تسجيل الدخول</a></div></section></div>'''
    page('/register', 'unidex-register.html', 'tRegister', 'UNidex | إنشاء حساب بدعوة', 'UNidex | Create an account by invitation', 'dRegister',
         'أنشئ حساب بوابة الطالب في UNidex باستخدام رمز الدعوة الشخصي الذي أرسله لك الفريق.',
         'Create your UNidex student-portal account with the personal invitation code the team sent you.',
         reg_body, '', ' data-page="register"', '\n<link rel="stylesheet" href="/assets/unidex.css">\n<script src="/assets/unidex.js" defer></script>')


if __name__ == '__main__':
    build_home(); build_universities(); build_directory(); build_programmes(); build_compare(); build_fees(); build_intakes(); build_scholarships(); build_eligibility(); build_saved(); build_institution(); build_programs(); build_english(); build_services()
    build_guide(); build_faq(); build_contact(); build_privacy(); build_not_found(); build_auth(); write_strings()
    missing = [k for k in AR if k not in EN]
    assert not missing, missing
    print(f'Built pages; {len(EN)} bilingual strings')
