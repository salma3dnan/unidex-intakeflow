# SUPERSEDED by data/research/batches/P04_utm.json (do not rerun; kept for history).
"""Programme batch P03 (2026-12-15): UTM international undergraduate fees page - MJIIT programmes (named rows).
Field-level fee bands on the same page are not attached to individual programmes (no programme list there)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from p01_um_hw import slug, field, write, D

SRC = {'id': 'utm-ug-intl-fees', 'url': 'https://admission.utm.my/programme-fees-ug-international/',
       'title': 'UTM - International Undergraduate Fees', 'retrieved': D}
ROWS = [('Bachelor of Electronic Systems Engineering with Honours', 81196), ('Bachelor of Mechanical Precision Engineering with Honours', 81196),
        ('Bachelor of Chemical Process Engineering with Honours', 81196), ('Bachelor in Software Engineering with Honours', 82256),
        ('Bachelor of Science (Industrial Mathematics) with Honours', 82256)]

def build():
    return [{'id': f'my-ua-utm--{slug(t)}', 'institution_id': 'my-ua-utm', 'title': t, 'level': 'bachelor', 'field_of_study': field(t),
             'campus': None, 'faculty': 'Malaysia-Japan International Institute of Technology (MJIIT)', 'duration': {'value': 8, 'unit': 'semesters'},
             'study_mode': None, 'language_of_instruction': None, 'accreditation_status': None, 'mqa_ref': None,
             'fees': [{'amount': a, 'currency': 'MYR', 'basis': 'total_programme', 'student_type': 'international', 'academic_year': None,
                       'note': 'Total tuition for 8 semesters incl. 6% SST, for students exempted from the bridging programme; registration RM6,152 and service RM1,090 per normal semester listed separately; refundable personal bond required.'}],
             'application_fee': None, 'intakes': [], 'application_deadlines': [], 'entry_requirements': None, 'english_requirements': None,
             'international_eligible': True, 'scholarships': [], 'application_url': 'https://admission.utm.my',
             'verified_fields': ['title', 'level', 'faculty', 'duration', 'fees', 'international_eligible', 'application_url'],
             'unverified_fields': ['field_of_study'],
             'sources': [{**SRC, 'supports': ['title', 'level', 'faculty', 'duration', 'fees', 'international_eligible', 'application_url']}],
             'notes': ['field_of_study is a UNidex classification of the title.'], 'last_verified': D} for t, a in ROWS]

if __name__ == '__main__':
    write('my-ua-utm', build())
