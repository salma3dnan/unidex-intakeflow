from __future__ import annotations
from datetime import date, datetime, timezone
from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, CheckConstraint, Boolean, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


class Staff(Base):
    __tablename__ = 'staff'
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default='staff')
    __table_args__ = (CheckConstraint("role IN ('admin', 'staff')", name='ck_staff_role'),)


class Partner(Base):
    __tablename__ = 'partners'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)


class Stage(Base):
    __tablename__ = 'stages'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    sequence: Mapped[int] = mapped_column(Integer, unique=True, nullable=False)


class Case(Base):
    __tablename__ = 'cases'
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(16), unique=True, nullable=False)
    student_alias: Mapped[str] = mapped_column(String(100), nullable=False)
    program: Mapped[str] = mapped_column(String(120), nullable=False)
    intake_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    assigned_staff_id: Mapped[int | None] = mapped_column(ForeignKey('staff.id'), nullable=True)
    partner_id: Mapped[int | None] = mapped_column(ForeignKey('partners.id'), nullable=True)
    stage_id: Mapped[int] = mapped_column(ForeignKey('stages.id'), nullable=False)
    stage_started_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    assigned_staff: Mapped[Staff | None] = relationship()
    partner: Mapped[Partner | None] = relationship()
    stage: Mapped[Stage] = relationship()
    documents: Mapped[list[DocumentRequirement]] = relationship(back_populates='case', cascade='all, delete-orphan')
    tasks: Mapped[list[FollowupTask]] = relationship(back_populates='case', cascade='all, delete-orphan')
    events: Mapped[list[CaseEvent]] = relationship(back_populates='case')


class DocumentRequirement(Base):
    __tablename__ = 'document_requirements'
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey('cases.id', ondelete='CASCADE'), nullable=False)
    label: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default='missing')
    correction_reason: Mapped[str | None] = mapped_column(String(40))
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    case: Mapped[Case] = relationship(back_populates='documents')
    __table_args__ = (
        CheckConstraint("status IN ('missing', 'received', 'correction', 'verified')", name='ck_doc_status'),
        CheckConstraint("(status = 'correction' AND correction_reason IS NOT NULL AND correction_reason IN ('unreadable', 'expired', 'missing_page', 'mismatch', 'other')) OR (status <> 'correction' AND correction_reason IS NULL)", name='ck_doc_reason_consistency'),
        UniqueConstraint('case_id','label',name='uq_case_document'))


class FollowupTask(Base):
    __tablename__ = 'followup_tasks'
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey('cases.id', ondelete='CASCADE'), nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    case: Mapped[Case] = relationship(back_populates='tasks')


class CaseEvent(Base):
    __tablename__ = 'case_events'
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey('cases.id', ondelete='RESTRICT'), nullable=False)
    actor_id: Mapped[int | None] = mapped_column(ForeignKey('staff.id'))
    event_type: Mapped[str] = mapped_column(String(45), nullable=False)
    message: Mapped[str] = mapped_column(String(300), nullable=False)
    payload_json: Mapped[str] = mapped_column(Text, nullable=False, default='{}')
    happened_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    case: Mapped[Case] = relationship(back_populates='events')
    actor: Mapped[Staff | None] = relationship()


class StudentAccount(Base):
    """Separate identity realm; never use staff credentials for student routes."""
    __tablename__ = 'student_accounts'
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    case_id: Mapped[int | None] = mapped_column(ForeignKey('cases.id', ondelete='RESTRICT'), unique=True, nullable=True)
    service_interest: Mapped[str | None] = mapped_column(String(32))
    registration_state: Mapped[str] = mapped_column(String(30), nullable=False, default='linked')
    registered_at: Mapped[datetime | None] = mapped_column(DateTime)
    contact_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    case: Mapped[Case | None] = relationship()
    __table_args__ = (
        CheckConstraint("registration_state IN ('pending_review','linked')",name='ck_student_registration_state'),
        CheckConstraint("service_interest IN ('university','english','other') OR service_interest IS NULL",name='ck_student_service_interest'),
    )


class StudentAccountLink(Base):
    """Append-only record of explicitly verified staff account-to-case association."""
    __tablename__ = 'student_account_links'
    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey('student_accounts.id',ondelete='RESTRICT'),nullable=False,unique=True)
    case_id: Mapped[int] = mapped_column(ForeignKey('cases.id',ondelete='RESTRICT'),nullable=False,unique=True)
    staff_id: Mapped[int] = mapped_column(ForeignKey('staff.id',ondelete='RESTRICT'),nullable=False)
    evidence_note: Mapped[str] = mapped_column(String(300),nullable=False)
    linked_at: Mapped[datetime] = mapped_column(DateTime,nullable=False,default=utc_now)


