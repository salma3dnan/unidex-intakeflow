"""UNidex education assistant (M11, Phase 5).

Grounded retrieval over the *verified* institution directory only. Every answer is assembled from stored, sourced
values and returns those sources; nothing is generated. Questions about fees, intakes, entry requirements or
programmes are answered honestly as "not yet in verified data" until the programme dataset exists.

Provider abstraction: ASSISTANT_PROVIDER selects how answers are phrased. Only 'none' (deterministic templates)
is implemented. A model provider may be added later behind this interface, server-side only, receiving only the
question (after the personal-data check below) and the retrieved public records - never student files or accounts.
"""
from __future__ import annotations

import os
import re

from . import directory

MAX_QUESTION = 300
SUPPORTED_PROVIDERS = {'none'}

PII = [re.compile(p) for p in (
    r'[\w.+-]+@[\w-]+\.[\w.-]+',                       # email
    r'(?:\+?\d[\s-]?){8,}',                            # phone / long numbers (IDs, passports)
    r'\b[A-Z]{1,2}\d{6,9}\b',                          # passport-like
)]
STOP = set('''the a an of in at on for to and or is are what where which who how many much does do can i my me about please tell
university universiti college kolej institute institution malaysia website site link state located location list
international students student approved approval fees fee tuition intake requirements programme program course
ما هي هو هل في من الى إلى على عن كم اين أين ماهو ماهي موقع رابط جامعة الجامعة كلية الكلية ولاية مدينة الطلاب طلاب الدوليين دوليين
رسوم الرسوم تخصص تخصصات شروط القبول موعد التسجيل'''.split())
INTENTS = {
    'website': ('website', 'site', 'link', 'url', 'موقع', 'رابط', 'الموقع'),
    'location': ('where', 'located', 'location', 'state', 'city', 'address', 'أين', 'اين', 'ولاية', 'مدينة', 'عنوان', 'تقع'),
    'international': ('international', 'foreign', 'دولي', 'الدوليين', 'دوليين', 'أجانب', 'الأجانب', 'kdn'),
    'unavailable': ('fee', 'fees', 'tuition', 'cost', 'price', 'intake', 'deadline', 'requirement', 'requirements', 'ielts', 'toefl',
                    'programme', 'program', 'course', 'major', 'scholarship', 'رسوم', 'الرسوم', 'تكلفة', 'سعر', 'موعد', 'التسجيل',
                    'شروط', 'القبول', 'تخصص', 'تخصصات', 'منحة', 'منح', 'آيلتس', 'ايلتس'),
}


# Common Arabic names -> abbreviation already stored in the verified directory (lookup aid only, adds no facts).
AR_ALIASES = {
    'مالايا': 'um', 'التكنولوجيا الماليزية': 'utm', 'بوترا': 'upm', 'الوطنية الماليزية': 'ukm', 'العلوم الماليزية': 'usm',
    'الإسلامية العالمية': 'uiam', 'الاسلامية العالمية': 'uiam', 'العلوم الإسلامية': 'usim', 'شمال ماليزيا': 'uum',
    'تكنولوجيا مارا': 'uitm', 'تايلورز': 'taylor', 'تايلور': 'taylor', 'ملتيميديا': 'multimedia',
}


class ProviderNotConfigured(RuntimeError):
    pass


def provider() -> str:
    p = (os.environ.get('ASSISTANT_PROVIDER') or 'none').strip().lower()
    if p not in SUPPORTED_PROVIDERS:
        raise ProviderNotConfigured(f'ASSISTANT_PROVIDER={p!r} is not implemented; supported: {sorted(SUPPORTED_PROVIDERS)}')
    return p


def contains_personal_data(text: str) -> bool:
    return any(p.search(text) for p in PII)


def _tokens(text: str) -> list[str]:
    text = text.lower().replace('\u2019', "'")
    for ar, key in AR_ALIASES.items():
        if ar in text:
            text += ' ' + key
    return [t for t in re.findall(r"[0-9a-z\u0621-\u064a\u00c0-\u024f]+", text) if len(t) > 1]


def _intents(tokens: list[str]) -> set[str]:
    return {k for k, words in INTENTS.items() if any(t in words for t in tokens)}


def _state(tokens: list[str]) -> str | None:
    joined = ' '.join(tokens)
    for key, (ar, en) in directory.STATES.items():
        if en.lower() in joined or ar in joined or key.replace('-', ' ') in joined:
            return key
    return None


def _match(tokens: list[str], qtext: str = '') -> list[dict]:
    terms = [t for t in tokens if t not in STOP]
    if not terms:
        return []
    scored = []
    for i in directory.load()['items']:
        abbrs = {a.lower() for a in [i.get('abbr') or '', *i.get('names_alt', [])] if a and len(a) <= 10}
        words = set(re.findall(r'\w+', i['_hay']))
        s = sum(3 for t in terms if t in abbrs) + sum(1 for t in terms if len(t) > 2 and t in words)
        if s and i['name'].lower() in qtext:
            s += 5
        if s:
            scored.append((s, i))
    if not scored:
        return []
    best = max(s for s, _ in scored)
    return [i for s, i in sorted(scored, key=lambda x: -x[0]) if s == best and best >= min(2, len(terms))][:3]


