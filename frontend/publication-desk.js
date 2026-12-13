/* Isolated editorial release workflow. Internal details never enter student API.
   All free text is escaped, all writes require staff CSRF at the API boundary. */
(function(global){'use strict';
const L=global.IntakeFlowI18n, locale=global.IntakeFlowPublicationLocale;
const t=key=>locale.t(key);
const h=s=>String(s??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]));
let ctx=null,desk=null,caseDetail=null,formCache=null,unsaved=false,previewed=false,previewVisible=false,acknowledged=false,previewRevision=null;
let optionalOpen={requirements:false,milestones:false};
const root=()=>document.getElementById('page-content');
const input=(name,value='',area=false,required=false)=>`<label class="pub-field"><span>${h(t(name))}</span>${area?`<textarea name="${name}" maxlength="500" rows="3" ${required?'required':''}>${h(value)}</textarea>`:`<input name="${name}" maxlength="${name.startsWith('program')||name.startsWith('stage')?160:350}" value="${h(value)}" ${required?'required':''}>`}</label>`;
const statusOptions=value=>['needed','received','confirmed','unknown'].map(s=>`<option value="${s}" ${s===value?'selected':''}>${h(t(s))}</option>`).join('');
function empty(){return {program_ar:'',program_en:'',stage_ar:'',stage_en:'',summary_ar:'',summary_en:'',next_step_ar:'',next_step_en:'',action_required:false,requirements:[],milestones:[]}}
function fromPublished(app){if(!app)return empty();return {
 program_ar:app.program?.ar||'',program_en:app.program?.en||'',stage_ar:app.stage?.ar||'',stage_en:app.stage?.en||'',
 summary_ar:app.summary?.ar||'',summary_en:app.summary?.en||'',next_step_ar:app.next_step?.ar||'',next_step_en:app.next_step?.en||'',
 action_required:!!app.action_required,requirements:app.requirements.map(r=>({label_ar:r.label?.ar||'',label_en:r.label?.en||'',status:r.status,instruction_ar:r.instruction?.ar||'',instruction_en:r.instruction?.en||''})),
 milestones:app.milestones.map(m=>({title_ar:m.title?.ar||'',title_en:m.title?.en||'',occurred_on:m.date||null,description_ar:m.description?.ar||'',description_en:m.description?.en||''}))
}}
function setData(value,caseRecord){desk=value;caseDetail=caseRecord;formCache=desk.draft?.content||fromPublished(desk.current.application);unsaved=false;previewed=false;previewVisible=false;acknowledged=false;previewRevision=null;optionalOpen={requirements:false,milestones:false};}
const reqRow=(r,i)=>`<fieldset class="pub-array-row" data-pub-req><legend>${h(t('requirements'))} ${i+1}</legend><div class="pub-input-grid">${input('req_ar',r.label_ar,true,true).replace('name="req_ar"','name="label_ar"')}${input('req_en',r.label_en,true,true).replace('name="req_en"','name="label_en"')}</div><label class="pub-field"><span>${h(t('req_status'))}</span><select name="status">${statusOptions(r.status)}</select></label><div class="pub-input-grid">${input('instruction_ar',r.instruction_ar,true)}${input('instruction_en',r.instruction_en,true)}</div><button type="button" class="ghost-button" data-pub-remove="requirement" data-index="${i}">${h(t('remove'))}</button></fieldset>`;
const milestoneRow=(m,i)=>`<fieldset class="pub-array-row" data-pub-milestone><legend>${h(t('milestones'))} ${i+1}</legend><div class="pub-input-grid">${input('event_ar',m.title_ar,true,true).replace('name="event_ar"','name="title_ar"')}${input('event_en',m.title_en,true,true).replace('name="event_en"','name="title_en"')}</div><label class="pub-field"><span>${h(t('event_date'))}</span><input type="date" name="occurred_on" value="${h(m.occurred_on||'')}"></label><div class="pub-input-grid">${input('event_desc_ar',m.description_ar,true).replace('name="event_desc_ar"','name="description_ar"')}${input('event_desc_en',m.description_en,true).replace('name="event_desc_en"','name="description_en"')}</div><button type="button" class="ghost-button" data-pub-remove="milestone" data-index="${i}">${h(t('remove'))}</button></fieldset>`;
function render(){
 if(!desk)return `<p>${h(t('loading'))}</p>`;
 const f=formCache, hasDraft=!!desk.draft, isPublished=desk.current.published;
 const alerts=caseDetail.alerts?.slice(0,3)||[];
 const signal=alerts.length?alerts.map(a=>`<li>${h(L.rule(a,caseDetail).explanation)}</li>`).join(''):`<li>${h(t('noExceptions'))}</li>`;
 const recordType={legacy_import:'imported',published:'publishedKind',corrected:'correctedKind',withdrawn:'withdrawnKind'};
 return `<section class="pub-heading"><div><p class="eyebrow">${h(t('deskKicker'))}</p><h1>${h(t('desk'))} <bdi dir="ltr">${h(caseDetail.code)}</bdi></h1><p>${h(t('intro'))}</p></div><button class="text-button" type="button" data-route="cases">${h(t('back'))}</button></section>
 <div class="pub-layout"><aside class="pub-internal"><div class="pub-privacy-tag">${h(t('internal'))}</div><h2>${h(t('internalStage'))}</h2><p class="pub-big">${h(L.stage(caseDetail.stage))}</p><p>${h(t('internalNote'))}</p><h3>${h(t('alerts'))}</h3><ul>${signal}</ul><div class="pub-micro">${h(t('student'))}: <bdi dir="auto">${h(desk.student_display_name)}</bdi><br>${h(t('latest'))}: ${desk.head_version?`${h(t('rev'))} ${desk.head_version}`:h(t('none'))}</div></aside>
 <div class="pub-public"><div class="pub-public-title"><span class="pub-privacy-tag student">${h(t('studentVisible'))}</span><strong>${h(t('privateDraft'))}</strong></div>
 <form id="publication-form" novalidate><p class="pub-section-kicker">${h(t('essential'))}</p><div class="pub-input-grid">${input('program_ar',f.program_ar,false,true)}${input('program_en',f.program_en,false,true)}${input('stage_ar',f.stage_ar)}${input('stage_en',f.stage_en)}</div>
 <div class="pub-input-grid">${input('summary_ar',f.summary_ar,true,true)}${input('summary_en',f.summary_en,true,true)}${input('next_step_ar',f.next_step_ar,true)}${input('next_step_en',f.next_step_en,true)}</div>
 <label class="pub-checkbox"><input type="checkbox" name="action_required" ${f.action_required?'checked':''}><span>${h(t('studentAction'))}</span></label><p class="hint">${h(t('actionCaveat'))}</p>
 <div class="pub-optional-intro"><p class="pub-section-kicker">${h(t('optionalHeading'))}</p><p class="hint">${h(t('optionalHelp'))}</p></div>
 <details class="pub-optional" data-pub-section="requirements" ${optionalOpen.requirements?'open':''}><summary><span>${h(t('requirements'))}</span><small>${h(t('optionalCount').replace('{count}',String((f.requirements||[]).length)))}</small></summary><div class="pub-optional-body"><div id="pub-reqs">${(f.requirements||[]).map(reqRow).join('')}</div><button type="button" class="ghost-button" id="pub-add-req" ${f.requirements.length>=12?'disabled':''}>+ ${h(t('addReq'))}</button></div></details>
 <details class="pub-optional" data-pub-section="milestones" ${optionalOpen.milestones?'open':''}><summary><span>${h(t('milestones'))}</span><small>${h(t('optionalCount').replace('{count}',String((f.milestones||[]).length)))}</small></summary><div class="pub-optional-body"><div id="pub-milestones">${(f.milestones||[]).map(milestoneRow).join('')}</div><button type="button" class="ghost-button" id="pub-add-milestone" ${f.milestones.length>=15?'disabled':''}>+ ${h(t('addMilestone'))}</button></div></details>
 <p id="pub-form-error" role="alert" class="error-text"></p><p id="pub-feedback" role="status" class="pub-feedback">${h(unsaved?t('notSaved'):hasDraft?t('saved'):t('noDraft'))}</p>
 <div class="pub-action-row"><button class="solid-button" type="submit" id="pub-save">${h(t('save'))}</button><button class="ghost-button" type="button" id="pub-preview" ${!hasDraft||unsaved?'disabled':''}>${h(t('preview'))}</button></div>
 </form><div id="pub-preview-box" ${previewVisible?'':'hidden'}><div class="pub-preview-label">${h(t('previewLabel'))}</div><iframe id="pub-preview-frame" title="${h(t('previewLabel'))}" loading="eager" src="${previewVisible?`/staff/publication-preview?case_id=${caseDetail.id}`:'about:blank'}"></iframe><label class="pub-review-check"><input type="checkbox" id="pub-reviewed" ${previewed?'':'disabled'} ${acknowledged?'checked':''}><span>${h(t('confirmReviewed'))}</span></label><p id="pub-preview-status" role="status">${h(t(previewed?'previewReady':'previewLoading'))}</p><div class="pub-final-release"><span>${h(t('finalCheck'))}</span><button class="solid-button" type="button" id="pub-publish" ${!hasDraft||unsaved||!previewed||!acknowledged?'disabled':''}>${h(t('publish'))}</button></div></div>
 <section class="pub-audit"><h3>${h(t('history'))}</h3><ol>${desk.history.map(r=>`<li><b>${h(t('rev'))} ${r.version} · ${h(t(recordType[r.kind]||'recorded'))}</b> <small>${h(L.time(r.at))} · ${r.actor_id===null?h(t('imported')):`#${r.actor_id}`}</small></li>`).join('')||`<li>${h(t('none'))}</li>`}</ol></section>
 ${isPublished?`<section class="pub-withdraw"><label class="pub-field"><span>${h(t('withdrawReason'))}</span><input id="pub-withdraw-reason" minlength="8" maxlength="300"></label><button type="button" class="ghost-button" id="pub-withdraw">${h(t('withdraw'))}</button></section>`:''}
 </div></div>`;
}
function readForm(){const f=root().querySelector('#publication-form');if(!f)return formCache;const val=name=>f.elements.namedItem(name)?.value?.trim()||'';
 const opt=name=>val(name)||null;
 return {program_ar:val('program_ar'),program_en:val('program_en'),stage_ar:opt('stage_ar'),stage_en:opt('stage_en'),summary_ar:val('summary_ar'),summary_en:val('summary_en'),next_step_ar:opt('next_step_ar'),next_step_en:opt('next_step_en'),action_required:f.elements.namedItem('action_required').checked,
 requirements:[...f.querySelectorAll('[data-pub-req]')].map(row=>({label_ar:row.querySelector('[name=label_ar]').value.trim(),label_en:row.querySelector('[name=label_en]').value.trim(),status:row.querySelector('[name=status]').value,instruction_ar:row.querySelector('[name=instruction_ar]').value.trim()||null,instruction_en:row.querySelector('[name=instruction_en]').value.trim()||null})),
 milestones:[...f.querySelectorAll('[data-pub-milestone]')].map(row=>({title_ar:row.querySelector('[name=title_ar]').value.trim(),title_en:row.querySelector('[name=title_en]').value.trim(),occurred_on:row.querySelector('[name=occurred_on]').value||null,description_ar:row.querySelector('[name=description_ar]').value.trim()||null,description_en:row.querySelector('[name=description_en]').value.trim()||null}))};
}
function notify(message,error=false){const feedback=root().querySelector(error?'#pub-form-error':'#pub-feedback');if(feedback)feedback.textContent=message;}
async function reload(){const newDesk=await ctx.request(`/api/cases/${caseDetail.id}/publication`);setData(newDesk,caseDetail);ctx.redraw();}
async function save(event){event.preventDefault();formCache=readForm();const button=root().querySelector('#pub-save');button.disabled=true;
 try{const response=await ctx.request(`/api/cases/${caseDetail.id}/publication/draft`,{method:'PUT',body:JSON.stringify({expected_draft_revision:desk.draft?.revision||0,expected_head_version:desk.head_version,content:formCache})});await reload();notify(t('saved'));}catch(e){notify(t('formError')+' '+e.message,true);button.disabled=false;}}
