"""Server-curated student updates. Never derive released text from internal case data.

The staff preview and the student view share the same public DTO shape.
Unpublished drafts and revision records are accessible to authorized staff ONLY.
"""
from __future__ import annotations
import json
from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, model_validator, field_validator
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from .models import PublicationRecord, StudentPublication, StudentPublicRequirement, StudentPublicMilestone


class RequirementContent(BaseModel):
    label_ar: str = Field(min_length=2, max_length=160)
    label_en: str = Field(min_length=2, max_length=160)
    status: Literal['needed', 'received', 'confirmed', 'unknown']
    instruction_ar: str | None = Field(None, max_length=350)
    instruction_en: str | None = Field(None, max_length=350)


class MilestoneContent(BaseModel):
    title_ar: str = Field(min_length=2, max_length=160)
    title_en: str = Field(min_length=2, max_length=160)
    occurred_on: date | None = None
    description_ar: str | None = Field(None, max_length=350)
    description_en: str | None = Field(None, max_length=350)


class PublicationContent(BaseModel):
    program_ar: str = Field(min_length=2, max_length=160)
    program_en: str = Field(min_length=2, max_length=160)
    stage_ar: str | None = Field(None, max_length=160)
    stage_en: str | None = Field(None, max_length=160)
    summary_ar: str = Field(min_length=8, max_length=500)
    summary_en: str = Field(min_length=8, max_length=500)
    next_step_ar: str | None = Field(None, max_length=500)
    next_step_en: str | None = Field(None, max_length=500)
    action_required: bool
    requirements: list[RequirementContent] = Field(default_factory=list, max_length=12)
    milestones: list[MilestoneContent] = Field(default_factory=list, max_length=15)

    @field_validator('program_ar','program_en','stage_ar','stage_en','summary_ar','summary_en',
                     'next_step_ar','next_step_en', mode='before')
    @classmethod
    def normalize(cls, v):
        return v.strip() if isinstance(v,str) else v

    @model_validator(mode='after')
    def consistent_actions(self):
        if bool(self.stage_ar) != bool(self.stage_en):
            raise ValueError('Provide both Arabic and English stage labels, or leave both unknown')
        if bool(self.next_step_ar) != bool(self.next_step_en):
            raise ValueError('Provide next steps in both languages, or leave both unknown')
        if self.action_required and not (self.next_step_ar and self.next_step_en):
            raise ValueError('A student action needs a clear next step in both languages')
        if not self.action_required and any(r.status=='needed' for r in self.requirements):
            raise ValueError('Needed documents require action_required=true; do not imply no action')
        if any(r.status=='needed' and not (r.instruction_ar and r.instruction_en) for r in self.requirements):
            raise ValueError('Needed requirements require bilingual instructions')
        return self


class DraftSave(BaseModel):
    expected_draft_revision: int = Field(ge=0)
    expected_head_version: int = Field(ge=0)
    content: PublicationContent


class PublishRequest(BaseModel):
    expected_draft_revision: int = Field(ge=1)
    expected_head_version: int = Field(ge=0)


class WithdrawRequest(BaseModel):
    expected_head_version: int = Field(ge=1)
    reason: str = Field(min_length=8, max_length=300)

    @field_validator('reason')
    @classmethod
    def strip_reason(cls, v):
        v=v.strip()
        if len(v)<8: raise ValueError('A meaningful withdrawal reason is required')
        return v


def public_content(pub: StudentPublication) -> dict:
    return {'program_ar':pub.program_ar,'program_en':pub.program_en,
        'stage_ar':pub.stage_ar,'stage_en':pub.stage_en,
        'summary_ar':pub.summary_ar,'summary_en':pub.summary_en,
        'next_step_ar':pub.next_step_ar,'next_step_en':pub.next_step_en,
        'action_required':pub.action_required,
        'requirements':[{'label_ar':r.label_ar,'label_en':r.label_en,'status':r.status,
                         'instruction_ar':r.instruction_ar,'instruction_en':r.instruction_en}
                        for r in sorted(pub.requirements,key=lambda r:r.id)],
        'milestones':[{'title_ar':m.title_ar,'title_en':m.title_en,
                       'occurred_on':m.occurred_on.isoformat() if m.occurred_on else None,
                       'description_ar':m.description_ar,'description_en':m.description_en}
                      for m in sorted(pub.milestones,key=lambda m:(m.occurred_on is None,m.occurred_on or date.max,m.id))]}


def make_public_application(reference:str, content:dict, published_at=None):
    """Single whitelisted output shape for student and staff preview."""
    return {'reference':reference,
        'program':{'ar':content['program_ar'],'en':content['program_en']},
        'stage':{'ar':content.get('stage_ar'),'en':content.get('stage_en')},
        'summary':{'ar':content['summary_ar'],'en':content['summary_en']},
        'next_step':{'ar':content.get('next_step_ar'),'en':content.get('next_step_en')},
        'action_required':content['action_required'],
        'published_at':published_at.isoformat()+'Z' if published_at else None,
        'requirements':[{'label':{'ar':r['label_ar'],'en':r['label_en']},'status':r['status'],
                         'instruction':{'ar':r.get('instruction_ar'),'en':r.get('instruction_en')}}
                        for r in content['requirements']],
        'milestones':[{'title':{'ar':m['title_ar'],'en':m['title_en']},
                       'date':m.get('occurred_on'),'description':{'ar':m.get('description_ar'),'en':m.get('description_en')}}
                      for m in sorted(content['milestones'],key=lambda m:(m.get('occurred_on') is None,m.get('occurred_on') or '9999-12-31'))]}


def head_record(session, case_id:int):
    return session.scalar(select(PublicationRecord).where(PublicationRecord.case_id==case_id).order_by(PublicationRecord.version.desc()).limit(1))


def existing_publication(session, case_id:int):
    return session.scalar(select(StudentPublication).options(
        selectinload(StudentPublication.requirements),
        selectinload(StudentPublication.milestones)).where(StudentPublication.case_id==case_id))


def write_public_snapshot(session, pub, case_id:int, reference:str, content:PublicationContent, when):
    if pub is None:
        pub=StudentPublication(case_id=case_id,reference=reference,program_ar=content.program_ar,
            program_en=content.program_en,summary_ar=content.summary_ar,summary_en=content.summary_en,
            action_required=content.action_required,published=True,published_at=when)
        session.add(pub)
        session.flush()
    pub.reference=reference
    for name in ['program_ar','program_en','stage_ar','stage_en','summary_ar','summary_en',
                 'next_step_ar','next_step_en','action_required']:
        setattr(pub,name,getattr(content,name))
    pub.published=True;pub.published_at=when
    pub.requirements=[StudentPublicRequirement(**r.model_dump()) for r in content.requirements]
    pub.milestones=[StudentPublicMilestone(**m.model_dump()) for m in content.milestones]
    return pub


def history_item(record):
    return {'version':record.version,'kind':record.kind,'actor_id':record.actor_id,
        'at':record.occurred_at.isoformat()+'Z','reason':record.reason}
