/* Independent student UI: only consumes published /api/student/* payloads.
   Dynamic content is added with textContent, not HTML from the server. */
(function(){
'use strict';
const i18n=window.IntakeFlowStudentI18n;
let csrf=null, student=null, publication=null;
const $=id=>document.getElementById(id);
const create=(tag,cls,content)=>{const el=document.createElement(tag);if(cls)el.className=cls;if(content!==undefined&&content!==null)el.textContent=String(content);return el};
const append=(parent,...els)=>els.forEach(el=>parent.append(el));
async function api(path,options={}){
  let response;
  try{response=await fetch('/api/student'+path,{credentials:'same-origin',headers:{'Content-Type':'application/json',...(options.method&&options.method!=='GET'?{'X-CSRF-Token':csrf||''}: {})},...options})}
  catch{throw new Error('network')}
  let data={};try{data=await response.json()}catch{}
  if(!response.ok){const err=new Error(data.detail||'error');err.status=response.status;throw err}
  return data;
}
function msg(error){return error.message==='network'?i18n.t('networkError'):error.status===401?(error.message==='Incorrect student credentials'?i18n.t('invalidCredentials'):i18n.t('sessionExpired')):i18n.t('networkError')}
function showLogin(){csrf=null;student=null;publication=null;$('student-login').hidden=false;$('student-portal').hidden=true;$('student-logout').hidden=true;$('student-password').value='';$('student-feedback').textContent='';$('student-login-error').textContent='';window.location.replace('/login')}
function showPortal(){ $('student-login').hidden=true;$('student-portal').hidden=false;$('student-logout').hidden=false;render() }
function localized(obj){return i18n.field(obj)}
/* M10: one plain-language overall status, plus guidance and help. Derived only from the published payload. */
const M10={ar:{yourStatus:'حالتك الآن',st_review:'قيد المراجعة',st_waiting:'بانتظار معلومات منك',st_progress:'قيد المتابعة',
 ex_review:'يراجع فريق UNidex ملفك. لا يلزمك فعل شيء الآن، وسيظهر هنا أي تحديث معتمد.',ex_waiting:'نحتاج منك إجراءً موضحًا في «الخطوة التالية» أدناه.',ex_progress:'ملفك يسير، ولا يوجد إجراء مطلوب منك في آخر تحديث منشور.',
 guides:'أدلة مفيدة',g1:'خطوات الدراسة في ماليزيا',g2:'خدمات UNidex',g3:'الأسئلة الشائعة',help:'تحتاج مساعدة؟',helpText:'أرسل استفسارًا واذكر رقمك المرجعي إن وُجد. لا ترسل مستندات عبر النموذج.',helpBtn:'تواصل مع الفريق',notice:'هذه الحالة لا تعني قرار قبول أو تأشيرة؛ تلك قرارات المؤسسة والجهات الرسمية.'},
 en:{yourStatus:'Your status now',st_review:'Under review',st_waiting:'Awaiting information from you',st_progress:'In progress',
 ex_review:'The UNidex team is reviewing your file. Nothing is needed from you right now; approved updates will appear here.',ex_waiting:'We need an action from you, shown under “Next step” below.',ex_progress:'Your file is moving and the latest published update needs nothing from you.',
 guides:'Helpful guides',g1:'Steps to study in Malaysia',g2:'UNidex services',g3:'Frequently asked questions',help:'Need help?',helpText:'Send an enquiry and include your reference if you have one. Do not send documents through the form.',helpBtn:'Contact the team',notice:'This status is not an admission or visa decision; those are made by the institution and the authorities.'}};
const m=k=>(M10[i18n.locale==='en'?'en':'ar']||M10.ar)[k];
function overallStatus(p){
  if(!p)return null;
  if(p.onboarding||!p.published)return 'review';
  const a=p.application;
  if(a.action_required)return 'waiting';
  if(a.requirements.some(r=>r.status==='unknown')||!i18n.field(a.stage)||!i18n.field(a.next_step))return 'review';
  return 'progress';
}
function decorate(container){
  const st=overallStatus(publication);if(!st)return;
  const box=create('section','journey-status s-'+st);box.setAttribute('aria-labelledby','journey-status-title');
  const h=create('p','kicker',m('yourStatus'));h.id='journey-status-title';
  append(box,h,create('h2','',m('st_'+st)),create('p','',m('ex_'+st)),create('p','minor',m('notice')));
  container.prepend(box);
  const aside=create('div','portal-help');
  const g=create('section','info-panel');append(g,create('h2','',m('guides')));
  const ul=create('ul','guide-links');for(const [href,k] of [['/guide','g1'],['/services','g2'],['/faq','g3']]){const li=create('li');const a=create('a','',m(k));a.href=href;li.append(a);ul.append(li)}
  g.append(ul);
  const hp=create('section','info-panel');const btn=create('a','primary-button',m('helpBtn'));
  const ref=publication.application&&publication.application.reference;btn.href='/contact'+(ref?'?ref='+encodeURIComponent(ref):'');
  append(hp,create('h2','',m('help')),create('p','',m('helpText')),btn);
  append(aside,g,hp);container.append(aside);
}
function render(){
 i18n.apply();
 if(!student)return;
 $('student-greeting').textContent=i18n.t('hello',{name:student.display_name});
 window.IntakeFlowStudentView.render($('student-content'),publication,i18n);
 if(publication)decorate($('student-content'));
}
async function loadOverview(){
  $('student-feedback').textContent='';publication=null;render();
  try{publication=await api('/overview');render()}
  catch(e){if(e.status===401){showLogin();$('student-login-error').textContent=msg(e);return}
    $('student-content').replaceChildren();const box=create('div','empty');append(box,create('p','',msg(e)));const retry=create('button','retry',i18n.t('retry'));retry.type='button';retry.addEventListener('click',loadOverview);box.append(retry);$('student-content').append(box)}
}
$('student-login-form').addEventListener('submit',async event=>{
  event.preventDefault();const button=$('student-login-button');$('student-login-error').textContent='';button.disabled=true;button.textContent=i18n.t('signingIn');
  try{const result=await api('/auth/login',{method:'POST',body:JSON.stringify({username:$('student-username').value.trim(),password:$('student-password').value})});csrf=result.csrf;student=result.student;showPortal();await loadOverview();$('student-main').focus()}
  catch(e){$('student-login-error').textContent=msg(e)}
  finally{button.disabled=false;button.textContent=i18n.t('signIn')}
});
$('student-logout').addEventListener('click',async()=>{
  try{await api('/auth/logout',{method:'POST'})}catch(e){$('student-feedback').textContent=msg(e);return}
  showLogin();$('student-username').focus();
});
$('language-button').addEventListener('click',()=>{
  i18n.switchLanguage();render();$('student-login-button').textContent=i18n.t('signIn');
  if($('student-login-error').textContent)$('student-login-error').textContent=i18n.t('invalidCredentials');
});
async function start(){i18n.apply();fetch('/api/health',{credentials:'same-origin'}).then(r=>r.ok?r.json():null).then(h=>{if(!h||!(h.demo_mode||h.staging_notice)){const f=document.querySelector('.footer');if(f)f.hidden=true}}).catch(()=>{});$('student-login').hidden=true;try{const me=await api('/me');csrf=me.csrf;student=me.student;showPortal();await loadOverview()}catch{window.location.replace('/login')}}
start();
})();
