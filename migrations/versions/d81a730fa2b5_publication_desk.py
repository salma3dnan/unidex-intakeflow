"""Add private drafts and immutable public-release audit; preserve existing student snapshots.

Revision ID: d81a730fa2b5
Revises: c43f0a20d4e1
"""
import json
from datetime import datetime, timezone
from alembic import op
import sqlalchemy as sa

revision='d81a730fa2b5'
down_revision='c43f0a20d4e1'
branch_labels=None
depends_on=None


def upgrade():
    op.create_table('publication_drafts',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('case_id',sa.Integer(),sa.ForeignKey('cases.id',ondelete='RESTRICT'),nullable=False,unique=True),
        sa.Column('revision',sa.Integer(),nullable=False),
        sa.Column('base_head_version',sa.Integer(),nullable=False),
        sa.Column('content_json',sa.Text(),nullable=False),
        sa.Column('updated_by_id',sa.Integer(),sa.ForeignKey('staff.id',ondelete='RESTRICT'),nullable=False),
        sa.Column('updated_at',sa.DateTime(),nullable=False),
        sa.CheckConstraint('revision > 0',name='ck_pub_draft_revision'),
        sa.CheckConstraint('base_head_version >= 0',name='ck_pub_draft_base'))
    op.create_table('publication_records',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('case_id',sa.Integer(),sa.ForeignKey('cases.id',ondelete='RESTRICT'),nullable=False),
        sa.Column('version',sa.Integer(),nullable=False),
        sa.Column('kind',sa.String(24),nullable=False),
        sa.Column('actor_id',sa.Integer(),sa.ForeignKey('staff.id',ondelete='RESTRICT')),
        sa.Column('occurred_at',sa.DateTime(),nullable=False),
        sa.Column('content_json',sa.Text()),
        sa.Column('reason',sa.String(300)),
        sa.UniqueConstraint('case_id','version',name='uq_publication_case_version'),
        sa.CheckConstraint("kind IN ('legacy_import','published','corrected','withdrawn')",name='ck_publication_kind'),
        sa.CheckConstraint('version > 0',name='ck_publication_version'))
    # Existing M04 data stays untouched. Legacy synthetic publications enter the
    # audit as *imports* with an unknown human actor, never fabricated approvals.
    connection=op.get_bind()
    pubs=connection.execute(sa.text('SELECT * FROM student_publications WHERE published = :yes AND published_at IS NOT NULL'),{'yes':True}).mappings().all()
    now=datetime.now(timezone.utc).replace(tzinfo=None)
    for pub in pubs:
        reqs=connection.execute(sa.text('SELECT * FROM student_public_requirements WHERE publication_id=:pid ORDER BY id'),{'pid':pub['id']}).mappings().all()
        milestones=connection.execute(sa.text('SELECT * FROM student_public_milestones WHERE publication_id=:pid ORDER BY id'),{'pid':pub['id']}).mappings().all()
        body={key:pub[key] for key in ['program_ar','program_en','stage_ar','stage_en','summary_ar','summary_en','next_step_ar','next_step_en','action_required']}
        body['action_required']=bool(body['action_required'])
        body['requirements']=[{key:r[key] for key in ['label_ar','label_en','status','instruction_ar','instruction_en']} for r in reqs]
        body['milestones']=[{key:(m[key].isoformat() if key=='occurred_on' and m[key] else m[key]) for key in ['title_ar','title_en','occurred_on','description_ar','description_en']} for m in milestones]
        connection.execute(sa.text('''INSERT INTO publication_records(case_id,version,kind,actor_id,occurred_at,content_json,reason)
            VALUES (:case_id,1,'legacy_import',NULL,:occurred_at,:content_json,:reason)'''),
            {'case_id':pub['case_id'],'occurred_at':now,'content_json':json.dumps(body,ensure_ascii=False),
             'reason':'Imported prior synthetic published snapshot; original publication actor unknown'})


def downgrade():
    # Intentionally do not offer destructive automatic rollback of publication history.
    raise RuntimeError('Publication audit history may not be dropped automatically')
