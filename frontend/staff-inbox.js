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
    resKicker: 'بيانات التعليم', resTitle: 'لوحة البحث', resIntro: 'تغطية بيانات المؤسسات مقارنة بالقوائم الرسمية، والحقول غير المؤكدة أو الناقصة، ومصدر كل قيمة. هذه البيانات للقراءة؛ التعديل يتم عبر ملفات البحث المراجَعة في GitHub.',
    resTotal: 'المؤسسات', resWebsite: 'مواقع مؤكدة', resState: 'ولايات مؤكدة', resUnverified: 'بها حقول غير مؤكدة', resDup: 'احتمال تكرار', resIntl: 'موافقة الطلاب الدوليين',
    resCoverage: 'التغطية مقابل القوائم الرسمية', resList: 'القائمة', resExpected: 'المتوقع', resInData: 'في البيانات', resBlockers: 'عوائق مفتوحة', resQueue: 'قائمة المهام',
    resFilter: 'عرض', f_all: 'الكل', f_unverified: 'حقول غير مؤكدة', f_review_name: 'أسماء للمراجعة', f_missing_website: 'بلا موقع مؤكد', f_missing_state: 'بلا ولاية مؤكدة',
    f_missing_address: 'بلا عنوان مؤكد', f_expired: 'انتهى تسجيلها', f_intl_approved: 'موافقة دولية', f_duplicates: 'احتمال تكرار',
    wfTitle: 'التعديلات والموافقات', wfIntro: 'اقترح تصحيحًا مع رابط المصدر الرسمي. يعتمد التعديل مسؤول آخر غير مقترحه، ثم يُطبَّق على ملفات البحث ويُحفظ في GitHub.',
    wfKind: 'النوع', wfId: 'معرّف السجل', wfField: 'الحقل', wfValue: 'القيمة الجديدة (نص أو JSON)', wfUrl: 'رابط المصدر (https)', wfNote: 'ملاحظة', wfSubmit: 'إرسال الاقتراح', wfSent: 'أُرسل الاقتراح للمراجعة.',
    wfPending: 'بانتظار الموافقة', wfHistory: 'سجل التحديثات', wfApprove: 'اعتماد', wfReject: 'رفض', wfNone: 'لا توجد اقتراحات.', wfBy: 'اقترحه', wfReviewed: 'راجعه',
    wfXlsx: 'تصدير Excel', wfImport: 'استيراد اقتراحات من Excel', wfImported: 'أُنشئ {n} اقتراحًا.', wfApprovedJson: 'تصدير المعتمد (JSON)', st_pending: 'بانتظار', st_approved: 'معتمد', st_rejected: 'مرفوض', st_applied: 'مطبّق',
    apKicker: 'طلبات الطلاب', apTitle: 'طلبات التقديم', apIntro: 'طلبات أرسلها الطلاب لبرامج محددة. راجع الأهلية والملف الأكاديمي، وغيّر الحالة، وراسل الطالب. لا تطلب مستندات عبر الرسائل.',
    apNone: 'لا توجد طلبات.', apStats: 'مؤشرات الطلبات', apTotal: 'إجمالي الطلبات', apOfferRate: 'نسبة العروض من القرارات', apWorkload: 'الطلبات المفتوحة لكل موظف', apStudent: 'الطالب', apProfile: 'الملف الأكاديمي', apSetStatus: 'تغيير الحالة', apMsg: 'رسالة للطالب', apSend: 'إرسال', apElig: 'الأهلية',
    as_submitted: 'أُرسل', as_under_review: 'قيد المراجعة', as_info_requested: 'مطلوب معلومات', as_sent_to_institution: 'أُرسل للمؤسسة', as_offer_received: 'وصل عرض', as_unsuccessful: 'غير ناجح', as_withdrawn: 'مسحوب',
    resSearch: 'بحث بالاسم', resExport: 'تصدير CSV', resMissing: 'ناقص', resUnv: 'غير مؤكد', resSources: 'المصادر', resChecked: 'آخر تحقق', resCount: '{n} سجل', resMore: 'عرض المزيد',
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
    resKicker: 'Education data', resTitle: 'Research dashboard', resIntro: 'Institution data coverage against the official lists, unverified or missing fields, and the source of every value. Read-only here; changes go through reviewed research files in GitHub.',
    resTotal: 'Institutions', resWebsite: 'Verified websites', resState: 'Verified states', resUnverified: 'With unverified fields', resDup: 'Possible duplicates', resIntl: 'International approval',
    resCoverage: 'Coverage against official lists', resList: 'List', resExpected: 'Expected', resInData: 'In dataset', resBlockers: 'Open blockers', resQueue: 'Task queue',
    resFilter: 'Show', f_all: 'All', f_unverified: 'Unverified fields', f_review_name: 'Names to review', f_missing_website: 'No verified website', f_missing_state: 'No verified state',
    f_missing_address: 'No verified address', f_expired: 'Registration expired', f_intl_approved: 'International approval', f_duplicates: 'Possible duplicates',
    wfTitle: 'Changes and approvals', wfIntro: 'Propose a correction with the official source link. Another administrator approves it; it is then applied to the research files and saved in GitHub.',
    wfKind: 'Kind', wfId: 'Record id', wfField: 'Field', wfValue: 'New value (text or JSON)', wfUrl: 'Source URL (https)', wfNote: 'Note', wfSubmit: 'Submit proposal', wfSent: 'Proposal sent for review.',
    wfPending: 'Awaiting approval', wfHistory: 'Update history', wfApprove: 'Approve', wfReject: 'Reject', wfNone: 'No proposals.', wfBy: 'Proposed by', wfReviewed: 'Reviewed by',
    wfXlsx: 'Export Excel', wfImport: 'Import proposals from Excel', wfImported: '{n} proposals created.', wfApprovedJson: 'Export approved (JSON)', st_pending: 'Pending', st_approved: 'Approved', st_rejected: 'Rejected', st_applied: 'Applied',
    apKicker: 'Student requests', apTitle: 'Applications', apIntro: 'Requests students sent for specific programmes. Review eligibility and the academic profile, change the status and message the student. Never ask for documents in messages.',
    apNone: 'No applications.', apStats: 'Application indicators', apTotal: 'Total requests', apOfferRate: 'Offer rate of decided', apWorkload: 'Open requests per staff member', apStudent: 'Student', apProfile: 'Academic profile', apSetStatus: 'Change status', apMsg: 'Message to the student', apSend: 'Send', apElig: 'Eligibility',
    as_submitted: 'Submitted', as_under_review: 'Under review', as_info_requested: 'Information requested', as_sent_to_institution: 'Sent to institution', as_offer_received: 'Offer received', as_unsuccessful: 'Unsuccessful', as_withdrawn: 'Withdrawn',
    resSearch: 'Search by name', resExport: 'Export CSV', resMissing: 'Missing', resUnv: 'Unverified', resSources: 'Sources', resChecked: 'Last verified', resCount: '{n} records', resMore: 'Show more',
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

