"""Programme search, comparison, eligibility pathways and recommendations (M11, Phase 3).

Data: backend/intakeflow/data/programmes.json, exported from data/research/programmes with verified values only.
Nothing here invents fees, intakes or requirements: missing values stay missing and are reported as such.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from . import directory

DATA = Path(__file__).resolve().parent / 'data' / 'programmes.json'
MAX_LIMIT = 60
LEVELS = {
    'foundation': ('أساسي (فاونديشن)', 'Foundation'), 'certificate': ('شهادة', 'Certificate'), 'diploma': ('دبلوم', 'Diploma'),
    'advanced_diploma': ('دبلوم متقدم', 'Advanced diploma'), 'bachelor': ('بكالوريوس', 'Bachelor'),
    'postgraduate_certificate': ('شهادة دراسات عليا', 'Postgraduate certificate'), 'postgraduate_diploma': ('دبلوم دراسات عليا', 'Postgraduate diploma'),
    'master': ('ماجستير', 'Master'), 'doctorate': ('دكتوراه', 'Doctorate'), 'professional': ('مهني', 'Professional'),
    'language': ('برنامج لغة', 'Language programme'), 'short_course': ('دورة قصيرة', 'Short course'), 'tvet': ('تعليم تقني ومهني', 'TVET'),
}
FIELDS = {
    'engineering': ('الهندسة', 'Engineering'), 'computing': ('الحاسب وتقنية المعلومات', 'Computing & IT'),
    'medicine_health': ('الطب والعلوم الصحية', 'Medicine & health'), 'business': ('إدارة الأعمال والمحاسبة والمالية', 'Business, accounting & finance'),
    'islamic_studies': ('الدراسات الإسلامية', 'Islamic studies'), 'law': ('القانون', 'Law'), 'languages': ('اللغات واللسانيات', 'Languages & linguistics'),
    'education': ('التربية', 'Education'), 'built_environment': ('العمارة والبيئة العمرانية', 'Architecture & built environment'),
    'arts_design': ('الفنون والتصميم', 'Arts & design'), 'sport': ('علوم الرياضة', 'Sport science'), 'science': ('العلوم', 'Science'),
    'social_sciences': ('العلوم الاجتماعية والإنسانية', 'Social sciences & humanities'),
}
SORTS = {'title', 'fee_asc', 'fee_desc'}
STUDENT_TYPES = {'international', 'local'}
QUALIFICATIONS = {
    # qualification -> levels it typically leads to in Malaysian higher education (indicative only)
    'secondary_gcc': ['foundation', 'diploma', 'bachelor'], 'spm': ['foundation', 'diploma', 'certificate'],
    'igcse_olevel': ['foundation', 'diploma'], 'stpm': ['bachelor'], 'a_level': ['bachelor'], 'ib': ['bachelor'],
    'foundation': ['bachelor'], 'diploma': ['bachelor'], 'bachelor': ['master', 'postgraduate_diploma', 'postgraduate_certificate'],
    'master': ['doctorate'],
}
QUAL_NOTES = {
    'secondary_gcc': ('شهادة الثانوية الخليجية (مثل الثانوية العامة السعودية) تقبل عادةً في برامج الفاونديشن أو الدبلوم، وتقبلها بعض الجامعات مباشرة في البكالوريوس حسب المعدل والمواد. تأكد من شروط كل برنامج.',
                      'A GCC secondary certificate (e.g. Saudi General Secondary) usually leads to foundation or diploma; some universities accept it directly for bachelor entry depending on grades and subjects. Check each programme.'),
}


@lru_cache(maxsize=1)
def load() -> dict:
    data = json.loads(DATA.read_text(encoding='utf-8'))
    inst = {i['id']: i for i in directory.load()['items']}
    for p in data['items']:
        i = inst.get(p['institution_id'], {})
        p['_inst'] = i
        p['_hay'] = re.sub(r'\s+', ' ', ' '.join([p['title'], p.get('faculty') or '', i.get('name', ''), i.get('abbr') or '']).lower())
        p['_annual'] = {t: annual_fee(p, t) for t in STUDENT_TYPES}
        # comparisons, budgets and RM filters only use ringgit amounts; other currencies are shown as published
        p['_myr'] = {t: (a if a and a['currency'] == 'MYR' else None) for t, a in p['_annual'].items()}
    return data


def _years(p) -> float | None:
    d = p.get('duration')
    if not d:
        return None
    return {'years': 1, 'semesters': 0.5, 'months': 1 / 12, 'weeks': 1 / 52}.get(d.get('unit'), 0) * d['value'] or None


def annual_fee(p: dict, student_type: str) -> dict | None:
    """Indicative yearly tuition for comparison, derived only from a verified published fee."""
    for f in p.get('fees', []):
        if f['student_type'] != student_type:
            continue
        if f['basis'] == 'per_year':
            return {'amount': f['amount'], 'currency': f['currency'], 'derived': False}
        if f['basis'] == 'per_semester':
            return {'amount': round(f['amount'] * 2), 'currency': f['currency'], 'derived': True, 'how': 'per_semester x 2'}
        if f['basis'] == 'total_programme':
            y = _years(p)
            if y and y >= 1:
                return {'amount': round(f['amount'] / y), 'currency': f['currency'], 'derived': True, 'how': f'total / {y:g} years'}
    return None


def _label(table, key):
    return {'key': key, 'ar': table[key][0], 'en': table[key][1]} if key in table else None


def public(p: dict) -> dict:
    out = {k: v for k, v in p.items() if not k.startswith('_')}
    i = p['_inst']
    out['institution'] = {'id': i.get('id'), 'name': i.get('name'), 'category': i.get('category'), 'state': i.get('state'),
                          'website': i.get('website'), 'international': i.get('international')}
    out['level_label'] = _label(LEVELS, p['level'])
    out['field_label'] = _label(FIELDS, p.get('field_of_study'))
    out['annual_fee'] = p['_annual']
    return out


def _check(level='', field='', student_type='', sort='title', category='', state=''):
    if level and level not in LEVELS: raise ValueError('unknown level')
    if field and field not in FIELDS: raise ValueError('unknown field')
    if student_type and student_type not in STUDENT_TYPES: raise ValueError('unknown student type')
    if sort not in SORTS: raise ValueError('unknown sort')
    if category and category not in directory.CATEGORIES: raise ValueError('unknown category')
    if state and state not in directory.STATES: raise ValueError('unknown state')


def search(q='', level='', field='', institution='', category='', state='', student_type='international', max_fee=None,
           has_fee=False, sort='title', limit=30, offset=0) -> dict:
    _check(level, field, student_type, sort, category, state)
    st = student_type or 'international'
    terms = [t for t in re.split(r'\s+', (q or '').lower().strip()) if t][:6]
    hits = []
    for p in load()['items']:
        i = p['_inst']
        if level and p['level'] != level: continue
        if field and p.get('field_of_study') != field: continue
        if institution and p['institution_id'] != institution: continue
        if category and i.get('category') != category: continue
        if state and i.get('state') != state: continue
        if not all(t in p['_hay'] for t in terms): continue
        fee = p['_myr'][st]
        if (has_fee or max_fee is not None) and not fee: continue
        if max_fee is not None and fee['amount'] > max_fee: continue
        hits.append(p)
    if sort == 'title':
        hits.sort(key=lambda p: (p['title'].lower(), p['institution_id']))
    else:
        big = 10 ** 12
        hits.sort(key=lambda p: p['_myr'][st]['amount'] * (1 if sort == 'fee_asc' else -1) if p['_myr'][st] else big)
    limit = max(1, min(int(limit), MAX_LIMIT)); offset = max(0, int(offset))
    return {'count': len(hits), 'offset': offset, 'limit': limit, 'student_type': st, 'items': [public(p) for p in hits[offset:offset + limit]]}


def get(pid: str) -> dict | None:
    return next((public(p) for p in load()['items'] if p['id'] == pid), None)


def facets() -> dict:
    items = load()['items']
    count = lambda key, k: sum(1 for p in items if p.get(key) == k)
    insts = sorted({p['institution_id'] for p in items})
    by_id = {i['id']: i for i in directory.load()['items']}
    return {'total': len(items), 'with_fees': sum(1 for p in items if p.get('fees')),
            'levels': [{**_label(LEVELS, k), 'count': count('level', k)} for k in LEVELS if count('level', k)],
            'fields': [{**_label(FIELDS, k), 'count': count('field_of_study', k)} for k in FIELDS if count('field_of_study', k)],
            'institutions': [{'id': i, 'name': by_id.get(i, {}).get('name', i)} for i in insts],
            'notice_ar': 'التخصصات والرسوم منقولة من صفحات ووثائق رسمية للمؤسسات مع تاريخ التحقق. التصنيف حسب المجال من UNidex. الرسوم قابلة للتغيير؛ تحقّق من المؤسسة قبل الدفع.',
            'notice_en': 'Programmes and fees are taken from official institution pages and documents with a verification date. The field grouping is UNidex\'s. Fees change; confirm with the institution before paying.'}


def compare_programmes(ids: list[str]) -> list[dict]:
    want = [i for i in ids if re.fullmatch(r'my-[a-z0-9-]{1,90}--[a-z0-9-]{1,80}', i)][:4]
    found = {p['id']: p for p in load()['items'] if p['id'] in want}
    return [public(found[i]) for i in want if i in found]


def compare_institutions(ids: list[str]) -> list[dict]:
    out = []
    items = load()['items']
    for iid in [i for i in ids if re.fullmatch(r'my-[a-z0-9-]{1,90}', i)][:4]:
        inst = directory.get(iid)
        if not inst:
            continue
        progs = [p for p in items if p['institution_id'] == iid]
        fees = [p['_myr']['international']['amount'] for p in progs if p['_myr']['international']]
        inst['programme_summary'] = {'programmes': len(progs), 'with_international_fee': len(fees),
                                     'international_annual_min': min(fees) if fees else None,
                                     'international_annual_max': max(fees) if fees else None,
                                     'levels': sorted({p['level'] for p in progs})}
        out.append(inst)
    return out


def eligibility(qualification: str, student_type='international', field='', budget=None) -> dict:
    if qualification not in QUALIFICATIONS: raise ValueError('unknown qualification')
    _check(field=field, student_type=student_type)
    levels = QUALIFICATIONS[qualification]
    hits = []
    for p in load()['items']:
        if p['level'] not in levels or (field and p.get('field_of_study') != field):
            continue
        if student_type == 'international' and p.get('international_eligible') is not True:
            continue
        fee = p['_myr'][student_type]
        if budget is not None and (not fee or fee['amount'] > budget):
            continue
        hits.append(p)
    hits.sort(key=lambda p: (levels.index(p['level']), (p['_myr'][student_type] or {'amount': 10 ** 12})['amount']))
    note = QUAL_NOTES.get(qualification)
    return {'qualification': qualification, 'levels': [_label(LEVELS, l) for l in levels], 'count': len(hits),
            'items': [public(p) for p in hits[:30]],
            'note_ar': (note[0] + ' ' if note else '') + 'هذه مسارات دراسية معتادة وليست قرار قبول. شروط القبول الرسمية لكل برنامج لم تُجمع بعد، والقبول قرار المؤسسة وحدها.',
            'note_en': (note[1] + ' ' if note else '') + 'These are typical study pathways, not an admission decision. Official entry requirements for each programme are not collected yet; admission is decided by the institution.'}


def recommend(field='', level='', student_type='international', budget=None, state='', limit=10) -> dict:
    _check(level=level, field=field, student_type=student_type, state=state)
    scored = []
    for p in load()['items']:
        i, reasons, s = p['_inst'], [], 0.0
        if field:
            if p.get('field_of_study') != field: continue
            s += 3; reasons.append('field')
        if level:
            if p['level'] != level: continue
            s += 2; reasons.append('level')
        fee = p['_myr'][student_type]
        if budget is not None:
            if fee and fee['amount'] <= budget:
                s += 2; reasons.append('within_budget')
            elif fee:
                continue
            else:
                reasons.append('fee_unknown')
        if state and i.get('state') == state:
            s += 1; reasons.append('state')
        if student_type == 'international':
            if p.get('international_eligible') is not True: continue
            if i.get('international') == 'approved' or i.get('category') == 'public_university':
                s += 1; reasons.append('institution_international')
        if fee:
            s += 0.5; reasons.append('verified_fee')
        scored.append((s, p, reasons))
    scored.sort(key=lambda x: (-x[0], (x[1]['_myr'][student_type] or {'amount': 10 ** 12})['amount']))
    return {'count': len(scored), 'items': [{**public(p), 'score': s, 'reasons': r} for s, p, r in scored[:max(1, min(limit, 20))]],
            'method_ar': 'ترتيب شفاف: المجال (+3)، المستوى (+2)، ضمن الميزانية (+2)، الولاية المفضلة (+1)، مؤسسة مسموح لها بالطلاب الدوليين (+1)، رسوم مؤكدة (+0.5). ليس توصية قبول.',
            'method_en': 'Transparent ranking: field (+3), level (+2), within budget (+2), preferred state (+1), institution approved for international students (+1), verified fee (+0.5). Not an admission recommendation.'}


def intakes() -> dict:
    rows = []
    for p in load()['items']:
        for it in p.get('intakes', []):
            rows.append({'programme_id': p['id'], 'title': p['title'], 'institution': p['_inst'].get('name'), 'intake': it,
                         'deadlines': [d for d in p.get('application_deadlines', []) if not d.get('intake') or it.get('month', '') in d['intake']]})
    return {'count': len(rows), 'items': rows}


@lru_cache(maxsize=1)
def scholarships() -> dict:
    data = json.loads((DATA.parent / 'scholarships.json').read_text(encoding='utf-8'))
    names = {i['id']: i['name'] for i in directory.load()['items']}
    for s in data['items']:
        s['institution_name'] = names.get(s['institution_id'])
    return data


# ------------------------------------------------------------------ three-state eligibility (M11 student journey)
ENGLISH_TESTS = {'ielts', 'toefl_ibt', 'pte', 'muet'}


def assess(p: dict, profile: dict) -> dict:
    """Compare a student profile with a programme's *verified* published minimums.

    confirmed                - verified academic and English minimums exist and the profile meets both
    possible                 - the usual pathway fits and what is verified is met (or English is below and a
                               language pathway may be needed), but not everything can be checked
    insufficient_information - the profile or the programme lacks the data needed to check anything
    not_typical_pathway      - the programme level is not a usual next step for the stated qualification
    Never an admission decision: the institution decides.
    """
    reasons, qual = [], profile.get('qualification')
    if not qual or qual not in QUALIFICATIONS:
        return {'status': 'insufficient_information', 'reasons': ['profile_missing_qualification']}
    if p['level'] not in QUALIFICATIONS[qual] and p['level'] not in ('language',):
        return {'status': 'not_typical_pathway', 'reasons': ['level_not_usual_next_step']}
    academic = english = None
    er = p.get('entry_requirements') if isinstance(p.get('entry_requirements'), dict) else None
    if er and er.get('accepted_qualifications'):
        academic = qual in er['accepted_qualifications']
        reasons.append('academic_met' if academic else 'qualification_not_listed')
    else:
        reasons.append('academic_requirements_not_verified')
    en = p.get('english_requirements') if isinstance(p.get('english_requirements'), dict) else None
    test, score = profile.get('english_test'), profile.get('english_score')
    if en and any(k in en for k in ENGLISH_TESTS):
        if test in ENGLISH_TESTS and test in en and score is not None:
            english = float(score) >= float(en[test])
            reasons.append('english_met' if english else 'english_below_minimum')
        else:
            reasons.append('english_score_missing_or_test_not_listed')
    else:
        reasons.append('english_requirements_not_verified')
    if academic is False:
        status = 'not_typical_pathway'
    elif academic and english:
        status = 'confirmed'
    elif academic or english is not None:
        status = 'possible'
    else:
        status = 'insufficient_information'
    fee = p['_myr'][profile.get('student_type') or 'international'] if '_myr' in p else None
    budget = profile.get('budget_myr')
    if budget is not None:
        reasons.append('fee_unknown' if not fee else ('within_budget' if fee['amount'] <= budget else 'over_budget'))
    return {'status': status, 'reasons': reasons}


def personal_recommendations(profile: dict, limit: int = 20) -> dict:
    st = profile.get('student_type') or 'international'
    groups = {'confirmed': [], 'possible': [], 'insufficient_information': []}
    for p in load()['items']:
        if profile.get('preferred_field') and p.get('field_of_study') != profile['preferred_field']: continue
        if profile.get('preferred_level') and p['level'] != profile['preferred_level']: continue
        if st == 'international' and p.get('international_eligible') is not True: continue
        a = assess(p, profile)
        if a['status'] not in groups or 'over_budget' in a['reasons']: continue
        groups[a['status']].append((p, a))
    key = lambda pa: ((pa[0]['_myr'][st] or {'amount': 10 ** 12})['amount'], pa[0]['title'])
    return {k: [{**public(p), 'assessment': a} for p, a in sorted(v, key=key)[:limit]] for k, v in groups.items()} | {
        'counts': {k: len(v) for k, v in groups.items()},
        'note_ar': 'تأكيد الأهلية يعني أن ملفك يطابق الحد الأدنى المنشور والمؤكد فقط، وليس قبولًا. القرار النهائي للمؤسسة.',
        'note_en': 'Confirmed means your profile meets the verified published minimums only; it is not an offer. The institution decides.'}
