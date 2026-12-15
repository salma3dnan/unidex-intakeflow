/* Email verification, password reset and "forgot password" pages. The token travels in the URL fragment (#...),
   which browsers never send to servers or put in access logs. Arabic first, English below. */
(function () {
  const page = document.getElementById('acct-page'), kind = page.dataset.kind;
  const title = document.getElementById('acct-title'), state = document.getElementById('acct-state'), form = document.getElementById('acct-form'), out = document.getElementById('acct-out');
  const token = location.hash.slice(1);
  history.replaceState(null, '', location.pathname);
  const post = (url, body) => fetch(url, {method: 'POST', credentials: 'same-origin', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)})
    .then(async r => ({ok: r.ok, d: await r.json().catch(() => ({}))}));
  const msg = d => (typeof d.detail === 'string' ? d.detail : '');
  if (kind === 'verify-email') {
    title.textContent = 'تأكيد البريد الإلكتروني · Email confirmation';
    if (!token) { state.textContent = 'الرابط غير مكتمل. · The link is incomplete.'; return; }
    state.textContent = '…';
    post('/api/student/verify-email/confirm', {token}).then(({ok, d}) => {
      state.textContent = ok ? 'تم تأكيد بريدك. يمكنك تسجيل الدخول. · Your email is confirmed. You can sign in.' : 'الرابط غير صالح أو انتهت صلاحيته. · ' + (msg(d) || 'Invalid or expired link.');
    });
    return;
  }
  const field = (name, type, label, extra = {}) => { const l = document.createElement('label'); l.textContent = label; const i = document.createElement('input'); i.name = name; i.type = type; i.required = true; Object.assign(i, extra); l.append(i); return l; };
  const btn = text => { const b = document.createElement('button'); b.type = 'submit'; b.className = 'btn btn-primary'; b.textContent = text; return b; };
  if (!token) {
    title.textContent = 'نسيت كلمة المرور · Forgot password';
    state.textContent = 'أدخل بريدك وسنرسل رابطًا إن كان له حساب. · Enter your email; we will send a link if it has an account.';
    form.append(field('email', 'email', 'البريد الإلكتروني · Email', {autocomplete: 'email', maxLength: 120}), btn('إرسال الرابط · Send link'));
    form.hidden = false;
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const {d} = await post('/api/student/password/forgot', {email: form.email.value, language: 'ar'});
      out.textContent = 'إن كان هناك حساب بهذا البريد فقد أُرسل رابط. · ' + (d.message || '');
    });
    return;
  }
  title.textContent = 'تعيين كلمة مرور جديدة · Set a new password';
  form.append(field('password', 'password', 'كلمة المرور الجديدة (10+ أحرف، كبيرة وصغيرة ورقم) · New password', {autocomplete: 'new-password', minLength: 10}), btn('حفظ · Save'));
  form.hidden = false;
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const {ok, d} = await post('/api/student/password/reset', {token, password: form.password.value});
    if (ok) { form.hidden = true; out.textContent = 'تم تغيير كلمة المرور. سجّل الدخول من /login · Password changed. Sign in at /login.'; }
    else out.textContent = msg(d) || 'Failed';
  });
})();