class StudentPublication(Base):
    """An explicitly approved *snapshot*, not the current internal case state."""
    __tablename__ = 'student_publications'
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey('cases.id', ondelete='RESTRICT'), unique=True, nullable=False)
    reference: Mapped[str] = mapped_column(String(25), nullable=False)
    program_ar: Mapped[str] = mapped_column(String(160), nullable=False)
    program_en: Mapped[str] = mapped_column(String(160), nullable=False)
    stage_ar: Mapped[str | None] = mapped_column(String(160))
    stage_en: Mapped[str | None] = mapped_column(String(160))
    summary_ar: Mapped[str] = mapped_column(String(500), nullable=False)
    summary_en: Mapped[str] = mapped_column(String(500), nullable=False)
    next_step_ar: Mapped[str | None] = mapped_column(String(500))
    next_step_en: Mapped[str | None] = mapped_column(String(500))
    action_required: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime)
    requirements: Mapped[list[StudentPublicRequirement]] = relationship(back_populates='publication', cascade='all, delete-orphan')
    milestones: Mapped[list[StudentPublicMilestone]] = relationship(back_populates='publication', cascade='all, delete-orphan')


class StudentPublicRequirement(Base):
    __tablename__ = 'student_public_requirements'
    id: Mapped[int] = mapped_column(primary_key=True)
    publication_id: Mapped[int] = mapped_column(ForeignKey('student_publications.id', ondelete='CASCADE'), nullable=False)
    label_ar: Mapped[str] = mapped_column(String(160), nullable=False)
    label_en: Mapped[str] = mapped_column(String(160), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    instruction_ar: Mapped[str | None] = mapped_column(String(350))
    instruction_en: Mapped[str | None] = mapped_column(String(350))
    publication: Mapped[StudentPublication] = relationship(back_populates='requirements')
    __table_args__ = (CheckConstraint("status IN ('needed','received','confirmed','unknown')", name='ck_student_public_req_status'),)


class StudentPublicMilestone(Base):
    __tablename__ = 'student_public_milestones'
    id: Mapped[int] = mapped_column(primary_key=True)
    publication_id: Mapped[int] = mapped_column(ForeignKey('student_publications.id', ondelete='CASCADE'), nullable=False)
    title_ar: Mapped[str] = mapped_column(String(160), nullable=False)
    title_en: Mapped[str] = mapped_column(String(160), nullable=False)
    occurred_on: Mapped[date | None] = mapped_column(Date)
    description_ar: Mapped[str | None] = mapped_column(String(350))
    description_en: Mapped[str | None] = mapped_column(String(350))
    publication: Mapped[StudentPublication] = relationship(back_populates='milestones')

class PublicationDraft(Base):
    """Private editable candidate; never served from a student endpoint."""
    __tablename__ = 'publication_drafts'
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey('cases.id', ondelete='RESTRICT'), unique=True, nullable=False)
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    base_head_version: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    content_json: Mapped[str] = mapped_column(Text, nullable=False)
    updated_by_id: Mapped[int] = mapped_column(ForeignKey('staff.id', ondelete='RESTRICT'), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    __table_args__ = (CheckConstraint('revision > 0', name='ck_pub_draft_revision'),
        CheckConstraint('base_head_version >= 0', name='ck_pub_draft_base'))


class PublicationRecord(Base):
    """Append-only audit and immutable payload of each release or withdrawal."""
    __tablename__ = 'publication_records'
    id: Mapped[int] = mapped_column(primary_key=True)
    case_id: Mapped[int] = mapped_column(ForeignKey('cases.id', ondelete='RESTRICT'), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    kind: Mapped[str] = mapped_column(String(24), nullable=False)
    actor_id: Mapped[int | None] = mapped_column(ForeignKey('staff.id', ondelete='RESTRICT'))
    occurred_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    content_json: Mapped[str | None] = mapped_column(Text)
    reason: Mapped[str | None] = mapped_column(String(300))
    __table_args__ = (
        UniqueConstraint('case_id', 'version', name='uq_publication_case_version'),
        CheckConstraint("kind IN ('legacy_import','published','corrected','withdrawn')", name='ck_publication_kind'),
        CheckConstraint('version > 0', name='ck_publication_version'),
    )


# ---------------------------------------------------------------------------
# M10: public enquiries, personal invitations, shared rate limiting, deletion log
# ---------------------------------------------------------------------------
ENQUIRY_SERVICES = ('university', 'english', 'summer', 'application', 'visa', 'arrival', 'accommodation', 'other')
ENQUIRY_STATUSES = ('new', 'contacted', 'in_progress', 'closed')


class Enquiry(Base):
    """A prospective student's question. Personal data is minimal and staff-only."""
    __tablename__ = 'enquiries'
    id: Mapped[int] = mapped_column(primary_key=True)
    reference: Mapped[str] = mapped_column(String(16), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(120), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(32))
    country: Mapped[str | None] = mapped_column(String(60))
    service: Mapped[str] = mapped_column(String(32), nullable=False)
    study_level: Mapped[str | None] = mapped_column(String(32))
    institution_slug: Mapped[str | None] = mapped_column(String(80))
    message: Mapped[str] = mapped_column(Text, nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(2), nullable=False, default='ar')
    consent_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default='new')
    assigned_staff_id: Mapped[int | None] = mapped_column(ForeignKey('staff.id', ondelete='SET NULL'))
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    assigned_staff: Mapped[Staff | None] = relationship()
    events: Mapped[list['EnquiryEvent']] = relationship(back_populates='enquiry', cascade='all, delete-orphan', passive_deletes=True)
    __table_args__ = (
        CheckConstraint("service IN ('university','english','summer','application','visa','arrival','accommodation','other')", name='ck_enquiry_service'),
        CheckConstraint("status IN ('new','contacted','in_progress','closed')", name='ck_enquiry_status'),
        CheckConstraint("preferred_language IN ('ar','en')", name='ck_enquiry_language'),
    )


class EnquiryEvent(Base):
    """Append-only staff activity on an enquiry (status, assignment, notes)."""
    __tablename__ = 'enquiry_events'
    id: Mapped[int] = mapped_column(primary_key=True)
    enquiry_id: Mapped[int] = mapped_column(ForeignKey('enquiries.id', ondelete='CASCADE'), nullable=False, index=True)
    actor_id: Mapped[int | None] = mapped_column(ForeignKey('staff.id', ondelete='SET NULL'))
    event_type: Mapped[str] = mapped_column(String(30), nullable=False)
    detail: Mapped[str] = mapped_column(String(500), nullable=False)
    happened_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    enquiry: Mapped[Enquiry] = relationship(back_populates='events')
    actor: Mapped[Staff | None] = relationship()


class StudentInvitation(Base):
    """Single-use, expiring, email-bound invitation. Only a hash of the code is stored."""
    __tablename__ = 'student_invitations'
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    code_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    created_by_id: Mapped[int] = mapped_column(ForeignKey('staff.id', ondelete='RESTRICT'), nullable=False)
    enquiry_id: Mapped[int | None] = mapped_column(ForeignKey('enquiries.id', ondelete='SET NULL'))
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    used_at: Mapped[datetime | None] = mapped_column(DateTime)
    account_id: Mapped[int | None] = mapped_column(ForeignKey('student_accounts.id', ondelete='SET NULL'))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_by: Mapped[Staff] = relationship()


class RateLimitEvent(Base):
    """Shared (database-backed) rate-limit counter usable by several app processes."""
    __tablename__ = 'rate_limit_events'
    id: Mapped[int] = mapped_column(primary_key=True)
    bucket: Mapped[str] = mapped_column(String(32), nullable=False)
    key_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    __table_args__ = (Index('ix_rate_limit_lookup', 'bucket', 'key_hash', 'created_at'),)


class DeletionLog(Base):
    """Records that personal data was erased, without retaining the personal data itself."""
    __tablename__ = 'deletion_log'
    id: Mapped[int] = mapped_column(primary_key=True)
    entity: Mapped[str] = mapped_column(String(30), nullable=False)
    entity_reference: Mapped[str] = mapped_column(String(40), nullable=False)
    staff_id: Mapped[int | None] = mapped_column(ForeignKey('staff.id', ondelete='SET NULL'))
    reason: Mapped[str] = mapped_column(String(200), nullable=False)
    deleted_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class ResearchChange(Base):
    """M11: a proposed correction to the research dataset. Staff propose; a different administrator approves.
    Approved changes are exported and applied to data/research by scripts/research/apply_research_changes.py."""
    __tablename__ = 'research_changes'
    id: Mapped[int] = mapped_column(primary_key=True)
    record_kind: Mapped[str] = mapped_column(String(20), nullable=False)
    record_id: Mapped[str] = mapped_column(String(180), nullable=False)
    field: Mapped[str] = mapped_column(String(40), nullable=False)
    new_value: Mapped[str] = mapped_column(Text, nullable=False)  # JSON
    source_url: Mapped[str] = mapped_column(String(500), nullable=False)
    source_title: Mapped[str | None] = mapped_column(String(200))
    note: Mapped[str | None] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(12), nullable=False, default='pending')
    origin: Mapped[str] = mapped_column(String(20), nullable=False, default='form')
    proposed_by: Mapped[int | None] = mapped_column(ForeignKey('staff.id', ondelete='SET NULL'))
    proposed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    reviewed_by: Mapped[int | None] = mapped_column(ForeignKey('staff.id', ondelete='SET NULL'))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime)
    review_note: Mapped[str | None] = mapped_column(String(300))
    __table_args__ = (
        CheckConstraint("record_kind IN ('institution','programme')", name='ck_research_change_kind'),
        CheckConstraint("status IN ('pending','approved','rejected','applied')", name='ck_research_change_status'),
        Index('ix_research_changes_status', 'status', 'proposed_at'),
    )


