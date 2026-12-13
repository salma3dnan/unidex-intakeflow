/* Deterministic localization contracts. Runs with Node; no browser or npm install needed. */
const fs=require('node:fs');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const dictionary=fs.readFileSync(path.join(root,'frontend','i18n.js'),'utf8');
const html=fs.readFileSync(path.join(root,'frontend','index.html'),'utf8');
const app=fs.readFileSync(path.join(root,'frontend','app.js'),'utf8');
function makeRuntime(previous=null){
 const storage={value:previous, getItem(k){assert.equal(k,'intakeflow.locale');return this.value},setItem(k,v){assert.equal(k,'intakeflow.locale');this.value=v}};
 const elements=[];
 const document={documentElement:{lang:'',dir:''},title:'',querySelectorAll(selector){return elements.filter(x=>x.selector===selector)}};
 const window={localStorage:storage};
 vm.runInNewContext(dictionary,{window,document,Intl,Date,String,Number},{filename:'i18n.js'});
 return {locale:window.IntakeFlowI18n,document,storage};
}
let checks=0;
const ok=(test,description)=>{test();checks++;console.log('PASS '+description)};
const {locale:l,document,storage}=makeRuntime();
ok(()=>{l.applyStatic();assert.equal(l.locale,'ar');assert.equal(document.documentElement.lang,'ar');assert.equal(document.documentElement.dir,'rtl');},'First visit is Arabic RTL');
ok(()=>{const ar=Object.keys(l.translations.ar).sort();const en=Object.keys(l.translations.en).sort();assert.deepEqual(ar,en);assert.ok(ar.length>130);},'Both catalogs contain matching message keys');
ok(()=>{for(const key of html.matchAll(/data-i18n(?:-title|-placeholder|-aria)?="([a-zA-Z][a-zA-Z0-9]*)"/g)){assert.ok(key[1] in l.translations.ar,`missing static key ${key[1]}`)}},'Every static label and accessible name has a translation');
ok(()=>{for(const match of app.matchAll(/\bt\(['"]([\w]+)['"]/g)){assert.ok(match[1] in l.translations.ar,`missing dynamic key ${match[1]}`)}},'All dynamic screen-message literals are localized');
ok(()=>{assert.equal(l.stage('Application review'),'مراجعة الطلب');assert.equal(l.documentName('Passport copy'),'نسخة جواز السفر');assert.equal(l.task('Request corrected transcript'),'طلب نسخة مصححة من السجل الأكاديمي');},'Workflow stages, documents, and tasks are localized');
ok(()=>{const result=l.rule({code:'OVERDUE_FOLLOWUP',evidence:{task_title:'Request corrected transcript',due_date:'2026-11-19'},missing_data:[]});assert.ok(result.explanation.includes('نسخة مصححة'));assert.ok(result.title.includes('متأخرة'));},'Evidence-linked overdue explanation is Arabic, not API English');
ok(()=>{const result=l.rule({code:'DOCUMENT_CORRECTION',evidence:{document_label:'Academic transcript',correction_reason:'unreadable'}});assert.ok(result.explanation.includes('السجل الأكاديمي'));assert.ok(result.explanation.includes('غير واضحة'));},'Evidence-linked document corrections are Arabic');
ok(()=>{const event={type:'stage_changed',evidence:{from_stage:'Application review',to_stage:'Offer pending',reason:'Institution acknowledged submission'}};assert.ok(l.eventText(event).includes('مراجعة الطلب'));assert.ok(l.eventText(event).includes('انتظار خطاب القبول'));},'Historical stage events localized from event payloads');
ok(()=>{assert.equal(l.error('Incorrect credentials',401),'اسم المستخدم أو كلمة المرور غير صحيحة.');assert.ok(l.error('An allowed correction reason is required',422).includes('سبب التصحيح'));},'Authentication and validation messages are Arabic');
ok(()=>{const text=l.date('2026-11-20');assert.ok(text.includes('م'));assert.ok(text.includes('٢٠٢٦')||text.includes('2026'));},'Gregorian date formatting explicitly identifies Gregorian year');
ok(()=>{l.setLocale('en');assert.equal(document.documentElement.dir,'ltr');assert.equal(storage.value,'en');assert.equal(l.stage('Application review'),'Application review');assert.equal(l.t('signout'),'Sign out');},'Switch to English LTR with preference persistence');
ok(()=>{const {locale:newSession}=makeRuntime(storage.value);assert.equal(newSession.locale,'en');newSession.setLocale('ar');assert.equal(newSession.t('signout'),'تسجيل الخروج');},'Preference survives reload and switches back to Arabic');
console.log(`${checks}/${checks} localization contracts passed`);
