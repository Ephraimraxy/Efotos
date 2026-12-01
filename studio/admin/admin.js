/* tiny helpers for the admin panel (no inline scripts, so the strict Content-Security-Policy stays on) */
/* in-page confirmation dialog (replaces the browser's own pop-up) */
(function () {
  var box, titleEl, textEl, okBtn, noBtn, pending = null, lastFocus = null;
  function build() {
    box = document.createElement('div'); box.className = 'dlg'; box.hidden = true;
    box.innerHTML = '<div class="dlg-scrim"></div><div class="dlg-card" role="alertdialog" aria-modal="true" aria-labelledby="dlg-t" aria-describedby="dlg-x"><div class="dlg-ic" aria-hidden="true"></div><h3 id="dlg-t"></h3><p id="dlg-x"></p><div class="dlg-btns"><button type="button" class="btn ghost" data-no>Cancel</button><button type="button" class="btn" data-ok>Confirm</button></div></div>';
    document.body.appendChild(box); titleEl = box.querySelector('h3'); textEl = box.querySelector('p'); okBtn = box.querySelector('[data-ok]'); noBtn = box.querySelector('[data-no]');
    box.querySelector('.dlg-scrim').addEventListener('click', close); noBtn.addEventListener('click', close);
    okBtn.addEventListener('click', function () { var p = pending; close(true); if (p) { p.form.__ok = true; try { p.form.requestSubmit(p.submitter || undefined); } catch (err) { p.form.submit(); } } });
    document.addEventListener('keydown', function (e) {
      if (box.hidden) return; if (e.key === 'Escape') { e.preventDefault(); close(); }
      if (e.key === 'Tab') { var f = [noBtn, okBtn], i = f.indexOf(document.activeElement); e.preventDefault(); f[(i + (e.shiftKey ? -1 : 1) + 2) % 2].focus(); }
    });
  }
  function close(keep) { if (!box) return; box.hidden = true; document.body.classList.remove('dlg-open'); if (keep !== true) pending = null; if (lastFocus && lastFocus.focus) try { lastFocus.focus(); } catch (e) {} }
  function ask(form, submitter, msg) {
    if (!box) build(); pending = { form: form, submitter: submitter }; lastFocus = document.activeElement;
    var danger = /delete|remove|restrict|restore|permanently|cannot be undone|stop |disconnect|replace all/i.test(msg) || (submitter && /danger/.test(submitter.className));
    var label = (submitter && submitter.textContent.trim()) || 'Confirm';
    titleEl.textContent = danger ? 'Please confirm' : 'Are you sure?'; textEl.textContent = msg;
    okBtn.textContent = label.length > 28 ? 'Confirm' : label; okBtn.className = 'btn' + (danger ? ' dlg-danger' : '');
    box.querySelector('.dlg-ic').className = 'dlg-ic' + (danger ? ' danger' : ''); box.querySelector('.dlg-ic').textContent = danger ? '!' : '?';
    box.hidden = false; document.body.classList.add('dlg-open'); okBtn.focus();
  }
  document.addEventListener('submit', function (e) {
    var f = e.target, m = f.getAttribute && f.getAttribute('data-confirm'); if (!m) return;
    if (f.__ok) { f.__ok = false; return; }
    e.preventDefault(); ask(f, e.submitter || null, m);
  });
})();
document.addEventListener('change', function (e) {
  var t = e.target;
  if (t.type === 'file' && t.closest('.slot') && t.files && t.files[0] && /^image\//.test(t.files[0].type)) {
    var img = t.closest('.slot').querySelector('img'); if (img) img.src = URL.createObjectURL(t.files[0]);
  }
});

/* password generator + table filter (external file: the strict CSP forbids inline scripts) */
document.addEventListener('click', function (e) {
  var b = e.target.closest && e.target.closest('[data-gen]'); if (!b) return;
  var inp = b.parentNode.querySelector('input[name=pw], input[name=password]') || b.previousElementSibling; if (!inp) return;
  var chars = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789', a = new Uint32Array(18), out = '';
  (window.crypto || window.msCrypto).getRandomValues(a); for (var i = 0; i < a.length; i++) out += chars[a[i] % chars.length];
  inp.value = out; inp.type = 'text';
});
document.addEventListener('input', function (e) {
  var f = e.target.getAttribute && e.target.getAttribute('data-filter'); if (!f) return;
  var q = e.target.value.toLowerCase(); document.querySelectorAll(f + ' tbody tr').forEach(function (r) { r.style.display = r.textContent.toLowerCase().indexOf(q) > -1 ? '' : 'none'; });
});