/* ---------------- research dashboard ---------------- */
const FILTERS = ['all', 'unverified', 'review_name', 'missing_website', 'missing_state', 'missing_address', 'expired', 'intl_approved', 'duplicates'];
async function renderResearch(root) {
  const sum = await call('/api/staff/research/summary');
  const metric = (k, v) => el('div', {class: 'metric'}, el('div', {class: 'metric-label', text: t(k)}), el('div', {class: 'metric-number', text: String(v)}));
  const cov = el('table', {class: 'res-table'}, el('thead', {}, el('tr', {}, ...['resList', 'resExpected', 'resInData'].map(k => el('th', {scope: 'col', text: t(k)})))),
    el('tbody', {}, sum.coverage.map(c => el('tr', {}, el('td', {}, c.url ? el('a', {href: c.url, target: '_blank', rel: 'noopener', text: c.list}) : c.list),
      el('td', {text: c.expected == null ? '—' : String(c.expected)}), el('td', {text: String(c.in_dataset)})))));
  const blockers = el('ul', {class: 'res-notes'}, sum.blockers.map(b => el('li', {dir: 'auto'}, el('strong', {text: b.what + ': '}), b.detail)));
  const queue = el('ul', {class: 'res-notes'}, sum.task_queue.map(q => el('li', {dir: 'auto'}, el('span', {class: 'res-chip ' + (q.status === 'done' ? 'ok' : q.status === 'blocked' ? 'bad' : ''), text: q.status}), ' ', q.id + ' · ' + q.task)));
  const sel = el('select', {id: 'res-filter'}, FILTERS.map(f => el('option', {value: f, text: t('f_' + f)})));
  sel.value = view.filter || 'all';
  const q = el('input', {id: 'res-q', type: 'search', maxlength: '80', placeholder: t('resSearch')});
  const list = el('div', {class: 'res-list', 'aria-live': 'polite'}), count = el('p', {class: 'res-count', role: 'status'});
  const more = el('button', {type: 'button', class: 'btn-secondary', text: t('resMore'), hidden: true});
  let items = [], total = 0, timer = null;
  const rec = r => el('article', {class: 'res-rec'},
    el('h3', {text: r.name}), el('p', {class: 'res-meta ltr', text: [r.id, r.category, r.state || '—', r.status || ''].join(' · ')}),
    el('p', {}, ...r.missing.map(f => el('span', {class: 'res-chip bad', text: t('resMissing') + ': ' + f})), ...r.unverified_fields.map(f => el('span', {class: 'res-chip warn', text: t('resUnv') + ': ' + f})),
      r.possible_duplicate ? el('span', {class: 'res-chip warn', text: t('f_duplicates')}) : null),
    r.notes.length ? el('ul', {class: 'res-notes'}, r.notes.map(n => el('li', {dir: 'auto', text: n}))) : null,
    el('details', {}, el('summary', {text: t('resSources') + ' (' + r.sources.length + ')'}),
      el('ul', {}, r.sources.map(s => el('li', {}, el('a', {href: s.url, target: '_blank', rel: 'noopener', text: s.title || s.url}), ' — ' + s.retrieved + ' — ' + s.supports.join(', '))))),
    el('p', {class: 'res-meta', text: t('resChecked') + ': ' + (r.last_verified || '—')}));
  async function load(reset) {
    view.filter = sel.value;
    const p = new URLSearchParams({filter: sel.value, q: q.value.trim(), limit: '50', offset: reset ? '0' : String(items.length)});
    const data = await call('/api/staff/research/records?' + p);
    total = data.count; items = reset ? data.items : items.concat(data.items);
    list.replaceChildren(...items.map(rec)); count.textContent = t('resCount', {n: total}); more.hidden = items.length >= total;
  }
  sel.addEventListener('change', () => load(true).catch(() => {}));
  q.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => load(true).catch(() => {}), 300); });
  more.addEventListener('click', () => load(false).catch(() => {}));
  root.replaceChildren(
    heading(t('resKicker'), t('resTitle'), t('resIntro')),
    el('div', {class: 'briefing-overview'}, metric('resTotal', sum.total), metric('resWebsite', sum.verified.website), metric('resState', sum.verified.state),
      metric('resUnverified', sum.with_unverified_fields), metric('resIntl', sum.international_approved), metric('resDup', sum.possible_duplicates)),
    el('section', {class: 'res-section'}, el('h2', {text: t('resCoverage')}), cov),
    el('section', {class: 'res-section'}, el('h2', {text: t('resBlockers')}), blockers),
    el('section', {class: 'res-section'}, el('h2', {text: t('resQueue')}), queue),
    el('section', {class: 'res-section'}, el('div', {class: 'res-tools'}, el('label', {for: 'res-filter', text: t('resFilter')}), sel, q,
      el('a', {class: 'btn-secondary', href: '/api/staff/research/export.csv', text: t('resExport')})), count, list, more));
  await load(true);
  root.append(await workflowSection());
}

