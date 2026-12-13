/* Evaluates the actual Publication Desk templates in both languages.
   This is NOT a real-browser accessibility result. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const root=path.resolve(__dirname,'..');
const document={documentElement:{lang:'ar',dir:'rtl'},querySelectorAll:()=>[],title:'',getElementById(){return null}};
const store={getItem(){return null},setItem(){}};
const window={localStorage:store,addEventListener(){}};
const context=vm.createContext({window,document,console,Intl,Date,JSON,String,Number});
for(const name of ['i18n.js','publication-desk-i18n.js','publication-desk.js'])vm.runInContext(fs.readFileSync(path.join(root,'frontend',name),'utf8'),context);
const P=window.IntakeFlowPublicationDesk;
let count=0;
function test(label,fun){fun();count++;console.log('PASS '+label)}
const body={reference:'IF-0001',program:{ar:'دبلوم',en:'Diploma'},stage:{ar:'قيد المراجعة',en:'Under review'},summary:{ar:'المستند قيد المراجعة',en:'Document being reviewed'},next_step:{ar:'أرسل النسخة الصحيحة',en:'Send a clear copy'},action_required:true,requirements:[{label:{ar:'سجل',en:'Transcript'},status:'needed',instruction:{ar:'نسخة واضحة',en:'Clear copy'}}],milestones:[{title:{ar:'بدء الطلب',en:'Application opened'},date:'2026-10-12',description:{ar:'بدأت المتابعة',en:'Follow-up started'}}]};
const fixture={case_code:'IF-0001',student_display_name:'مايا نور',head_version:1,current:{published:true,application:body},draft:null,history:[{version:1,kind:'legacy_import',actor_id:null,at:'2026-11-01T10:00:00Z'}]};
const c={id:1,code:'IF-0001',stage:'Application review',alerts:[]};
P.setData(fixture,c);
test('Arabic is the first-load publication language and RTL',()=>{assert.equal(document.documentElement.dir,'rtl');const html=P.render();assert.match(html,/مكتب النشر/);assert.match(html,/للموظفين فقط/);assert.match(html,/سيظهر للطالب بعد النشر/);});
test('Arabic preview and publish require a saved draft',()=>{const html=P.render();assert.match(html,/id="pub-preview" disabled/);assert.match(html,/id="pub-publish" disabled/)});
test('English switching renders LTR with separate public/internal headings',()=>{window.IntakeFlowI18n.setLocale('en');assert.equal(document.documentElement.dir,'ltr');const html=P.render();assert.match(html,/Publication Desk/);assert.match(html,/Staff only/);assert.match(html,/Visible only after publication/);});
test('Escaping protects student and staff content in form HTML',()=>{const f={...fixture,current:{published:true,application:{...body,summary:{ar:'<script>alert(1)</script>',en:'safe'}}}};P.setData(f,c);const out=P.render();assert.ok(!out.includes('<script>alert(1)</script>'));assert.ok(out.includes('&lt;script&gt;'));});
test('Bilingual publication dictionary keys match exactly',()=>{assert.deepEqual(Object.keys(window.IntakeFlowPublicationLocale.translations.ar).sort(),Object.keys(window.IntakeFlowPublicationLocale.translations.en).sort())});
test('Student preview uses the same renderer and styles as the actual portal',()=>{const student=fs.readFileSync(path.join(root,'frontend/student.html'),'utf8');const preview=fs.readFileSync(path.join(root,'frontend/publication-preview.html'),'utf8');for(const name of ['student-view.js','student.css','student-i18n.js']){assert.ok(student.includes(name));assert.ok(preview.includes(name));}});
console.log(`${count}/${count} Publication Desk language/template checks passed`);
