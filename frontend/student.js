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
function render(){
 i18n.apply();
 if(!student)return;
 $('student-greeting').textContent=i18n.t('hello',{name:student.display_name});
 window.IntakeFlowStudentView.render($('student-content'),publication,i18n);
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
async function start(){i18n.apply();$('student-login').hidden=true;try{const me=await api('/me');csrf=me.csrf;student=me.student;showPortal();await loadOverview()}catch{window.location.replace('/login')}}
start();
})();