async function renderApplications(root) {
  const data = await call('/api/staff/applications' + (view.filter ? '?status=' + view.filter : ''));
  const tabs = el('div', {class: 'res-tools'}, ['', ...Object.keys(data.counts)].map(st => el('button', {type: 'button', class: 'btn-secondary' + (view.filter === st ? ' active' : ''),
    text: (st ? t('as_' + st) : t('all')) + (st ? ` (${data.counts[st]})` : ''), onclick: () => { view.filter = st; mount(); }})));
  const items = data.items.map(a => {
    const sel = el('select', {'aria-label': t('apSetStatus')}, ['under_review', 'info_requested', 'sent_to_institution', 'offer_received', 'unsuccessful'].map(s => el('option', {value: s, text: t('as_' + s)})));
    const msg = el('textarea', {rows: '2', maxlength: '2000', 'aria-label': t('apMsg'), placeholder: t('apMsg')});
    const p = a.profile || {};
    return el('article', {class: 'res-rec'}, el('h3', {text: `${a.reference} · ${a.programme_title}`}),
      el('p', {class: 'res-meta', text: `${a.institution_name || a.institution_id} · ${t('apStudent')}: ${a.student ? a.student.display_name : '—'}`}),
      el('p', {}, el('span', {class: 'res-chip', text: t('as_' + a.status)}), ' ', el('span', {class: 'res-chip ' + (a.eligibility === 'confirmed' ? 'ok' : a.eligibility === 'possible' ? 'warn' : ''), text: t('apElig') + ': ' + a.eligibility})),
      el('p', {class: 'res-meta ltr', text: `${t('apProfile')}: ${p.qualification || '—'} · ${p.english_test || '—'} ${p.english_score ?? ''} · RM ${p.budget_myr ?? '—'} · ${p.student_type || ''}`}),
      el('ul', {class: 'res-notes'}, a.messages.map(m => el('li', {dir: 'auto', text: `${m.from}: ${m.body}`}))),
      a.status === 'withdrawn' ? null : el('div', {class: 'res-tools'}, sel, msg,
        el('button', {type: 'button', class: 'btn-secondary', text: t('apSetStatus'), onclick: async () => { await call(`/api/staff/applications/${a.id}/status`, {method: 'POST', body: JSON.stringify({status: sel.value, message: msg.value.trim() || null})}); view.message = t('saved'); mount(); }}),
        el('button', {type: 'button', class: 'btn-secondary', text: t('apSend'), onclick: async () => { if (!msg.value.trim()) return; await call(`/api/staff/applications/${a.id}/messages`, {method: 'POST', body: JSON.stringify({body: msg.value.trim()})}); view.message = t('saved'); mount(); }})));
  });
  let stats = null;
  if (ctx.user && ctx.user.role === 'admin') {
    try {
      const a = await call('/api/staff/analytics/journey');
      stats = el('section', {class: 'res-section'}, el('h2', {text: t('apStats')}),
        el('p', {class: 'res-meta', text: `${t('apTotal')}: ${a.applications_total}` + (a.offer_rate_of_decided != null ? ` · ${t('apOfferRate')}: ${a.offer_rate_of_decided}%` : '')}),
        el('ul', {class: 'res-notes'}, a.top_institutions.map(i => el('li', {dir: 'auto', text: `${i.institution}: ${i.requests}`}))),
        el('p', {class: 'res-meta', text: t('apWorkload') + ': ' + (a.staff_open_workload.map(w => `${w.staff} (${w.open})`).join(' · ') || '—')}),
        el('p', {class: 'res-meta', text: a.privacy_note}));
    } catch {}
  }
  root.replaceChildren(heading(t('apKicker'), t('apTitle'), t('apIntro')), ...(stats ? [stats] : []), tabs, ...(items.length ? items : [el('p', {class: 'res-meta', text: t('apNone')})]));
  flash(root);
}

