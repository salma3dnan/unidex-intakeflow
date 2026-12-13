/* Student language template contracts, not a substitute for browser rendering. */
const fs=require('node:fs');const vm=require('node:vm');const assert=require('node:assert/strict');const path=require('node:path');
const root=path.resolve(__dirname,'..');
const staffJS=fs.readFileSync(path.join(root,'frontend/i18n.js'),'utf8');
const studentJS=fs.readFileSync(path.join(root,'frontend/student-i18n.js'),'utf8');
const html=fs.readFileSync(path.join(root,'frontend/student.html'),'utf8');
const script=fs.readFileSync(path.join(root,'frontend/student.js'),'utf8') + '\n' + fs.readFileSync(path.join(root,'frontend/student-view.js'),'utf8');
const nodes=new Map();
function node(id){if(!nodes.has(id))nodes.set(id,{textContent:'',setAttribute(key,v){this[key]=v},querySelectorAll(){return []},lang:'',dir:'',dataset:{}});return nodes.get(id)}
const document={documentElement:{lang:'',dir:''},title:'',getElementById:node,querySelectorAll:()=>[]};
const storage={value:null,getItem(){return this.value},setItem(k,v){this.value=v}};
const window={localStorage:storage};
vm.runInNewContext(staffJS,{window,document,Intl,Date,String,Number});
vm.runInNewContext(studentJS,{window,document,Intl,Date,String,Number});
const i=window.IntakeFlowStudentI18n;
let checks=0;const test=(description,fn)=>{fn();checks++;console.log('PASS '+description)};
test('Student first visit is Arabic with RTL',()=>{i.apply();assert.equal(document.documentElement.lang,'ar');assert.equal(document.documentElement.dir,'rtl');assert.equal(i.t('currentStage'),'أين وصل طلبي؟')});
test('Student Arabic/English dictionary keys and page labels complete',()=>{assert.deepEqual(Object.keys(i.strings.ar).sort(),Object.keys(i.strings.en).sort());for(const key of html.matchAll(/data-student-i18n="([\w]+)"/g))assert.ok(Object.hasOwn(i.strings.ar,key[1]),key[1]);});
test('Student dynamic text keys are present',()=>{for(const key of script.matchAll(/i18n\.t\('([\w]+)'/g))assert.ok(Object.hasOwn(i.strings.ar,key[1]),key[1])});
test('English changes direction and persists',()=>{i.switchLanguage();assert.equal(i.locale,'en');assert.equal(document.documentElement.dir,'ltr');assert.equal(storage.value,'en');assert.equal(i.t('nextAction'),'What happens next?');});
test('Bilingual publication fields are not machine-translated',()=>{assert.equal(i.field({ar:'قيد المتابعة',en:'Under review'}),'Under review');i.switchLanguage();assert.equal(i.field({ar:'قيد المتابعة',en:'Under review'}),'قيد المتابعة')});
test('Unknown status stays unknown, not confirmed',()=>{assert.equal(i.t('unknown'),'قيد التحقق');assert.equal(i.field({ar:null,en:null}),null);assert.equal(i.t('stageUnknown'),'لم تُنشر المرحلة الحالية بعد')});
test('Gregorian dates visible in Arabic',()=>{const d=i.date('2026-11-20');assert.ok(d.includes('م')&&(d.includes('٢٠٢٦')||d.includes('2026')));});
test('Both language modes use the shared preference',()=>{assert.equal(storage.value,'ar');assert.ok(html.includes('lang="ar" dir="rtl"'));assert.ok(script.includes('i18n.switchLanguage()'))});
console.log(`${checks}/${checks} student locale contracts passed`);