class AuditEvent(Base):
    """M11: persistent security/audit trail. Never stores personal data, document contents or secrets."""
    __tablename__ = 'audit_events'
    id: Mapped[int] = mapped_column(primary_key=True)
    actor_type: Mapped[str] = mapped_column(String(10), nullable=False)
    actor_id: Mapped[int | None] = mapped_column(Integer)
    action: Mapped[str] = mapped_column(String(60), nullable=False)
    entity: Mapped[str | None] = mapped_column(String(40))
    entity_ref: Mapped[str | None] = mapped_column(String(180))
    outcome: Mapped[str] = mapped_column(String(10), nullable=False, default='ok')
    detail: Mapped[str | None] = mapped_column(String(300))
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    __table_args__ = (
        CheckConstraint("actor_type IN ('staff','student','system','public')", name='ck_audit_actor'),
        CheckConstraint("outcome IN ('ok','denied','error')", name='ck_audit_outcome'),
        Index('ix_audit_created', 'created_at'), Index('ix_audit_entity', 'entity', 'entity_ref'),
    )


class StudentDocument(Base):
    """M11: metadata of a private student document. The bytes live encrypted in private storage under a random key,
    never in the database, the web root or the repository. Uploads are disabled unless DOCUMENT_UPLOADS_ENABLED."""
    __tablename__ = 'student_documents'
    id: Mapped[int] = mapped_column(primary_key=True)
    student_account_id: Mapped[int] = mapped_column(ForeignKey('student_accounts.id', ondelete='CASCADE'), nullable=False)
    doc_type: Mapped[str] = mapped_column(String(30), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    content_type: Mapped[str] = mapped_column(String(40), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(10), nullable=False, default='stored')
    uploaded_by_kind: Mapped[str] = mapped_column(String(10), nullable=False)
    uploaded_by_id: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    retention_until: Mapped[date | None] = mapped_column(Date)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime)
    __table_args__ = (
        CheckConstraint("doc_type IN ('passport','transcript','certificate','english_test','photo','offer_letter','other')", name='ck_document_type'),
        CheckConstraint("status IN ('stored','deleted')", name='ck_document_status'),
        CheckConstraint("uploaded_by_kind IN ('staff','student')", name='ck_document_uploader'),
        Index('ix_student_documents_owner', 'student_account_id', 'status'),
    )


