/* Staff-only preview calls a staff-authorized endpoint but renders using the
   exact student portal renderer and stylesheet. No staff case DTO is passed. */
(function(){'use strict';
const L=window.IntakeFlowStudentI18n;
const $=id=>document.getElementById(id);
let result=null;
const labels={ar:'معاينة داخلية — غير منشورة للطالب',en:'Staff preview — not yet shared with the student'};
function render(){L.apply();$('preview-tag').textContent=labels[L.locale];$('preview-kicker').textContent=L.t('portalKicker');$('preview-greeting').textContent=L.t('hello',{name:result?.student?.display_name||'—'});$('preview-lead').textContent=L.t('portalLead');$('preview-language').textContent=L.locale==='ar'?'English':'العربية';if(result)window.IntakeFlowStudentView.render($('student-content'),result,L);}
$('preview-language').addEventListener('click',()=>{L.switchLanguage();render()});
async function start(){render();const id=new URLSearchParams(location.search).get('case_id');if(!id||!/^[0-9]+$/.test(id)){$('preview-error').textContent=L.t('networkError');return}
  try{const response=await fetch(`/api/cases/${id}/publication/preview`,{credentials:'same-origin',headers:{'Accept':'application/json'}});if(!response.ok)throw Error('Preview unavailable');result=await response.json();render();if(window.parent!==window)window.parent.postMessage({type:'intakeflow:preview-ready',case_id:String(id),draft_revision:result.draft_revision},location.origin);}
  catch{$('preview-error').textContent=L.t('networkError');if(window.parent!==window)window.parent.postMessage({type:'intakeflow:preview-error',case_id:String(id),draft_revision:null},location.origin)}
}
start();
})();
