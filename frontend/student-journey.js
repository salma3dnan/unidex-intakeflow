/* M11 student journey: academic profile, personal recommendations (confirmed / possible / insufficient information),
   saved programmes, application requests, tracking and messages. Synthetic data only on staging. textContent only. */
(function () {
'use strict';
const D = {
  ar: {title: 'خطتي الدراسية', profile: 'ملفي الأكاديمي', qual: 'آخر مؤهل', test: 'اختبار اللغة الإنجليزية', score: 'الدرجة', budget: 'الميزانية السنوية للرسوم (رنغيت)',
    field: 'المجال المفضل', level: 'المستوى المطلوب', stype: 'نوع الطالب', intl: 'دولي', local: 'ماليزي', any: 'أي', none: 'لا يوجد', save: 'حفظ الملف', saved: 'تم الحفظ.',
    recs: 'برامج تناسب ملفك', confirmed: 'أهلية مؤكدة (تطابق الحد الأدنى المنشور)', possible: 'أهلية محتملة', insufficient_information: 'معلومات غير كافية للتأكد',
    empty: 'لا توجد برامج في هذه الفئة.', apply: 'قدّم طلبًا عبر UNidex', applied: 'تم إرسال طلبك', savedList: 'برامجي المحفوظة', noSaved: 'لا توجد برامج محفوظة في هذا المتصفح.',
    apps: 'طلباتي', noApps: 'لم ترسل أي طلب بعد.', msg: 'رسالة إلى الفريق', send: 'إرسال', withdraw: 'سحب الطلب', yearly: 'سنويًا تقريبًا', feeNone: 'الرسوم غير مؤكدة',
    reasons: 'التفاصيل', fill: 'أكمل ملفك الأكاديمي لترى توصيات مخصصة.', from_staff: 'فريق UNidex', from_student: 'أنت', error: 'تعذّر تنفيذ الطلب: ',
    s_submitted: 'وصل طلبك إلى UNidex', s_under_review: 'قيد المراجعة', s_info_requested: 'مطلوب منك معلومات', s_sent_to_institution: 'أُرسل للمؤسسة', s_offer_received: 'وصل عرض', s_unsuccessful: 'غير ناجح', s_withdrawn: 'مسحوب',
    e_confirmed: 'أهلية مؤكدة', e_possible: 'أهلية محتملة', e_insufficient_information: 'معلومات غير كافية', e_not_typical_pathway: 'ليس المسار المعتاد',
    noDocs: 'لا ترسل جواز السفر أو أي مستند عبر الرسائل.', note: 'هذا طلب مراجعة لدى UNidex وليس تقديمًا رسميًا للجامعة ولا قرار قبول.',
    q_secondary_gcc: 'ثانوية خليجية', q_spm: 'SPM', q_igcse_olevel: 'IGCSE / O-Level', q_stpm: 'STPM', q_a_level: 'A-Level', q_ib: 'IB', q_foundation: 'فاونديشن', q_diploma: 'دبلوم', q_bachelor: 'بكالوريوس', q_master: 'ماجستير',
    r_academic_met: 'المؤهل مقبول', r_qualification_not_listed: 'المؤهل غير مدرج', r_academic_requirements_not_verified: 'شروط القبول الأكاديمية غير مؤكدة بعد',
    r_english_met: 'تحقق شرط اللغة', r_english_below_minimum: 'درجة اللغة أقل من المطلوب (قد تحتاج برنامج لغة)', r_english_score_missing_or_test_not_listed: 'درجة اللغة غير متوفرة أو الاختبار غير مدرج',
    r_english_requirements_not_verified: 'شرط اللغة غير مؤكد بعد', r_within_budget: 'ضمن ميزانيتك', r_over_budget: 'أعلى من ميزانيتك', r_fee_unknown: 'الرسوم غير مؤكدة',
    r_profile_missing_qualification: 'أضف مؤهلك', acct: 'حسابي وخصوصيتي', verified: 'البريد مؤكد', notVerified: 'البريد غير مؤكد', sendVerify: 'أرسل رابط التأكيد', verifySent: 'أُنشئ رابط التأكيد.', mailOff: 'إرسال البريد غير مفعّل بعد على هذا الخادم؛ تواصل مع الفريق.',
    cPrivacy: 'أوافق على سياسة الخصوصية', cTerms: 'أوافق على شروط الاستخدام', cEmail: 'أرغب في رسائل التحديثات عبر البريد', cSave: 'حفظ الموافقات', cSaved: 'حُفظت الموافقات.',
    del: 'حذف حسابي', delHelp: 'يحذف حسابك وملفك وطلباتك ورسائلك في البوابة نهائيًا. اكتب DELETE وكلمة المرور للتأكيد.', delBtn: 'احذف نهائيًا', pw: 'كلمة المرور', already: 'لديك طلب لهذا البرنامج بالفعل', b_per_year: 'سنويًا', b_per_semester: 'لكل فصل', b_total_programme: 'إجمالي البرنامج', b_per_credit: 'لكل ساعة', r_level_not_usual_next_step: 'المستوى ليس الخطوة المعتادة'},
  en: {title: 'My study plan', profile: 'My academic profile', qual: 'Latest qualification', test: 'English test', score: 'Score', budget: 'Yearly tuition budget (RM)',
    field: 'Preferred field', level: 'Level wanted', stype: 'Student type', intl: 'International', local: 'Malaysian', any: 'Any', none: 'None', save: 'Save profile', saved: 'Saved.',
    recs: 'Programmes that fit your profile', confirmed: 'Confirmed eligibility (meets published minimums)', possible: 'Possible eligibility', insufficient_information: 'Not enough information to check',
    empty: 'No programmes in this group.', apply: 'Request to apply via UNidex', applied: 'Request sent', savedList: 'My saved programmes', noSaved: 'No programmes saved in this browser.',
    apps: 'My requests', noApps: 'You have not sent a request yet.', msg: 'Message to the team', send: 'Send', withdraw: 'Withdraw request', yearly: 'per year (indicative)', feeNone: 'Fee not verified',
    reasons: 'Details', fill: 'Complete your academic profile to see personal suggestions.', from_staff: 'UNidex team', from_student: 'You', error: 'Request failed: ',
    s_submitted: 'Received by UNidex', s_under_review: 'Under review', s_info_requested: 'Information requested', s_sent_to_institution: 'Sent to institution', s_offer_received: 'Offer received', s_unsuccessful: 'Unsuccessful', s_withdrawn: 'Withdrawn',
    e_confirmed: 'Confirmed eligibility', e_possible: 'Possible eligibility', e_insufficient_information: 'Insufficient information', e_not_typical_pathway: 'Not the usual pathway',
    noDocs: 'Do not send your passport or any document in messages.', note: 'This is a review request with UNidex, not an official university application or an admission decision.',
    q_secondary_gcc: 'GCC secondary', q_spm: 'SPM', q_igcse_olevel: 'IGCSE / O-Level', q_stpm: 'STPM', q_a_level: 'A-Level', q_ib: 'IB', q_foundation: 'Foundation', q_diploma: 'Diploma', q_bachelor: "Bachelor's", q_master: "Master's",
    r_academic_met: 'qualification accepted', r_qualification_not_listed: 'qualification not listed', r_academic_requirements_not_verified: 'academic entry requirements not verified yet',
    r_english_met: 'English requirement met', r_english_below_minimum: 'English score below the minimum (a language programme may be needed)', r_english_score_missing_or_test_not_listed: 'English score missing or test not listed',
    r_english_requirements_not_verified: 'English requirement not verified yet', r_within_budget: 'within your budget', r_over_budget: 'over your budget', r_fee_unknown: 'fee not verified',
    r_profile_missing_qualification: 'add your qualification', acct: 'My account and privacy', verified: 'Email confirmed', notVerified: 'Email not confirmed', sendVerify: 'Send confirmation link', verifySent: 'Confirmation link created.', mailOff: 'Email delivery is not enabled on this server yet; contact the team.',
    cPrivacy: 'I agree to the privacy policy', cTerms: 'I agree to the terms of use', cEmail: 'I want update emails', cSave: 'Save consents', cSaved: 'Consents saved.',
    del: 'Delete my account', delHelp: 'Permanently deletes your portal account, profile, requests and messages. Type DELETE and your password to confirm.', delBtn: 'Delete permanently', pw: 'Password', already: 'You already have a request for this programme', b_per_year: 'per year', b_per_semester: 'per semester', b_total_programme: 'whole programme', b_per_credit: 'per credit', r_level_not_usual_next_step: 'level is not the usual next step'},
};
const lang = () => (document.documentElement.lang === 'en' ? 'en' : 'ar');
const t = k => D[lang()][k] ?? D.ar[k] ?? k;
const el = (tag, attrs = {}, ...kids) => { const n = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) { if (v == null || v === false) continue; if (k === 'text') n.textContent = v; else if (k.startsWith('on')) n.addEventListener(k.slice(2), v); else n.setAttribute(k, v === true ? '' : v); } for (const c of kids.flat()) if (c != null && c !== false) n.append(c.nodeType ? c : document.createTextNode(String(c))); return n; };
let csrf = null, root = null, facets = null;
async function api(path, opts = {}) {
  const r = await fetch(path, {credentials: 'same-origin', ...opts, headers: {'Content-Type': 'application/json', Accept: 'application/json', ...(opts.method && opts.method !== 'GET' ? {'X-CSRF-Token': csrf || ''} : {})}});
  let d = {}; try { d = await r.json(); } catch {}
  if (!r.ok) throw new Error(typeof d.detail === 'string' ? d.detail : 'HTTP ' + r.status);
  return d;
}
const fmt = n => Number(n).toLocaleString('en-US');
function select(name, opts, value) { const s = el('select', {name, id: 'sj-' + name}); opts.forEach(([v, label]) => s.append(el('option', {value: v, text: label}))); s.value = value ?? ''; return s; }
function field(label, input) { return el('label', {class: 'sj-field'}, el('span', {text: label}), input); }
function card(p, onApply) {
  const a = p.annual_fee && p.annual_fee[p._st || 'international'];
  const c = el('article', {class: 'sj-card'}, el('h4', {text: p.title}), el('p', {class: 'minor', text: (p.institution && p.institution.name || '') + ' · ' + ((p.level_label && p.level_label[lang()]) || p.level)}),
    el('p', {text: a ? (a.currency === 'MYR' ? 'RM ' : a.currency + ' ') + fmt(a.amount) + ' ' + t('yearly')
      : (p.fees && p.fees.length ? p.fees.map(f => (f.currency === 'MYR' ? 'RM ' : f.currency + ' ') + fmt(f.amount) + ' ' + t('b_' + f.basis)).join(' · ') : t('feeNone'))}));
  if (p.assessment) c.append(el('details', {}, el('summary', {text: t('reasons')}), el('ul', {}, p.assessment.reasons.map(r => el('li', {text: t('r_' + r)})))));
  if (onApply) { const b = el('button', {type: 'button', class: 'secondary-button', text: t('apply')}); b.addEventListener('click', async () => { b.disabled = true; try { await onApply(p.id); b.textContent = t('applied'); } catch (e) { b.disabled = false; b.textContent = /already/i.test(e.message) ? t('already') : t('error') + e.message; } }); c.append(b); }
  return c;
}
async function render() {
  if (!root) return;
  let me; try { me = await api('/api/student/me'); csrf = me.csrf; } catch { root.hidden = true; return; }
  root.hidden = false;
  if (!facets) { try { facets = await api('/api/public/programmes/facets'); } catch { facets = {fields: [], levels: []}; } }
  const prof = await api('/api/student/profile');
  const L = o => o[lang()];
  const form = el('form', {class: 'sj-form'},
    field(t('qual'), select('qualification', [['', '—'], ...['secondary_gcc', 'spm', 'igcse_olevel', 'stpm', 'a_level', 'ib', 'foundation', 'diploma', 'bachelor', 'master'].map(q => [q, t('q_' + q)])], prof.qualification)),
    field(t('test'), select('english_test', [['', '—'], ['ielts', 'IELTS'], ['toefl_ibt', 'TOEFL iBT'], ['pte', 'PTE'], ['muet', 'MUET'], ['none', t('none')]], prof.english_test)),
    field(t('score'), el('input', {name: 'english_score', id: 'sj-english_score', type: 'number', step: '0.5', min: '0', max: '120', value: prof.english_score ?? ''})),
    field(t('budget'), el('input', {name: 'budget_myr', id: 'sj-budget_myr', type: 'number', step: '1000', min: '0', value: prof.budget_myr ?? ''})),
    field(t('field'), select('preferred_field', [['', t('any')], ...facets.fields.map(f => [f.key, L(f)])], prof.preferred_field)),
    field(t('level'), select('preferred_level', [['', t('any')], ...facets.levels.map(f => [f.key, L(f)])], prof.preferred_level)),
    field(t('stype'), select('student_type', [['international', t('intl')], ['local', t('local')]], prof.student_type)),
    el('button', {type: 'submit', class: 'primary-button', text: t('save')}));
  const status = el('p', {class: 'minor', role: 'status'});
  form.addEventListener('submit', async e => {
    e.preventDefault(); const fd = new FormData(form); const body = {};
    for (const [k, v] of fd.entries()) body[k] = v === '' ? null : (['english_score', 'budget_myr'].includes(k) ? Number(v) : v);
    body.student_type = body.student_type || 'international';
    try { await api('/api/student/profile', {method: 'PUT', body: JSON.stringify(body)}); status.textContent = t('saved'); await drawRecs(); } catch (err) { status.textContent = t('error') + err.message; }
  });
  const recBox = el('div', {id: 'sj-recs'}), savedBox = el('div', {id: 'sj-saved'}), appBox = el('div', {id: 'sj-apps'});
  const applyFn = async pid => { await api('/api/student/applications', {method: 'POST', body: JSON.stringify({programme_id: pid})}); await drawApps(); };
  async function drawRecs() {
    const p = await api('/api/student/profile');
    if (!p.qualification) { recBox.replaceChildren(el('p', {class: 'minor', text: t('fill')})); return; }
    const r = await api('/api/student/recommendations');
    recBox.replaceChildren(el('h3', {text: t('recs')}), el('p', {class: 'minor', text: lang() === 'en' ? r.note_en : r.note_ar}),
      ...['confirmed', 'possible', 'insufficient_information'].map(k => el('section', {class: 'sj-group sj-' + k}, el('h4', {text: `${t(k)} (${r.counts[k]})`}),
        r[k].length ? el('div', {class: 'sj-cards'}, r[k].slice(0, 6).map(x => card({...x, _st: p.student_type}, applyFn))) : el('p', {class: 'minor', text: t('empty')}))));
  }
  async function drawSaved() {
    let ids = []; try { ids = (JSON.parse(localStorage.getItem('unidex.saved') || '{}').programmes || []).slice(0, 8); } catch {}
    if (!ids.length) { savedBox.replaceChildren(el('h3', {text: t('savedList')}), el('p', {class: 'minor', text: t('noSaved')})); return; }
    const d = await api('/api/public/compare?programme_ids=' + encodeURIComponent(ids.slice(0, 4).join(',')));
    savedBox.replaceChildren(el('h3', {text: t('savedList')}), el('div', {class: 'sj-cards'}, d.programmes.map(x => card(x, applyFn))));
  }
  async function drawApps() {
    const d = await api('/api/student/applications');
    appBox.replaceChildren(el('h3', {text: t('apps')}), el('p', {class: 'minor', text: t('note')}),
      ...(d.items.length ? d.items.map(a => {
        const box = el('article', {class: 'sj-app'}, el('h4', {text: `${a.reference} · ${a.programme_title}`}), el('p', {class: 'minor', text: a.institution_name || ''}),
          el('p', {}, el('span', {class: 'sj-chip', text: t('s_' + a.status)}), ' ', el('span', {class: 'sj-chip', text: t('e_' + a.eligibility)})),
          el('ul', {class: 'sj-msgs'}, a.messages.map(m => el('li', {class: 'from-' + m.from}, el('strong', {text: t('from_' + m.from) + ': '}), m.body))));
        if (!['withdrawn', 'unsuccessful', 'offer_received'].includes(a.status)) {
          const ta = el('textarea', {rows: '2', maxlength: '2000', 'aria-label': t('msg')});
          const send = el('button', {type: 'button', class: 'secondary-button', text: t('send'), onclick: async () => { if (!ta.value.trim()) return; await api(`/api/student/applications/${a.id}/messages`, {method: 'POST', body: JSON.stringify({body: ta.value})}); await drawApps(); }});
          const wd = el('button', {type: 'button', class: 'secondary-button', text: t('withdraw'), onclick: async () => { await api(`/api/student/applications/${a.id}/withdraw`, {method: 'POST'}); await drawApps(); }});
          box.append(el('p', {class: 'minor', text: t('noDocs')}), ta, el('div', {class: 'sj-actions'}, send, wd));
        }
        return box;
      }) : [el('p', {class: 'minor', text: t('noApps')})]));
  }
  const acctBox = el('section', {class: 'sj-account'});
  async function drawAccount() {
    const a = await api('/api/student/account');
    const st = el('p', {class: 'minor', role: 'status'});
    const verify = a.email_verified ? el('span', {class: 'sj-chip', text: t('verified')}) : el('button', {type: 'button', class: 'secondary-button', text: t('sendVerify'),
      onclick: async () => { const r = await api('/api/student/verify-email/request', {method: 'POST'}); st.textContent = r.sent ? t('verifySent') : t('mailOff'); }});
    const box = (name, label, on) => el('label', {class: 'sj-check'}, el('input', {type: 'checkbox', name, checked: on || null}), ' ' + label);
    const c = a.consents || {};
    const cf = el('form', {class: 'sj-consent'}, box('privacy_policy', t('cPrivacy'), c.privacy_policy && c.privacy_policy.granted), box('terms', t('cTerms'), c.terms && c.terms.granted),
      box('email_updates', t('cEmail'), c.email_updates && c.email_updates.granted), el('button', {type: 'submit', class: 'secondary-button', text: t('cSave')}));
    cf.addEventListener('submit', async e => { e.preventDefault(); await api('/api/student/consents', {method: 'POST', body: JSON.stringify({privacy_policy: cf.privacy_policy.checked, terms: cf.terms.checked, email_updates: cf.email_updates.checked})}); st.textContent = t('cSaved'); });
    const pw = el('input', {type: 'password', autocomplete: 'current-password', 'aria-label': t('pw'), placeholder: t('pw')});
    const cfm = el('input', {type: 'text', 'aria-label': 'DELETE', placeholder: 'DELETE', dir: 'ltr'});
    const delBtn = el('button', {type: 'button', class: 'secondary-button', text: t('delBtn'), onclick: async () => {
      try { await api('/api/student/account/delete', {method: 'POST', body: JSON.stringify({password: pw.value, confirm: cfm.value.trim()})}); location.href = '/'; }
      catch (err) { st.textContent = t('error') + err.message; } }});
    acctBox.replaceChildren(el('h3', {text: t('acct')}), el('p', {}, el('span', {class: 'sj-chip', text: a.email_verified ? t('verified') : t('notVerified')}), ' ', a.email_verified ? null : verify),
      cf, el('details', {}, el('summary', {text: t('del')}), el('p', {class: 'minor', text: t('delHelp')}), pw, cfm, delBtn), st);
  }
  root.replaceChildren(el('h2', {text: t('title')}), el('section', {class: 'sj-profile'}, el('h3', {text: t('profile')}), form, status), recBox, savedBox, appBox, acctBox);
  drawAccount().catch(() => {});
  await Promise.all([drawRecs(), drawSaved(), drawApps()]).catch(() => {});
}
function start() {
  const portal = document.getElementById('student-portal'); if (!portal) return;
  root = el('section', {id: 'student-journey', class: 'student-journey', hidden: true}); portal.append(root);
  new MutationObserver(() => { if (!portal.hidden) render(); }).observe(portal, {attributes: true, attributeFilter: ['hidden']});
  new MutationObserver(() => { if (!portal.hidden) render(); }).observe(document.documentElement, {attributes: true, attributeFilter: ['lang']});
  if (!portal.hidden) render();
}
document.addEventListener('DOMContentLoaded', start);
window.StudentJourney = {render};
})();