/* eye icon on every password field (show / hide) */
(function () {
  var eye = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>';
  var eyeOff = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3l18 18"/><path d="M10.6 5.1A10.6 10.6 0 0 1 12 5c6.4 0 10 7 10 7a17 17 0 0 1-3.3 4.2M6.6 6.6C3.7 8.4 2 12 2 12s3.6 7 10 7c1.7 0 3.2-.4 4.5-1"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/></svg>';
  function wrap(inp) {
    if (inp.dataset.eye) return; inp.dataset.eye = '1';
    var w = document.createElement('span'); w.className = 'pwwrap'; inp.parentNode.insertBefore(w, inp); w.appendChild(inp);
    var b = document.createElement('button'); b.type = 'button'; b.className = 'eye'; b.setAttribute('aria-label', 'Show password'); b.title = 'Show / hide password'; b.innerHTML = eye; w.appendChild(b);
    b.addEventListener('click', function () { var show = inp.type === 'password'; inp.type = show ? 'text' : 'password'; b.innerHTML = show ? eyeOff : eye; b.setAttribute('aria-label', show ? 'Hide password' : 'Show password'); inp.focus(); });
  }
  function init() { Array.prototype.forEach.call(document.querySelectorAll('input[type=password]'), wrap); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();

/* admin search: type to search pages, news, texts, photos, messages, websites and email accounts */
(function () {
  var inp = document.getElementById('gsearch'); if (!inp) return; var res = inp.parentNode.querySelector('.gs-res'), t = null, cur = -1, items = [], seq = 0;
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function hide() { res.hidden = true; cur = -1; }
  function show(list, q) {
    var html = '', last = '';
    if (!list.length) html = '<div class="gs-none">No results for “' + esc(q) + '”.</div>';
    list.forEach(function (r) { if (r.g !== last) { html += '<div class="gs-g">' + esc(r.g) + '</div>'; last = r.g; } html += '<a class="gs-r" href="' + esc(r.u) + '"><b>' + esc(r.t) + '</b>' + (r.s ? '<span>' + esc(r.s) + '</span>' : '') + '</a>'; });
    res.innerHTML = html; res.hidden = false; items = [].slice.call(res.querySelectorAll('a.gs-r')); cur = items.length ? 0 : -1; mark();
  }
  function mark() { items.forEach(function (a, i) { a.classList.toggle('cur', i === cur); if (i === cur) a.scrollIntoView({ block: 'nearest' }); }); }
  inp.addEventListener('input', function () {
    var q = inp.value.trim(); clearTimeout(t); if (q.length < 2) { hide(); return; }
    t = setTimeout(function () { var my = ++seq; fetch('?page=search&q=' + encodeURIComponent(q), { credentials: 'same-origin', headers: { 'Accept': 'application/json' } }).then(function (r) { return r.json(); }).then(function (j) { if (my === seq) show(j.results || [], q); }).catch(function () { }); }, 180);
  });
  inp.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { if (!items.length) return; e.preventDefault(); cur = (cur + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length; mark(); }
    else if (e.key === 'Enter') { var a = items[cur]; if (a) { e.preventDefault(); location.href = a.getAttribute('href'); } }
    else if (e.key === 'Escape') { inp.value = ''; hide(); inp.blur(); }
  });
  document.addEventListener('click', function (e) { if (!e.target.closest('.gs')) hide(); });
  document.addEventListener('keydown', function (e) {
    var el = e.target, typing = el && (/^(input|textarea|select)$/i.test(el.tagName) || el.isContentEditable);
    if (((e.key === '/' && !typing) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k')) && !document.querySelector('.dlg:not([hidden])')) { e.preventDefault(); inp.focus(); inp.select(); }
  });
})();

/* live feedback: every save / upload / install / delete shows progress (and a clear error) instead of a silent wait */
(function () {
  var VERB = { site_live: 'Switching the website…', site_add: 'Uploading and adding the website…', site_replace: 'Uploading and replacing the files…', site_delete: 'Deleting the website…', site_register: 'Registering the website…', site_rename: 'Saving the name…', preview: 'Starting the preview…', preview_end: 'Ending the preview…',
    update_apply: 'Installing the update…', update_restore: 'Restoring the previous version…', email_add: 'Creating the email account…', email_delete: 'Deleting the email account…', email_pass: 'Changing the password…', email_quota: 'Updating the mailbox size…', email_login: 'Updating sign-in access…', email_incoming: 'Updating incoming mail…', email_connect: 'Connecting to cPanel…', email_disconnect: 'Disconnecting…',
    user_add: 'Creating the user…', user_delete: 'Removing the user…', maintenance: 'Changing the website mode…', logout: 'Signing out…', password: 'Changing your password…' };
  var AFTER = { update_apply: 'Checking the files, making a backup and installing…', site_add: 'Unpacking the website on the server…', site_replace: 'Unpacking the new files on the server…', update_restore: 'Putting the old files back…' };
  var SECRETS = ['password', 'password2', 'current', 'new', 'pw', 'cptoken'];
  var ov, titleEl, subEl, barEl, fillEl, pctEl, btnEl, icEl, timer = null, t0 = 0, xhrCur = null;
  function build() {
    ov = document.createElement('div'); ov.className = 'dlg live'; ov.hidden = true;
    ov.innerHTML = '<div class="dlg-scrim"></div><div class="dlg-card" role="alertdialog" aria-live="polite"><div class="dlg-ic spin" aria-hidden="true"></div><h3></h3><p class="lv-sub"></p><div class="lv-bar" hidden><i></i></div><div class="lv-pct" hidden></div><div class="dlg-btns"><button type="button" class="btn ghost" hidden>Cancel</button></div></div>';
    document.body.appendChild(ov); titleEl = ov.querySelector('h3'); subEl = ov.querySelector('.lv-sub'); barEl = ov.querySelector('.lv-bar'); fillEl = barEl.firstChild; pctEl = ov.querySelector('.lv-pct'); btnEl = ov.querySelector('.btn'); icEl = ov.querySelector('.dlg-ic');
  }
  function show(title, sub, mode) { if (!ov) build(); ov.hidden = false; document.body.classList.add('dlg-open'); titleEl.textContent = title; subEl.textContent = sub || ''; icEl.className = 'dlg-ic ' + (mode || 'spin'); icEl.textContent = mode === 'ok' ? '✓' : (mode === 'err' ? '!' : ''); }
  function hide() { if (ov) ov.hidden = true; document.body.classList.remove('dlg-open'); clearInterval(timer); }
  function fmt(b) { return b >= 1048576 ? (b / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round(b / 1024)) + ' KB'; }
  function fail(title, msg) { clearInterval(timer); show(title, msg, 'err'); barEl.hidden = true; pctEl.hidden = true; btnEl.hidden = false; btnEl.textContent = 'Close'; btnEl.onclick = hide; }
  function b64(v) { try { return 'b64:' + btoa(unescape(encodeURIComponent(v))); } catch (e) { return v; } }
  document.addEventListener('submit', function (e) {
    var f = e.target; if (e.defaultPrevented || !f || (f.method || '').toLowerCase() !== 'post' || f.hasAttribute('data-nolive')) return;
    var fd = new FormData(f), sub = e.submitter; if (sub && sub.name) fd.append(sub.name, sub.value);
    var act = fd.get('action') || (sub && sub.name === 'action' ? sub.value : '') || '', files = [], total = 0;
    f.querySelectorAll('input[type=file]').forEach(function (i) { if (i.files) for (var k = 0; k < i.files.length; k++) { files.push(i.files[k]); total += i.files[k].size; } });
    var lim = parseInt(document.body.getAttribute('data-limit') || '0', 10);
    e.preventDefault(); if (!ov) build();
    if (files.length && lim && total > lim) { fail('File is too big for this server', 'You chose ' + fmt(total) + ' but this server accepts up to ' + fmt(lim) + ' per upload. Raise the limit in cPanel → MultiPHP INI Editor (upload_max_filesize and post_max_size), or choose a smaller file.'); return; }
    SECRETS.forEach(function (k) { if (fd.has(k) && typeof fd.get(k) === 'string' && fd.get(k) !== '') fd.set(k, b64(fd.get(k))); }); fd.set('_enc', '1');
    var verb = VERB[act] || (files.length ? 'Uploading…' : 'Saving…');
    show(verb, files.length ? files.map(function (x) { return x.name; }).join(', ').slice(0, 80) + ' (' + fmt(total) + ')' : 'Please wait…', 'spin');
    barEl.hidden = !files.length; pctEl.hidden = !files.length; fillEl.style.width = '0%'; barEl.className = 'lv-bar'; btnEl.hidden = !files.length; btnEl.textContent = 'Cancel';
    t0 = Date.now(); clearInterval(timer); var phase = 'send';
    timer = setInterval(function () { var s = Math.round((Date.now() - t0) / 1000); if (phase === 'wait') subEl.textContent = (AFTER[act] || 'Saving on the server…') + ' ' + s + 's'; else if (!files.length) subEl.textContent = 'Please wait… ' + s + 's'; }, 500);
    var x = new XMLHttpRequest(); xhrCur = x; x.open('POST', f.getAttribute('action') || location.href); x.setRequestHeader('X-Requested-With', 'XMLHttpRequest'); x.setRequestHeader('Accept', 'application/json, text/html');
    btnEl.onclick = function () { x.abort(); hide(); };
    x.upload.onprogress = function (ev) { if (!ev.lengthComputable) return; var pc = Math.round(ev.loaded / ev.total * 100); fillEl.style.width = pc + '%'; pctEl.textContent = pc + '%  ·  ' + fmt(ev.loaded) + ' of ' + fmt(ev.total); };
    x.upload.onload = function () { phase = 'wait'; if (files.length) { fillEl.style.width = '100%'; barEl.className = 'lv-bar busy'; pctEl.textContent = 'Upload complete'; btnEl.hidden = true; } };
    x.onerror = function () { fail('Connection problem', 'The request did not reach the server (network error). Nothing was confirmed. Check your internet and try again.'); };
    x.ontimeout = x.onerror;
    x.onload = function () {
      clearInterval(timer); var ct = x.getResponseHeader('Content-Type') || '';
      if (x.status >= 200 && x.status < 300 && /json/.test(ct)) { var j = {}; try { j = JSON.parse(x.responseText); } catch (er) { } if (j.redirect) { show('Done', 'Loading the result…', 'ok'); barEl.hidden = true; pctEl.hidden = true; btnEl.hidden = true; setTimeout(function () { location.href = j.redirect; }, 350); return; } }
      if (x.status >= 200 && x.status < 300 && /html/.test(ct) && x.responseText.indexOf('<html') > -1) { document.open(); document.write(x.responseText); document.close(); return; }
      var code = x.status, why = code === 406 || code === 403 ? 'The hosting firewall refused this request (HTTP ' + code + ', "Not Acceptable"). This comes from the server\'s security filter, not from the admin. The change may not have been saved: check the list, then try again. Use Health check → Firewall test to find what is refused.' : code === 413 ? 'The file is larger than the server allows (HTTP 413). Raise the upload limit in cPanel → MultiPHP INI Editor, or choose a smaller file.' : code >= 500 ? 'The server had an error (HTTP ' + code + '). Nothing was confirmed. Open Health check, or try again in a minute.' : 'The server answered with HTTP ' + code + '. Nothing was confirmed.';
      var snip = (x.responseText || '').replace(/<style[\s\S]*?<\/style>/gi, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 140); fail('That did not go through', why + (snip ? '  [Server said: "' + snip + '" · ' + (x.getResponseHeader('Server') || 'server') + ']' : ''));
    };
    x.send(fd);
  });
})();

/* firewall self-test (Health check): sends harmless probes and reports which are refused */
(function () {
  var b = document.getElementById('fwtest'); if (!b) return; var out = document.getElementById('fwres');
  function enc(v) { return 'b64:' + btoa(v); }
  function csrf() { var i = document.querySelector('input[name=_t]'); return i ? i.value : ''; }
  var T = [
    ['Plain request', '?page=probe', { action: 'x' }],
    ['Request to the Users page', '?page=users', { action: 'x' }],
    ['…with a username field', '?page=users', { username: 'effy' }],
    ['…with a role field', '?page=users', { role: 'editor' }],
    ['…with a password (plain)', '?page=users', { password: 'Abc123xyz789' }],
    ['…with a password (encoded)', '?page=users', { password: enc('Abc123xyz789'), _enc: '1' }],
    ['…with the word user_add', '?page=users', { action: 'user_add' }],
    ['Full "add user" form (encoded password)', '?page=users', { action: 'user_add', username: 'effy', password: enc('Abc123xyz789'), role: 'editor', _enc: '1', _t: csrf() }],
    ['Same form, other field names', '?page=users', { a: 'user_add', u: 'effy', p: enc('Abc123xyz789'), r: 'editor', _enc: '1' }],
    ['Same form, different page name', '?page=people', { action: 'user_add', username: 'effy', password: enc('Abc123xyz789'), role: 'editor', _enc: '1' }],
    ['Password form on another page', '?page=account', { action: 'password', current: enc('Abc123xyz789'), new: enc('Abc123xyz7890'), _enc: '1' }]
  ];
  b.addEventListener('click', function () {
    b.disabled = true; out.innerHTML = '<p class="muted small">Testing…</p>'; var rows = '', i = 0;
    (function next() {
      if (i >= T.length) { out.innerHTML = '<table><tr><th>Test</th><th>Result</th></tr>' + rows + '</table><p class="muted small">Send a screenshot of this table. A red line is what the firewall refuses.</p>'; b.disabled = false; return; }
      var t = T[i++], body = new URLSearchParams(); body.set('_probe', '1'); Object.keys(t[2]).forEach(function (k) { body.set(k, t[2][k]); });
      fetch(t[1], { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'X-Requested-With': 'XMLHttpRequest' }, body: body.toString() })
        .then(function (r) { rows += '<tr><td>' + t[0] + '</td><td class="' + (r.status === 200 ? 'okc' : 'errc') + '">' + (r.status === 200 ? '✔ allowed' : '✖ refused (HTTP ' + r.status + ')') + '</td></tr>'; })
        .catch(function () { rows += '<tr><td>' + t[0] + '</td><td class="errc">✖ no answer</td></tr>'; }).then(next);
    })();
  });
})();

/* firewall test with the person's real values */
(function () {
  var b = document.getElementById('fwreal'); if (!b) return; var out = document.getElementById('fwres2');
  function enc(v) { try { return 'b64:' + btoa(unescape(encodeURIComponent(v))); } catch (e) { return v; } }
  b.addEventListener('click', function () {
    var u = document.getElementById('fwu').value, p = document.getElementById('fwp').value; if (!u && !p) { out.innerHTML = '<p class="errc small">Type the username and/or password first.</p>'; return; }
    var T = [['Username only', { username: u }], ['Password only (plain)', { password: p }], ['Password only (encoded)', { password: enc(p), _enc: '1' }], ['Username + password (encoded) + role', { action: 'user_add', username: u, password: enc(p), role: 'editor', _enc: '1' }], ['Username + password (plain) + role', { action: 'user_add', username: u, password: p, role: 'editor' }]];
    b.disabled = true; out.innerHTML = '<p class="muted small">Testing…</p>'; var rows = '', i = 0;
    (function next() {
      if (i >= T.length) { out.innerHTML = '<table><tr><th>Test (your values)</th><th>Result</th></tr>' + rows + '</table>'; b.disabled = false; return; }
      var t = T[i++], body = new URLSearchParams(); body.set('_probe', '1'); Object.keys(t[1]).forEach(function (k) { body.set(k, t[1][k]); });
      fetch('?page=users', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'X-Requested-With': 'XMLHttpRequest' }, body: body.toString() })
        .then(function (r) { rows += '<tr><td>' + t[0] + '</td><td class="' + (r.status === 200 ? 'okc' : 'errc') + '">' + (r.status === 200 ? '✔ allowed' : '✖ refused (HTTP ' + r.status + ')') + '</td></tr>'; })
        .catch(function () { rows += '<tr><td>' + t[0] + '</td><td class="errc">✖ no answer</td></tr>'; }).then(next);
    })();
  });
})();

/* real-save test: creates and removes a temporary user, shows what answers if it is refused */
(function () {
  var b = document.getElementById('fwlive'); if (!b) return; var out = document.getElementById('fwres3');
  function rnd(n) { var c = 'abcdefghijkmnpqrstuvwxyz23456789', a = new Uint32Array(n), o = ''; crypto.getRandomValues(a); for (var i = 0; i < n; i++) o += c[a[i] % c.length]; return o; }
  function csrf() { var i = document.querySelector('input[name=_t]'); return i ? i.value : ''; }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function post(kind, fields) {
    var body, hdr = { 'X-Requested-With': 'XMLHttpRequest' };
    if (kind === 'multipart') { body = new FormData(); Object.keys(fields).forEach(function (k) { body.append(k, fields[k]); }); } else { body = new URLSearchParams(fields).toString(); hdr['Content-Type'] = 'application/x-www-form-urlencoded'; }
    return fetch('?page=users', { method: 'POST', credentials: 'same-origin', headers: hdr, body: body }).then(function (r) { return r.text().then(function (t) { return { st: r.status, ct: r.headers.get('content-type') || '', srv: r.headers.get('server') || '', t: t }; }); }).catch(function () { return { st: 0, ct: '', srv: '', t: 'no answer' }; });
  }
  function line(label, r) { var ok = r.st === 200 && /json/.test(r.ct); return '<tr><td>' + esc(label) + '</td><td class="' + (ok ? 'okc' : 'errc') + '">' + (ok ? '✔ HTTP 200' : '✖ HTTP ' + r.st) + '</td><td class="small muted">' + esc(r.t.replace(/<style[\s\S]*?<\/style>/gi, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 110)) + (r.srv ? ' · ' + esc(r.srv) : '') + '</td></tr>'; }
  b.addEventListener('click', function () {
    b.disabled = true; out.innerHTML = '<p class="muted small">Testing…</p>'; var rows = '';
    function round(kind, done) {
      var u = 'fwtmp' + rnd(5), pw = rnd(18);
      post(kind, { action: 'user_add', username: u, password: 'b64:' + btoa(pw), role: 'editor', _enc: '1', _t: csrf() }).then(function (r) {
        rows += line('Add temporary user (' + kind + ')', r);
        if (r.st === 200) post(kind, { action: 'user_remove', username: u, _t: csrf() }).then(function (r2) { rows += line('Remove it again (' + kind + ')', r2); done(); }); else done();
      });
    }
    round('form', function () { round('multipart', function () { out.innerHTML = '<table><tr><th>Step</th><th>Result</th><th>Server answer</th></tr>' + rows + '</table><p class="muted small">Send a screenshot of this table.</p>'; b.disabled = false; }); });
  });
})();

/* Design page: colour pickers, presets and live preview (postMessage to the preview frame) */
(function () {
  var f = document.getElementById('dform'); if (!f) return; var pv = document.getElementById('pv');
  function val() {
    var d = {}; f.querySelectorAll('[data-h]').forEach(function (i) { if (/^#[0-9a-f]{6}$/i.test(i.value)) d[i.getAttribute('data-h')] = i.value; });
    f.querySelectorAll('[data-k]').forEach(function (i) { d[i.getAttribute('data-k')] = i.value; }); return d;
  }
  function send() { if (pv && pv.contentWindow) pv.contentWindow.postMessage({ type: 'studio-design', design: val() }, location.origin); }
  function setAll(d) {
    Object.keys(d).forEach(function (k) {
      var t = f.querySelector('[data-h="' + k + '"]'), c = f.querySelector('[data-c="' + k + '"]'), s = f.querySelector('[data-k="' + k + '"]');
      if (t) { t.value = d[k]; } if (c && /^#[0-9a-f]{6}$/i.test(d[k])) c.value = d[k]; if (s) s.value = d[k];
    }); send();
  }
  f.addEventListener('input', function (e) {
    var t = e.target;
    if (t.hasAttribute('data-c')) { var h = f.querySelector('[data-h="' + t.getAttribute('data-c') + '"]'); if (h) h.value = t.value; }
    if (t.hasAttribute('data-h') && /^#[0-9a-f]{6}$/i.test(t.value)) { var c = f.querySelector('[data-c="' + t.getAttribute('data-h') + '"]'); if (c) c.value = t.value; }
    send();
  });
  document.querySelectorAll('.preset').forEach(function (b) { b.addEventListener('click', function () { try { setAll(JSON.parse(b.getAttribute('data-preset'))); } catch (e) { } }); });
  if (pv) pv.addEventListener('load', send);
})();