class StudentProfile(Base):
    """M11: the student's own academic profile used for recommendations and eligibility checks."""
    __tablename__ = 'student_profiles'
    id: Mapped[int] = mapped_column(primary_key=True)
    student_account_id: Mapped[int] = mapped_column(ForeignKey('student_accounts.id', ondelete='CASCADE'), unique=True, nullable=False)
    qualification: Mapped[str | None] = mapped_column(String(20))
    english_test: Mapped[str | None] = mapped_column(String(10))
    english_score: Mapped[float | None] = mapped_column()
    budget_myr: Mapped[int | None] = mapped_column(Integer)
    preferred_field: Mapped[str | None] = mapped_column(String(30))
    preferred_level: Mapped[str | None] = mapped_column(String(30))
    preferred_state: Mapped[str | None] = mapped_column(String(30))
    student_type: Mapped[str] = mapped_column(String(15), nullable=False, default='international')
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    __table_args__ = (CheckConstraint("english_test IN ('ielts','toefl_ibt','pte','muet','none') OR english_test IS NULL", name='ck_profile_english_test'),
                      CheckConstraint("student_type IN ('international','local')", name='ck_profile_student_type'))


class StudentApplication(Base):
    """M11: an application request a student submits for a programme; UNidex staff review it before anything is sent
    to an institution. Not an institutional application or admission decision."""
    __tablename__ = 'student_applications'
    id: Mapped[int] = mapped_column(primary_key=True)
    reference: Mapped[str] = mapped_column(String(16), unique=True, nullable=False)
    student_account_id: Mapped[int] = mapped_column(ForeignKey('student_accounts.id', ondelete='CASCADE'), nullable=False)
    programme_id: Mapped[str] = mapped_column(String(180), nullable=False)
    institution_id: Mapped[str] = mapped_column(String(100), nullable=False)
    programme_title: Mapped[str] = mapped_column(String(250), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default='submitted')
    eligibility: Mapped[str] = mapped_column(String(24), nullable=False)
    assigned_staff_id: Mapped[int | None] = mapped_column(ForeignKey('staff.id', ondelete='SET NULL'))
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    __table_args__ = (
        CheckConstraint("status IN ('submitted','under_review','info_requested','sent_to_institution','offer_received','unsuccessful','withdrawn')", name='ck_application_status'),
        CheckConstraint("eligibility IN ('confirmed','possible','insufficient_information','not_typical_pathway')", name='ck_application_eligibility'),
        UniqueConstraint('student_account_id', 'programme_id', name='uq_application_student_programme'),
        Index('ix_applications_status', 'status', 'updated_at'),
    )