def _say(lang, ar, en):
    return ar if lang == 'ar' else en


def _describe(i: dict, intents: set[str], lang: str) -> str:
    cat = directory.CATEGORIES[i['category']][0 if lang == 'ar' else 1]
    st = directory.STATES.get(i.get('state'), (None, None))[0 if lang == 'ar' else 1]
    parts = [f"{i['name']} ({cat})"]
    if 'location' in intents or not intents:
        parts.append(_say(lang, f'الولاية: {st}', f'State: {st}') if st else _say(lang, 'الولاية غير مؤكدة بعد', 'State not yet verified'))
        if i.get('city'):
            parts.append(_say(lang, f"المدينة: {i['city']}", f"City: {i['city']}"))
    if 'website' in intents or not intents:
        parts.append(_say(lang, f"الموقع الرسمي: {i['website']}", f"Official website: {i['website']}") if i.get('website')
                     else _say(lang, 'الموقع الرسمي غير مؤكد بعد', 'Official website not yet verified'))
    if 'international' in intents or not intents:
        lab = directory.INTERNATIONAL.get(i.get('international'))
        parts.append(lab[0 if lang == 'ar' else 1] if lab else _say(lang, 'لا توجد معلومة مؤكدة عن قبول الطلاب الدوليين',
                                                                       'No verified information on international-student approval'))
    return parts[0] + ''.join('\n• ' + x for x in parts[1:])


def ask(question: str, lang: str = 'ar') -> dict:
    lang = 'en' if lang == 'en' else 'ar'
    q = (question or '').strip()
    base = {'mode': 'retrieval', 'provider': provider(), 'grounded': True, 'items': [], 'sources': []}
    if not 3 <= len(q) <= MAX_QUESTION:
        raise ValueError('question length')
    if contains_personal_data(q):
        return {**base, 'kind': 'personal_data', 'answer': _say(lang,
                'يبدو أن سؤالك يحتوي على بيانات شخصية (بريد أو رقم). لا ترسلها هنا؛ استخدم نموذج التواصل أو واتساب ليتابع معك فريقنا.',
                'Your question seems to contain personal details (an email or number). Please do not share them here; use the contact form or WhatsApp so our team can help.')}
    tokens = _tokens(q)
    intents = _intents(tokens)
    hits = _match(tokens, ' '.join(tokens))
    notes = []
    if 'unavailable' in intents:
        notes.append(_say(lang, 'الرسوم والتخصصات ومواعيد القبول وشروطه ليست ضمن البيانات المؤكدة بعد. لن نخمّنها؛ تحقّق من الموقع الرسمي أو اسأل فريقنا.',
                          'Fees, programmes, intakes and entry requirements are not in our verified data yet. We will not guess; check the official website or ask our team.'))
    if hits:
        lines = [_describe(i, intents - {'unavailable'}, lang) for i in hits]
        kind = 'institutions'
    else:
        st = _state(tokens)
        if st:
            res = directory.search(state=st, international='approved' if 'international' in intents else '', limit=8)
            name = directory.STATES[st][0 if lang == 'ar' else 1]
            hits = [directory.load_item(x['id']) for x in res['items']]
            lines = [_say(lang, f'وجدنا {res["count"]} مؤسسة في {name}' + (' مسموح لها بقبول طلاب دوليين' if 'international' in intents else '') + '. أمثلة:',
                          f'We found {res["count"]} institutions in {name}' + (' approved for international students' if 'international' in intents else '') + '. Examples:')]
            lines += [f"• {i['name']}" for i in hits]
            lines.append(_say(lang, f'القائمة كاملة: /directory?state={st}', f'Full list: /directory?state={st}'))
            kind = 'state_list'
        else:
            kind = 'no_match'
            lines = [] if notes else [_say(lang, 'لم أجد مؤسسة مطابقة في الدليل المؤكد. جرّب اسم المؤسسة أو اختصارها (مثل UM أو UTM)، أو تصفّح /directory.',
                                         'I could not find a matching institution in the verified directory. Try the institution name or abbreviation (e.g. UM, UTM), or browse /directory.')]
    sources, seen = [], set()
    for i in hits:
        for s in i.get('sources', []):
            if s['url'] not in seen:
                seen.add(s['url']); sources.append({'institution': i['id'], **s})
    return {**base, 'kind': kind, 'answer': ('\n\n' if kind == 'institutions' else '\n').join(lines) + ('\n\n' + '\n'.join(notes) if notes and lines else '\n'.join(notes)),
            'items': [{'id': i['id'], 'name': i['name'], 'last_verified': i.get('last_verified')} for i in hits],
            'sources': sources[:12],
            'disclaimer': _say(lang, 'إجابة مبنية فقط على بيانات مؤكدة من مصادر رسمية مع تاريخ التحقق. ليست استشارة قبول.',
                               'Answer built only from verified data from official sources with verification dates. Not admissions advice.')}