async function workflowSection() {
  const sec = el('section', {class: 'res-section', id: 'res-workflow'}, el('h2', {text: t('wfTitle')}), el('p', {class: 'res-meta', text: t('wfIntro')}));
  const f = el('form', {class: 'res-form'});
  const field = (id, label, input) => el('label', {for: id}, el('span', {text: label}), input);
  const kind = el('select', {id: 'wf-kind', name: 'record_kind'}, el('option', {value: 'institution', text: 'institution'}), el('option', {value: 'programme', text: 'programme'}));
  const rid = el('input', {id: 'wf-id', name: 'record_id', required: true, maxlength: '180', dir: 'ltr'});
  const fld = el('input', {id: 'wf-field', name: 'field', required: true, maxlength: '40', dir: 'ltr', placeholder: 'website'});
  const val = el('textarea', {id: 'wf-value', name: 'new_value', required: true, rows: '2', dir: 'ltr'});
  const url = el('input', {id: 'wf-url', name: 'source_url', type: 'url', required: true, maxlength: '500', dir: 'ltr', placeholder: 'https://'});
  const note = el('input', {id: 'wf-note', name: 'note', maxlength: '500'});
  f.append(field('wf-kind', t('wfKind'), kind), field('wf-id', t('wfId'), rid), field('wf-field', t('wfField'), fld), field('wf-value', t('wfValue'), val),
    field('wf-url', t('wfUrl'), url), field('wf-note', t('wfNote'), note), el('button', {type: 'submit', class: 'btn-secondary', text: t('wfSubmit')}));
  const msg = el('p', {class: 'res-count', role: 'status'});
  f.addEventListener('submit', async e => {
    e.preventDefault();
    let v = val.value.trim(); try { v = JSON.parse(v); } catch {}
    try {
      await ctx.request('/api/staff/research/changes', {method: 'POST', body: JSON.stringify({record_kind: kind.value, record_id: rid.value.trim(), field: fld.value.trim(), new_value: v, source_url: url.value.trim(), note: note.value.trim() || null})});
      msg.textContent = t('wfSent'); f.reset(); await drawLists();
    } catch (err) { msg.textContent = err.message; }
  });
  const file = el('input', {type: 'file', id: 'wf-file', accept: '.xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'});
  file.addEventListener('change', async () => {
    if (!file.files[0]) return;
    try {
      const r = await ctx.request('/api/staff/research/import.xlsx', {method: 'POST', body: await file.files[0].arrayBuffer(), headers: {'Content-Type': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}});
      msg.textContent = r.errors.length ? r.errors.join(' | ') : t('wfImported', {n: r.created}); await drawLists();
    } catch (err) { msg.textContent = err.message; } finally { file.value = ''; }
  });
  const tools = el('div', {class: 'res-tools'}, el('a', {class: 'btn-secondary', href: '/api/staff/research/export.xlsx', text: t('wfXlsx')}),
    el('label', {for: 'wf-file', class: 'btn-secondary', text: t('wfImport')}), file,
    ctx.user && ctx.user.role === 'admin' ? el('a', {class: 'btn-secondary', href: '/api/staff/research/changes/approved.json', text: t('wfApprovedJson')}) : null);
  const pend = el('div', {id: 'wf-pending'}), hist = el('div', {id: 'wf-history'});
  async function drawLists() {
    const all = (await ctx.request('/api/staff/research/changes')).items;
    const row = c => el('article', {class: 'res-rec'}, el('h3', {class: 'ltr', text: `${c.record_id} · ${c.field}`}),
      el('p', {class: 'res-meta ltr', text: JSON.stringify(c.new_value).slice(0, 300)}),
      el('p', {class: 'res-meta'}, el('span', {class: 'res-chip ' + (c.status === 'approved' || c.status === 'applied' ? 'ok' : c.status === 'rejected' ? 'bad' : 'warn'), text: t('st_' + c.status)}),
        ` ${t('wfBy')}: ${c.proposed_by || '—'} · ${(c.proposed_at || '').slice(0, 16)}` + (c.reviewed_by ? ` · ${t('wfReviewed')}: ${c.reviewed_by}` : '')),
      el('p', {class: 'res-meta'}, el('a', {href: c.source_url, target: '_blank', rel: 'noopener', class: 'ltr', text: c.source_url})),
      c.status === 'pending' && ctx.user && ctx.user.role === 'admin' ? el('div', {class: 'res-tools'},
        el('button', {type: 'button', class: 'btn-secondary', text: t('wfApprove'), onclick: () => decide(c.id, 'approve')}),
        el('button', {type: 'button', class: 'btn-secondary', text: t('wfReject'), onclick: () => decide(c.id, 'reject')})) : null);
    const p = all.filter(c => c.status === 'pending');
    pend.replaceChildren(el('h3', {text: t('wfPending') + ` (${p.length})`}), ...(p.length ? p.map(row) : [el('p', {class: 'res-meta', text: t('wfNone')})]));
    const h = all.filter(c => c.status !== 'pending');
    hist.replaceChildren(el('h3', {text: t('wfHistory')}), ...(h.length ? h.map(row) : [el('p', {class: 'res-meta', text: t('wfNone')})]));
  }
  async function decide(id, decision) {
    try { await ctx.request(`/api/staff/research/changes/${id}/review`, {method: 'POST', body: JSON.stringify({decision})}); await drawLists(); }
    catch (err) { msg.textContent = err.message; }
  }
  sec.append(tools, f, msg, pend, hist);
  await drawLists();
  return sec;
}

async function mount() {
  if (!ctx) return;
  const root = ctx.root;
  try { if (view.route === 'enquiries') await renderEnquiries(root); else if (view.route === 'research') await renderResearch(root); else if (view.route === 'applications') await renderApplications(root); else await renderAccounts(root); }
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
