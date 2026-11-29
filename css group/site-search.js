/* Website search: header button (or press "/" or Ctrl+K). Searches every page and the news articles. */
(function () {
  var ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>';
  function norm(s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function docs() {
    var d = (window.SITE_SEARCH || []).map(function (x) { return { g: x.g, t: x.t, u: x.u, d: x.d, x: x.x }; });
    (window.NEWS || []).forEach(function (n) { d.push({ g: 'News', t: n.title, u: 'article.html?a=' + n.slug, d: n.summary || '', x: (n.body || '') + ' ' + (n.date || '') }); });
    d.forEach(function (x) { x.nt = norm(x.t); x.nd = norm(x.d); x.nx = norm(x.x); }); return d;
  }
  function search(q) {
    var toks = norm(q).split(/[^a-z0-9]+/).filter(function (t) { return t.length > 1; }); if (!toks.length) return [];
    var all = docs(), out = [];
    all.forEach(function (x) { var s = 0, hit = 0; toks.forEach(function (t) { var a = x.nt.indexOf(t) > -1, b = x.nd.indexOf(t) > -1, c = x.nx.indexOf(t) > -1; if (a || b || c) hit++; s += (a ? 8 : 0) + (b ? 3 : 0) + (c ? 1 + Math.min(3, (x.nx.split(t).length - 1) * .3) : 0); if (x.nt.indexOf(t) === 0) s += 3; }); if (hit === toks.length) out.push({ x: x, s: s }); });
    if (!out.length) all.forEach(function (x) { var s = 0; toks.forEach(function (t) { if (x.nt.indexOf(t) > -1) s += 6; if (x.nd.indexOf(t) > -1) s += 2; if (x.nx.indexOf(t) > -1) s += 1; }); if (s) out.push({ x: x, s: s * .5 }); });
    out.sort(function (a, b) { return b.s - a.s; }); return out.slice(0, 8).map(function (o) { return o.x; });
  }
  function snippet(x, toks) {
    var src = x.d || x.x || '', ns = norm(src), at = -1; for (var i = 0; i < toks.length; i++) { at = ns.indexOf(toks[i]); if (at > -1) break; }
    var body = x.x || x.d || '', nb = norm(body), p = -1; for (var j = 0; j < toks.length; j++) { p = nb.indexOf(toks[j]); if (p > -1) break; }
    var text = p > -1 ? body : src, pos = p > -1 ? p : Math.max(0, at); var from = Math.max(0, pos - 50), piece = text.substr(from, 150); if (from > 0) piece = '…' + piece; if (text.length > from + 150) piece += '…';
    var h = esc(piece); toks.forEach(function (t) { h = h.replace(new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig'), '<mark>$1</mark>'); }); return h;
  }
  var box, input, list, cur = -1, items = [];
  function build() {
    box = document.createElement('div'); box.className = 'sx'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', 'Search the website');
    box.innerHTML = '<div class="sx-scrim"></div><div class="sx-box"><div class="sx-in">' + ICON + '<input type="search" placeholder="Search services, news, careers, contact…" autocomplete="off" aria-label="Search"><button type="button" class="sx-x" aria-label="Close">Esc</button></div><div class="sx-list" role="listbox"></div><div class="sx-foot"><span>↑ ↓ to move</span><span>Enter to open</span><span>Esc to close</span></div></div>';
    document.body.appendChild(box); input = box.querySelector('input'); list = box.querySelector('.sx-list');
    box.querySelector('.sx-scrim').addEventListener('click', close); box.querySelector('.sx-x').addEventListener('click', close);
    input.addEventListener('input', render); list.addEventListener('click', function (e) { if (e.target.closest('a')) setTimeout(close, 30); });
    box.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.preventDefault(); close(); }
      else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (!items.length) return; cur = (cur + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length; mark(); }
      else if (e.key === 'Enter') { var a = items[cur >= 0 ? cur : 0]; if (a) { e.preventDefault(); a.click(); } }
    });
  }
  function mark() { items.forEach(function (a, i) { a.classList.toggle('cur', i === cur); if (i === cur) a.scrollIntoView({ block: 'nearest' }); }); }
  function render() {
    var q = input.value.trim(), toks = norm(q).split(/[^a-z0-9]+/).filter(function (t) { return t.length > 1; }), res;
    if (!toks.length) { res = (window.SITE_SEARCH || []).filter(function (x) { return /^(services|careers|contact|news|about)/.test(x.u); }).slice(0, 5); list.innerHTML = '<div class="sx-h">Popular</div>' + res.map(function (x) { return '<a class="sx-r" href="' + esc(x.u) + '"><b>' + esc(x.t) + '<em>' + esc(x.g) + '</em></b><span>' + esc((x.d || '').slice(0, 110)) + '</span></a>'; }).join(''); }
    else { res = search(q); list.innerHTML = res.length ? res.map(function (x) { return '<a class="sx-r" href="' + esc(x.u) + '"><b>' + esc(x.t) + '<em>' + esc(x.g) + '</em></b><span>' + snippet(x, toks) + '</span></a>'; }).join('') : '<div class="sx-empty">No results for “' + esc(q) + '”.<br>Try another word, or <a href="contact.html">contact us</a>.</div>'; }
    items = [].slice.call(list.querySelectorAll('a.sx-r')); cur = items.length && toks.length ? 0 : -1; mark();
  }
  function open() { if (!box) build(); box.classList.add('on'); document.body.classList.add('sx-open'); input.value = ''; render(); setTimeout(function () { input.focus(); }, 30); }
  function close() { if (box) { box.classList.remove('on'); document.body.classList.remove('sx-open'); } }
  function inject() {
    var a = document.querySelector('.hd-actions'); if (!a || a.querySelector('.sx-btn')) return;
    var b = document.createElement('button'); b.type = 'button'; b.className = 'sx-btn'; b.setAttribute('aria-label', 'Search'); b.title = 'Search (/)'; b.innerHTML = ICON; b.addEventListener('click', open); a.insertBefore(b, a.firstChild);
  }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && box && box.classList.contains('on')) { e.preventDefault(); close(); return; }
    var t = e.target, typing = t && (/^(input|textarea|select)$/i.test(t.tagName) || t.isContentEditable);
    if ((e.key === '/' && !typing && !e.ctrlKey && !e.metaKey) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k')) { e.preventDefault(); open(); }
  });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', inject); else inject();
  new MutationObserver(function () { inject(); }).observe(document.documentElement, { childList: true, subtree: true });
})();