async function preview(){
 try{
  formCache=readForm();
  const data=await ctx.request(`/api/cases/${caseDetail.id}/publication/preview`);
  if(!data.preview||data.draft_revision!==desk.draft?.revision)throw Error(t('previewError'));
  previewed=false;acknowledged=false;previewVisible=true;previewRevision=data.draft_revision;
  ctx.redraw();root().querySelector('#pub-preview-box').scrollIntoView({block:'nearest',behavior:'auto'});
 }catch(e){notify(t('previewError')+' '+e.message,true);}
}
function previewMessage(event){
 if(!caseDetail||!previewVisible||!desk?.draft||event.origin!==global.location.origin)return;
 const frame=root()?.querySelector('#pub-preview-frame');
 if(!frame||event.source!==frame.contentWindow||event.data?.case_id!==String(caseDetail.id))return;
 const state=event.data?.type;
 if(state==='intakeflow:preview-error'){
  previewed=false;acknowledged=false;
  const check=root().querySelector('#pub-reviewed');if(check){check.checked=false;check.disabled=true;}
  const publishButton=root().querySelector('#pub-publish');if(publishButton)publishButton.disabled=true;
  const status=root().querySelector('#pub-preview-status');if(status)status.textContent=t('previewError');
  return;
 }
 if(state!=='intakeflow:preview-ready'||event.data?.draft_revision!==previewRevision)return;
 previewed=true;acknowledged=false;
 const check=root().querySelector('#pub-reviewed');if(check){check.checked=false;check.disabled=false;}
 const status=root().querySelector('#pub-preview-status');if(status)status.textContent=t('previewReady');
}
global.addEventListener('message',previewMessage);
async function publish(){if(!previewed||!acknowledged||unsaved){notify(t('requiresPreview'),true);return;}if(!global.confirm(t('confirmPublish')))return;
 try{await ctx.request(`/api/cases/${caseDetail.id}/publication/publish`,{method:'POST',body:JSON.stringify({expected_draft_revision:desk.draft.revision,expected_head_version:desk.head_version})});await reload();notify(t('published'));}catch(e){notify(t('formError')+' '+e.message,true);}}
