BEGIN;

CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> 594880aa8db5

CREATE TABLE partners (
    id SERIAL NOT NULL, 
    name VARCHAR(120) NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (name)
);

CREATE TABLE staff (
    id SERIAL NOT NULL, 
    username VARCHAR(80) NOT NULL, 
    display_name VARCHAR(100) NOT NULL, 
    password_hash VARCHAR(255) NOT NULL, 
    role VARCHAR(20) NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_staff_role CHECK (role IN ('admin', 'staff')), 
    UNIQUE (username)
);

CREATE TABLE stages (
    id SERIAL NOT NULL, 
    name VARCHAR(80) NOT NULL, 
    sequence INTEGER NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (name), 
    UNIQUE (sequence)
);

CREATE TABLE cases (
    id SERIAL NOT NULL, 
    code VARCHAR(16) NOT NULL, 
    student_alias VARCHAR(100) NOT NULL, 
    program VARCHAR(120) NOT NULL, 
    intake_date DATE, 
    assigned_staff_id INTEGER, 
    partner_id INTEGER, 
    stage_id INTEGER NOT NULL, 
    stage_started_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(assigned_staff_id) REFERENCES staff (id), 
    FOREIGN KEY(partner_id) REFERENCES partners (id), 
    FOREIGN KEY(stage_id) REFERENCES stages (id), 
    UNIQUE (code)
);

CREATE TABLE case_events (
    id SERIAL NOT NULL, 
    case_id INTEGER NOT NULL, 
    actor_id INTEGER, 
    event_type VARCHAR(45) NOT NULL, 
    message VARCHAR(300) NOT NULL, 
    payload_json TEXT NOT NULL, 
    happened_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(actor_id) REFERENCES staff (id), 
    FOREIGN KEY(case_id) REFERENCES cases (id) ON DELETE RESTRICT
);

CREATE TABLE document_requirements (
    id SERIAL NOT NULL, 
    case_id INTEGER NOT NULL, 
    label VARCHAR(120) NOT NULL, 
    status VARCHAR(20) NOT NULL, 
    correction_reason VARCHAR(40), 
    updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_doc_status CHECK (status IN ('missing', 'received', 'correction', 'verified')), 
    FOREIGN KEY(case_id) REFERENCES cases (id) ON DELETE CASCADE, 
    CONSTRAINT uq_case_document UNIQUE (case_id, label)
);

CREATE TABLE followup_tasks (
    id SERIAL NOT NULL, 
    case_id INTEGER NOT NULL, 
    title VARCHAR(180) NOT NULL, 
    due_date DATE NOT NULL, 
    completed_at TIMESTAMP WITHOUT TIME ZONE, 
    PRIMARY KEY (id), 
    FOREIGN KEY(case_id) REFERENCES cases (id) ON DELETE CASCADE
);

INSERT INTO alembic_version (version_num) VALUES ('594880aa8db5') RETURNING alembic_version.version_num;

-- Running upgrade 594880aa8db5 -> 8bd5912c0220

ALTER TABLE document_requirements ADD CONSTRAINT ck_doc_reason_consistency CHECK ((status = 'correction' AND correction_reason IS NOT NULL AND correction_reason IN ('unreadable', 'expired', 'missing_page', 'mismatch', 'other')) OR (status <> 'correction' AND correction_reason IS NULL));

UPDATE alembic_version SET version_num='8bd5912c0220' WHERE alembic_version.version_num = '594880aa8db5';

-- Running upgrade 8bd5912c0220 -> c43f0a20d4e1

CREATE TABLE student_accounts (
    id SERIAL NOT NULL, 
    username VARCHAR(80) NOT NULL, 
    display_name VARCHAR(100) NOT NULL, 
    password_hash VARCHAR(255) NOT NULL, 
    case_id INTEGER NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (username), 
    UNIQUE (case_id), 
    FOREIGN KEY(case_id) REFERENCES cases (id) ON DELETE RESTRICT
);

