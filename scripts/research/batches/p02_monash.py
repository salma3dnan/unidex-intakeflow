"""Programme batch P02 (2026-12-15): Monash University Malaysia undergraduate fees page (2027 fees)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from p01_um_hw import slug, field, write, D

SRC = {'id': 'monash-ug-fees', 'url': 'https://www.monash.edu.my/study/undergraduate/fees',
       'title': 'Monash University Malaysia - Undergraduate fees (2027 courses)', 'retrieved': D}
ROWS = """bachelor|Arts and Social Sciences|Bachelor of Arts and Social Sciences|3|44640|53280
bachelor|Arts and Social Sciences|Bachelor of Digital Media and Communication|3|44640|53280
bachelor|Arts and Social Sciences|Bachelor of Arts (Honours)|1|44640|51360
bachelor|Business|Bachelor of Business and Commerce|3|45600|54240
bachelor|Business|Bachelor in Actuarial Analytics|3|48480|57600
bachelor|Business|Bachelor of Digital Business|3|45600|54240
bachelor|Business|Bachelor of Business and Commerce (Honours)|1|45600|54240
bachelor|Business|Bachelor of Business and Commerce and Bachelor of Computer Science (double degree)|4|48480|57600
bachelor|Business|Bachelor of Business and Commerce and Bachelor of Digital Media and Communication (double degree)|4|45600|54240
bachelor|Engineering|Bachelor of Engineering (Honours)|4|56160|68160
bachelor|Information Technology|Bachelor of Computer Science|3|48480|57600
bachelor|Information Technology|Bachelor of Computer Science in Artificial Intelligence|3|48480|57600
bachelor|Information Technology|Bachelor of Computer Science in Data Science|3|48480|57600
bachelor|Information Technology|Bachelor of Computer Science (Honours)|1|48000|57120
bachelor|Jeffrey Cheah School of Medicine and Health Sciences|Bachelor of Medical Science and Doctor of Medicine|5|120960|148320
bachelor|Jeffrey Cheah School of Medicine and Health Sciences|Bachelor of Psychology|3|44640|53280
bachelor|Jeffrey Cheah School of Medicine and Health Sciences|Bachelor of Psychology and Business|3|45600|54240
bachelor|Jeffrey Cheah School of Medicine and Health Sciences|Bachelor of Human Nutrition|3|52800|63360
bachelor|Jeffrey Cheah School of Medicine and Health Sciences|Bachelor of Health Sciences (Honours)|1|45600|53760
bachelor|Jeffrey Cheah School of Medicine and Health Sciences|Bachelor of Medical Science (Honours)|1|51840|62880
bachelor|Jeffrey Cheah School of Medicine and Health Sciences|Bachelor of Psychology (Honours)|1|45600|53760
bachelor|Pharmacy|Bachelor of Pharmacy (Honours)|4|62400|74400
bachelor|Pharmacy|Bachelor of Pharmaceutical Science|3|52800|63360
bachelor|Pharmacy|Bachelor of Pharmaceutical Science (Honours)|1|49440|58080
bachelor|Science|Bachelor of Science|3|52800|63360
bachelor|Science|Bachelor of Applied Data Science|3|52800|63360
bachelor|Science|Bachelor of Food Science and Technology|3|52800|63360
bachelor|Science|Bachelor of Medical Bioscience|3|52800|64800
bachelor|Science|Bachelor of Science (Honours)|1|52800|62400
diploma|Other courses|Diploma in Business|2|36000|42240
language|Other courses|Monash English (20 weeks)|20w|12000|12600
language|Other courses|Monash English (10 weeks)|10w|7100|8000"""

def build():
    out = []
    for line in ROWS.splitlines():
        lvl, fac, title, dur, loc, intl = line.split('|')
        duration = {'value': int(dur[:-1]), 'unit': 'weeks'} if dur.endswith('w') else {'value': int(dur), 'unit': 'years'}
        basis = 'total_programme' if lvl == 'language' else 'per_year'
        out.append({'id': f'my-bc-monash-university-malaysia--{slug(title)}', 'institution_id': 'my-bc-monash-university-malaysia',
                    'title': title, 'level': lvl, 'field_of_study': field(title), 'campus': None, 'faculty': fac, 'duration': duration,
                    'study_mode': None, 'language_of_instruction': None, 'accreditation_status': None, 'mqa_ref': None,
                    'fees': [{'amount': int(loc), 'currency': 'MYR', 'basis': basis, 'student_type': 'local', 'academic_year': '2027'},
                             {'amount': int(intl), 'currency': 'MYR', 'basis': basis, 'student_type': 'international', 'academic_year': '2027',
                              'note': 'Page states 6% service tax applies to tuition and related fees for international students from 1 July 2025.'}],
                    'application_fee': {'amount': 100, 'currency': 'MYR', 'note': 'Once-only; registration RM200 once-only; general amenities RM100 per semester'},
                    'intakes': [], 'application_deadlines': [], 'entry_requirements': None, 'english_requirements': None,
                    'international_eligible': True, 'scholarships': [], 'application_url': None,
                    'verified_fields': ['title', 'level', 'faculty', 'duration', 'fees', 'application_fee', 'international_eligible'],
                    'unverified_fields': ['field_of_study'],
                    'sources': [{**SRC, 'supports': ['title', 'level', 'faculty', 'duration', 'fees', 'application_fee', 'international_eligible']}],
                    'notes': ['field_of_study is a UNidex classification of the title.'] + (['Fee is for the whole 20/10-week course as listed.'] if lvl == 'language' else []),
                    'last_verified': D})
    return out

if __name__ == '__main__':
    write('my-bc-monash-university-malaysia', build())