class ApplicationMessage(Base):
    __tablename__ = 'application_messages'
    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(ForeignKey('student_applications.id', ondelete='CASCADE'), nullable=False)
    sender_kind: Mapped[str] = mapped_column(String(10), nullable=False)
    sender_id: Mapped[int] = mapped_column(Integer, nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    __table_args__ = (CheckConstraint("sender_kind IN ('student','staff','system')", name='ck_message_sender'), Index('ix_messages_application', 'application_id', 'created_at'))


class AccountToken(Base):
    """M11: single-use, expiring token for email verification or password reset. Only a SHA-256 hash is stored."""
    __tablename__ = 'account_tokens'
    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(20), nullable=False)
    student_account_id: Mapped[int] = mapped_column(ForeignKey('student_accounts.id', ondelete='CASCADE'), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    used_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    __table_args__ = (CheckConstraint("kind IN ('verify_email','reset_password')", name='ck_token_kind'),)


class EmailOutbox(Base):
    """M11: transactional email queue. Messages carry a reference and a link only - no case details or documents."""
    __tablename__ = 'email_outbox'
    id: Mapped[int] = mapped_column(primary_key=True)
    to_address: Mapped[str] = mapped_column(String(120), nullable=False)
    template: Mapped[str] = mapped_column(String(40), nullable=False)
    language: Mapped[str] = mapped_column(String(2), nullable=False, default='ar')
    params: Mapped[str] = mapped_column(Text, nullable=False, default='{}')
    status: Mapped[str] = mapped_column(String(10), nullable=False, default='queued')
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime)
    __table_args__ = (CheckConstraint("status IN ('queued','sent','failed','discarded')", name='ck_outbox_status'), Index('ix_outbox_status', 'status', 'created_at'))


class ConsentRecord(Base):
    """M11: append-only record of what a student agreed to, and when."""
    __tablename__ = 'consent_records'
    id: Mapped[int] = mapped_column(primary_key=True)
    student_account_id: Mapped[int | None] = mapped_column(ForeignKey('student_accounts.id', ondelete='SET NULL'))
    kind: Mapped[str] = mapped_column(String(20), nullable=False)
    version: Mapped[str] = mapped_column(String(20), nullable=False)
    granted: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)
    __table_args__ = (CheckConstraint("kind IN ('privacy_policy','terms','email_updates')", name='ck_consent_kind'), Index('ix_consent_student', 'student_account_id', 'kind'))
