/* Runs the actual student DOM renderer against minimal DOM primitives.
 * Checks wording/state selection only; not a visual browser test. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
class Elem{constructor(tag){this.tag=tag;this.children=[];this.textContent='';this.className='';this.dir=''}append(...elements){this.children.push(...elements)}replaceChildren(...elements){this.children=[...elements]}}
const document={createElement:tag=>new Elem(tag)};
const window={};vm.runInNewContext(fs.readFileSync('frontend/student-view.js','utf8'),{document,window});
const i18n={t:k=>k,field:obj=>obj?.ar||null,time:x=>x,date:x=>x};
const payload=(stage,next,reqs=[],action=false)=>({published:true,application:{reference:'IF-0001',program:{ar:'دبلوم',en:'Diploma'},stage:stage?{ar:stage,en:stage}:null,summary:{ar:'ملخص',en:'Summary'},next_step:next?{ar:next,en:next}:null,action_required:action,published_at:'2026-11-20T10:00:00Z',requirements:reqs,milestones:[]}});
function allText(el){return [el.textContent,...el.children.map(allText)].join(' ')}
function render(p){const root=new Elem('div');window.IntakeFlowStudentView.render(root,p,i18n);return allText(root)}
const known=render(payload('قيد المراجعة','انتظار الرد'));
assert(known.includes('noAction'));assert(!known.includes('pendingVerification'));
const stageUnknown=render(payload(null,null));assert(stageUnknown.includes('pendingVerification'));assert(!stageUnknown.includes('noAction'));
const nextUnknown=render(payload('قيد المراجعة',null));assert(nextUnknown.includes('pendingVerification'));assert(!nextUnknown.includes('noAction'));
const unknownReq=render(payload('قيد المراجعة','انتظار الرد',[{label:{ar:'مستند'},status:'unknown',instruction:{ar:'قيد التحقق'}}]));assert(unknownReq.includes('pendingVerification'));
const action=render(payload('قيد المراجعة','إرسال السجل',[],true));assert(action.includes('needAction'));
console.log('PASS 5 public-status wording cases: known, missing stage, missing next step, unknown requirement, action required');
