/* IntakeFlow staff workspace: Arabic-first, reusable localization module, no framework dependency.
   Existing APIs, routes, and auditable update operations are preserved. */
'use strict';
const L=window.IntakeFlowI18n;
const PublicationDesk=window.IntakeFlowPublicationDesk;
if(!L)throw Error('IntakeFlow locale module must load before app.js');
const state={user:null,csrf:null,route:'briefing',briefing:null,analytics:null,stages:[],activeCase:null,previousFocus:null,previousFocusCaseId:null};
const $=(s,root=document)=>root.querySelector(s);
const $$=(s,root=document)=>Array.from(root.querySelectorAll(s));
const t=(k,args)=>L.t(k,args);
const h=s=>String(s??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]));
const n=v=>h(L.number(v));
const sectionNo=i=>L.locale==='ar'?['٠١','٠٢','٠٣','٠٤','٠٥','٠٦','٠٧'][i-1]:String(i).padStart(2,'0');
const date=v=>h(L.date(v));
const numDays=v=>v===null||v===undefined?t('unknown'):v<0?t('daysAgo',{days:L.number(Math.abs(v))}):v===0?t('today'):t('daysRemaining',{days:L.number(v)});
const bdi=(value,dir='auto')=>`<bdi dir="${dir}">${h(value)}</bdi>`;
const attr=s=>h(s);
const status=(severity,label)=>`<span class="status-tag ${attr(severity)}">${h(label||L.labelSeverity(severity))}</span>`;
const announcement=msg=>{$('#global-status').textContent=msg;};
const localizedLabel=value=>h(L.stage(value));
function showError(message){
  announcement(t('failedAction')+' '+message);
  const activeDialog=!$('#dialog-backdrop').hidden;
  const target=activeDialog?$('#action-error'):$('#page-error');
  if(target){target.textContent=message;target.hidden=false;}
}
function clearErrors(){for(const element of [$('#action-error'),$('#page-error')])if(element){element.textContent='';element.hidden=true;}}
async function request(path,init={}){
  const headers={'Accept':'application/json',...(init.body?{'Content-Type':'application/json'}:{}),...(init.method&&init.method!=='GET'?{'X-CSRF-Token':state.csrf}:{}),...init.headers};
  let response;
  try{response=await fetch(path,{credentials:'same-origin',...init,headers});}
  catch{throw Error(t('networkError'));}
  if(!response.ok){
    let detail='';try{const payload=await response.json();detail=typeof payload.detail==='string'?payload.detail:Array.isArray(payload.detail)?payload.detail.map(x=>x.msg||'').join('; '):'';}catch{}
    if(response.status===401&&!path.includes('/auth/login'))signOutLocal();
    throw Error(L.error(detail,response.status));
  }
  if(response.headers.get('content-type')?.includes('application/json'))return response.json();
  return response;
}
function signOutLocal(){
  state.user=null;state.csrf=null;state.briefing=null;state.analytics=null;
  closeCase();$('#app-shell').hidden=true;$('#login-screen').hidden=false;$('.skip').hidden=true;
  $('#password').value='';window.location.replace('/login');
}
function showShell(){
  $('#login-screen').hidden=true;$('#app-shell').hidden=false;$('.skip').hidden=false;
  $$('[data-admin-only]').forEach(el=>{el.hidden=state.user.role!=='admin';});
  $('#account-name').textContent=state.user.display_name;
}
async function boot(){
  L.applyStatic();
  try{const result=await request('/api/me');state.user=result.user;state.csrf=result.csrf;showShell();await refresh();}
  catch{if(!state.user)signOutLocal();}
}
async function refresh(){
  try{
    const [briefing,analytics,stages]=await Promise.all([request('/api/briefing'),request('/api/analytics/overview'),request('/api/stages')]);
    state.briefing=briefing;state.analytics=analytics;state.stages=stages;render();
  }catch(e){showError(e.message);}
}
function navigate(route){
  if(!['briefing','cases','analytics','enquiries','accounts','research','applications'].includes(route))return;
  if(route==='accounts'&&state.user?.role!=='admin')return;
  state.route=route;clearErrors();render();$('#main').focus();
}
function heading(kicker,title,intro,aside='',compact=false){
  return `<div class="page-heading${compact?' page-heading--briefing':''}"><div><div class="eyebrow">${h(kicker)}</div><h1>${title}</h1></div><div class="page-intro">${aside?`<span class="micro">${h(aside)}</span>`:''}${h(intro)}</div></div>`;
}
function render(){
  if(!state.briefing)return;
  $$('.nav-item').forEach(button=>{
    const current=button.dataset.route===state.route;
    button.classList.toggle('active',current);
    if(current)button.setAttribute('aria-current','page');else button.removeAttribute('aria-current');
  });
  if(state.route==='publication'){ $('#page-content').innerHTML=PublicationDesk.render();PublicationDesk.mount();return;}
  if(state.route==='enquiries'||state.route==='accounts'||state.route==='research'||state.route==='applications'){window.StaffInbox.mount($('#page-content'),state.route,{request,user:state.user,navigate});return;}
  $('#page-content').innerHTML=state.route==='briefing'?renderBriefing():state.route==='cases'?renderCasebook():renderAnalytics();
  if(state.route==='cases'){
    $('#search-cases').addEventListener('input',filterCases);
    $('#filter-stage').addEventListener('change',filterCases);
  }
}
function caseIdentity(c){return `${bdi(c.student_alias)} <span class="case-subtitle">${bdi(c.code,'ltr')} · ${h(L.stage(c.stage))} · ${h(L.owner(c.assigned_staff))}</span>`;}
function renderBriefing(){
  const briefing=state.briefing;
  const pending=briefing.cases.filter(c=>c.alert_count>0);
  const progressing=briefing.cases.filter(c=>c.alert_count===0);
  const approaching=briefing.cases.filter(c=>c.days_to_intake!==null&&c.days_to_intake>=0).sort((a,b)=>a.days_to_intake-b.days_to_intake).slice(0,5);
  return `${heading(t('kickerBriefing',{date:L.date(briefing.date)}),t('titleBriefing'),t('introBriefing'),t('asideBriefing'),true)}
    <div class="briefing-overview"><div class="metric"><div class="metric-label">${h(t('casesToReview'))}</div><div class="metric-number">${n(briefing.requires_attention)}</div></div><div class="metric"><div class="metric-label">${h(t('overdueTasks'))}</div><div class="metric-number">${n(briefing.overdue_followups)}</div></div><div class="metric"><div class="metric-label">${h(t('casesInView'))}</div><div class="metric-number">${n(briefing.cases.length)}</div></div><button type="button" class="metric metric-link" data-route="enquiries"><div class="metric-label">${h(window.StaffInbox?window.StaffInbox.label('newEnquiries'):'')}</div><div class="metric-number">${n(briefing.new_enquiries||0)}</div></button></div>
    <div class="content-grid"><section aria-labelledby="priority-head"><div class="section-head"><div><div class="section-kicker">${h(t('priorityKicker'))}</div><h2 id="priority-head">${h(t('priorityTitle'))}</h2></div><small>${h(t('flaggedCases',{count:L.number(pending.length)}))}</small></div>
      <div class="list-stack">${pending.length?pending.slice(0,8).map((c,i)=>{
        const first=L.rule(c.alerts[0],c);
        return `<button class="case-item" data-case-id="${c.id}" type="button" aria-label="${attr(t('openCase',{code:c.code,name:c.student_alias}))}"><span class="case-index">${n(i+1)}</span><span><span class="case-name">${bdi(c.student_alias)}</span><span class="case-subtitle">${bdi(c.code,'ltr')} · ${h(L.stage(c.stage))} · ${h(L.owner(c.assigned_staff))}</span><span>${status(c.alerts[0].severity,first.title)}</span><span class="case-reason">${h(first.explanation)}</span><span class="case-action"><b>${h(t('next'))}</b> ${h(first.action)}</span></span><span class="case-arrow" aria-hidden="true">↗</span></button>`;
      }).join(''):`<p class="empty-note">${h(t('noExceptions'))}</p>`}</div>
      <button class="text-button" type="button" data-route="cases">${h(t('browse'))} <span aria-hidden="true">↗</span></button>
    </section><section aria-labelledby="horizon-head"><div class="section-head"><div><div class="section-kicker">${h(t('horizonKicker'))}</div><h2 id="horizon-head">${h(t('horizonTitle'))}</h2></div></div>
      <div class="horizon-list">${approaching.map(c=>`<button class="horizon-row" type="button" data-case-id="${c.id}" aria-label="${attr(t('openCase',{code:c.code,name:c.student_alias}))}"><span class="day-figure">${n(c.days_to_intake)}<span>${h(t('daysOut'))}</span></span><span><strong>${bdi(c.student_alias)}</strong><small>${h(L.program(c.program))}</small><small>${date(c.intake_date)} · ${h(t('unverifiedCount',{count:L.number(c.outstanding_documents)}))}</small></span></button>`).join('')||`<p class="empty-note">${h(t('dateUnknown'))}</p>`}</div>
      <div class="note-panel"><div class="section-kicker">${h(t('assumptionsTitle'))}</div><p>${h(t('assumptionsText'))}</p></div>
    </section></div>
    <section class="progress-section" aria-labelledby="progress-head"><div class="section-head"><div><div class="section-kicker">${h(t('progressKicker'))}</div><h2 id="progress-head">${h(t('progressTitle'))}</h2></div><small>${h(t('clearCount',{count:L.number(progressing.length)}))}</small></div>
      ${progressing.length?`<div class="progress-list">${progressing.map(c=>`<button class="progress-row" data-case-id="${c.id}" type="button"><span><b>${bdi(c.student_alias)}</b><small>${bdi(c.code,'ltr')} · ${h(L.stage(c.stage))}</small></span>${status('clear')}</button>`).join('')}</div>`:`<p class="empty-note">${h(t('progressEmpty'))}</p>`}
    </section><div class="dialog-notice">${h(t('syntheticNotice'))}</div>`;
}
function renderCasebook(){
  const cases=state.briefing.cases;
  const names=[...new Set(cases.map(c=>c.stage))].sort();
  return `${heading(t('casebookKicker'),t('casebookTitle'),t('casebookIntro'),t('syntheticRecords',{count:L.number(cases.length)}))}
    <div class="toolbar"><label class="visually-hidden" for="search-cases">${h(t('searchCases'))}</label><input id="search-cases" type="search" placeholder="${attr(t('searchPlaceholder'))}"><label class="visually-hidden" for="filter-stage">${h(t('filterStage'))}</label><select id="filter-stage"><option value="">${h(t('allStages'))}</option>${names.map(s=>`<option value="${attr(s)}">${localizedLabel(s)}</option>`).join('')}</select></div>
    <div class="table-wrap"><table class="case-table"><thead><tr>${['case','currentStage','intakeDate','assignedTo','signal','open'].map(k=>`<th>${h(t(k))}</th>`).join('')}</tr></thead><tbody id="cases-body">${cases.map(c=>`<tr data-name="${attr((c.student_alias+' '+c.code+' '+c.program+' '+L.program(c.program)).toLocaleLowerCase())}" data-stage="${attr(c.stage)}"><td><strong>${bdi(c.student_alias)}</strong><br><span class="hint">${bdi(c.code,'ltr')} · ${h(L.program(c.program))}</span></td><td>${localizedLabel(c.stage)}</td><td>${date(c.intake_date)}</td><td>${h(L.owner(c.assigned_staff))}</td><td>${c.alert_count?status(c.alerts[0].severity,t('alerts',{count:L.number(c.alert_count)})):status('clear',t('noAlerts'))}</td><td><button class="table-link" data-case-id="${c.id}" type="button">${h(t('review'))} <span aria-hidden="true">↗</span></button></td></tr>`).join('')}</tbody></table></div><p class="hint" id="filter-count" role="status">${h(t('showingCases',{count:L.number(cases.length)}))}</p>`;
}
function filterCases(){
  const query=$('#search-cases').value.trim().toLocaleLowerCase(),stage=$('#filter-stage').value;
  let visible=0;
  $$('#cases-body tr').forEach(row=>{row.hidden=!(row.dataset.name.includes(query)&&(!stage||row.dataset.stage===stage));if(!row.hidden)visible++;});
  $('#filter-count').textContent=visible?t('showingCases',{count:L.number(visible)}):t('noMatchingCases');
}
function bars(rows,labelKey,valueKey,type){
  const maximum=Math.max(1,...rows.map(x=>x[valueKey]));
  return rows.length?rows.map(x=>{
    const title=type==='stage'?L.stage(x[labelKey]):type==='reason'?L.reason(x[labelKey]):type==='staff'?L.owner(x[labelKey]):String(x[labelKey]);
    const value=Number(x[valueKey]);
    return `<div class="barline"><span>${h(title)}</span><div class="bar-track" aria-hidden="true"><div class="bar-fill" style="width:${(value/maximum*100).toFixed(1)}%"></div></div><strong aria-label="${attr(title+': '+L.number(value))}">${n(value)}</strong></div>`;
  }).join(''):`<p class="muted">${h(t('noAlertsData'))}</p>`;
}
function renderAnalytics(){
  const a=state.analytics;
  return `${heading(t('ledgerKicker'),t('ledgerTitle'),t('ledgerIntro'),t('asOf',{date:L.date(a.as_of)}))}
    <div class="insight-strip"><div class="section-kicker">${h(t('sampleObservation'))}</div><p><strong>${h(t('activeCases',{count:L.number(a.active_cases)}))}</strong> ${h(t('fictionalJourneys',{count:L.number(a.total_cases)}))}. <strong>${h(t('overdueCount',{count:L.number(a.overdue_followups)}))}</strong> ${h(t('metricContext'))}</p></div>
    <section class="decision-ledger" aria-labelledby="decision-head"><div class="section-kicker">${h(t('evidenceAction'))}</div><h2 id="decision-head">${h(t('reviewOrder'))}</h2><p class="hint">${h(t('reviewOrderNote'))}</p>
      ${a.decision_queue?.length?`<ol class="decision-list">${a.decision_queue.map(row=>{
        const r=L.rule({code:row.rule,evidence:row.evidence},row);
        return `<li><strong>${bdi(row.case_code,'ltr')} · ${h(r.title)}</strong><span>${h(L.stage(row.stage))} · ${h(L.labelSeverity(row.severity))}</span><p>${h(r.action)}</p>${row.additional_signals?`<small>${h(t('otherSignals',{count:L.number(row.additional_signals)}))}</small>`:''}</li>`;
      }).join('')}</ol>`:`<p>${h(t('noAlertsData'))}</p>`}</section>
    <div class="analytic-grid">
      <section class="analytic-panel"><div class="section-kicker">٠١ / ${h(t('distribution'))}</div><h3>${h(t('stageDistribution'))}</h3>${bars(a.cases_by_stage,'stage','cases','stage')}</section>
      <section class="analytic-panel"><div class="section-kicker">٠٢ / ${h(t('responsibility'))}</div><h3>${h(t('staffWorkload'))}</h3>${bars(a.workload_by_staff,'staff','cases','staff')}</section>
      <section class="analytic-panel"><div class="section-kicker">٠٣ / ${h(t('completedEvents'))}</div><h3>${h(t('stageThroughput'))}</h3>${bars(a.stage_throughput,'stage','transitions_out','stage')}<p class="hint">${h(t('stageThroughputNote'))}</p></section>
      <section class="analytic-panel"><div class="section-kicker">٠٤ / ${h(t('distribution'))}</div><h3>${h(t('stageDuration'))}</h3><table class="report-table"><thead><tr>${['exitedStage','sample','medianDays'].map(k=>`<th>${h(t(k))}</th>`).join('')}</tr></thead><tbody>${a.completed_stage_duration.length?a.completed_stage_duration.map(row=>`<tr><td>${h(L.stage(row.stage))}</td><td>${n(row.observations)}</td><td>${n(row.median_days)}</td></tr>`).join(''):`<tr><td colspan="3">${h(t('noDurations'))}</td></tr>`}</tbody></table></section>
      <section class="analytic-panel"><div class="section-kicker">٠٥ / ${h(t('corrections'))}</div><h3>${h(t('correctionReasons'))}</h3>${bars(a.correction_reasons,'reason','events','reason')}<p class="hint">${h(t('correctionNote'))}</p></section>
      <section class="analytic-panel"><div class="section-kicker">٠٦ / ${h(t('limitations'))}</div><h3>${h(t('partnerDeferred'))}</h3><p class="muted">${h(t('partnerCaveat'))}</p></section>
    </div><section class="analytic-panel document-evidence"><div class="section-kicker">٠٧ / ${h(t('requirements'))}</div><h3>${h(t('docsByType'))}</h3><div class="table-wrap"><table class="compact-table"><thead><tr>${['requirement','missing','correction','received','verified','all'].map(k=>`<th>${h(t(k))}</th>`).join('')}</tr></thead><tbody>${a.document_frequency?.length?a.document_frequency.map(d=>`<tr><th>${h(L.documentName(d.document))}</th><td>${n(d.missing)}</td><td>${n(d.correction)}</td><td>${n(d.received)}</td><td>${n(d.verified)}</td><td>${n(d.requirements)}</td></tr>`).join(''):`<tr><td colspan="6">${h(t('noRequirements'))}</td></tr>`}</tbody></table></div><p class="hint">${h(t('docCountsNote'))}</p></section>
    <div class="caveat"><strong>${h(t('interpretation'))}</strong> ${h(t('interpretationNote'))}</div>
    <div class="report-actions"><span class="hint">${h(t('exportNotice'))}</span><button id="download-events" class="solid-button" type="button">${h(t('exportEvents'))} <span aria-hidden="true">↗</span></button></div>`;
}
function renderDialog(c){
  const current=state.stages.find(s=>s.id===c.stage_id);
  const adjacent=current?state.stages.filter(s=>Math.abs(s.sequence-current.sequence)===1):[];
  const alerts=c.alerts.map(a=>{
    const r=L.rule(a,c);
    return `<div class="alert-box ${attr(a.severity)}"><strong>${h(r.title)}</strong><p>${h(r.explanation)}</p><small><b>${h(t('suggestedAction'))}</b> ${h(r.action)}</small>${r.unknown?.length?`<p><small>${h(t('missingData'))} ${h(r.unknown.join('، '))}</small></p>`:''}</div>`;
  }).join('');
  return `<div class="dialog-intro"><span class="eyebrow">${bdi(c.code,'ltr')} / ${h(L.program(c.program))}</span><h2 id="dialog-title">${bdi(c.student_alias)}</h2><p class="dialog-meta">${h(t('currentStageValue',{stage:L.stage(c.stage)}))} · ${c.stage_age_days===null?h(t('stageTimingUnknown')):h(t('stageAge',{days:L.number(c.stage_age_days)}))}</p><p class="error-text dialog-error" id="action-error" role="alert" hidden></p></div>
    <div class="dialog-grid"><div class="detail-datum"><span class="micro">${h(t('intendedIntake'))}</span><b>${date(c.intake_date)}</b><small>${h(numDays(c.days_to_intake))}</small></div><div class="detail-datum"><span class="micro">${h(t('caseOwner'))}</span><b>${h(L.owner(c.assigned_staff))}</b><small>${bdi(c.partner||t('partnerNotRecorded'))}</small></div></div>
    <section class="case-section"><div class="section-kicker">${h(t('explainKicker'))}</div><h3>${h(t('whyFlagged'))}</h3>${alerts||`<p class="muted">${h(t('noActiveExceptions'))}</p>`}</section>
    <section class="case-section"><div class="section-kicker">${h(t('documentsKicker'))}</div><h3>${h(t('documentRequirements'))}</h3><p class="hint">${h(t('statusMetadata'))}</p>
      ${c.documents.map(d=>`<form class="document-row" data-document="${d.id}" data-case="${c.id}"><div><strong>${h(L.documentName(d.label))}</strong><small>${h(t('recorded'))} ${h(L.status(d.status))}${d.correction_reason?' · '+h(L.reason(d.correction_reason)):''}</small></div><div><label class="visually-hidden" for="doc-${d.id}">${h(t('statusFor',{document:L.documentName(d.label)}))}</label><select id="doc-${d.id}" name="status">${['missing','received','correction','verified'].map(s=>`<option value="${s}" ${d.status===s?'selected':''}>${h(L.status(s))}</option>`).join('')}</select><div class="reason-wrap" ${d.status!=='correction'?'hidden':''}><label class="visually-hidden" for="reason-${d.id}">${h(t('correctionReason'))}</label><select id="reason-${d.id}" name="reason" class="reason-select"><option value="">${h(t('chooseReason'))}</option>${['unreadable','expired','missing_page','mismatch','other'].map(r=>`<option value="${r}" ${d.correction_reason===r?'selected':''}>${h(L.reason(r))}</option>`).join('')}</select></div></div><button class="ghost-button" type="submit">${h(t('saveStatus'))}</button></form>`).join('')}
    </section><section class="case-section"><div class="section-kicker">${h(t('tasksKicker'))}</div><h3>${h(t('assignedFollowups'))}</h3>${c.tasks.length?c.tasks.map(task=>`<div class="task-row"><div><strong>${h(L.task(task.title))}</strong><small>${h(t('due'))} ${date(task.due_date)} · ${h(t(task.completed?'completed':'openStatus'))}</small></div><button class="ghost-button" type="button" data-task-id="${task.id}" data-case-id="${c.id}" data-completed="${task.completed?'false':'true'}">${h(t(task.completed?'reopen':'markComplete'))}</button></div>`).join(''):`<p class="muted">${h(t('noTasks'))}</p>`}</section>
    <section class="case-section"><div class="section-kicker">${h(t('stageKicker'))}</div><h3>${h(t('moveStage'))}</h3><form id="stage-form" class="stage-form" data-case="${c.id}"><label for="new-stage">${h(t('adjacentStage'))}</label><select id="new-stage" name="stage_id" required><option value="">${h(t('chooseStage'))}</option>${adjacent.map(s=>`<option value="${s.id}">${h(L.stage(s.name))}</option>`).join('')}</select><label for="stage-reason">${h(t('reasonRequired'))}</label><input id="stage-reason" name="reason" minlength="5" maxlength="240" required placeholder="${attr(t('stageReasonPlaceholder'))}"><button class="solid-button" type="submit">${h(t('saveStage'))} <span aria-hidden="true">↗</span></button></form>${adjacent.length?'':`<p class="hint">${h(t('noAdjacentStages'))}</p>`}</section>
    <section class="case-section"><div class="section-kicker">${h(t('historyKicker'))}</div><h3>${h(t('caseStory'))}</h3><p class="hint">${h(t('historyIntro'))}</p><div class="timeline">${c.events.length?c.events.map(event=>`<div class="timeline-entry"><strong>${h(L.eventText(event,c))}</strong>${event.type==='stage_changed'&&event.evidence?.reason?`<p class="timeline-reason">${h(t('eventReason'))} ${h(event.evidence.reason)}</p>`:''}<small>${h(L.time(event.at))} · ${bdi(event.actor)}</small></div>`).join(''):`<p class="muted">${h(t('noHistory'))}</p>`}</div></section>
    <section class="case-section"><div class="section-kicker">${h(PublicationDesk.title())}</div><p class="hint">${h(PublicationDesk.intro())}</p><button class="solid-button" type="button" data-publication-case-id="${c.id}">${h(PublicationDesk.title())} <span aria-hidden="true">↗</span></button></section><div class="dialog-notice">${h(t('caseNotice'))}</div>`;
}
async function openPublicationDesk(id){
  const [c,desk]=await Promise.all([request(`/api/cases/${id}`),request(`/api/cases/${id}/publication`)]);
  PublicationDesk.setData(desk,c);closeCase();state.route='publication';clearErrors();render();$('#main').focus();
}
async function openCase(id){
  state.previousFocus=document.activeElement;state.previousFocusCaseId=String(id);
  try{
    const c=await request(`/api/cases/${id}`);
    state.activeCase=c;$('#dialog-content').innerHTML=renderDialog(c);
    $('#dialog-backdrop').hidden=false;document.body.style.overflow='hidden';
    $('#close-dialog').focus();announcement(t('openedCase',{code:c.code}));
  }catch(error){showError(error.message);}
}
function closeCase(){
  if($('#dialog-backdrop').hidden)return;
  $('#dialog-backdrop').hidden=true;document.body.style.overflow='';state.activeCase=null;
  const fallback=state.previousFocusCaseId?document.querySelector(`[data-case-id="${state.previousFocusCaseId}"]:not([data-task-id])`):null;
  const target=state.previousFocus?.isConnected?state.previousFocus:(fallback||document.querySelector('.nav-item.active'));
  target?.focus();state.previousFocusCaseId=null;
}
async function updateFromForm(url,payload){
  clearErrors();const result=await request(url,{method:'POST',body:JSON.stringify(payload)});
  state.activeCase=result.case;$('#dialog-content').innerHTML=renderDialog(result.case);
  await refresh();$('#close-dialog').focus();announcement(t(result.changed?'saved':'noChange'));
}
// Preserve unsaved form values when changing interface language while a case dialog is open.
function switchLanguage(trigger){
  const active=state.activeCase;
  const draft=active?Array.from($$('#dialog-content input,#dialog-content select')).map(el=>[el.id,el.value]):[];
  const focusId=document.activeElement?.id;
  const previousQuery=$('#search-cases')?.value||'';
  const previousStage=$('#filter-stage')?.value||'';
  if(state.route==='publication')PublicationDesk.preserveBeforeLanguageSwitch();
  L.setLocale(L.locale==='ar'?'en':'ar');
  document.querySelectorAll('[data-language-toggle]').forEach(el=>{el.lang=L.locale==='ar'?'en':'ar';el.dir=L.locale==='ar'?'ltr':'rtl';});
  if(state.briefing){render();if(state.route==='cases'){ $('#search-cases').value=previousQuery;$('#filter-stage').value=previousStage;filterCases();}}
  if(active){
    $('#dialog-content').innerHTML=renderDialog(active);
    for(const [id,value] of draft){const element=document.getElementById(id);if(element)element.value=value;}
    $$('#dialog-content form.document-row').forEach(form=>{$('.reason-wrap',form).hidden=$('select[name="status"]',form).value!=='correction';});
  }
  if(focusId){const element=document.getElementById(focusId);if(element)element.focus();}
  else if(trigger?.isConnected)trigger.focus();
}
$('#login-form').addEventListener('submit',async event=>{
  event.preventDefault();$('#login-error').textContent='';const button=$('#login-form button[type="submit"]');button.disabled=true;
  try{
    const response=await request('/api/auth/login',{method:'POST',body:JSON.stringify({username:$('#username').value,password:$('#password').value})});
    state.user=response.user;state.csrf=response.csrf;showShell();await refresh();$('#main').focus();announcement(t('signedIn'));
  }catch(error){$('#login-error').textContent=error.message;}
  finally{button.disabled=false;}
});
$('#sign-out').addEventListener('click',async()=>{
  try{await request('/api/auth/logout',{method:'POST'});signOutLocal();announcement(t('signedOut'));}
  catch(error){showError(t('signoutFailed')+' '+error.message);}
});
$('#close-dialog').addEventListener('click',closeCase);
$('#dialog-backdrop').addEventListener('click',event=>{if(event.target===$('#dialog-backdrop'))closeCase();});
document.addEventListener('keydown',event=>{
  if(event.key==='Escape')closeCase();
  if(event.key==='Tab'&&!$('#dialog-backdrop').hidden){
    const dialog=$('#case-dialog');
    const focusable=$$('#case-dialog button:not([disabled]),#case-dialog select:not([disabled]),#case-dialog input:not([disabled])').filter(el=>el.getClientRects().length>0);
    if(!focusable.length){event.preventDefault();dialog.focus();return;}
    const first=focusable[0],last=focusable[focusable.length-1];
    if(!dialog.contains(document.activeElement)){event.preventDefault();(event.shiftKey?last:first).focus();}
    else if(event.shiftKey&&document.activeElement===first){event.preventDefault();last.focus();}
    else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first.focus();}
  }
});
document.addEventListener('click',event=>{
  const switcher=event.target.closest('[data-language-toggle]');if(switcher){switchLanguage(switcher);return;}
  const pub=event.target.closest('[data-publication-case-id]');if(pub){openPublicationDesk(pub.dataset.publicationCaseId).catch(e=>showError(e.message));return;}
  const route=event.target.closest('[data-route]');if(route){navigate(route.dataset.route);return;}
  const caseButton=event.target.closest('[data-case-id]:not([data-task-id])');if(caseButton){openCase(caseButton.dataset.caseId);return;}
  const task=event.target.closest('[data-task-id]');
  if(task){task.disabled=true;updateFromForm(`/api/cases/${task.dataset.caseId}/tasks/${task.dataset.taskId}`,{completed:task.dataset.completed==='true'}).catch(error=>{if(task.isConnected)task.disabled=false;showError(error.message);});return;}
  if(event.target.closest('#download-events'))window.location.assign('/api/analytics/events.csv');
});
document.addEventListener('change',event=>{
  if(event.target.matches('form.document-row select[name="status"]')){
    const form=event.target.closest('form');$('.reason-wrap',form).hidden=event.target.value!=='correction';
  }
});
document.addEventListener('submit',async event=>{
  if(event.target.matches('form.document-row')){
    event.preventDefault();const form=event.target,button=$('button[type="submit"]',form);button.disabled=true;
    const desiredStatus=$('select[name="status"]',form).value;
    const reason=$('select[name="reason"]',form).value;
    if(desiredStatus==='correction'&&!reason){button.disabled=false;showError(t('invalidCorrection'));return;}
    try{await updateFromForm(`/api/cases/${form.dataset.case}/documents/${form.dataset.document}`,{status:desiredStatus,correction_reason:reason||null});}
    catch(error){if(button.isConnected)button.disabled=false;showError(error.message);}
  }else if(event.target.id==='stage-form'){
    event.preventDefault();const form=event.target,button=$('button[type="submit"]',form);button.disabled=true;
    const reason=$('#stage-reason').value.trim();
    if(reason.length<5){button.disabled=false;showError(t('invalidReason'));return;}
    try{await updateFromForm(`/api/cases/${form.dataset.case}/stage`,{stage_id:Number($('#new-stage').value),reason});}
    catch(error){if(button.isConnected)button.disabled=false;showError(error.message);}
  }
});
window.addEventListener('hashchange',()=>{const route=location.hash.slice(1);if(['briefing','cases','analytics','enquiries','accounts','research','applications'].includes(route)&&state.user)navigate(route);});
PublicationDesk.configure({request,redraw:render});
boot();
