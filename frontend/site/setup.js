(async function () {
  const state = document.getElementById('setup-state'), form = document.getElementById('setup-form'), out = document.getElementById('setup-out');
  try {
    const s = await (await fetch('/api/setup/status', {credentials: 'same-origin'})).json();
    if (!s.available) { state.textContent = 'Setup is closed: an administrator already exists or no setup token is configured. · الإعداد مغلق.'; return; }
    state.textContent = 'No administrator exists yet. · لا يوجد مسؤول بعد.'; form.hidden = false;
  } catch { state.textContent = 'Could not check setup status.'; return; }
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(form).entries());
    const r = await fetch('/api/setup/admin', {method: 'POST', credentials: 'same-origin', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
    let d = {}; try { d = await r.json(); } catch {}
    if (r.ok) { form.hidden = true; out.textContent = 'Administrator created. Remove ADMIN_SETUP_TOKEN in the hosting dashboard, then sign in at /login. · تم الإنشاء.'; }
    else out.textContent = typeof d.detail === 'string' ? d.detail : 'Setup failed (' + r.status + ')';
  });
})();
