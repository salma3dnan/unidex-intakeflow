"""Read-only public catalogue (M10). Data lives in data/catalog.json and is reviewed through version control.

No fees, intakes, rankings or entry requirements are published: those are confirmed during consultation.
"""
from __future__ import annotations

import json
import unicodedata
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'data' / 'catalog.json'

LABELS = {
    'type': {
        'public': ('جامعة حكومية', 'Public university'),
        'private': ('جامعة خاصة', 'Private university'),
        'branch': ('فرع لجامعة دولية', 'International branch campus'),
    },
    'level': {
        'foundation': ('السنة التأسيسية', 'Foundation'),
        'diploma': ('الدبلوم', 'Diploma'),
        'bachelor': ('البكالوريوس', "Bachelor's"),
        'master': ('الماجستير', "Master's"),
        'doctorate': ('الدكتوراه', 'Doctorate (PhD)'),
    },
    'field': {
        'business': ('إدارة الأعمال والمحاسبة', 'Business & accounting'),
        'computing': ('الحاسوب وتقنية المعلومات', 'Computing & IT'),
        'engineering': ('الهندسة', 'Engineering'),
        'medicine_health': ('الطب والعلوم الصحية', 'Medicine & health sciences'),
        'pharmacy': ('الصيدلة', 'Pharmacy'),
        'science': ('العلوم', 'Science'),
        'social_sciences': ('العلوم الاجتماعية', 'Social sciences'),
        'education': ('التربية', 'Education'),
        'law': ('القانون', 'Law'),
        'islamic_studies': ('الدراسات الإسلامية', 'Islamic studies'),
        'arts_humanities': ('الآداب والعلوم الإنسانية', 'Arts & humanities'),
        'architecture_design': ('العمارة والتصميم', 'Architecture & design'),
        'hospitality': ('الضيافة والسياحة', 'Hospitality & tourism'),
        'communication': ('الإعلام والاتصال', 'Media & communication'),
        'agriculture': ('الزراعة', 'Agriculture'),
    },
    'state': {
        'kuala-lumpur': ('كوالالمبور', 'Kuala Lumpur'),
        'selangor': ('سلانغور', 'Selangor'),
        'putrajaya': ('بوتراجايا', 'Putrajaya'),
        'penang': ('بينانغ', 'Penang'),
        'johor': ('جوهور', 'Johor'),
    },
    'course_type': {
        'general': ('إنجليزية عامة', 'General English'),
        'intensive': ('برنامج مكثف', 'Intensive programme'),
        'academic': ('إنجليزية أكاديمية', 'Academic English'),
        'exam_prep': ('تحضير IELTS / TOEFL', 'IELTS / TOEFL preparation'),
        'business': ('إنجليزية للأعمال', 'Business English'),
    },
}

# Indicative ranges typical of Malaysian higher education; always confirmed per programme.
DURATIONS = {
    'foundation': ('سنة تقريبًا', 'About 1 year'),
    'diploma': ('سنتان إلى 3 سنوات', '2–3 years'),
    'bachelor': ('3 إلى 4 سنوات (وأكثر للطب)', '3–4 years (longer for medicine)'),
    'master': ('سنة إلى سنتين', '1–2 years'),
    'doctorate': ('3 سنوات أو أكثر', '3 years or more'),
}

LEVEL_ORDER = list(LABELS['level'])


def labels(kind: str, keys):
    table = LABELS[kind]
    return [{'key': k, 'ar': table[k][0], 'en': table[k][1]} for k in keys if k in table]


@lru_cache(maxsize=1)
def load() -> dict:
    data = json.loads(DATA.read_text(encoding='utf-8'))
    for item in data['institutions']:
        if item['type'] not in LABELS['type'] or item['state'] not in LABELS['state'] \
                or not set(item['levels']) <= set(LABELS['level']) or not set(item['fields']) <= set(LABELS['field']):
            raise ValueError(f"catalog.json: unknown label in {item['slug']}")
    return data


def _norm(text: str) -> str:
    text = unicodedata.normalize('NFKC', text or '').casefold()
    return ''.join(c for c in text if not unicodedata.category(c).startswith('M'))


def _matches(item: dict, q: str) -> bool:
    if not q:
        return True
    hay = _norm(' '.join([item['name_en'], item['name_ar'], item.get('city_en', ''), item.get('city_ar', ''), item['slug']]))
    return all(part in hay for part in _norm(q).split())


def institution_view(item: dict) -> dict:
    return {**item,
            'type_label': labels('type', [item['type']])[0],
            'state_label': labels('state', [item['state']])[0],
            'level_labels': labels('level', sorted(item['levels'], key=LEVEL_ORDER.index)),
            'field_labels': labels('field', item['fields'])}


def search_institutions(q: str = '', type_: str = '', state: str = '', level: str = '', field: str = '') -> list[dict]:
    out = []
    for item in load()['institutions']:
        if type_ and item['type'] != type_:
            continue
        if state and item['state'] != state:
            continue
        if level and level not in item['levels']:
            continue
        if field and field not in item['fields']:
            continue
        if not _matches(item, q):
            continue
        out.append(institution_view(item))
    return sorted(out, key=lambda x: x['name_en'])


def get_institution(slug: str) -> dict | None:
    for item in load()['institutions']:
        if item['slug'] == slug:
            return institution_view(item)
    return None


def study_options(q: str = '', type_: str = '', state: str = '', level: str = '', field: str = '') -> list[dict]:
    """Institution x study area x level combinations, derived only from the verified catalogue."""
    rows = []
    for item in search_institutions(q, type_, state, level, ''):
        fields = [f for f in item['fields'] if not field or f == field]
        levels = [lv for lv in sorted(item['levels'], key=LEVEL_ORDER.index) if lv != 'foundation' and (not level or lv == level)]
        for f in fields:
            if not levels:
                continue
            rows.append({'institution_slug': item['slug'], 'institution_en': item['name_en'], 'institution_ar': item['name_ar'],
                         'type_label': item['type_label'], 'state_label': item['state_label'],
                         'city_en': item['city_en'], 'city_ar': item['city_ar'], 'website': item['website'],
                         'field': labels('field', [f])[0],
                         'levels': [{**labels('level', [lv])[0], 'duration_ar': DURATIONS[lv][0], 'duration_en': DURATIONS[lv][1]} for lv in levels]})
    return rows


def language_centres(state: str = '', course_type: str = '', q: str = '') -> list[dict]:
    out = []
    for item in load()['language_centres']:
        if state and state not in item['states']:
            continue
        if course_type and course_type not in item['course_types']:
            continue
        if q and not _matches({**item, 'city_en': ' '.join(item['locations_en']), 'city_ar': ' '.join(item['locations_ar'])}, q):
            continue
        out.append({**item, 'course_labels': labels('course_type', item['course_types'])})
    return out


def facets() -> dict:
    data = load()
    return {'version': data['version'], 'notice_ar': data['notice_ar'], 'notice_en': data['notice_en'],
            'types': labels('type', LABELS['type']), 'states': labels('state', LABELS['state']),
            'levels': labels('level', LEVEL_ORDER), 'fields': labels('field', LABELS['field']),
            'course_types': labels('course_type', LABELS['course_type']),
            'counts': {'institutions': len(data['institutions']), 'language_centres': len(data['language_centres'])}}
