/* UNidex public site (M10). No framework; all dynamic text is inserted with textContent. */
(() => {
'use strict';
const S = window.UNIDEX_STRINGS || {ar: {}, en: {}};
const KEY = 'intakeflow.locale';
let lang = (() => { try { return localStorage.getItem(KEY) === 'en' ? 'en' : 'ar'; } catch { return 'ar'; } })();
const rerenders = [];
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
const t = (key, vars) => {
  let v = (S[lang] && S[lang][key]) || (S.ar && S.ar[key]) || key;
  if (vars) for (const [k, val] of Object.entries(vars)) v = v.replace('{' + k + '}', String(val));
  return v;
};
const SEP = () => (lang === 'en' ? ', ' : '، ');
const place = i => { const c = lang === 'en' ? i.city_en : i.city_ar, st = L(i.state_label); return c === st ? c : c + SEP() + st; };
const byName = (a, b) => (lang === 'en' ? a.name_en : a.name_ar).localeCompare(lang === 'en' ? b.name_en : b.name_ar, lang);
const L = obj => (obj ? (lang === 'en' ? (obj.en ?? obj.name_en) : (obj.ar ?? obj.name_ar)) : '');
function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') node.className = v; else if (k === 'text') node.textContent = v; else node.setAttribute(k, v === true ? '' : v);
  }
  for (const c of children.flat()) if (c !== null && c !== undefined && c !== false) node.append(c.nodeType ? c : document.createTextNode(String(c)));
  return node;
}

/* ---------------- language ---------------- */
function applyLanguage() {
  const root = document.documentElement;
  root.lang = lang; root.dir = lang === 'ar' ? 'rtl' : 'ltr';
  $$('[data-i18n]').forEach(n => { const k = n.dataset.i18n; if (S[lang][k] !== undefined) n.textContent = S[lang][k]; });
  $$('[data-i18n-attr]').forEach(n => n.dataset.i18nAttr.split(',').forEach(pair => {
    const [attr, k] = pair.split(':'); if (S[lang][k] !== undefined) n.setAttribute(attr, S[lang][k]);
  }));
  const title = $('title[data-i18n-title]'); if (title && S[lang][title.dataset.i18nTitle]) document.title = S[lang][title.dataset.i18nTitle];
  $$('[data-lang-switch]').forEach(b => {
    b.textContent = lang === 'ar' ? 'English' : 'العربية';
    b.lang = lang === 'ar' ? 'en' : 'ar';
    b.setAttribute('aria-label', lang === 'ar' ? 'Switch to English' : 'التغيير إلى العربية');
  });
  rerenders.forEach(fn => fn());
  document.dispatchEvent(new CustomEvent('unidex:lang', {detail: {lang}}));
}
function switchLanguage() {
  lang = lang === 'ar' ? 'en' : 'ar';
  try { localStorage.setItem(KEY, lang); } catch { /* private mode: keep for this page only */ }
  applyLanguage();
}

/* ---------------- shell ---------------- */
function initShell() {
  $$('[data-lang-switch]').forEach(b => b.addEventListener('click', switchLanguage));
  const menu = $('.menu-btn'), nav = $('#main-nav');
  if (menu && nav) {
    const close = () => { nav.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); };
    menu.addEventListener('click', () => { const open = !nav.classList.contains('open'); nav.classList.toggle('open', open); menu.setAttribute('aria-expanded', String(open)); if (open) $('a', nav)?.focus(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { close(); menu.focus(); } });
    window.matchMedia('(min-width: 1181px)').addEventListener?.('change', close);
  }
  $$('[data-year]').forEach(n => { n.textContent = String(new Date().getFullYear()); });
  fetch('/api/health', {credentials: 'same-origin'}).then(r => r.ok ? r.json() : null).then(h => {
    if (h && (h.demo_mode || h.staging_notice)) { const b = $('#env-banner'); if (b) b.hidden = false; }
  }).catch(() => {});
  const wa = () => $$('[data-wa]').forEach(a => { const u = new URL(a.href); u.searchParams.set('text', t('waMsg')); a.href = u.toString(); });
  wa(); rerenders.push(wa);
  loadPhotos();
}

/* Photos are optional: slots stay as clean brand blocks unless a licensed photo is listed in the manifest. */
function loadPhotos() {
  const slots = $$('[data-photo]');
  if (!slots.length) return;
  fetch('/assets/photos/manifest.json').then(r => r.ok ? r.json() : null).then(m => {
    if (!m || !m.photos) return;
    const render = () => slots.forEach(slot => {
      const p = m.photos[slot.dataset.photo]; if (!p) return;
      let img = $('img', slot);
      if (!img) { img = el('img', {src: '/assets/photos/' + p.file, loading: slot.classList.contains('city-band') ? 'eager' : 'lazy', decoding: 'async', width: p.width, height: p.height}); slot.prepend(img); }
      img.alt = slot.getAttribute('aria-hidden') === 'true' ? '' : (lang === 'en' ? p.alt_en : p.alt_ar);
    });
    render(); rerenders.push(render);
  }).catch(() => {});
}

