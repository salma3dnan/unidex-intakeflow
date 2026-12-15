"""Build private-HEI records from the parsed JPT register (Senarai Daftar IPTS) and KDN approval lists.

Inputs (parsed with parse_reg.py / parse_kdn.py from the official PDFs supplied by the owner):
  research_inputs/jpt_2026-07/register.json, kdn_active.json, kdn_inactive.json
Only institution-level fields are kept. Chief-executive names and personal contacts are deliberately dropped.
"""
import difflib, json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IN = ROOT / 'research_inputs' / 'jpt_2026-07'
D = '2026-12-15'
REG_DATE = '2026-07-31'
REG_SRC = {'id': 'jpt_register', 'url': 'https://jpt.mohe.gov.my/portal/index.php/ms/ipt/ipt-swasta/25-senarai-daftar-dan-statistik-ipt-swasta',
           'title': 'Senarai Daftar IPTS (kemaskini sehingga 31 Julai 2026)', 'publisher': 'Jabatan Pendidikan Tinggi (JPT), KPT',
           'retrieved': D, 'document': '7. Senarai Daftar IPTS 31 Julai 2026.pdf (supplied by the owner from the JPT Google Drive folder)'}
KDN_SRC = {'id': 'kdn_approval', 'url': REG_SRC['url'], 'title': 'Senarai IPTS yang mempunyai kelulusan pengambilan pelajar antarabangsa sehingga 31 Julai 2026 (aktif / tidak aktif)',
           'publisher': 'Jabatan Pendidikan Tinggi (JPT), KPT', 'retrieved': D, 'document': 'updated 20 Ogos 2026; supplied by the owner'}
CAT = {'UNIVERSITI SWASTA': ('private_university', 'pu'), 'KAMPUS CAWANGAN LUAR NEGERI': ('foreign_branch_campus', 'bc'),
       'KOLEJ UNIVERSITI SWASTA': ('private_university_college', 'uc'), 'KOLEJ SWASTA': ('private_college', 'pc')}
STATES = {'johor': 'johor', 'kedah': 'kedah', 'kelantan': 'kelantan', 'melaka': 'melaka', 'negeri sembilan': 'negeri-sembilan',
          'pahang': 'pahang', 'pulau pinang': 'penang', 'perak': 'perak', 'perlis': 'perlis', 'sabah': 'sabah', 'sarawak': 'sarawak',
          'selangor': 'selangor', 'terengganu': 'terengganu', 'kuala lumpur': 'kuala-lumpur', 'wilayah persekutuan kuala lumpur': 'kuala-lumpur',
          'putrajaya': 'putrajaya', 'labuan': 'labuan'}
GENERIC = re.compile(r'^(info|inquir|enquir|admission|admissions|admit|registr|marketing|contact|admin|hello|general|study|student|international|intl|office|pejabat|pentadbiran|pro|corporate|customer|support|webmaster|recruit|academic|akademik|hep|ukk)[a-z0-9._-]*@', re.I)
ADDR = re.compile(r'^(Lot|No\.?\s|No\.?\d|Level|Aras|Tingkat|Ting\.|Tkt|Blok|Block|Bangunan|Menara|Wisma|Kompleks|Komplek|Persiaran|Lebuh|Lebuhraya|Unit|Batu|KM|Km|PT\s?\d|Lorong|Taman|Plaza|Jalan|Jln|Chancellery|Suite|Kampung|Kg\.|Kawasan|Pusat|Bandar|Mukim|Peti|P\.?O\.?|Ground|First|Second|Third|Fourth|Fifth|Floor|Tower|Block|Wisma|Seksyen|Section|\d|[A-Z]-\d|G-|B-|A-)', re.I)
LABEL = re.compile(r'^(Nama\s*[Ll]ama|Alamat\s*[Ll]ama|Kampus\s*Cawangan|Premis\s*Tambahan|Premis|Lokasi|Nama\s*Baharu)\b', re.I)


def state_of(text):
    t = text.lower()
    hits = [v for k, v in STATES.items() if re.search(r'\b' + k + r'\b', t)]
    return hits[-1] if hits else None


def blocks(lines):
    """Split column-1 lines into name, address, old names, campuses."""
    name = [lines[0]]
    i = 1
    while i < len(lines) and len(name) < 5:
        l = lines[i]
        if ADDR.match(l) or re.search(r'\b\d{5}\b', l) or LABEL.match(l):
            break
        joined = ' '.join(name)
        if l.startswith('(') or joined.count('(') > joined.count(')') or '(' not in joined or re.match(r'^,?\s*(Kampus|Campus)\s+\w+', l):
            name.append(l); i += 1
            continue
        break
    return (' '.join(name),) + rest(lines[i:])