async function withdraw(){const reason=root().querySelector('#pub-withdraw-reason').value.trim();if(reason.length<8){notify(t('withdrawReason'),true);return;}if(!global.confirm(t('confirmWithdraw')))return;
 try{await ctx.request(`/api/cases/${caseDetail.id}/publication/withdraw`,{method:'POST',body:JSON.stringify({expected_head_version:desk.head_version,reason})});await reload();notify(t('withdrawn'));}catch(e){notify(t('formError')+' '+e.message,true);}}
function redrawWithCache(){formCache=readForm();ctx.redraw();}
function mount(){const area=root();area.querySelector('#publication-form')?.addEventListener('submit',save);
 area.querySelector('#publication-form')?.addEventListener('input',e=>{if(!unsaved){unsaved=true;previewed=false;previewVisible=false;acknowledged=false;previewRevision=null;const save=area.querySelector('#pub-save');area.querySelector('#pub-preview').disabled=true;area.querySelector('#pub-publish').disabled=true;notify(t('notSaved'));area.querySelector('#pub-preview-box').hidden=true;}});
 area.querySelector('#publication-form')?.addEventListener('change',e=>{if(!unsaved){unsaved=true;previewed=false;previewVisible=false;acknowledged=false;previewRevision=null;area.querySelector('#pub-preview').disabled=true;area.querySelector('#pub-publish').disabled=true;notify(t('notSaved'));area.querySelector('#pub-preview-box').hidden=true;}});
 area.querySelectorAll('[data-pub-section]').forEach(section=>section.addEventListener('toggle',()=>{optionalOpen[section.dataset.pubSection]=section.open;}));
 area.querySelector('#pub-add-req')?.addEventListener('click',()=>{optionalOpen.requirements=true;formCache=readForm();formCache.requirements.push({label_ar:'',label_en:'',status:'unknown',instruction_ar:null,instruction_en:null});unsaved=true;previewed=false;previewVisible=false;acknowledged=false;previewRevision=null;ctx.redraw();});
 area.querySelector('#pub-add-milestone')?.addEventListener('click',()=>{optionalOpen.milestones=true;formCache=readForm();formCache.milestones.push({title_ar:'',title_en:'',occurred_on:null,description_ar:null,description_en:null});unsaved=true;previewed=false;previewVisible=false;acknowledged=false;previewRevision=null;ctx.redraw();});
 area.querySelectorAll('[data-pub-remove]').forEach(b=>b.addEventListener('click',()=>{formCache=readForm();formCache[b.dataset.pubRemove==='requirement'?'requirements':'milestones'].splice(Number(b.dataset.index),1);unsaved=true;previewed=false;previewVisible=false;acknowledged=false;previewRevision=null;ctx.redraw();}));
 area.querySelector('#pub-preview')?.addEventListener('click',preview);
 area.querySelector('#pub-reviewed')?.addEventListener('change',e=>{acknowledged=previewed&&e.target.checked;const b=area.querySelector('#pub-publish');if(b)b.disabled=!acknowledged||unsaved;});
 area.querySelector('#pub-publish')?.addEventListener('click',publish);
 area.querySelector('#pub-withdraw')?.addEventListener('click',withdraw);
}
function configure(options){ctx=options;}
function preserveBeforeLanguageSwitch(){if(root().querySelector('#publication-form'))formCache=readForm();previewed=false;acknowledged=false;previewVisible=false;previewRevision=null;}
global.IntakeFlowPublicationDesk={configure,setData,render,mount,preserveBeforeLanguageSwitch,title:()=>t('desk'),intro:()=>t('intro')};
})(window);