/* ---------------- data helpers ---------------- */
async function getJSON(url) {
  const r = await fetch(url, {credentials: 'same-origin', headers: {Accept: 'application/json'}});
  if (!r.ok) { const e = new Error('HTTP ' + r.status); e.status = r.status; throw e; }
  return r.json();
}
let facetsPromise = null;
const facets = () => (facetsPromise ||= getJSON('/api/public/catalog/facets'));
function fillSelects(form, f) {
  const fill = () => $$('select[data-facet]', form).forEach(sel => {
    const current = sel.value || sel.dataset.pending || '';
    const first = sel.options[0];
    sel.replaceChildren(first);
    (f[sel.dataset.facet] || []).forEach(o => sel.append(el('option', {value: o.key, text: L(o)})));
    sel.value = current; delete sel.dataset.pending;
  });
  fill(); rerenders.push(fill);
}
function formParams(form) {
  const p = new URLSearchParams();
  new FormData(form).forEach((v, k) => { if (String(v).trim()) p.set(k, String(v).trim()); });
  return p;
}
function restoreForm(form) {
  const q = new URLSearchParams(location.search);
  $$('input,select', form).forEach(f => { if (!f.name || !q.has(f.name)) return; if (f.tagName === 'SELECT') f.dataset.pending = q.get(f.name); f.value = q.get(f.name); });
}
function countText(n) { return n === 0 ? t('results0') : n === 1 ? t('results1') : t('resultsN', {n}); }
function chipList(items, max) {
  const ul = el('ul', {class: 'chips'});
  items.slice(0, max).forEach(i => ul.append(el('li', {text: L(i)})));
  if (items.length > max) ul.append(el('li', {text: t('moreN', {n: items.length - max})}));
  return ul;
}
function discovery({form, endpoint, render, onResults}) {
  const results = $('#results'), count = $('#result-count');
  let timer = null, seq = 0, lastData = null;
  async function run(push = true) {
    const params = formParams(form);
    if (push) history.replaceState(null, '', location.pathname + (params.toString() ? '?' + params : ''));
    const mine = ++seq;
    results.setAttribute('aria-busy', 'true');
    try {
      const data = await getJSON(endpoint + '?' + params);
      if (mine !== seq) return;
      lastData = data; draw();
    } catch {
      if (mine !== seq) return;
      results.replaceChildren($('#error-tpl').content.cloneNode(true));
      applyLanguage();
      $('[data-retry]', results)?.addEventListener('click', () => run(false));
      count.textContent = '';
    } finally { if (mine === seq) results.setAttribute('aria-busy', 'false'); }
  }
  function draw() {
    if (!lastData) return;
    count.textContent = countText(lastData.count);
    if (!lastData.count) {
      results.replaceChildren($('#empty-tpl').content.cloneNode(true));
      $$('[data-i18n]', results).forEach(n => { if (S[lang][n.dataset.i18n]) n.textContent = S[lang][n.dataset.i18n]; });
      $('[data-reset]', results)?.addEventListener('click', () => { form.reset(); run(); });
    } else results.replaceChildren(render(lastData.items));
    onResults && onResults(lastData);
  }
  form.addEventListener('input', e => { clearTimeout(timer); timer = setTimeout(run, e.target.type === 'search' ? 300 : 0); });
  form.addEventListener('change', () => { clearTimeout(timer); run(); });
  form.addEventListener('submit', e => { e.preventDefault(); run(); });
  form.addEventListener('reset', () => setTimeout(run, 0));
  rerenders.push(draw);
  facets().then(f => {
    fillSelects(form, f);
    const note = $('#catalog-note'); if (note) { const n = () => { note.textContent = lang === 'en' ? f.notice_en : f.notice_ar; }; n(); rerenders.push(n); }
    run(false);
  }).catch(() => run(false));
  return {run};
}

/* ---------------- pages ---------------- */
/* ---- M11: saved items and comparison (kept in this browser only) ---- */
const store = {
  get(k) { try { const v = JSON.parse(localStorage.getItem('unidex.' + k) || 'null'); if (v && Array.isArray(v.programmes) && Array.isArray(v.institutions)) return v; } catch {} return {programmes: [], institutions: []}; },
  set(k, v) { try { localStorage.setItem('unidex.' + k, JSON.stringify(v)); } catch {} },
  has(k, kind, id) { return this.get(k)[kind].includes(id); },
  toggle(k, kind, id, max) {
    const v = this.get(k), list = v[kind], i = list.indexOf(id);
    if (i >= 0) list.splice(i, 1); else { if (max && list.length >= max) list.shift(); list.push(id); }
    this.set(k, v); return i < 0;
  },
};
const fmtNum = n => Number(n).toLocaleString('en-US', {maximumFractionDigits: 2});
const durationText = d => d ? d.value + ' ' + t('u_' + d.unit) : '—';
const annualText = a => a ? (a.currency === 'MYR' ? 'RM ' : a.currency + ' ') + fmtNum(a.amount) + (a.derived ? ' *' : '') : t('feeNone');
function feeList(fees) {
  if (!fees || !fees.length) return t('feeNone');
  return el('ul', {class: 'fee-list'}, fees.map(f => el('li', {}, el('span', {class: 'ltr', text: f.currency + ' ' + fmtNum(f.amount)}), ' ' + t('basis_' + f.basis) + ' · ' + t('st_' + f.student_type) + (f.academic_year ? ' · ' + f.academic_year : ''))));
}
function sourceList(srcs) {
  return el('ul', {class: 'src-list'}, (srcs || []).map(s => el('li', {}, el('a', {href: s.url, rel: 'noopener', target: '_blank', text: s.title || s.url}), ' ', el('span', {class: 'ltr', text: '(' + s.retrieved + ')'}))));
}
function trayUpdate() {
  const tray = $('#cmp-tray'); if (!tray) return;
  const n = store.get('compare').programmes.length; tray.hidden = n === 0; $('#cmp-status').textContent = t('cmpCount', {n});
}
function toggleBtn(k, kind, id, onText, offText, max) {
  const b = el('button', {type: 'button', class: 'btn btn-secondary btn-small', 'aria-pressed': String(store.has(k, kind, id))});
  const sync = () => { const on = store.has(k, kind, id); b.textContent = on ? onText() : offText(); b.setAttribute('aria-pressed', String(on)); };
  b.addEventListener('click', () => { store.toggle(k, kind, id, max); sync(); trayUpdate(); }); sync(); return b;
}
function instActions(i) {
  return el('div', {class: 'card-actions'}, toggleBtn('saved', 'institutions', i.id, () => t('saved'), () => t('saveInst')),
    toggleBtn('compare', 'institutions', i.id, () => t('inCompare'), () => t('addCompare'), 4));
}
function programmeCard(p, st) {
  const box = el('article', {class: 'inst-card dir-card prog-card'}, el('h3', {text: p.title}),
    el('p', {class: 'meta'}, el('span', {class: 'badge', text: L(p.level_label)}), el('span', {text: p.institution.name})));
  const dl = el('dl', {class: 'dir-facts'});
  const add = (k, v) => { if (v) dl.append(el('dt', {text: k}), el('dd', {}, v)); };
  // WS2: a missing fact is shown as "confirmation required", never left out silently or guessed
  const need = () => el('span', {class: 'needs-confirm', text: t('needsConfirm')});
  add(t('faculty'), p.faculty); add(t('duration'), p.duration ? durationText(p.duration) : need());
  add(t('fees'), (p.fees && p.fees.length) ? feeList(p.fees) : need()); add(t('yearly') + ' (' + t('st_' + st) + ')', annualText(p.annual_fee && p.annual_fee[st]));
  if (p.application_fee) add(t('appFee'), 'RM ' + fmtNum(p.application_fee.amount));
  if (p.field_label) add(t('pgField'), L(p.field_label) + ' (' + t('fieldNote') + ')');
  add(t('dirVerified'), p.last_verified);
  box.append(dl, el('details', {class: 'dir-sources'}, el('summary', {text: t('dirSources')}), sourceList(p.sources)));
  box.append(el('div', {class: 'card-actions'}, toggleBtn('saved', 'programmes', p.id, () => t('saved'), () => t('save')),
    toggleBtn('compare', 'programmes', p.id, () => t('inCompare'), () => t('addCompare'), 4),
    (() => { const a = el('a', {class: 'btn btn-primary btn-small', href: '/student', text: t('applyVia')}); a.addEventListener('click', () => { if (!store.has('saved', 'programmes', p.id)) store.toggle('saved', 'programmes', p.id); }); return a; })(),
    el('a', {class: 'btn btn-secondary btn-small', href: '/contact?service=university&institution=' + encodeURIComponent(p.institution_id), text: t('ask')})));
  return box;
}
function compareTable(items, rows, head) {
  const tbl = el('table', {class: 'compare-table'});
  tbl.append(el('thead', {}, el('tr', {}, el('th', {scope: 'col', text: ''}), items.map(i => el('th', {scope: 'col', text: head(i)})))));
  tbl.append(el('tbody', {}, rows.map(([label, fn]) => el('tr', {}, el('th', {scope: 'row', text: label}), items.map(i => { const v = fn(i); return el('td', {}, v == null || v === '' ? el('span', {class: 'needs-confirm', text: t('needsConfirm')}) : v); })))));
  return tbl;
}
const programmeFacets = f => ({...f, institutions: (f.institutions || []).map(i => ({key: i.id, ar: i.name, en: i.name}))});

