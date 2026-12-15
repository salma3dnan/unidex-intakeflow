"""Read-only directory of Malaysian higher-education institutions built from the research dataset.

The data file is produced by scripts/research/export_directory.py and contains verified values only.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'data' / 'directory.json'

CATEGORIES = {
    'public_university': ('جامعة حكومية', 'Public university'),
    'private_university': ('جامعة خاصة', 'Private university'),
    'foreign_branch_campus': ('فرع لجامعة أجنبية', 'Foreign university branch campus'),
    'private_university_college': ('كلية جامعية خاصة', 'Private university college'),
    'private_college': ('كلية خاصة', 'Private college'),
    'polytechnic': ('بوليتكنك', 'Polytechnic'),
    'community_college': ('كلية مجتمع', 'Community college'),
}
STATES = {
    'johor': ('جوهور', 'Johor'), 'kedah': ('قدح', 'Kedah'), 'kelantan': ('كلنتن', 'Kelantan'), 'melaka': ('ملاكا', 'Melaka'),
    'negeri-sembilan': ('نيجري سمبيلان', 'Negeri Sembilan'), 'pahang': ('باهانغ', 'Pahang'), 'penang': ('بينانغ', 'Penang'),
    'perak': ('بيراك', 'Perak'), 'perlis': ('برليس', 'Perlis'), 'sabah': ('صباح', 'Sabah'), 'sarawak': ('سراوق', 'Sarawak'),
    'selangor': ('سلانغور', 'Selangor'), 'terengganu': ('ترنغانو', 'Terengganu'), 'kuala-lumpur': ('كوالالمبور', 'Kuala Lumpur'),
    'putrajaya': ('بوتراجايا', 'Putrajaya'), 'labuan': ('لابوان', 'Labuan'),
}
INTERNATIONAL = {
    'approved': ('مسموح لها بقبول طلاب دوليين (قائمة JPT/KDN)', 'Approved to recruit international students (JPT/KDN list)'),
    'approval_inactive': ('موافقة قبول الطلاب الدوليين غير سارية', 'International-student approval not active'),
}
MAX_LIMIT = 60


@lru_cache(maxsize=1)
def load() -> dict:
    data = json.loads(DATA.read_text(encoding='utf-8'))
    for item in data['items']:
        hay = ' '.join([item['name'], item.get('abbr') or '', *item.get('names_alt', []), item.get('city') or '', item.get('address') or ''])
        item['_hay'] = re.sub(r'\s+', ' ', hay.lower())
    return data


def _label(table, key):
    return {'key': key, 'ar': table[key][0], 'en': table[key][1]} if key in table else None


def public(item: dict) -> dict:
    out = {k: v for k, v in item.items() if not k.startswith('_')}
    out['category_label'] = _label(CATEGORIES, item['category'])
    out['state_label'] = _label(STATES, item.get('state'))
    out['international_label'] = _label(INTERNATIONAL, item.get('international'))
    return out


def search(q: str = '', category: str = '', state: str = '', international: str = '', limit: int = 30, offset: int = 0) -> dict:
    if category and category not in CATEGORIES:
        raise ValueError('unknown category')
    if state and state not in STATES:
        raise ValueError('unknown state')
    if international and international not in INTERNATIONAL:
        raise ValueError('unknown international status')
    limit = max(1, min(int(limit), MAX_LIMIT)); offset = max(0, int(offset))
    terms = [t for t in re.split(r'\s+', (q or '').lower().strip()) if t][:6]
    hits = [i for i in load()['items']
            if (not category or i['category'] == category) and (not state or i.get('state') == state)
            and (not international or i.get('international') == international)
            and all(t in i['_hay'] for t in terms)]
    return {'count': len(hits), 'offset': offset, 'limit': limit, 'items': [public(i) for i in hits[offset:offset + limit]]}


def get(item_id: str) -> dict | None:
    for i in load()['items']:
        if i['id'] == item_id:
            return public(i)
    return None


def load_item(item_id: str) -> dict | None:
    return next((i for i in load()['items'] if i['id'] == item_id), None)


def facets() -> dict:
    items = load()['items']
    by_cat = {}
    for i in items:
        by_cat[i['category']] = by_cat.get(i['category'], 0) + 1
    return {'categories': [{**_label(CATEGORIES, k), 'count': by_cat.get(k, 0)} for k in CATEGORIES],
            'states': [_label(STATES, k) for k in STATES],
            'international': [_label(INTERNATIONAL, k) for k in INTERNATIONAL],
            'total': len(items),
            'notice_ar': 'المصدر: قوائم رسمية (وزارة التعليم العالي، JPT، JPPKK) مع تاريخ التحقق لكل مؤسسة. تحقّق دائمًا من الموقع الرسمي قبل التقديم.',
            'notice_en': 'Source: official lists (MOHE, JPT, JPPKK) with a verification date for every institution. Always confirm on the official website before applying.'}
