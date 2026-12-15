"""Programme batch P01 (2026-12-15): Universiti Malaya bachelor programmes (international fee schedule) and
Heriot-Watt University Malaysia (fees page). Values transcribed from official documents; see sources per record."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'data/research/programmes'
D = '2026-12-15'

def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:70]

# ---------------- Universiti Malaya ----------------
UM_FEE = {'id': 'um-fee-ug-intl', 'url': 'https://study.um.edu.my/doc/tution-fee/Fee%20Structure%2C%20UG%2C%20International%20-%20Updated%2022%20Oct%202025.pdf',
          'title': 'Universiti Malaya fee structure, bachelor programmes (international), academic session 2025/2026, updated 22 Oct 2025', 'retrieved': D}
UM_BRO = {'id': 'um-brochure-ug', 'url': 'https://study.um.edu.my/doc/brochures/brochure-undergraduate-2026.pdf',
          'title': 'Universiti Malaya undergraduate brochure 2026 (programme list by faculty)', 'retrieved': D}
# Rows whose amounts also appear in a second official UM document or search extract of the same PDF (cross-checked).
UM_CROSS = {'Bachelor of Medicine & Bachelor of Surgery', 'Bachelor of Biomedical Science', 'Bachelor of Nursing Science',
            'Bachelor of Malay Studies', 'Bachelor of Professional Malay Language', 'Bachelor of Malay Linguistics',
            'Bachelor of Malay Literature', 'Bachelor of Dental Surgery'}
UM = """Faculty of Languages and Linguistics|Bachelor of Arabic Language and Linguistics|65100
Faculty of Languages and Linguistics|Bachelor of Japanese Language and Linguistics|70000
Faculty of Languages and Linguistics|Bachelor of Chinese Language and Linguistics|65100
Faculty of Languages and Linguistics|Bachelor of English Language and Linguistics|70100
Faculty of Languages and Linguistics|Bachelor of French Language and Linguistics|65000
Faculty of Languages and Linguistics|Bachelor of German Language and Linguistics|65000
Faculty of Languages and Linguistics|Bachelor of Spanish Language and Linguistics|65000
Faculty of Languages and Linguistics|Bachelor of Italian Language and Linguistics|65000
Faculty of Languages and Linguistics|Bachelor of Tamil Language and Linguistics|65100
Faculty of Pharmacy|Bachelor of Pharmacy with Honours|280100
Faculty of Sports and Exercise Science|Bachelor of Sports Management|75100
Faculty of Sports and Exercise Science|Bachelor of Exercise Science|84700
Faculty of Built Environment|Bachelor of Science in Architecture|103900
Faculty of Built Environment|Bachelor of Building Surveying|85000
Faculty of Built Environment|Bachelor of Quantity Surveying|92900
Faculty of Built Environment|Bachelor of Real Estate|90100
Faculty of Built Environment|Bachelor of Urban and Regional Planning|96100
Faculty of Engineering|Bachelor of Civil Engineering|132100
Faculty of Engineering|Bachelor of Biomedical Engineering|132100
Faculty of Engineering|Bachelor of Electrical Engineering|132100
Faculty of Engineering|Bachelor of Mechanical Engineering|132100
Faculty of Engineering|Bachelor of Chemical Engineering|132100
Academy of Islamic Studies|Bachelor of Muamalat Management|69600
Academy of Islamic Studies|Bachelor of Shariah|60900
Academy of Islamic Studies|Bachelor of Usuluddin|60900
Academy of Islamic Studies|Bachelor of Al-Quran and Al-Hadith|60900
Academy of Islamic Studies|Bachelor of Shariah and Law|82500
Faculty of Medicine|Bachelor of Medicine & Bachelor of Surgery|673200
Faculty of Medicine|Bachelor of Biomedical Science|149200
Faculty of Medicine|Bachelor of Nursing Science|149200
Academy of Malay Studies|Bachelor of Malay Studies|76300
Academy of Malay Studies|Bachelor of Professional Malay Language|76300
Academy of Malay Studies|Bachelor of Malay Linguistics|76300
Academy of Malay Studies|Bachelor of Malay Literature|76300
Faculty of Business and Economics|Bachelor of Economics|77100
Faculty of Business and Economics|Bachelor in Accounting|99100
Faculty of Business and Economics|Bachelor of Business Administration|77100
Faculty of Business and Economics|Bachelor of Finance|84100
Faculty of Dentistry|Bachelor of Dental Surgery|655000
Faculty of Computer Science and Information Technology|Bachelor of Computer Science (Artificial Intelligence)|89200
Faculty of Computer Science and Information Technology|Bachelor of Computer Science (Software Engineering)|89200
Faculty of Computer Science and Information Technology|Bachelor of Computer Science (Computer System and Network)|89200
Faculty of Computer Science and Information Technology|Bachelor of Computer Science (Information Systems)|89200
Faculty of Computer Science and Information Technology|Bachelor of Computer Science (Multimedia Computing)|89200
Faculty of Computer Science and Information Technology|Bachelor of Computer Science (Data Science)|
Faculty of Science|Bachelor of Science in Ecology and Biodiversity|70600
Faculty of Science|Bachelor of Science in Biotechnology|70600
Faculty of Science|Bachelor of Science in Environmental Management|70600
Faculty of Science|Bachelor of Actuarial Science|78400
Faculty of Science|Bachelor of Science in Biochemistry|70600
Faculty of Science|Bachelor of Science in Statistics|70600
Faculty of Science|Bachelor of Science in Chemistry|78500
Faculty of Science|Bachelor of Science in Mathematics|78400
Faculty of Science|Bachelor of Science in Physics|70600
Faculty of Science|Bachelor of Science in Applied Geology|78400
Faculty of Science|Bachelor of Science in Microbiology and Molecular Genetics|70600
Faculty of Science|Bachelor of Science with Education|
Faculty of Arts and Social Sciences|Bachelor of Arts Anthropology and Sociology|60900
Faculty of Arts and Social Sciences|Bachelor of Geography|68100
Faculty of Creative Arts|Bachelor of Arts English|60900
Faculty of Arts and Social Sciences|Bachelor of Environmental Studies|75900
Faculty of Arts and Social Sciences|Bachelor of Arts International & Strategic Studies|65100
Faculty of Arts and Social Sciences|Bachelor of Arts Chinese Studies|68000
Faculty of Arts and Social Sciences|Bachelor of Arts Southeast Asian Studies|60900
Faculty of Arts and Social Sciences|Bachelor of Social Administration|60900
Faculty of Arts and Social Sciences|Bachelor of Media Studies|68100
Faculty of Arts and Social Sciences|Bachelor of East Asian Studies|60900
Faculty of Arts and Social Sciences|Bachelor of Arts History|61000
Faculty of Arts and Social Sciences|Bachelor of Arts Indian Studies|60900
Faculty of Creative Arts|Bachelor of Music|64500
Faculty of Creative Arts|Bachelor of Dance|62500
Faculty of Creative Arts|Bachelor of Drama|62100
Faculty of Creative Arts|Bachelor of Performing Arts|62500
Faculty of Education|Bachelor of Counselling|69600
Faculty of Education|Bachelor of Education Teaching English as a Second Language|75100
Faculty of Education|Bachelor of Early Childhood Education|69600
Faculty of Law|Bachelor of Laws|"""

# Second official UM fee table (Student Financial Centre, Bursary, ref. 22.11.2024, session 2025/2026) whose programme and
# fee are on the same line. Used to manually verify the irregular October 2025 schedule row by row (2026-12-15).
UM_BW_SRC = {'id': 'um-fee-ug-intl-bursary', 'url': 'https://study.um.edu.my/doc/tution-fee/tf-ug-prog-international/UG_BW.20252026%20(2)_.pdf',
             'title': 'Universiti Malaya Bursary - Tuition fees for undergraduate programme (international), session 2025/2026 (ref. 22.11.2024)', 'retrieved': D}
UM_BW = {'malay studies': 76300, 'professional malay language': 76300, 'malay linguistics': 76300, 'malay literature': 76300,
 'arabic language and linguistics': 65100, 'japanese language and linguistics': 70000, 'chinese language and linguistics': 65100,
 'tamil language and linguistics': 65100, 'english language and linguistics': 70100, 'french language and linguistics': 65000,
 'german language and linguistics': 65000, 'spanish language and linguistics': 65000, 'italian language and linguistics': 65000,
 'laws': 98300, 'science in architecture': 103900, 'building surveying': 85000, 'quantity surveying': 92900, 'real estate': 90100,
 'urban and regional planning': 96100, 'pharmacy with honours': 280100, 'sports management': 75100, 'exercise science': 82400,
 'civil engineering': 132100, 'biomedical engineering': 132100, 'electrical engineering': 132100, 'mechanical engineering': 132100,
 'chemical engineering': 132100, 'medicine & bachelor of surgery': 673200, 'biomedical science': 149200, 'nursing science': 149200,
 'economics': 77100, 'in accounting': 99100, 'business administration': 77100, 'finance': 84100, 'muamalat management': 69600,
 'shariah': 60900, 'usuluddin': 60900, 'al-quran and al-hadith': 60900, 'shariah and law': 82500, 'counselling': 69600,
 'education teaching english as a second language': 75100, 'early childhood education': 69600, 'arts anthropology and sociology': 60900,
 'geography': 68100, 'arts english': 60900, 'environmental studies': 75900, 'arts international & strategic studies': 65100,
 'arts southeast asian studies': 60900, 'east asian studies': 59400, 'arts indian studies': 60900, 'media studies': 66600,
 'arts chinese studies': 68000, 'social administration': 60900, 'arts history': 60900, 'music': 62500, 'drama': 62100, 'dance': 62500,
 'performing arts': 62500, 'computer science (computer system and network)': 89200, 'computer science (artificial intelligence)': 89200,
 'computer science (information systems)': 89200, 'computer science (software engineering)': 89200, 'computer science (multimedia computing)': 89200,
 'computer science (data science)': 160100, 'science in chemistry': 78500, 'science in ecology and biodiversity': 70600, 'science in physics': 70600,
 'science in environmental management': 70600, 'science in applied geology': 78400, 'science in biochemistry': 70600, 'science in mathematics': 78400,
 'science in biotechnology': 70600, 'actuarial science': 78400, 'science in microbiology and molecular genetics': 70600, 'science in statistics': 70600,
 'dental surgery': 655000}


def um_bw(title):
    k = title.lower().removeprefix('bachelor of ').removeprefix('bachelor ').strip()
    return UM_BW.get(k)


FIELD = [('Engineering', 'engineering'), ('Computer', 'computing'), ('Medicine', 'medicine_health'), ('Nursing', 'medicine_health'),
         ('Biomedical Science', 'medicine_health'), ('Dental', 'medicine_health'), ('Pharmacy', 'medicine_health'),
         ('Accounting', 'business'), ('Business', 'business'), ('Finance', 'business'), ('Economics', 'business'), ('Actuarial', 'business'),
         ('Muamalat', 'islamic_studies'), ('Shariah', 'islamic_studies'), ('Usuluddin', 'islamic_studies'), ('Quran', 'islamic_studies'),
         ('Laws', 'law'), ('Language', 'languages'), ('Malay', 'languages'), ('Arts English', 'languages'), ('Education', 'education'),
         ('Counselling', 'education'), ('Architecture', 'built_environment'), ('Surveying', 'built_environment'), ('Real Estate', 'built_environment'),
         ('Planning', 'built_environment'), ('Music', 'arts_design'), ('Dance', 'arts_design'), ('Drama', 'arts_design'), ('Performing', 'arts_design'),
         ('Sports', 'sport'), ('Exercise', 'sport'), ('Science', 'science'), ('Arts', 'social_sciences'), ('Geography', 'social_sciences'),
         ('Studies', 'social_sciences'), ('Social', 'social_sciences')]

def field(t):
    return next((f for k, f in FIELD if k in t), None)

def um():
    progs = []
    for line in UM.splitlines():
        fac, title, fee = line.split('|')
        p = {'id': f'my-ua-um--{slug(title)}', 'institution_id': 'my-ua-um', 'title': title, 'level': 'bachelor',
             'field_of_study': field(title), 'campus': None, 'faculty': fac, 'duration': None, 'study_mode': None,
             'language_of_instruction': None, 'accreditation_status': None, 'mqa_ref': None, 'fees': [], 'application_fee': None,
             'intakes': [], 'application_deadlines': [], 'entry_requirements': None, 'english_requirements': None,
             'international_eligible': None, 'scholarships': [], 'application_url': 'https://study.um.edu.my/programmes',
             'verified_fields': ['title', 'level', 'faculty', 'application_url'], 'unverified_fields': ['field_of_study'],
             'sources': [{**UM_BRO, 'supports': ['title', 'level', 'faculty']},
                         {'id': 'um-programmes', 'url': 'https://study.um.edu.my/programmes', 'title': 'UM programmes and how to apply', 'retrieved': D, 'supports': ['application_url']}],
             'notes': ['field_of_study is a UNidex classification of the title, not an official value.'], 'last_verified': D}
        bw = um_bw(title)
        note = 'Schedule states fees are based on the minimum or common period of study; accommodation not included; subject to change.'
        if fee and bw == int(fee):
            p['fees'] = [{'amount': int(fee), 'currency': 'MYR', 'basis': 'total_programme', 'student_type': 'international', 'academic_year': '2025/2026', 'note': note}]
            p['international_eligible'] = True
            p['verified_fields'] += ['fees', 'international_eligible']
            p['sources'] += [{**UM_FEE, 'supports': ['fees', 'international_eligible']}, {**UM_BW_SRC, 'supports': ['fees']}]
            p['notes'].append('Manually verified: the same amount appears on the programme\'s own line in the UM Bursary table.')
        elif fee and bw:
            p['fees'] = [{'amount': int(fee), 'currency': 'MYR', 'basis': 'total_programme', 'student_type': 'international', 'academic_year': '2025/2026', 'note': note}]
            p['international_eligible'] = True
            p['unverified_fields'] += ['fees']; p['verified_fields'] += ['international_eligible']
            p['sources'] += [{**UM_FEE, 'supports': ['international_eligible']}, {**UM_BW_SRC, 'supports': []}]
            p['notes'].append(f'Two official UM fee documents disagree (RM {int(fee):,} in the Oct 2025 schedule vs RM {bw:,} in the Bursary table ref. 22.11.2024); not published until UM confirms.')
        elif bw:
            p['fees'] = [{'amount': bw, 'currency': 'MYR', 'basis': 'total_programme', 'student_type': 'international', 'academic_year': '2025/2026', 'note': note}]
            p['international_eligible'] = True
            p['verified_fields'] += ['fees', 'international_eligible']
            p['sources'].append({**UM_BW_SRC, 'supports': ['fees', 'international_eligible']})
            p['notes'].append('Fee from the UM Bursary table (ref. 22.11.2024), where programme and fee share one line; not found in the Oct 2025 schedule.')
        else:
            p['notes'].append('Listed in the 2026 brochure; no international fee row found in either UM international fee table.')
        progs.append(p)
    return progs

# ---------------- Heriot-Watt University Malaysia ----------------
HW_SRC = {'id': 'hw-fees', 'url': 'https://www.hw.ac.uk/malaysia/study/fees-and-funding/tuition-fees',
          'title': 'Heriot-Watt University Malaysia - Tuition fees 2026/2027', 'retrieved': D}
HW = """foundation|Foundation in Science|29370|39718.20|total_programme
foundation|Foundation in Business|26490|36252|total_programme
bachelor|BSc (Hons) Actuarial Science|45240|55035.20|per_year
bachelor|MA (Hons) Accounting and Business Finance|39300|51007.20|per_year
bachelor|BBA (Hons) Business Administration|39300|51007.20|per_year
bachelor|MA (Hons) Business and Finance|39300|51007.20|per_year
bachelor|MA (Hons) Finance with Data Analytics|39300|51007.20|per_year
bachelor|MA (Hons) International Business Management|39300|51007.20|per_year
bachelor|MA (Hons) International Business Management with Marketing|39300|49046.20|per_year
bachelor|BSc (Hons) Information Systems with Data Analytics|41160|51304|per_year
bachelor|MEng (Hons) Civil Engineering|46350|59529.60|per_year
bachelor|BSc (Hons) Computing Science|41160|51304|per_year
bachelor|MEng (Hons) Chemical Engineering|46350|59529.60|per_year
bachelor|MEng (Hons) Electrical and Electronic Engineering|46350|59529.60|per_year
bachelor|MEng (Hons) Mechanical Engineering|46350|59529.60|per_year
bachelor|MEng (Hons) Robotic and Mechatronic Engineering|46350|59529.60|per_year
bachelor|BSc (Hons) Psychology|39300|51007.20|per_year
bachelor|BSc (Hons) Psychology with Management|39300|51007.20|per_year
bachelor|BSc (Hons) Psychology with Marketing|39300|51007.20|per_year
bachelor|BSc (Hons) Quantity Surveying|39300|51007.20|per_year
bachelor|BSc (Hons) Statistical Data Science|45240|55035.20|per_year
master|MSc Business Strategy, Leadership and Change|51110|63875.60|total_programme
master|Master of Business Administration|62820|73935|total_programme
master|Master of Business Administration (Part-Time)|62820|73935|total_programme
master|MSc International Business Management|51110|63875.60|total_programme
master|MSc Petroleum Engineering|51110|63875.60|total_programme
doctorate|PhD Business and Administration (full-time)|36500|42612|per_year
doctorate|PhD Business and Administration (part-time)|18250|21306|per_year
doctorate|PhD Building (full-time)|40200|47276|per_year
doctorate|PhD Building (part-time)|20100|23638|per_year
doctorate|PhD Computer Science (full-time)|36500|42612|per_year
doctorate|PhD Computer Science (part-time)|18250|21306|per_year
doctorate|PhD Statistics (full-time)|36500|42612|per_year
doctorate|PhD Statistics (part-time)|18250|21306|per_year
doctorate|PhD Engineering and Engineering Trades (full-time)|40200|47276|per_year
doctorate|PhD Engineering and Engineering Trades (part-time)|20100|23638|per_year
doctorate|PhD Social and Behavioural Science (full-time)|36500|42612|per_year
doctorate|PhD Social and Behavioural Science (part-time)|18250|21306|per_year"""

def hw():
    out = []
    for line in HW.splitlines():
        lvl, title, loc, intl, basis = line.split('|')
        num = lambda x: float(x) if '.' in x else int(x)
        mode = 'part_time' if 'part-time' in title.lower() or 'Part-Time' in title else 'full_time'
        out.append({'id': f'my-bc-heriot-watt-university-malaysia--{slug(title)}', 'institution_id': 'my-bc-heriot-watt-university-malaysia',
                    'title': title, 'level': lvl, 'field_of_study': field(title), 'campus': 'Putrajaya', 'faculty': None, 'duration': None,
                    'study_mode': mode, 'language_of_instruction': None, 'accreditation_status': None, 'mqa_ref': None,
                    'fees': [{'amount': num(loc), 'currency': 'MYR', 'basis': basis, 'student_type': 'local', 'academic_year': '2026/2027'},
                             {'amount': num(intl), 'currency': 'MYR', 'basis': basis, 'student_type': 'international', 'academic_year': '2026/2027',
                              'note': 'International figure includes 6% service tax for non-Malaysian students (expanded SST from 1 July 2025), per the fees page.'}],
                    'application_fee': None, 'intakes': [], 'application_deadlines': [], 'entry_requirements': None, 'english_requirements': None,
                    'international_eligible': True, 'scholarships': [], 'application_url': None,
                    'verified_fields': ['title', 'level', 'fees', 'international_eligible', 'study_mode'],
                    'unverified_fields': ['field_of_study', 'campus'],
                    'sources': [{**HW_SRC, 'supports': ['title', 'level', 'fees', 'international_eligible', 'study_mode']}],
                    'notes': ['field_of_study is a UNidex classification; campus from the institution register address (Putrajaya), not the fees page.'],
                    'last_verified': D})
    return out

def write(iid, progs):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f'{iid}.json').write_text(json.dumps({'institution_id': iid, 'batch': 'P01', 'programmes': progs}, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(iid, len(progs))

if __name__ == '__main__':
    write('my-ua-um', um()); write('my-bc-heriot-watt-university-malaysia', hw())
