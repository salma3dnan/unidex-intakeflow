/* Shared student-facing DOM renderer; identical for real portal and staff preview. */
(function(global){
'use strict';
const create=(tag,cls,content)=>{const el=document.createElement(tag);if(cls)el.className=cls;if(content!==undefined&&content!==null)el.textContent=String(content);return el};
const append=(parent,...els)=>els.forEach(el=>parent.append(el));
function render(content,publication,i18n){
  content.replaceChildren();
  if(publication===null){content.append(create('p','minor',i18n.t('loading')));return}
  if(publication.onboarding?.state==='pending_review'){
    const box=create('section','onboarding-pending');
    append(box,create('span','onboarding-label',i18n.t('pendingReviewTag')),
      create('h2','',i18n.t('pendingReviewTitle')),create('p','',i18n.t('pendingReviewDesc')));
    const steps=create('ol','onboarding-steps');
    for(const key of ['pendingReview1','pendingReview2','pendingReview3'])steps.append(create('li','',i18n.t(key)));
    box.append(steps,create('p','minor',i18n.t('pendingReviewHelp')));
    content.append(box);return;
  }
  if(!publication.published){
    const section=create('section','empty');append(section,create('h2','',i18n.t(publication.withdrawn?'withdrawnTitle':'notPublishedTitle')),create('p','',i18n.t(publication.withdrawn?'withdrawnText':'notPublishedText')));content.append(section);return;
  }
  const app=publication.application;
  if(publication.corrected) content.append(create('p','correction-notice',i18n.t('correctedNotice')));
  const details=create('div','status-bar');
  const ref=create('span','ref',`${i18n.t('ref')}: ${app.reference}`);ref.dir='auto';
  append(details,ref,create('span','published-date',`${i18n.t('published')}: ${app.published_at?i18n.time(app.published_at):i18n.t('previewDate')}`));content.append(details);
  const status=create('section','main-status');
  const pendingStatus=!app.action_required&&(app.requirements.some(r=>r.status==='unknown')||!i18n.field(app.stage)||!i18n.field(app.next_step));
  const badge=create('span','status-line'+(app.action_required?' needed':''),i18n.t(app.action_required?'needAction':pendingStatus?'pendingVerification':'noAction'));
  const programme=create('p','minor',i18n.t('program')+': '+(i18n.field(app.program)||'—'));programme.dir='auto';
  append(status,programme,badge,create('p','kicker',i18n.t('currentStage')),create('h2','',i18n.field(app.stage)||i18n.t('stageUnknown')),create('p','',i18n.field(app.summary)));
  content.append(status);
  const columns=create('div','content-row');
  const left=create('div');const right=create('div');
  const next=create('section','info-panel');append(next,create('h2','',i18n.t('nextAction')));
  const action=create('div','next-action');append(action,create('p','',i18n.field(app.next_step)||i18n.t('nextUnknown')));next.append(action);left.append(next);
  const requirements=create('section','info-panel');append(requirements,create('h2','',i18n.t('requirements')));
  if(!app.requirements.length)requirements.append(create('p','minor',i18n.t('noRequirements')));
  for(const item of app.requirements){
    const r=create('div','requirement');const heading=create('div');append(heading,create('div','req-title',i18n.field(item.label)),create('p','req-help',i18n.field(item.instruction)||''));
    append(r,heading,create('span','pill '+item.status,i18n.t(item.status)));requirements.append(r);
  }
  left.append(requirements);
  const timeline=create('section','info-panel');append(timeline,create('h2','',i18n.t('timeline')));
  if(!app.milestones.length)timeline.append(create('p','minor',i18n.t('noMilestones')));
  else{
    const ol=create('ol','timeline');for(const item of app.milestones){const li=create('li','milestone');const time=create('time','',i18n.date(item.date));if(item.date)time.dateTime=item.date;append(li,time,create('h3','',i18n.field(item.title)),create('p','',i18n.field(item.description)||''));ol.append(li)}timeline.append(ol);
  }
  right.append(timeline);append(columns,left,right);content.append(columns);
  content.append(create('p','safe-notice',i18n.t('safeNotice')));
}
global.IntakeFlowStudentView={render};
})(window);