CREATE TABLE student_publications (
    id SERIAL NOT NULL, 
    case_id INTEGER NOT NULL, 
    reference VARCHAR(25) NOT NULL, 
    program_ar VARCHAR(160) NOT NULL, 
    program_en VARCHAR(160) NOT NULL, 
    stage_ar VARCHAR(160), 
    stage_en VARCHAR(160), 
    summary_ar VARCHAR(500) NOT NULL, 
    summary_en VARCHAR(500) NOT NULL, 
    next_step_ar VARCHAR(500), 
    next_step_en VARCHAR(500), 
    action_required BOOLEAN NOT NULL, 
    published BOOLEAN NOT NULL, 
    published_at TIMESTAMP WITHOUT TIME ZONE, 
    PRIMARY KEY (id), 
    UNIQUE (case_id), 
    FOREIGN KEY(case_id) REFERENCES cases (id) ON DELETE RESTRICT
);

CREATE TABLE student_public_requirements (
    id SERIAL NOT NULL, 
    publication_id INTEGER NOT NULL, 
    label_ar VARCHAR(160) NOT NULL, 
    label_en VARCHAR(160) NOT NULL, 
    status VARCHAR(20) NOT NULL, 
    instruction_ar VARCHAR(350), 
    instruction_en VARCHAR(350), 
    PRIMARY KEY (id), 
    CONSTRAINT ck_student_public_req_status CHECK (status IN ('needed','received','confirmed','unknown')), 
    FOREIGN KEY(publication_id) REFERENCES student_publications (id) ON DELETE CASCADE
);

CREATE TABLE student_public_milestones (
    id SERIAL NOT NULL, 
    publication_id INTEGER NOT NULL, 
    title_ar VARCHAR(160) NOT NULL, 
    title_en VARCHAR(160) NOT NULL, 
    occurred_on DATE, 
    description_ar VARCHAR(350), 
    description_en VARCHAR(350), 
    PRIMARY KEY (id), 
    FOREIGN KEY(publication_id) REFERENCES student_publications (id) ON DELETE CASCADE
);

UPDATE alembic_version SET version_num='c43f0a20d4e1' WHERE alembic_version.version_num = '8bd5912c0220';

-- Running upgrade c43f0a20d4e1 -> d81a730fa2b5

CREATE TABLE publication_drafts (
    id SERIAL NOT NULL, 
    case_id INTEGER NOT NULL, 
    revision INTEGER NOT NULL, 
    base_head_version INTEGER NOT NULL, 
    content_json TEXT NOT NULL, 
    updated_by_id INTEGER NOT NULL, 
    updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    PRIMARY KEY (id), 
    CONSTRAINT ck_pub_draft_revision CHECK (revision > 0), 
    CONSTRAINT ck_pub_draft_base CHECK (base_head_version >= 0), 
    UNIQUE (case_id), 
    FOREIGN KEY(case_id) REFERENCES cases (id) ON DELETE RESTRICT, 
    FOREIGN KEY(updated_by_id) REFERENCES staff (id) ON DELETE RESTRICT
);

CREATE TABLE publication_records (
    id SERIAL NOT NULL, 
    case_id INTEGER NOT NULL, 
    version INTEGER NOT NULL, 
    kind VARCHAR(24) NOT NULL, 
    actor_id INTEGER, 
    occurred_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    content_json TEXT, 
    reason VARCHAR(300), 
    PRIMARY KEY (id), 
    CONSTRAINT uq_publication_case_version UNIQUE (case_id, version), 
    CONSTRAINT ck_publication_kind CHECK (kind IN ('legacy_import','published','corrected','withdrawn')), 
    CONSTRAINT ck_publication_version CHECK (version > 0), 
    FOREIGN KEY(case_id) REFERENCES cases (id) ON DELETE RESTRICT, 
    FOREIGN KEY(actor_id) REFERENCES staff (id) ON DELETE RESTRICT
);

SELECT * FROM student_publications WHERE published = NULL AND published_at IS NOT NULL;

