/* Staff workspace (M10): enquiry inbox and student accounts (pending accounts, personal invitations, verified linking).
   Mounted by app.js for routes "enquiries" and "accounts". All data is rendered with textContent. */
(() => {
'use strict';
const D = {
  ar: {
    enqKicker: 'الاستفسارات الواردة', enqTitle: 'استفسارات الطلاب', enqIntro: 'استفسارات الموقع العام. ابدأ بالجديدة وغير المسندة، وسجّل كل تواصل.',
    accKicker: 'حسابات الطلاب', accTitle: 'الحسابات والدعوات', accIntro: 'أصدر دعوة شخصية لطالب تواصلت معه، ثم اربط حسابه بملفه بعد التحقق من هويته خارج النظام.',
    all: 'الكل', new: 'جديد', contacted: 'تم التواصل', in_progress: 'قيد المتابعة', closed: 'مغلق',
    unassignedNew: 'جديدة غير مسندة: {n}', none: 'لا توجد استفسارات في هذه القائمة.', received: 'وصل', ago: 'منذ {h} ساعة',
    assignedTo: 'المسؤول', unassigned: 'غير مسند', open: 'فتح', back: 'العودة إلى القائمة',
    from: 'المرسل', email: 'البريد', phone: 'الجوال', country: 'البلد', service: 'الخدمة', level: 'المستوى', institution: 'المؤسسة', language: 'لغة الرد', consent: 'الموافقة',
    message: 'الرسالة', status: 'الحالة', note: 'ملاحظة داخلية (اختيارية)', assignMe: 'إسناده لي', assignTo: 'إسناد إلى', save: 'حفظ التغييرات', saved: 'تم الحفظ.',
    history: 'سجل النشاط', openCase: 'فتح ملف متابعة', caseProgram: 'البرنامج أو الخدمة', caseBtn: 'فتح الملف', caseDone: 'تم فتح الملف {c}. يمكنك الآن إصدار دعوة ثم ربط حساب الطالب به.', caseHint: 'ينشئ ملفًا داخليًا في المرحلة الأولى ومسندًا إليك. لا يُرسل شيء للطالب.', invite: 'إصدار دعوة لبوابة الطالب', inviteHint: 'تظهر الدعوة مرة واحدة فقط. أرسلها للطالب بنفسك عبر البريد الإلكتروني.',
    del: 'حذف البيانات الشخصية', delReason: 'سبب الحذف', delConfirm: 'تأكيد الحذف النهائي', delDone: 'تم حذف الاستفسار، وسُجّل الحذف دون بيانات شخصية.',
    delWarn: 'لا يمكن التراجع عن الحذف. استخدمه لطلبات الحذف أو انتهاء مدة الاحتفاظ.',
    pending: 'حسابات بانتظار الربط', noPending: 'لا توجد حسابات بانتظار الربط.', link: 'ربط بملف', caseCode: 'رمز الملف (مثل IF-0002)',
    evidence: 'كيف تحققت من الهوية؟', confirmIdentity: 'أؤكد أنني تحققت من هوية الطالب خارج النظام', linkBtn: 'ربط الحساب', linked: 'تم الربط بالملف {c}.',
    invites: 'الدعوات الشخصية', newInvite: 'دعوة جديدة', inviteEmail: 'بريد الطالب', createInvite: 'إصدار الدعوة', code: 'رمز الدعوة', expires: 'تنتهي', copy: 'نسخ الرمز', copied: 'تم النسخ',
    state_active: 'فعّالة', state_used: 'مستخدمة', state_expired: 'منتهية', state_revoked: 'ملغاة', revoke: 'إلغاء', noInvites: 'لم تصدر دعوات بعد.',
    adminOnly: 'هذه الصفحة للمسؤولين فقط.', contactUnverified: 'البريد غير مؤكد', svc_university: 'الجامعات', svc_english: 'اللغة الإنجليزية', svc_summer: 'برامج صيفية',
    svc_application: 'تجهيز الطلب', svc_visa: 'التأشيرة', svc_arrival: 'الاستقبال والسكن', svc_accommodation: 'السكن', svc_other: 'أخرى', newEnquiries: 'استفسارات جديدة',
    error: 'تعذّر تنفيذ الطلب: {m}', required: 'أكمل الحقول المطلوبة.', createdBy: 'أصدرها',
  },
  en: {
    enqKicker: 'Incoming enquiries', enqTitle: 'Student enquiries', enqIntro: 'Enquiries from the public website. Start with new, unassigned ones and record every contact.',
    accKicker: 'Student accounts', accTitle: 'Accounts and invitations', accIntro: 'Issue a personal invitation to a student you have spoken with, then link their account to a case after checking identity outside the system.',
    all: 'All', new: 'New', contacted: 'Contacted', in_progress: 'In progress', closed: 'Closed',
    unassignedNew: 'New and unassigned: {n}', none: 'No enquiries in this list.', received: 'Received', ago: '{h} h ago',
    assignedTo: 'Owner', unassigned: 'Unassigned', open: 'Open', back: 'Back to list',
    from: 'From', email: 'Email', phone: 'Mobile', country: 'Country', service: 'Service', level: 'Level', institution: 'Institution', language: 'Reply language', consent: 'Consent',
    message: 'Message', status: 'Status', note: 'Internal note (optional)', assignMe: 'Assign to me', assignTo: 'Assign to', save: 'Save changes', saved: 'Saved.',
    history: 'Activity', openCase: 'Open a follow-up case', caseProgram: 'Programme or service', caseBtn: 'Open case', caseDone: 'Case {c} opened. You can now issue an invitation and link the student account to it.', caseHint: 'Creates an internal case at the first stage, assigned to you. Nothing is sent to the student.', invite: 'Issue a student-portal invitation', inviteHint: 'The code is shown only once. Send it to the student yourself by email.',
    del: 'Delete personal data', delReason: 'Reason for deletion', delConfirm: 'Confirm permanent deletion', delDone: 'The enquiry was deleted; the deletion was logged without personal data.',
    delWarn: 'Deletion cannot be undone. Use it for erasure requests or when the retention period ends.',
    pending: 'Accounts waiting to be linked', noPending: 'No accounts are waiting to be linked.', link: 'Link to case', caseCode: 'Case code (e.g. IF-0002)',
    evidence: 'How did you verify identity?', confirmIdentity: 'I confirm I verified the student’s identity outside the system', linkBtn: 'Link account', linked: 'Linked to case {c}.',
    invites: 'Personal invitations', newInvite: 'New invitation', inviteEmail: 'Student email', createInvite: 'Issue invitation', code: 'Invitation code', expires: 'Expires', copy: 'Copy code', copied: 'Copied',
    state_active: 'Active', state_used: 'Used', state_expired: 'Expired', state_revoked: 'Revoked', revoke: 'Revoke', noInvites: 'No invitations issued yet.',
    adminOnly: 'This page is for administrators only.', contactUnverified: 'Email not verified', svc_university: 'Universities', svc_english: 'English', svc_summer: 'Summer programmes',
    svc_application: 'Application', svc_visa: 'Visa', svc_arrival: 'Arrival & accommodation', svc_accommodation: 'Accommodation', svc_other: 'Other', newEnquiries: 'New enquiries',
    error: 'Request failed: {m}', required: 'Complete the required fields.', createdBy: 'Issued by',
  },
};
let ctx = null, view = {route: null, filter: '', detail: null, invite: null, message: ''};
const lang = () => (window.IntakeFlowI18n && window.IntakeFlowI18n.locale === 'en' ? 'en' : 'ar');
const t = (k, v) => { let s = D[lang()][k] ?? D.ar[k] ?? k; if (v) for (const [a, b] of Object.entries(v)) s = s.replace('{' + a + '}', b); return s; };
function el(tag, attrs = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) { if (v == null || v === false) continue; if (k === 'text') n.textContent = v; else if (k === 'class') n.className = v; else if (k.startsWith('on')) n.addEventListener(k.slice(2), v); else n.setAttribute(k, v === true ? '' : v); }
  for (const c of kids.flat()) if (c != null && c !== false) n.append(c.nodeType ? c : document.createTextNode(String(c)));
  return n;
}
const fmt = iso => { try { return new Date(iso).toLocaleString(lang() === 'ar' ? 'ar-SA-u-nu-latn-ca-gregory' : 'en-GB', {dateStyle: 'medium', timeStyle: 'short', timeZone: 'Asia/Kuala_Lumpur'}); } catch { return iso; } };
function heading(kicker, title, intro) {
  return el('div', {class: 'page-heading'}, el('div', {}, el('div', {class: 'eyebrow', text: kicker}), el('h1', {text: title})), el('div', {class: 'page-intro', text: intro}));
}
function flash(root) { if (view.message) { root.prepend(el('div', {class: 'inbox-flash', role: 'status', text: view.message})); view.message = ''; } }
async function call(path, init) {
  try { return await ctx.request(path, init); }
  catch (e) { view.message = t('error', {m: e.message}); throw e; }
}

/* ---------------- enquiries ---------------- */
async function renderEnquiries(root) {
  if (view.detail) return renderEnquiry(root, view.detail);
  const q = view.filter ? '?status=' + view.filter : '';
  const data = await call('/api/staff/enquiries' + q);
  const tabs = el('div', {class: 'inbox-tabs', role: 'group', 'aria-label': t('status')},
    ['', 'new', 'contacted', 'in_progress', 'closed'].map(s => el('button', {type: 'button', class: 'inbox-tab' + (view.filter === s ? ' active' : ''), 'aria-pressed': String(view.filter === s),
      onclick: () => { view.filter = s; mount(); }}, (s ? t(s) : t('all')) + (s ? ` (${data.counts[s]})` : ''))));
  const rows = data.items.map(e => el('tr', {class: e.status === 'new' && !e.assigned_staff_id ? 'is-new' : ''},
    el('td', {}, el('span', {class: 'status-pill s-' + e.status, text: t(e.status)})),
    el('td', {}, el('strong', {text: e.full_name}), el('div', {class: 'muted ltr', text: e.reference})),
    el('td', {text: t('svc_' + e.service)}),
    el('td', {text: e.institution ? (lang() === 'en' ? e.institution.en : e.institution.ar) : '—'}),
    el('td', {text: e.assigned_to || t('unassigned')}),
    el('td', {text: fmt(e.created_at)}),
    el('td', {}, el('button', {type: 'button', class: 'text-button', 'aria-label': t('open') + ' ' + e.reference, onclick: () => { view.detail = e.id; mount(); }, text: t('open')}))));
  const table = data.items.length ? el('div', {class: 'inbox-table-wrap'}, el('table', {class: 'inbox-table'},
    el('thead', {}, el('tr', {}, [t('status'), t('from'), t('service'), t('institution'), t('assignedTo'), t('received'), ''].map(h => el('th', {scope: 'col', text: h})))),
    el('tbody', {}, rows))) : el('p', {class: 'empty-note', text: t('none')});
  root.replaceChildren(heading(t('enqKicker'), t('enqTitle'), t('enqIntro')), el('p', {class: 'inbox-summary', text: t('unassignedNew', {n: data.unassigned_new})}), tabs, table);
  flash(root);
}

async function renderEnquiry(root, id) {
  const [e, team] = await Promise.all([call('/api/staff/enquiries/' + id), ctx.user.role === 'admin' ? call('/api/staff/team') : Promise.resolve({staff: []})]);
  const statusSel = el('select', {id: 'enq-status'}, ['new', 'contacted', 'in_progress', 'closed'].map(s => el('option', {value: s, text: t(s)})));
  statusSel.value = e.status;
  const note = el('textarea', {id: 'enq-note', maxlength: '500', rows: '3'});
  const assignSel = ctx.user.role === 'admin' ? el('select', {id: 'enq-assign'}, el('option', {value: '', text: '—'}), team.staff.map(s => el('option', {value: String(s.id), text: s.display_name}))) : null;
  if (assignSel && e.assigned_staff_id) assignSel.value = String(e.assigned_staff_id);
  const save = async (extra = {}) => {
    const body = {status: statusSel.value, note: note.value.trim() || null, ...extra};
    if (assignSel && assignSel.value && Number(assignSel.value) !== e.assigned_staff_id && !extra.assign_to_me) body.assigned_staff_id = Number(assignSel.value);
    try { await call('/api/staff/enquiries/' + id, {method: 'POST', body: JSON.stringify(body)}); view.message = t('saved'); } catch { /* message set */ }
    mount();
  };
  const facts = [['email', el('a', {href: 'mailto:' + e.email, class: 'ltr', text: e.email})], ['phone', e.phone ? el('span', {class: 'ltr', text: e.phone}) : '—'], ['country', e.country || '—'],
    ['service', t('svc_' + e.service)], ['level', e.study_level || '—'], ['institution', e.institution ? (lang() === 'en' ? e.institution.en : e.institution.ar) : '—'],
    ['language', e.preferred_language === 'en' ? 'English' : 'العربية'], ['consent', fmt(e.consent_at)]];
  const dl = el('dl', {class: 'enq-facts'}, facts.flatMap(([k, v]) => [el('dt', {text: t(k)}), el('dd', {}, v)]));
  const actions = el('form', {class: 'enq-actions', onsubmit: ev => { ev.preventDefault(); save(); }},
    el('label', {for: 'enq-status', text: t('status')}), statusSel,
    assignSel ? [el('label', {for: 'enq-assign', text: t('assignTo')}), assignSel] : null,
    el('label', {for: 'enq-note', text: t('note')}), note,
    el('div', {class: 'enq-buttons'}, el('button', {type: 'submit', class: 'solid-button', text: t('save')}),
      e.assigned_staff_id !== ctx.user.id ? el('button', {type: 'button', class: 'text-button', text: t('assignMe'), onclick: () => save({assign_to_me: true})}) : null));
  const historyList = el('ol', {class: 'enq-history'}, e.events.map(ev => el('li', {}, el('strong', {text: ev.detail}), el('span', {class: 'muted', text: ` · ${ev.actor} · ${fmt(ev.at)}`}))));
  const side = [el('h2', {text: t('history')}), historyList];
  if (!e.events.some(ev => ev.type === 'case_created')) {
    const prog = el('input', {id: 'case-program', maxlength: '120'});
    side.push(el('h2', {text: t('openCase')}), el('p', {class: 'muted', text: t('caseHint')}),
      el('form', {class: 'inline-form', onsubmit: async ev2 => { ev2.preventDefault(); if (prog.value.trim().length < 2) { prog.focus(); prog.setAttribute('aria-invalid', 'true'); return; }
        try { const r = await call(`/api/staff/enquiries/${id}/case`, {method: 'POST', body: JSON.stringify({program: prog.value.trim()})}); view.message = t('caseDone', {c: r.case_code}); } catch { /* shown */ }
        mount(); }}, el('label', {for: 'case-program', text: t('caseProgram')}), prog, el('button', {type: 'submit', id: 'open-case', class: 'solid-button', text: t('caseBtn')})));
  }
  if (ctx.user.role === 'admin') {
    side.push(el('h2', {text: t('invite')}), el('p', {class: 'muted', text: t('inviteHint')}),
      el('button', {type: 'button', id: 'issue-invite', class: 'solid-button', text: t('createInvite'), onclick: async () => {
        try { view.invite = await call('/api/staff/invitations', {method: 'POST', body: JSON.stringify({email: e.email, enquiry_id: e.id})}); view.route = 'accounts'; view.detail = null; ctx.navigate('accounts'); } catch { mount(); }
      }}));
    const reason = el('input', {id: 'del-reason', maxlength: '200'});
    side.push(el('details', {class: 'danger-zone'}, el('summary', {text: t('del')}), el('p', {class: 'muted', text: t('delWarn')}),
      el('label', {for: 'del-reason', text: t('delReason')}), reason,
      el('button', {type: 'button', class: 'danger-button', text: t('delConfirm'), onclick: async () => {
        if (reason.value.trim().length < 5) { reason.focus(); reason.setAttribute('aria-invalid', 'true'); return; }
        try { await call('/api/staff/enquiries/' + id, {method: 'DELETE', body: JSON.stringify({reason: reason.value.trim()})}); view.message = t('delDone'); view.detail = null; } catch { /* shown */ }
        mount();
      }})));
  }
  root.replaceChildren(
    el('button', {type: 'button', class: 'text-button back-link', text: '← ' + t('back'), onclick: () => { view.detail = null; mount(); }}),
    el('div', {class: 'page-heading'}, el('div', {}, el('div', {class: 'eyebrow ltr', text: e.reference}), el('h1', {text: e.full_name})), el('div', {class: 'page-intro'}, el('span', {class: 'status-pill s-' + e.status, text: t(e.status)}), ' ', el('span', {class: 'muted', text: t('contactUnverified')}))),
    el('div', {class: 'enq-layout'}, el('section', {}, dl, el('h2', {text: t('message')}), el('p', {class: 'enq-message', text: e.message}), actions), el('aside', {class: 'enq-side'}, side)));
  flash(root);
}

/* ---------------- accounts & invitations ---------------- */
async function renderAccounts(root) {
  if (ctx.user.role !== 'admin') { root.replaceChildren(heading(t('accKicker'), t('accTitle'), t('accIntro')), el('p', {class: 'empty-note', text: t('adminOnly')})); return; }
  const [pending, invites] = await Promise.all([call('/api/staff/student-accounts/pending'), call('/api/staff/invitations')]);
  const parts = [heading(t('accKicker'), t('accTitle'), t('accIntro'))];
  if (view.invite) {
    const code = view.invite.code;
    parts.push(el('div', {class: 'invite-reveal', role: 'status'}, el('h2', {text: t('code')}), el('p', {class: 'invite-code ltr', text: code}),
      el('p', {class: 'muted'}, `${view.invite.email} · ${t('expires')}: ${fmt(view.invite.expires_at)}`), el('p', {class: 'muted', text: t('inviteHint')}),
      el('button', {type: 'button', class: 'text-button', text: t('copy'), onclick: ev => { navigator.clipboard?.writeText(code).then(() => { ev.target.textContent = t('copied'); }).catch(() => {}); }})));
    view.invite = null; // never shown again after leaving this view
  }
  // invitation form
  const email = el('input', {id: 'inv-email', type: 'email', dir: 'ltr', maxlength: '120', required: true});
  parts.push(el('section', {class: 'acc-block'}, el('h2', {text: t('newInvite')}),
    el('form', {class: 'inline-form', onsubmit: async ev => { ev.preventDefault(); if (!email.value.trim()) { email.focus(); return; }
      try { view.invite = await call('/api/staff/invitations', {method: 'POST', body: JSON.stringify({email: email.value.trim()})}); } catch { /* shown */ } mount(); }},
      el('label', {for: 'inv-email', text: t('inviteEmail')}), email, el('button', {type: 'submit', class: 'solid-button', text: t('createInvite')}))));
  // pending accounts with linking
  const pend = pending.accounts.length ? el('ul', {class: 'acc-list'}, pending.accounts.map(a => {
    const code = el('input', {id: 'code-' + a.id, maxlength: '16', dir: 'ltr', required: true, placeholder: 'IF-0000'});
    const ev = el('textarea', {id: 'ev-' + a.id, maxlength: '300', rows: '2', required: true});
    const ok = el('input', {type: 'checkbox', id: 'ok-' + a.id});
    return el('li', {}, el('div', {}, el('strong', {text: a.display_name}), el('div', {class: 'muted ltr', text: a.contact}), el('div', {class: 'muted', text: t('svc_' + (a.service_interest || 'other')) + ' · ' + t('contactUnverified')})),
      el('details', {}, el('summary', {text: t('link')}), el('form', {class: 'link-form', onsubmit: async e2 => { e2.preventDefault();
        if (!code.value.trim() || ev.value.trim().length < 12 || !ok.checked) { view.message = t('required'); mount(); return; }
        try { const r = await call(`/api/staff/student-accounts/${a.id}/link`, {method: 'POST', body: JSON.stringify({case_code: code.value.trim().toUpperCase(), identity_confirmed: true, evidence_note: ev.value.trim()})}); view.message = t('linked', {c: r.case_code}); } catch { /* shown */ }
        mount(); }},
        el('label', {for: 'code-' + a.id, text: t('caseCode')}), code, el('label', {for: 'ev-' + a.id, text: t('evidence')}), ev,
        el('label', {class: 'check'}, ok, el('span', {text: t('confirmIdentity')})), el('button', {type: 'submit', class: 'solid-button', text: t('linkBtn')}))));
  })) : el('p', {class: 'empty-note', text: t('noPending')});
  parts.push(el('section', {class: 'acc-block'}, el('h2', {text: t('pending')}), pend));
  // invitations list
  const inv = invites.items.length ? el('div', {class: 'inbox-table-wrap'}, el('table', {class: 'inbox-table'},
    el('thead', {}, el('tr', {}, [t('inviteEmail'), t('status'), t('expires'), t('createdBy'), ''].map(h => el('th', {scope: 'col', text: h})))),
    el('tbody', {}, invites.items.map(i => el('tr', {}, el('td', {class: 'ltr', text: i.email}), el('td', {}, el('span', {class: 'status-pill inv-' + i.state, text: t('state_' + i.state)})), el('td', {text: fmt(i.expires_at)}), el('td', {text: i.created_by}),
      el('td', {}, i.state === 'active' ? el('button', {type: 'button', class: 'text-button', text: t('revoke'), onclick: async () => { try { await call(`/api/staff/invitations/${i.id}/revoke`, {method: 'POST'}); } catch { /* shown */ } mount(); }}) : null)))))) : el('p', {class: 'empty-note', text: t('noInvites')});
  parts.push(el('section', {class: 'acc-block'}, el('h2', {text: t('invites')}), inv));
  root.replaceChildren(...parts);
  flash(root);
}

async function mount() {
  if (!ctx) return;
  const root = ctx.root;
  try { if (view.route === 'enquiries') await renderEnquiries(root); else await renderAccounts(root); }
  catch { root.replaceChildren(el('p', {class: 'error-banner', role: 'alert', text: view.message || t('error', {m: ''})})); view.message = ''; }
}
function relabel() { document.querySelectorAll('[data-inbox-label]').forEach(n => { n.textContent = t(n.dataset.inboxLabel); }); }
new MutationObserver(relabel).observe(document.documentElement, {attributes: true, attributeFilter: ['lang']});
document.addEventListener('DOMContentLoaded', () => {
  relabel();
  // Demo labels only on demonstration servers.
  fetch('/api/health', {credentials: 'same-origin'}).then(r => r.ok ? r.json() : null).then(h => {
    if (!h || !h.demo_mode) document.querySelectorAll('.demo-pill,.login-foot').forEach(n => { n.hidden = true; });
  }).catch(() => {});
});
window.StaffInbox = {
  mount(root, route, context) { if (view.route !== route) { view.detail = null; view.filter = ''; } view.route = route; ctx = {...context, root}; return mount(); },
  label: k => t(k),
};
})();
