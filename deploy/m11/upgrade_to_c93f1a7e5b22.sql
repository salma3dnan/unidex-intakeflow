BEGIN;

-- Running upgrade a7c3e1d2b410 -> b81e4c2d9a10

CREATE TABLE research_changes (
    id SERIAL NOT NULL, 
    record_kind VARCHAR(20) NOT NULL, 
    record_id VARCHAR(180) NOT NULL, 
    field VARCHAR(40) NOT NULL, 
    new_value TEXT NOT NULL, 
    source_url VARCHAR(500) NOT NULL, 
    source_title VARCHAR(200), 
    note VARCHAR(500), 
    status VARCHAR(12) DEFAULT 'pending' NOT NULL, 
    origin VARCHAR(20) DEFAULT 'form' NOT NULL, 
    proposed_by INTEGER, 
    proposed_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    reviewed_by INTEGER, 
    reviewed_at TIMESTAMP WITHOUT TIME ZONE, 
    review_note VARCHAR(300), 
    PRIMARY KEY (id), 
    CONSTRAINT ck_research_change_kind CHECK (record_kind IN ('institution','programme')), 
    CONSTRAINT ck_research_change_status CHECK (status IN ('pending','approved','rejected','applied')), 
    FOREIGN KEY(proposed_by) REFERENCES staff (id) ON DELETE SET NULL, 
    FOREIGN KEY(reviewed_by) REFERENCES staff (id) ON DELETE SET NULL
);

CREATE INDEX ix_research_changes_status ON research_changes (status, proposed_at);

CREATE TABLE audit_events (
    id SERIAL NOT NULL, 
    actor_type VARCHAR(10) NOT NULL, 
    actor_id INTEGER, 
    action VARCHAR(60) NOT NULL, 
    entity VARCHAR(40), 
    entity_ref VARCHAR(180), 
    outcome VARCHAR(10) DEFAULT 'ok' NOT NULL, 
    detail VARCHAR(300), 
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_audit_actor CHECK (actor_type IN ('staff','student','system','public')), 
    CONSTRAINT ck_audit_outcome CHECK (outcome IN ('ok','denied','error'))
);

CREATE INDEX ix_audit_created ON audit_events (created_at);

CREATE INDEX ix_audit_entity ON audit_events (entity, entity_ref);

CREATE TABLE student_documents (
    id SERIAL NOT NULL, 
    student_account_id INTEGER NOT NULL, 
    doc_type VARCHAR(30) NOT NULL, 
    storage_key VARCHAR(64) NOT NULL, 
    content_type VARCHAR(40) NOT NULL, 
    size_bytes INTEGER NOT NULL, 
    sha256 VARCHAR(64) NOT NULL, 
    status VARCHAR(10) DEFAULT 'stored' NOT NULL, 
    uploaded_by_kind VARCHAR(10) NOT NULL, 
    uploaded_by_id INTEGER NOT NULL, 
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    retention_until DATE, 
    deleted_at TIMESTAMP WITHOUT TIME ZONE, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_document_type CHECK (doc_type IN ('passport','transcript','certificate','english_test','photo','offer_letter','other')), 
    CONSTRAINT ck_document_status CHECK (status IN ('stored','deleted')), 
    CONSTRAINT ck_document_uploader CHECK (uploaded_by_kind IN ('staff','student')), 
    FOREIGN KEY(student_account_id) REFERENCES student_accounts (id) ON DELETE CASCADE, 
    UNIQUE (storage_key)
);

CREATE INDEX ix_student_documents_owner ON student_documents (student_account_id, status);

UPDATE alembic_version SET version_num='b81e4c2d9a10' WHERE alembic_version.version_num = 'a7c3e1d2b410';

-- Running upgrade b81e4c2d9a10 -> c93f1a7e5b22

CREATE TABLE student_profiles (
    id SERIAL NOT NULL, 
    student_account_id INTEGER NOT NULL, 
    qualification VARCHAR(20), 
    english_test VARCHAR(10), 
    english_score FLOAT, 
    budget_myr INTEGER, 
    preferred_field VARCHAR(30), 
    preferred_level VARCHAR(30), 
    preferred_state VARCHAR(30), 
    student_type VARCHAR(15) DEFAULT 'international' NOT NULL, 
    updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_profile_english_test CHECK (english_test IN ('ielts','toefl_ibt','pte','muet','none') OR english_test IS NULL), 
    CONSTRAINT ck_profile_student_type CHECK (student_type IN ('international','local')), 
    UNIQUE (student_account_id), 
    FOREIGN KEY(student_account_id) REFERENCES student_accounts (id) ON DELETE CASCADE
);

CREATE TABLE student_applications (
    id SERIAL NOT NULL, 
    reference VARCHAR(16) NOT NULL, 
    student_account_id INTEGER NOT NULL, 
    programme_id VARCHAR(180) NOT NULL, 
    institution_id VARCHAR(100) NOT NULL, 
    programme_title VARCHAR(250) NOT NULL, 
    status VARCHAR(24) DEFAULT 'submitted' NOT NULL, 
    eligibility VARCHAR(24) NOT NULL, 
    assigned_staff_id INTEGER, 
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_application_status CHECK (status IN ('submitted','under_review','info_requested','sent_to_institution','offer_received','unsuccessful','withdrawn')), 
    CONSTRAINT ck_application_eligibility CHECK (eligibility IN ('confirmed','possible','insufficient_information','not_typical_pathway')), 
    CONSTRAINT uq_application_student_programme UNIQUE (student_account_id, programme_id), 
    UNIQUE (reference), 
    FOREIGN KEY(student_account_id) REFERENCES student_accounts (id) ON DELETE CASCADE, 
    FOREIGN KEY(assigned_staff_id) REFERENCES staff (id) ON DELETE SET NULL
);

CREATE INDEX ix_applications_status ON student_applications (status, updated_at);

CREATE TABLE application_messages (
    id SERIAL NOT NULL, 
    application_id INTEGER NOT NULL, 
    sender_kind VARCHAR(10) NOT NULL, 
    sender_id INTEGER NOT NULL, 
    body TEXT NOT NULL, 
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_message_sender CHECK (sender_kind IN ('student','staff','system')), 
    FOREIGN KEY(application_id) REFERENCES student_applications (id) ON DELETE CASCADE
);

CREATE INDEX ix_messages_application ON application_messages (application_id, created_at);

UPDATE alembic_version SET version_num='c93f1a7e5b22' WHERE alembic_version.version_num = 'b81e4c2d9a10';

COMMIT;

