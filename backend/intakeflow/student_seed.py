"""SYNTHETIC, explicitly published student views. No real client information.

Idempotent: existing student logins/publications are not changed on restart.
Staff-side case events and later edits NEVER auto-publish to students.
"""
import os
from datetime import datetime, timedelta, timezone
from argon2 import PasswordHasher
from sqlalchemy import select
from .models import Case, StudentAccount, StudentPublication, StudentPublicRequirement, StudentPublicMilestone, PublicationRecord


def seed_student_demo(session):
    if session.scalar(select(StudentAccount.id).limit(1)):
        return False
    cases = {c.code: c for c in session.scalars(select(Case).where(Case.code.in_(['IF-0001', 'IF-0003', 'IF-0005'])))}
    if len(cases) != 3:
        return False
    ph = PasswordHasher()
    session.add_all([
        StudentAccount(username='demo.student1', display_name='مايا نور',case_id=cases['IF-0001'].id, password_hash=ph.hash(os.getenv('DEMO_STUDENT_PASSWORD','<redacted-M09-demo-password>'))),
        StudentAccount(username='demo.student2', display_name='هناء إدريس',case_id=cases['IF-0003'].id,password_hash=ph.hash(os.getenv('DEMO_STUDENT2_PASSWORD','<redacted-M09-demo-password>'))),
        StudentAccount(username='demo.student3', display_name='دينا أيوب',case_id=cases['IF-0005'].id,password_hash=ph.hash(os.getenv('DEMO_STUDENT3_PASSWORD','<redacted-M09-demo-password>'))),
    ])
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    maya = StudentPublication(case_id=cases['IF-0001'].id,reference='IF-0001', program_ar='دبلوم إدارة الأعمال',program_en='Business Diploma',
        stage_ar='مراجعة مستندات الطلب',stage_en='Reviewing application documents',
        summary_ar='الملف قيد المتابعة. هذه المعلومات منشورة لك للتوضيح ولا تعني صدور قرار قبول.',
        summary_en='Your file is being followed up. This update does not mean an admission decision has been issued.',
        next_step_ar='يرجى تجهيز نسخة أوضح من السجل الأكاديمي والتواصل مع مسؤول المتابعة.',
        next_step_en='Prepare a clearer transcript copy and contact your case coordinator.',
        action_required=True,published=True,published_at=now)
    maya.requirements = [
        StudentPublicRequirement(label_ar='السجل الأكاديمي', label_en='Academic transcript',status='needed',
            instruction_ar='مطلوب نسخة واضحة؛ النسخة السابقة لم تكن مقروءة.',instruction_en='A clear copy is needed; the previous copy could not be read.'),
        StudentPublicRequirement(label_ar='نسخة جواز السفر',label_en='Passport copy',status='confirmed',
            instruction_ar=None,instruction_en=None)]
    maya.milestones = [
        StudentPublicMilestone(title_ar='فتح ملف المتابعة',title_en='Case opened',occurred_on=now.date()-timedelta(days=21),
            description_ar='تم إنشاء سجل لمتابعة الطلب.',description_en='A record was created to follow the application.'),
        StudentPublicMilestone(title_ar='مراجعة قائمة المستندات',title_en='Document checklist reviewed',occurred_on=now.date()-timedelta(days=2),
            description_ar='تم تحديد المستند الذي يحتاج إلى نسخة أوضح.',description_en='A document requiring a clearer copy was identified.')]
    hana = StudentPublication(case_id=cases['IF-0003'].id,reference='IF-0003', program_ar='التحضير للغة الإنجليزية',program_en='English preparation',
        stage_ar='جمع المستندات',stage_en='Collecting documents',
        summary_ar='نراجع المستندات اللازمة للانتقال إلى الخطوة التالية.',summary_en='We are reviewing the documents needed for the next step.',
        next_step_ar='جهّزي السجل الأكاديمي، واسألي الفريق عن حالة نسخة جواز السفر.',
        next_step_en='Prepare your academic transcript and ask the team about your passport copy.',
        action_required=True,published=True,published_at=now)
    hana.requirements=[
        StudentPublicRequirement(label_ar='السجل الأكاديمي',label_en='Academic transcript',status='needed',instruction_ar='لم يُسجل استلامه بعد.',instruction_en='Not recorded as received yet.'),
        StudentPublicRequirement(label_ar='نسخة جواز السفر',label_en='Passport copy',status='unknown',instruction_ar='الحالة قيد التحقق؛ لا تحتاجين لإعادة الإرسال قبل التأكيد.',instruction_en='Status is being checked; do not resend until confirmed.')]
    hana.milestones=[StudentPublicMilestone(title_ar='بدء المتابعة',title_en='Follow-up started',occurred_on=now.date()-timedelta(days=11),description_ar='بدأت متابعة المستندات.',description_en='Document follow-up started.')]
    session.add_all([maya,hana])
    session.flush()
    # Baseline synthetic publications are marked as imported fixture snapshots,
    # not as actual UNidex staff approvals.
    from .publication import public_content
    import json
    for pub in (maya,hana):
        session.add(PublicationRecord(case_id=pub.case_id,version=1,kind='legacy_import',
            actor_id=None,occurred_at=now,content_json=json.dumps(public_content(pub),ensure_ascii=False),
            reason='Synthetic demonstration baseline; not customer approved'))
    session.commit()
    return True
