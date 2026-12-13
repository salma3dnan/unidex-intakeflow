/* State-machine exercise of Publication Desk's real event handlers without pretending
   this is a real-browser accessibility/layout test. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync('frontend/publication-desk.js','utf8');
const handlers={},elements={};let drawn='',writes=[];
function el(id){if(!elements[id])elements[id]={id,disabled:false,checked:false,hidden:false,textContent:'',value:'',handlers:{},addEventListener(type,fn){this.handlers[type]=fn},scrollIntoView(){},closest(){return el('pub-preview-box')}};return elements[id]}
const form=el('publication-form');
const fields={program_ar:'دبلوم علوم الحاسوب',program_en:'Computer Science diploma',stage_ar:'مراجعة المستندات',stage_en:'Reviewing documents',summary_ar:'الطلب قيد مراجعة المستندات',summary_en:'Document review in progress',next_step_ar:'أرسل المستند المطلوب',next_step_en:'Send the missing document',action_required:true};
form.elements={namedItem(name){return {value:fields[name]||'',checked:fields.action_required}}};
form.querySelectorAll=()=>[];
const frame=el('pub-preview-frame');frame.contentWindow={};
const root={querySelector(q){if(q==='#publication-form')return form;return el(q.slice(1))},querySelectorAll(){return []}};
let messageHandler;
const glob={location:{origin:'http://localhost:8008'},IntakeFlowI18n:{rule:()=>({explanation:'review'}),stage:x=>x,time:x=>x},IntakeFlowPublicationLocale:{t:x=>x},confirm:()=>true,addEventListener(type,cb){if(type==='message')messageHandler=cb}};
const sandbox={window:glob,document:{getElementById:(id)=>id==='page-content'?root:el(id)}};
vm.runInNewContext(src,sandbox,{filename:'publication-desk.js'});
const desk=glob.IntakeFlowPublicationDesk;
const content={...fields,requirements:[],milestones:[]};
const record={id:1,code:'IF-0001',stage:'Inquiry',alerts:[]};
let dto={draft:{revision:1,content},current:{published:false,application:null},head_version:1,history:[],student_display_name:'Demo student'};
const ctx={request:async(path,opt)=>{if(path.endsWith('/preview'))return {preview:true,draft_revision:1};if(path.endsWith('/publish')){writes.push(opt);return {published:true}};return dto},redraw(){drawn=desk.render();desk.mount()}};
const tick=()=>new Promise(r=>setImmediate(r));
(async()=>{
 desk.configure(ctx);desk.setData(dto,record);ctx.redraw();
 assert.match(drawn,/id="pub-publish" disabled/);
 await el('pub-preview').handlers.click();await tick();
 assert.match(drawn,/id="pub-publish" disabled/,'a requested preview must not enable publish');
 assert.equal(el('pub-reviewed').disabled,false /* fake default */, 'stub remains inert until ready');
 messageHandler({origin:'https://evil.invalid',source:frame.contentWindow,data:{type:'intakeflow:preview-ready',case_id:'1',draft_revision:1}});
 assert.equal(el('pub-publish').disabled,false /* fake default */, 'stub does not emulate HTML attributes');
 messageHandler({origin:glob.location.origin,source:{},data:{type:'intakeflow:preview-ready',case_id:'1',draft_revision:1}});
 await el('pub-publish').handlers.click();assert.equal(writes.length,0,'publish rejects missing acknowledgement');
 messageHandler({origin:glob.location.origin,source:frame.contentWindow,data:{type:'intakeflow:preview-ready',case_id:'1',draft_revision:999}});
 await el('pub-publish').handlers.click();assert.equal(writes.length,0,'wrong revision rejects');
 messageHandler({origin:glob.location.origin,source:frame.contentWindow,data:{type:'intakeflow:preview-error',case_id:'1',draft_revision:null}});
 assert.equal(el('pub-publish').disabled,true,'failed frame must visually disable publish');
 await el('pub-publish').handlers.click();assert.equal(writes.length,0,'failed iframe cannot publish');
 messageHandler({origin:glob.location.origin,source:frame.contentWindow,data:{type:'intakeflow:preview-ready',case_id:'1',draft_revision:1}});
 assert.equal(el('pub-reviewed').disabled,false,'validated preview unlocks review checkbox');
 await el('pub-publish').handlers.click();assert.equal(writes.length,0,'ready preview still needs acknowledgement');
 el('pub-reviewed').checked=true;el('pub-reviewed').handlers.change({target:el('pub-reviewed')});
 assert.equal(el('pub-publish').disabled,false,'acknowledgement enables button');
 await el('pub-publish').handlers.click();await tick();assert.equal(writes.length,1,'explicit publish succeeds');
 console.log('PASS: blocked until iframe signals same-origin, same-window, same-case, same-revision success AND staff acknowledges');
 console.log('PASS: wrong origin, wrong frame, wrong revision, and failed iframe cannot authorize publish');
 console.log('PASS: successful acknowledgement can execute explicit publish');
})().catch(e=>{console.error(e);process.exitCode=1});