const pages = {
  home() {
    getJSON('/api/public/catalog/facets').then(f => {
      $$('[data-count]').forEach(n => { const v = f.counts[n.dataset.count]; if (v) { n.textContent = String(v); n.hidden = false; } });
    }).catch(() => {});
  },

  directory() {
    const askForm = $('#ask-form'), askOut = $('#ask-out');
    if (askForm) askForm.addEventListener('submit', async e => {
      e.preventDefault();
      const q = $('#ask-q').value.trim(); if (q.length < 3) return;
      askOut.replaceChildren(el('p', {class: 'meta', text: t('askBusy')}));
      try {
        const r = await fetch('/api/public/assistant', {method: 'POST', credentials: 'same-origin', headers: {'Content-Type': 'application/json', Accept: 'application/json'}, body: JSON.stringify({question: q, lang})});
        if (!r.ok) throw new Error(String(r.status));
        const a = await r.json();
        const box = el('div', {class: 'ask-answer'}, el('p', {class: 'ask-text', text: a.answer}));
        if (a.sources && a.sources.length) box.append(el('details', {}, el('summary', {text: t('askSources') + ' (' + a.sources.length + ')'}),
          el('ul', {}, a.sources.map(s => el('li', {}, el('a', {href: s.url, target: '_blank', rel: 'noopener', text: s.title || s.url}), el('span', {class: 'ltr', text: ' — ' + s.retrieved}))))));
        if (a.citations && a.citations.length) box.append(el('ol', {class: 'src-list'}, a.citations.map(c => el('li', {value: String(c.n)}, el('a', {href: c.url, target: '_blank', rel: 'noopener', class: 'ltr', text: c.url}), ' ', el('span', {class: 'ltr', text: '(' + (c.verified || '') + ')'})))));
        if (a.disclaimer) box.append(el('p', {class: 'meta', text: a.disclaimer}));
        askOut.replaceChildren(box);
      } catch { askOut.replaceChildren(el('p', {class: 'meta', role: 'alert', text: t('askError')})); }
    });
    const form = $('#filters'); restoreForm(form);
    const results = $('#results'), count = $('#result-count'), more = $('#dir-more');
    let items = [], total = 0, seq = 0, timer = null;
    const fmtDate = d => d ? el('span', {class: 'ltr', text: d}) : '';
    function card(i) {
      const meta = el('p', {class: 'meta'}, el('span', {class: 'badge', text: L(i.category_label)}));
      if (i.state_label) meta.append(el('span', {text: [i.city, L(i.state_label)].filter(Boolean).join(SEP())}));
      const box = el('article', {class: 'inst-card dir-card'}, el('h3', {text: i.name}));
      if (i.names_alt && i.names_alt.length) box.append(el('p', {class: 'alt-name ltr', text: i.names_alt.join(' · ')}));
      box.append(meta);
      if (i.international_label) box.append(el('p', {class: 'intl ' + (i.international === 'approved' ? 'ok' : 'warn'), text: L(i.international_label)}));
      if (i.registration && i.registration.end && i.status === 'registration_expired') box.append(el('p', {class: 'intl warn', text: t('dirExpired')}));
      const dl = el('dl', {class: 'dir-facts'});
      const add = (label, value) => { if (value) dl.append(el('dt', {text: label}), el('dd', {}, value)); };
      add(t('dirAddress'), i.address);
      add(t('dirPhone'), i.phone ? el('a', {href: 'tel:' + i.phone.replace(/[^0-9+]/g, '').slice(0, 15), class: 'ltr', text: i.phone}) : '');
      add(t('dirEmail'), i.email ? el('a', {href: 'mailto:' + i.email, class: 'ltr', text: i.email}) : '');
      if (i.registration && i.registration.start) add(t('dirRegistration'), el('span', {class: 'ltr', text: i.registration.start + ' → ' + (i.registration.end || '')}));
      if (i.international_approval && i.international_approval.approval_end) add(t('dirIntlPeriod'), el('span', {class: 'ltr', text: (i.international_approval.approval_start || '') + ' → ' + i.international_approval.approval_end}));
      add(t('dirVerified'), fmtDate(i.last_verified));
      if (dl.children.length) box.append(dl);
      if (i.has_unverified || i.name_needs_review) box.append(el('p', {class: 'catalog-note', text: t('dirReview')}));
      const src = el('details', {class: 'dir-sources'}, el('summary', {text: t('dirSources')}),
        el('ul', {}, i.sources.map(s => el('li', {}, el('a', {href: s.url, rel: 'noopener', target: '_blank', text: s.title || s.url}), ' ', el('span', {class: 'ltr', text: '(' + s.retrieved + ')'})))));
      box.append(src);
      const actions = el('div', {class: 'card-actions'});
      if (i.website) actions.append(el('a', {class: 'btn btn-secondary btn-small', href: i.website, rel: 'noopener', target: '_blank', text: t('officialSite')}));
      actions.append(el('a', {class: 'btn btn-primary btn-small', href: '/contact?service=university&institution=' + encodeURIComponent(i.id), text: t('ask')}));
      box.append(actions, instActions(i));
      return box;
    }
    function draw() {
      count.textContent = total ? t('dirShowing', {a: items.length, n: total}) : countText(0);
      if (!total) {
        results.replaceChildren($('#empty-tpl').content.cloneNode(true)); applyLanguage();
        $('[data-reset]', results)?.addEventListener('click', () => { form.reset(); load(true); });
      } else results.replaceChildren(el('div', {class: 'cards'}, items.map(card)));
      more.hidden = items.length >= total;
    }
    async function load(reset) {
      const params = formParams(form);
      if (reset) history.replaceState(null, '', location.pathname + (params.toString() ? '?' + params : ''));
      params.set('limit', '30'); params.set('offset', reset ? '0' : String(items.length));
      const mine = ++seq; results.setAttribute('aria-busy', 'true');
      try {
        const data = await getJSON('/api/public/directory?' + params);
        if (mine !== seq) return;
        total = data.count; items = reset ? data.items : items.concat(data.items); draw();
      } catch {
        if (mine !== seq) return;
        results.replaceChildren($('#error-tpl').content.cloneNode(true)); applyLanguage();
        $('[data-retry]', results)?.addEventListener('click', () => load(true));
      } finally { if (mine === seq) results.setAttribute('aria-busy', 'false'); }
    }
    form.addEventListener('input', e => { clearTimeout(timer); timer = setTimeout(() => load(true), e.target.type === 'search' ? 300 : 0); });
    form.addEventListener('change', () => { clearTimeout(timer); load(true); });
    form.addEventListener('submit', e => { e.preventDefault(); load(true); });
    form.addEventListener('reset', () => setTimeout(() => load(true), 0));
    more.addEventListener('click', () => load(false));
    rerenders.push(() => { if (items.length || total === 0) draw(); });
    getJSON('/api/public/directory/facets').then(f => {
      fillSelects(form, f);
      const note = $('#catalog-note'); if (note) { const n = () => { note.textContent = lang === 'en' ? f.notice_en : f.notice_ar; }; n(); rerenders.push(n); }
      load(true);
    }).catch(() => load(true));
  },

  programmes() {
    const form = $('#filters'); restoreForm(form);
    const results = $('#results'), count = $('#result-count'), more = $('#pg-more');
    let items = [], total = 0, seq = 0, timer = null;
    function draw() {
      count.textContent = total ? t('pgShowing', {a: items.length, n: total}) : countText(0);
      if (!total) {
        results.replaceChildren($('#empty-tpl').content.cloneNode(true)); applyLanguage();
        $('[data-reset]', results)?.addEventListener('click', () => { form.reset(); load(true); });
      } else results.replaceChildren(el('div', {class: 'cards'}, items.map(p => programmeCard(p, form.student_type.value))));
      more.hidden = items.length >= total; trayUpdate();
    }
    async function load(reset) {
      const params = formParams(form);
      if (reset) history.replaceState(null, '', location.pathname + (params.toString() ? '?' + params : ''));
      params.set('limit', '30'); params.set('offset', reset ? '0' : String(items.length));
      const mine = ++seq; results.setAttribute('aria-busy', 'true');
      try {
        const data = await getJSON('/api/public/programmes?' + params);
        if (mine !== seq) return;
        total = data.count; items = reset ? data.items : items.concat(data.items); draw();
      } catch {
        if (mine !== seq) return;
        results.replaceChildren($('#error-tpl').content.cloneNode(true)); applyLanguage();
        $('[data-retry]', results)?.addEventListener('click', () => load(true));
      } finally { if (mine === seq) results.setAttribute('aria-busy', 'false'); }
    }
    form.addEventListener('input', e => { clearTimeout(timer); timer = setTimeout(() => load(true), e.target.type === 'search' || e.target.type === 'number' ? 350 : 0); });
    form.addEventListener('change', () => { clearTimeout(timer); load(true); });
    form.addEventListener('submit', e => { e.preventDefault(); load(true); });
    form.addEventListener('reset', () => setTimeout(() => load(true), 0));
    more.addEventListener('click', () => load(false));
    rerenders.push(() => { if (items.length || total === 0) draw(); });
    getJSON('/api/public/programmes/facets').then(f => {
      fillSelects(form, programmeFacets(f));
      const note = $('#catalog-note'); if (note) { const n = () => { note.textContent = lang === 'en' ? f.notice_en : f.notice_ar; }; n(); rerenders.push(n); }
      load(true);
    }).catch(() => load(true));
  },

  async compare() {
    const pBox = $('#cmp-programmes'), iBox = $('#cmp-institutions');
    async function render() {
      const c = store.get('compare');
      if (!c.programmes.length && !c.institutions.length) { pBox.replaceChildren(el('p', {class: 'meta', text: t('cmpEmpty')})); iBox.replaceChildren(); return; }
      const data = await getJSON('/api/public/compare?programme_ids=' + encodeURIComponent(c.programmes.join(',')) + '&institution_ids=' + encodeURIComponent(c.institutions.join(',')));
      const draw = () => {
        pBox.replaceChildren(data.programmes.length ? compareTable(data.programmes, [
          [t('institution'), p => p.institution.name], [t('level'), p => L(p.level_label)], [t('faculty'), p => p.faculty || '—'],
          [t('duration'), p => durationText(p.duration)], [t('fees'), p => feeList(p.fees)],
          [t('yearly') + ' (' + t('st_international') + ')', p => annualText(p.annual_fee.international)],
          [t('yearly') + ' (' + t('st_local') + ')', p => annualText(p.annual_fee.local)], [t('dirVerified'), p => p.last_verified || '—'],
          [t('dirSources'), p => sourceList(p.sources)], ['', p => el('button', {type: 'button', class: 'btn btn-secondary btn-small', text: t('remove'), 'data-rm-p': p.id})]], p => p.title) : el('p', {class: 'meta', text: t('cmpEmpty')}));
        iBox.replaceChildren(data.institutions.length ? compareTable(data.institutions, [
          [t('dCategory'), i => L(i.category_label)], [t('state'), i => L(i.state_label) || '—'],
          [t('dIntl'), i => i.international_label ? L(i.international_label) : '—'],
          [t('website'), i => i.website ? el('a', {href: i.website, target: '_blank', rel: 'noopener', class: 'ltr', text: i.website}) : '—'],
          [t('programmesN'), i => String(i.programme_summary.programmes)],
          [t('feeRange'), i => i.programme_summary.international_annual_min ? 'RM ' + fmtNum(i.programme_summary.international_annual_min) + ' – ' + fmtNum(i.programme_summary.international_annual_max) : t('feeNone')],
          [t('dirSources'), i => sourceList(i.sources)], ['', i => el('button', {type: 'button', class: 'btn btn-secondary btn-small', text: t('remove'), 'data-rm-i': i.id})]], i => i.name) : el('p', {class: 'meta', text: ''}));
        $$('[data-rm-p]').forEach(b => b.addEventListener('click', () => { store.toggle('compare', 'programmes', b.dataset.rmP); render(); }));
        $$('[data-rm-i]').forEach(b => b.addEventListener('click', () => { store.toggle('compare', 'institutions', b.dataset.rmI); render(); }));
      };
      draw(); rerenders.push(draw);
    }
    $('#cmp-clear').addEventListener('click', () => { store.set('compare', {programmes: [], institutions: []}); render(); });
    render().catch(() => pBox.replaceChildren(el('p', {class: 'error-state', text: t('loadError')})));
  },

  fees() {
    const form = $('#fee-filters'), out = $('#fee-chart');
    async function load() {
      const params = formParams(form); params.set('has_fee', 'true'); params.set('sort', 'fee_asc'); params.set('limit', '60');
      const data = await getJSON('/api/public/programmes?' + params);
      const st = form.student_type.value;
      const draw = () => {
        if (!data.items.length) { out.replaceChildren(el('p', {class: 'meta', text: t('noFeeData')})); return; }
        const max = Math.max(...data.items.map(p => p.annual_fee[st].amount));
        out.replaceChildren(el('ol', {class: 'fee-bars'}, data.items.map(p => {
          const a = p.annual_fee[st];
          return el('li', {}, el('span', {class: 'fee-label'}, el('strong', {text: p.title}), el('span', {class: 'meta', text: ' · ' + p.institution.name})),
            el('span', {class: 'fee-bar', style: 'inline-size:' + Math.max(4, Math.round(a.amount / max * 100)) + '%'}),
            el('span', {class: 'fee-val ltr', text: 'RM ' + fmtNum(a.amount) + (a.derived ? ' *' : '')}));
        })), el('p', {class: 'meta', text: '* ' + t('derivedFee') + ' · ' + t('pgShowing', {a: data.items.length, n: data.count})}));
      };
      draw(); rerenders.push(draw);
    }
    form.addEventListener('change', () => load().catch(() => {}));
    getJSON('/api/public/programmes/facets').then(f => { fillSelects(form, programmeFacets(f)); load(); }).catch(() => load());
  },

  async intakes() {
    const box = $('#intake-list');
    try {
      const data = await getJSON('/api/public/intakes');
      if (!data.count) { box.replaceChildren($('#intake-empty').content.cloneNode(true)); applyLanguage(); return; }
      const months = {};
      data.items.forEach(r => { const m = (r.intake && r.intake.month) || '—'; (months[m] = months[m] || []).push(r); });
      const dl = d => el('span', {class: 'meta'}, ' · ' + t('appWindow') + ': ', el('span', {class: 'ltr', text: (d.opens || '') + ' → ' + (d.closes || '') + (d.intake ? ' (' + d.intake + ')' : '')}));
      const item = r => el('li', {}, el('strong', {text: r.title}), ' · ' + r.institution, ...(r.deadlines || []).map(dl));
      const draw = () => box.replaceChildren(...Object.entries(months).map(([m, rows]) =>
        el('section', {class: 'intake-month'}, el('h2', {text: t('m_' + m.toLowerCase()) + ' (' + rows.length + ')'}), el('ul', {class: 'dir-list'}, rows.map(item)))));
      draw(); rerenders.push(draw);
    } catch { box.replaceChildren(el('p', {class: 'error-state', text: t('loadError')})); }
  },

  async scholarships() {
    const box = $('#sch-list');
    try {
      const data = await getJSON('/api/public/scholarships');
      const draw = () => box.replaceChildren(el('div', {class: 'cards'}, data.items.map(s => {
        const dl = el('dl', {class: 'dir-facts'});
        const add = (k, v) => { if (v) dl.append(el('dt', {text: k}), el('dd', {}, v)); };
        add(t('institution'), s.institution_name); add(t('schWho'), t('nat_' + s.eligible_nationality)); add(t('level'), s.course);
        add(t('schValidity'), s.validity); add(t('dirVerified'), s.last_verified);
        return el('article', {class: 'inst-card dir-card'}, el('h3', {text: s.name}), dl,
          el('div', {class: 'card-actions'}, el('a', {class: 'btn btn-secondary btn-small', href: s.official_url, target: '_blank', rel: 'noopener', text: t('schOfficial')})));
      })));
      draw(); rerenders.push(draw);
    } catch { box.replaceChildren(el('p', {class: 'error-state', text: t('loadError')})); }
  },

  eligibility() {
    const form = $('#elig-form'), eo = $('#elig-out'), ro = $('#rec-out');
    getJSON('/api/public/programmes/facets').then(f => fillSelects(form, programmeFacets(f))).catch(() => {});
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const p = formParams(form), st = form.student_type.value;
      try {
        const [el1, rec] = await Promise.all([getJSON('/api/public/eligibility?' + p), getJSON('/api/public/recommendations?' + new URLSearchParams({field: p.get('field') || '', student_type: st, ...(p.get('budget') ? {budget: p.get('budget')} : {})}))]);
        const draw = () => {
          eo.replaceChildren(el('div', {class: 'note blue'}, el('h2', {text: t('eLevels')}), el('ul', {class: 'chips'}, el1.levels.map(l => el('li', {text: L(l)}))),
            el('p', {text: lang === 'en' ? el1.note_en : el1.note_ar}), el('p', {class: 'meta', text: t('eMatches', {n: el1.count})})),
            el('div', {class: 'cards'}, el1.items.slice(0, 12).map(x => programmeCard(x, st))));
          ro.replaceChildren(el('h2', {text: t('recTitle')}), el('p', {class: 'meta', text: lang === 'en' ? rec.method_en : rec.method_ar}),
            el('div', {class: 'cards'}, rec.items.map(x => { const c = programmeCard(x, st); c.append(el('p', {class: 'meta', text: t('why') + ' ' + x.reasons.map(r => t('r_' + r)).join(SEP())})); return c; })));
        };
        draw(); rerenders.push(draw);
      } catch { eo.replaceChildren(el('p', {class: 'error-state', text: t('loadError')})); }
    });
  },

  async saved() {
    const box = $('#saved-list');
    async function render() {
      const sv = store.get('saved');
      if (!sv.programmes.length && !sv.institutions.length) { box.replaceChildren(el('p', {class: 'meta', text: t('savedEmpty')})); return; }
      const data = await getJSON('/api/public/compare?programme_ids=' + encodeURIComponent(sv.programmes.slice(0, 4).join(',')) + '&institution_ids=' + encodeURIComponent(sv.institutions.slice(0, 4).join(',')));
      const draw = () => box.replaceChildren(el('div', {class: 'cards'}, data.programmes.map(p => programmeCard(p, 'international')),
        data.institutions.map(i => el('article', {class: 'inst-card dir-card'}, el('h3', {text: i.name}), el('p', {class: 'meta', text: L(i.category_label) + (i.state_label ? SEP() + L(i.state_label) : '')}), instActions(i)))));
      draw(); rerenders.push(draw);
    }
    $('#saved-clear').addEventListener('click', () => { store.set('saved', {programmes: [], institutions: []}); render(); });
    render().catch(() => box.replaceChildren(el('p', {class: 'error-state', text: t('loadError')})));
  },

  universities() {
    const form = $('#filters'); restoreForm(form);
    const selected = new Map();
    const tray = $('#compare-tray'), status = $('#compare-status');
    function updateTray() {
      tray.hidden = selected.size === 0;
      status.textContent = t('cmpSelected', {n: selected.size});
      $('#compare-open').disabled = selected.size < 2;
    }
    function card(i) {
      const box = el('input', {type: 'checkbox', 'data-slug': i.slug});
      box.checked = selected.has(i.slug);
      box.addEventListener('change', () => {
        if (box.checked) { if (selected.size >= 3) { box.checked = false; status.textContent = t('cmpMax'); return; } selected.set(i.slug, i); }
        else selected.delete(i.slug);
        updateTray();
      });
      return el('article', {class: 'inst-card'},
        el('h3', {}, el('a', {href: '/universities/' + i.slug, text: lang === 'en' ? i.name_en : i.name_ar})),
        el('p', {class: 'meta'}, el('span', {class: 'badge type-' + i.type, text: L(i.type_label)}), el('span', {text: place(i)})),
        el('p', {class: 'card-label', text: t('levelsLabel')}), chipList(i.level_labels, 5),
        el('p', {class: 'card-label', text: t('areasLabel')}), chipList(i.field_labels, 4),
        el('div', {class: 'card-actions'},
          el('a', {class: 'btn btn-secondary btn-small', href: '/universities/' + i.slug, text: t('viewProfile')}),
          el('a', {class: 'btn btn-primary btn-small', href: '/contact?service=university&institution=' + i.slug, text: t('ask')}),
          el('label', {class: 'compare-toggle'}, box, el('span', {text: t('compare')}))));
    }
    discovery({form, endpoint: '/api/public/institutions', render: items => el('div', {class: 'cards'}, [...items].sort(byName).map(card))});
    function compareTable() {
      const list = [...selected.values()];
      const row = (label, fn) => el('tr', {}, el('th', {scope: 'row', text: label}), list.map(i => el('td', {}, fn(i))));
      return el('table', {class: 'compare'},
        el('thead', {}, el('tr', {}, el('td', {}), list.map(i => el('th', {scope: 'col'}, el('a', {href: '/universities/' + i.slug, text: lang === 'en' ? i.name_en : i.name_ar}))))),
        el('tbody', {},
          row(t('rowType'), i => L(i.type_label)),
          row(t('rowLocation'), i => place(i)),
          row(t('rowLevels'), i => i.level_labels.map(L).join(SEP())),
          row(t('rowAreas'), i => i.field_labels.map(L).join(SEP())),
          row(t('rowWebsite'), i => el('a', {href: i.website, rel: 'noopener', target: '_blank', class: 'ltr', text: i.website.replace(/^https:\/\//, '')})),
          row(t('rowChecked'), i => el('span', {class: 'ltr', text: i.last_checked}))));
    }
    const show = () => {
      if (selected.size < 2) { status.textContent = t('cmpNeed2'); return; }
      $('#compare-table').replaceChildren(compareTable()); $('#compare-section').hidden = false; $('#compare-title').focus();
    };
    $('#compare-open').addEventListener('click', show);
    $('#compare-clear').addEventListener('click', () => { selected.clear(); $$('#results input[data-slug]').forEach(b => { b.checked = false; }); $('#compare-section').hidden = true; updateTray(); });
    rerenders.push(() => { updateTray(); if (!$('#compare-section').hidden && selected.size >= 2) $('#compare-table').replaceChildren(compareTable()); });
  },

  async institution() {
    const slug = decodeURIComponent(location.pathname.split('/')[2] || '');
    let data = null;
    const draw = () => {
      if (!data) return;
      const name = lang === 'en' ? data.name_en : data.name_ar;
      $('#inst-name').textContent = name; $('#inst-name').removeAttribute('data-i18n');
      document.title = name + ' | UNidex';
      $('#inst-meta').replaceChildren(el('span', {class: 'badge type-' + data.type, text: L(data.type_label)}), el('span', {text: place(data)}),
        el('span', {lang: lang === 'en' ? 'ar' : 'en', text: lang === 'en' ? data.name_ar : data.name_en}));
      const dl = el('dl', {class: 'facts'},
        el('dt', {text: t('rowType')}), el('dd', {text: L(data.type_label)}),
        el('dt', {text: t('rowLocation')}), el('dd', {text: place(data)}),
        el('dt', {text: t('rowLevels')}), el('dd', {}, chipList(data.level_labels, 10)),
        el('dt', {text: t('rowAreas')}), el('dd', {}, chipList(data.field_labels, 20)),
        el('dt', {text: t('rowWebsite')}), el('dd', {}, el('a', {href: data.website, rel: 'noopener', target: '_blank', class: 'ltr', text: data.website.replace(/^https:\/\//, '')})),
        el('dt', {text: t('rowChecked')}), el('dd', {class: 'ltr', text: data.last_checked}));
      $('#inst-body').replaceChildren(
        el('p', {class: 'lead', text: lang === 'en' ? data.summary_en : data.summary_ar}),
        el('h2', {text: t('factsTitle')}), dl,
        el('div', {class: 'note blue', style: 'margin-top:24px'}, el('h3', {text: t('confirmTitle')}), el('p', {text: t('confirmText')})),
        el('p', {style: 'margin-top:20px'}, el('a', {class: 'text-link', href: '/programs?q=' + encodeURIComponent(data.name_en.split(' (')[0]), text: t('seeOptions')})));
      $('#inst-ask').href = '/contact?service=university&institution=' + data.slug;
    };
    rerenders.push(draw);
    try { data = await getJSON('/api/public/institutions/' + encodeURIComponent(slug)); draw(); }
    catch { $('#inst-name').textContent = t('notFound'); $('#inst-body').replaceChildren(el('div', {class: 'error-state', text: t('loadError')})); }
  },

  programs() {
    const form = $('#filters'); restoreForm(form);
    const more = $('#load-more'); let shown = 20, items = [];
    const row = r => el('article', {class: 'option-row'},
      el('div', {}, el('h3', {text: L(r.field)}), el('p', {class: 'meta'}, el('a', {href: '/universities/' + r.institution_slug, text: lang === 'en' ? r.institution_en : r.institution_ar}), el('span', {text: '· ' + (lang === 'en' ? r.city_en : r.city_ar)}))),
      el('ul', {class: 'levels', 'aria-label': t('levelsLabel')}, r.levels.map(lv => el('li', {}, L(lv), el('small', {text: t('indicative') + ': ' + (lang === 'en' ? lv.duration_en : lv.duration_ar)})))),
      el('a', {class: 'btn btn-primary btn-small', href: `/contact?service=university&institution=${r.institution_slug}&level=${r.levels[0].key}`, text: t('askAbout')}));
    const render = list => { items = list; const wrap = el('div', {class: 'option-list'}, list.slice(0, shown).map(row)); more.hidden = list.length <= shown; return wrap; };
    const d = discovery({form, endpoint: '/api/public/study-options', render, onResults: () => {}});
    form.addEventListener('change', () => { shown = 20; });
    more.addEventListener('click', () => { const before = shown; shown += 20; $('#results').replaceChildren(render(items)); $$('.option-row', $('#results'))[before]?.querySelector('a')?.focus(); });
    void d;
  },

  english() {
    const form = $('#filters'); restoreForm(form);
    const card = c => el('article', {class: 'inst-card'},
      el('h3', {text: lang === 'en' ? c.name_en : c.name_ar}),
      el('p', {class: 'card-label', text: t('locations')}), el('p', {class: 'meta', text: (lang === 'en' ? c.locations_en : c.locations_ar).join(SEP())}),
      el('p', {text: lang === 'en' ? c.summary_en : c.summary_ar}),
      el('p', {class: 'card-label', text: t('courses')}), chipList(c.course_labels, 6),
      el('div', {class: 'card-actions'},
        el('a', {class: 'btn btn-secondary btn-small', href: c.website, rel: 'noopener', target: '_blank', text: t('officialSite')}),
        el('a', {class: 'btn btn-primary btn-small', href: '/contact?service=english', text: t('ask')})));
    discovery({form, endpoint: '/api/public/language-centres', render: items => el('div', {class: 'cards'}, items.map(card))});
  },

  contact() {
    const form = $('#enquiry-form'), q = new URLSearchParams(location.search);
    const inst = $('#f-inst');
    let institutions = [];
    const fillInst = () => { const v = inst.value || q.get('institution') || ''; inst.replaceChildren(inst.options[0]); institutions.forEach(i => inst.append(el('option', {value: i.slug, text: lang === 'en' ? i.name_en : i.name_ar}))); inst.value = institutions.some(i => i.slug === v) ? v : ''; };
    getJSON('/api/public/institutions').then(d => { institutions = d.items; fillInst(); rerenders.push(fillInst); }).catch(() => {});
    if (q.get('service')) $('#f-service').value = q.get('service');
    if (q.get('level')) $('#f-level').value = q.get('level');
    if (/^[A-Z0-9-]{4,20}$/.test(q.get('ref') || '')) $('#f-message').value = (lang === 'en' ? 'My reference: ' : 'رقمي المرجعي: ') + q.get('ref') + '\n';
    if (lang === 'en') { const en = $('input[name=preferred_language][value=en]'); if (en) en.checked = true; }
    const rules = {
      full_name: v => v.trim().length >= 2 && /\p{L}/u.test(v) ? '' : 'errName',
      email: v => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()) ? '' : 'errEmail',
      phone: v => !v.trim() || /^\+?[0-9 ()\-]{6,30}$/.test(v.trim()) ? '' : 'errPhone',
      service: v => v ? '' : 'errService',
      message: v => v.trim().length >= 10 ? '' : 'errMessage',
      consent: (v, f) => f.checked ? '' : 'errConsent',
    };
    const fieldInput = name => form.elements[name];
    let lastErrors = {};
    function showErrors(errors) {
      lastErrors = errors;
      $$('.field', form).forEach(f => f.classList.remove('invalid'));
      $$('.err', form).forEach(e => { e.hidden = true; e.textContent = ''; });
      const list = $('#error-list'), summary = $('#error-summary');
      list.replaceChildren();
      const names = Object.keys(errors);
      names.forEach(name => {
        const input = fieldInput(name), msg = t(errors[name]);
        const box = $(`[data-field="${name}"]`, form); box?.classList.add('invalid');
        const err = $('#e-' + name); if (err) { err.textContent = msg; err.hidden = false; }
        input?.setAttribute('aria-invalid', 'true');
        const id = input?.id || '';
        list.append(el('li', {}, el('a', {href: '#' + id, text: msg})));
      });
      $$('[aria-invalid]', form).forEach(i => { if (!names.includes(i.name)) i.removeAttribute('aria-invalid'); });
      summary.hidden = names.length === 0;
      return names.length === 0;
    }
    $('#error-list').addEventListener('click', e => { const a = e.target.closest('a'); if (!a) return; e.preventDefault(); document.getElementById(a.getAttribute('href').slice(1))?.focus(); });
    rerenders.push(() => { if (Object.keys(lastErrors).length) showErrors(lastErrors); });
    function validate() {
      const errors = {};
      for (const [name, rule] of Object.entries(rules)) { const f = fieldInput(name); const key = rule(f.value || '', f); if (key) errors[name] = key; }
      return errors;
    }
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const errors = validate();
      if (!showErrors(errors)) { $('#error-summary').focus(); return; }
      const btn = $('#enquiry-submit'); btn.disabled = true; const label = btn.textContent; btn.textContent = t('sending');
      const fd = new FormData(form);
      const body = {full_name: fd.get('full_name'), email: fd.get('email'), phone: fd.get('phone') || null, country: fd.get('country') || null,
        service: fd.get('service'), study_level: fd.get('study_level') || null, institution_slug: fd.get('institution_slug') || null,
        message: fd.get('message'), preferred_language: fd.get('preferred_language') || 'ar', consent: true, website: fd.get('website') || null};
      try {
        const r = await fetch('/api/public/enquiries', {method: 'POST', credentials: 'same-origin', headers: {'Content-Type': 'application/json', Accept: 'application/json'}, body: JSON.stringify(body)});
        if (r.status === 201) {
          const data = await r.json();
          $('#enquiry-ref').textContent = data.reference;
          $('#enquiry-panel').hidden = true; const ok = $('#enquiry-success'); ok.hidden = false; ok.focus();
          return;
        }
        if (r.status === 422) {
          const data = await r.json().catch(() => ({}));
          const map = {full_name: 'errName', email: 'errEmail', phone: 'errPhone', service: 'errService', message: 'errMessage', consent: 'errConsent'};
          const errs = {};
          (data.detail || []).forEach(d => { const f = Array.isArray(d.loc) ? d.loc[d.loc.length - 1] : ''; if (map[f]) errs[f] = map[f]; });
          showErrors(Object.keys(errs).length ? errs : {message: 'errMessage'}); $('#error-summary').focus(); return;
        }
        showErrors({message: r.status === 429 ? 'errTooMany' : 'errNetwork'}); $('#error-summary').focus();
      } catch { showErrors({message: 'errNetwork'}); $('#error-summary').focus(); }
      finally { btn.disabled = false; btn.textContent = label; }
    });
  },
};

function start() {
  initShell();
  applyLanguage();
  const name = document.body.dataset.page;
  if (pages[name]) pages[name]();
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
window.UNIDEX = {get lang() { return lang; }, t, onLanguage: fn => rerenders.push(fn)};
})();