def rest(lines):
    addr, label, extra = [], None, {}
    for l in lines:
        m = LABEL.match(l)
        if m:
            label = re.sub(r'\s+', ' ', m.group(1)).lower(); extra.setdefault(label, []).append([l[m.end():].lstrip(' :')]); continue
        if label is None:
            addr.append(l)
        else:
            extra[label][-1].append(l)
    return ', '.join(a.rstrip(',') for a in addr), extra


def contacts(c2):
    txt = ''
    for l in c2:
        txt += (l if txt.endswith('-') or txt.endswith('@') or txt.endswith('.') else ' ' + l)
    phone = re.search(r'T\s?e\s?l\s*\.?\s*:?\s*([0-9][0-9 \-/+()]{6,40})', txt)
    web = re.search(r'Laman\s*web\s*:?\s*(\S+)', txt, re.I)
    emails = sorted(set(e.lower() for e in re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', txt) if GENERIC.match(e)))
    w = web.group(1).strip().rstrip(',;') if web and web.group(1) not in ('-', ':') else None
    if w and not re.search(r'\.[a-z]{2,}', w, re.I):
        w = None
    if w:
        w = 'https://' + re.sub(r'^https?://', '', w, flags=re.I).rstrip('/')
    return (phone.group(1).strip(' -/') if phone else None), (emails[0] if emails else None), w


def norm(s):
    s = s.lower().replace('&', ' and ')
    s = re.sub(r'\(.*?\)', ' ', s)
    s = re.sub(r'\b(sdn|bhd|the)\b', ' ', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def kdn_name(lines):
    out = []
    for l in lines:
        if re.match(r'^(SWASTA|UNIVERSITI SWASTA|KOLEJ)\s*[-–]', l):
            continue
        if re.match(r'^(Nama\s*[Ll]ama|\(Kampus|Alamat)', l):
            break
        out.append(l)
    return ' '.join(out).strip()


REVIEW = ROOT / 'data/research/review/register_name_review.json'


def reviewed(e):
    if not REVIEW.exists():
        return None
    for row in json.loads(REVIEW.read_text(encoding='utf-8'))['rows']:
        if row['page'] == e['page'] and e['c1'] and e['c1'][0] == row['first_line']:
            return row
    return None


def main():
    reg = json.loads((IN / 'register.json').read_text(encoding='utf-8'))
    recs, ids, report = [], set(), Counter()
    for e in reg:
        cat, pre = CAT[e['section']]
        name, addr, extra = blocks(e['c1'])
        rv = reviewed(e)
        if rv:  # manual line-layout review of this register row
            n = rv['name_lines']
            name = ' '.join(e['c1'][:n])
            addr, extra = rest(e['c1'][n:])
        eng = re.search(r'\(([^()]*[a-z][^()]*)\)\s*$', name)
        abbr = re.search(r'\(([A-Z][A-Za-z0-9&\-\. ]{1,14})\)', name)
        main_name = re.sub(r'\s+,', ',', re.sub(r'\s*\([^()]*\)\s*', ' ', name)).strip().rstrip(',')
        if rv and rv.get('name'):
            main_name = rv['name']
        phone, email, web = contacts(e['c2'])
        dates = re.findall(r'\d{1,2}/\d{1,2}/\d{4}', ' '.join(e['c4']))
        iso = ['-'.join(reversed(d.split('/'))).replace('-', '-') for d in dates]
        iso = [f'{y}-{int(m):02d}-{int(d):02d}' for d, m, y in (x.split('/') for x in dates)]
        status = 'registered'
        if len(iso) >= 2 and iso[1] < REG_DATE:
            status = 'registration_expired'
        sec_state = STATES.get((e['state'] or '').lower())
        addr_state = state_of(addr)
        slug = re.sub(r'[^a-z0-9]+', '-', norm(main_name)).strip('-')[:60] or f'bil-{e["bil"]}'
        rid = f'my-{pre}-{slug}'
        k = 2
        while rid in ids:
            rid = f'my-{pre}-{slug}-{k}'; k += 1
        ids.add(rid)
        sup = ['name', 'category', 'status', 'address', 'registration']
        r = {'id': rid, 'name': main_name, 'abbr': abbr.group(1) if abbr and abbr.group(1).isupper() else None,
             'names_alt': [eng.group(1).strip()] if eng and eng.group(1).strip() != (abbr.group(1) if abbr else '') else [],
             'category': cat, 'status': status, 'state': addr_state or sec_state, 'city': None, 'address': addr or None,
             'website': web, 'phone': phone, 'email': email,
             'registration': {'start': iso[0] if iso else None, 'end': iso[1] if len(iso) > 1 else None, 'register_edition': REG_DATE,
                              'register_section': f"{e['section']} - {e['state']}".strip(' -'), 'register_bil': e['bil'], 'register_page': e['page']},
             'old_names': [' '.join(x).strip() for x in extra.get('nama lama', []) if ' '.join(x).strip()],
             'campuses_listed': [' '.join(x).strip()[:200] for x in extra.get('kampus cawangan', []) if ' '.join(x).strip()],
             'verified_fields': [], 'unverified_fields': [], 'sources': [], 'last_verified': D, 'notes': []}
        if rv:
            r['name'] = rv.get('name', r['name'])
            if 'abbr' in rv: r['abbr'] = rv['abbr']
            if 'names_alt' in rv: r['names_alt'] = rv['names_alt']
            if rv.get('campus_note'): r['notes'].append(rv['campus_note'])
        if r['abbr']: sup.append('abbr')
        if r['names_alt']: sup.append('names_alt')
        if r['state']: sup.append('state')
        if web: sup.append('website')
        if phone: sup.append('phone')
        if email: sup.append('email')
        if addr_state and sec_state and addr_state != sec_state:
            r['notes'].append(f'Listed under the {e["state"]} section of the register, but the address is in {addr_state}.')
        if status == 'registration_expired':
            r['notes'].append(f'Registration period in the {REG_DATE} register ended on {iso[1]}; check the next register edition.')
        if rv:
            r['sources'].append({'id': 'name-review', 'url': REG_SRC['url'], 'title': 'Manual review of the register row layout',
                                 'retrieved': D, 'supports': ['name'] + (['names_alt'] if r['names_alt'] else []),
                                 'evidence': f'Register page {e["page"]}: first {rv["name_lines"]} line(s) of column 1 form the name; data/research/review/register_name_review.json'})
        elif re.search(r'\d|,\s|,$|\b(Jalan|Lot|Blok|Block|Complex|Tingkat|Laman|Centre|Kampus\s+\w+,)\b', main_name) or len(main_name) > 75:
            sup.remove('name')
            if 'abbr' in sup: sup.remove('abbr'); r['unverified_fields'].append('abbr')
            r['unverified_fields'].append('name')
            r['notes'].append(f'Name read from the register may include address text (PDF columns overlap); confirm on register page {e["page"]}.')
        r['verified_fields'] = sup
        r['sources'].append({**REG_SRC, 'supports': list(sup), 'evidence': f'Register page {e["page"]}, section {r["registration"]["register_section"]}, Bil. {e["bil"]}'})
        recs.append(r); report[cat] += 1

    # Official-website checks (data/research/review/website_checks.json)
    wp = ROOT / 'data/research/review/website_checks.json'
    if wp.exists():
        by = {r['id']: r for r in recs}
        for w in json.loads(wp.read_text(encoding='utf-8'))['rows']:
            r = by.get(w['id'])
            if not r or 'website' in r['verified_fields']:
                continue
            r['website'] = w['url']
            if w['status'] == 'verified':
                r['verified_fields'].append('website')
                r['sources'].append({'id': 'homepage', 'url': w['url'], 'title': 'Official website (homepage)', 'retrieved': w['checked'],
                                     'supports': ['website'], 'evidence': w['evidence']})
            else:
                r['unverified_fields'].append('website')
                r['notes'].append('Website is a candidate from the register email domain; not yet confirmed.')

    # KDN international-student approval
    index = []
    for r in recs:
        for n in [r['name']] + r['names_alt']:
            index.append((norm(n), r))
    kdn_rows = []
    manual = {}
    mp = ROOT / 'data/research/review/kdn_manual_matches.json'
    if mp.exists():
        manual = {(x['list'], x['page'], x['bil']): x for x in json.loads(mp.read_text(encoding='utf-8'))['rows']}
    by_id = {r['id']: r for r in recs}
    for fname, active in (('kdn_active.json', True), ('kdn_inactive.json', False)):
        for row in json.loads((IN / fname).read_text(encoding='utf-8')):
            nm = re.sub(r'^NAMA INSTITUSI\s*', '', kdn_name(row['name_lines']))
            nn = norm(nm.split('(')[0])
            nfull = norm(re.sub(r'\([^()]*\)', ' ', re.sub(r'\([^()]*\([^()]*\)[^()]*\)', ' ', nm)))
            campus = bool(re.search(r'\b(kampus|campus|cawangan)\b', nfull))
            base = re.split(r'\s(kampus|campus|cawangan)\s?', nn)[0].strip()
            best, score = None, 0
            exact = [r for key, r in index if key and key == nfull]
            if exact:
                best, score, campus = exact[0], 1.0, False
            for key, r in ([] if exact else index):
                s = 1.0 if key and (key == base or key == nn) else difflib.SequenceMatcher(None, base if campus else nn, key).ratio()
                if s > score:
                    best, score = r, s
            d = row['dates']
            entry = {'list': 'active' if active else 'inactive', 'bil': row['bil'], 'section': row['section'], 'name': nm,
                     'approval_start': '-'.join(reversed(d[2].split('.'))) if len(d) >= 4 else None,
                     'approval_end': '-'.join(reversed(d[3].split('.'))) if len(d) >= 4 else None,
                     'rating': row['rating'] or None, 'page': row['page'],
                     'matched_id': best['id'] if best and score >= 0.92 else None, 'match_score': round(score, 3)}
            entry['campus_row'] = campus
            mm = manual.get((entry['list'], row['page'], row['bil']))
            if mm and not entry['matched_id']:
                best = by_id[mm['id']]; campus = mm['campus']
                entry.update(matched_id=best['id'], campus_row=campus, manual_review=mm['reason'])
            kdn_rows.append(entry)
            if entry['matched_id'] and campus:
                best.setdefault('international_campus_approvals', []).append(
                    {k: entry[k] for k in ('name', 'list', 'approval_start', 'approval_end', 'rating')})
                continue
            if entry['matched_id'] and best.get('international_students') != 'approved':
                status = 'approved' if active else 'approval_inactive'
                if best.get('international_students') == 'approved' and not active:
                    continue
                best['international_students'] = status
                best['international_approval'] = {k: entry[k] for k in ('approval_start', 'approval_end', 'rating')}
                if 'international_students' not in best['verified_fields']:
                    best['verified_fields'].append('international_students')
                    best['sources'].append({**KDN_SRC, 'supports': ['international_students'],
                                            'evidence': f'{"Active" if active else "Inactive"} list page {row["page"]}, Bil. {row["bil"]}: "{nm}"'})
    files = {'private_university': 'private_universities.json', 'foreign_branch_campus': 'foreign_branch_campuses.json',
             'private_university_college': 'private_university_colleges.json', 'private_college': 'private_colleges.json'}
    for cat, fn in files.items():
        out = [r for r in recs if r['category'] == cat]
        (ROOT / 'data/research/institutions' / fn).write_text(json.dumps(
            {'category': cat, 'reference_list': 'mohe_private_hei_register', 'institutions': out}, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    ref = json.loads((ROOT / 'data/research/reference_lists/mohe_private_hei_register.json').read_text(encoding='utf-8'))
    ref.update({'retrieved': D, 'status': 'retrieved', 'latest_edition_seen': '7. Senarai Daftar IPTS 31 Julai 2026.pdf',
                'expected_count': len(recs), 'expected_by_category_register_2026_07': dict(report),
                'blocker': None, 'entries': [{'id': r['id'], 'name': r['name'], 'category': r['category']} for r in recs]})
    (ROOT / 'data/research/reference_lists/mohe_private_hei_register.json').write_text(json.dumps(ref, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    (ROOT / 'data/research/reference_lists/kdn_international_approval_2026_07.json').write_text(json.dumps({
        'list_id': 'kdn_international_approval_2026_07', 'title': KDN_SRC['title'], 'publisher': KDN_SRC['publisher'], 'url': KDN_SRC['url'],
        'retrieved': D, 'expected_count': None, 'note': 'Rows are institutions or campuses. matched_id is set only for a name match >= 0.92; unmatched rows need manual review.',
        'rows': kdn_rows, 'entries': []}, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    m = sum(1 for k in kdn_rows if k['matched_id'])
    print(dict(report), 'total', len(recs), '| KDN rows', len(kdn_rows), 'matched', m,
          '| approved', sum(1 for r in recs if r.get('international_students') == 'approved'),
          '| expired registrations', sum(1 for r in recs if r['status'] == 'registration_expired'))


if __name__ == '__main__':
    main()
