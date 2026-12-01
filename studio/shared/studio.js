/* Studio runtime. Applies the owner's choices (studio-config.js) on every page and after every in-place navigation:
   colours, fonts, shape, texts [data-t], section on/off [data-sec], logo, favicon, page title.
   The pages themselves already contain the default content, so the site also works without any configuration. */
(function () {
  var FONTS = { 'Poppins': 'Poppins:wght@400;500;600;700;800', 'Inter': 'Inter:wght@400;500;600;700;800', 'Montserrat': 'Montserrat:wght@400;500;600;700;800', 'Playfair Display': 'Playfair+Display:wght@400;500;600;700;800', 'DM Sans': 'DM+Sans:wght@400;500;700', 'Manrope': 'Manrope:wght@400;500;600;700;800', 'Space Grotesk': 'Space+Grotesk:wght@400;500;600;700', 'Rubik': 'Rubik:wght@400;500;600;700', 'Barlow': 'Barlow:wght@400;500;600;700;800', 'Barlow Condensed': 'Barlow+Condensed:wght@500;600;700;800', 'Oswald': 'Oswald:wght@400;500;600;700', 'Raleway': 'Raleway:wght@400;500;600;700;800', 'Nunito': 'Nunito:wght@400;600;700;800', 'Lora': 'Lora:wght@400;500;600;700', 'Merriweather': 'Merriweather:wght@400;700;900', 'Libre Baskerville': 'Libre+Baskerville:wght@400;700', 'Cormorant Garamond': 'Cormorant+Garamond:wght@500;600;700', 'Syne': 'Syne:wght@500;600;700;800', 'Outfit': 'Outfit:wght@400;500;600;700;800', 'Plus Jakarta Sans': 'Plus+Jakarta+Sans:wght@400;500;600;700;800', 'Urbanist': 'Urbanist:wght@400;500;600;700;800', 'Sora': 'Sora:wght@400;500;600;700;800', 'Work Sans': 'Work+Sans:wght@400;500;600;700;800', 'Bebas Neue': 'Bebas+Neue', 'Anton': 'Anton', 'Archivo Black': 'Archivo+Black', 'Fraunces': 'Fraunces:wght@500;600;700;800', 'Caveat': 'Caveat:wght@500;700', 'Quicksand': 'Quicksand:wght@500;600;700', 'Atkinson Hyperlegible': 'Atkinson+Hyperlegible:wght@400;700' };
  window.STUDIO_FONTS = Object.keys(FONTS);
  var S = window.STUDIO || {}, root = document.documentElement;
  function q(s, r) { return [].slice.call((r || document).querySelectorAll(s)); }
  function loadFont(name) { if (!name || !FONTS[name] || document.querySelector('link[data-sf="' + name + '"]')) return; var l = document.createElement('link'); l.rel = 'stylesheet'; l.setAttribute('data-sf', name); l.href = 'https://fonts.googleapis.com/css2?family=' + FONTS[name] + '&display=swap'; document.head.appendChild(l); }
  var VARS = { c1: '--c1', c2: '--c2', ink: '--ink', muted: '--muted', bg: '--bg', alt: '--alt', dark: '--dark' };
  var BTN = { solid: '8px', pill: '999px', square: '0px' };
  function lum(h) { h = String(h || '').replace('#', ''); if (h.length !== 6) return 0; var c = [0, 2, 4].map(function (i) { var v = parseInt(h.substr(i, 2), 16) / 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }); return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]; }
  function on(h) { return lum(h) > .42 ? '#10131a' : '#ffffff'; }
  function cr(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); }
  var cur = {};
  function accent(d) { Object.keys(d).forEach(function (k) { cur[k] = d[k]; }); var bg = cur.bg || '#ffffff', c2 = cur.c2 || '#000000', c1 = cur.c1 || '#000000'; root.style.setProperty('--ac', cr(c2, bg) >= 3 ? c2 : (cr(c1, bg) >= 3 ? c1 : (cur.ink || '#111111'))); }
  function design(d) {
    if (!d) return; var st = root.style; accent(d);
    if (d.bg || d.alt) { var bgc = d.bg || cur.bg || '#ffffff'; st.setProperty('--card', lum(bgc) < .2 ? (d.alt || cur.alt || '#16342d') : '#ffffff'); }
    if (d.c1) st.setProperty('--on1', on(d.c1)); if (d.c2) st.setProperty('--on2', on(d.c2));
    Object.keys(VARS).forEach(function (k) { if (d[k]) st.setProperty(VARS[k], d[k]); });
    if (d.radius != null && d.radius !== '') st.setProperty('--r', parseInt(d.radius, 10) + 'px');
    if (d.btn && BTN[d.btn] != null) st.setProperty('--rb', BTN[d.btn]);
    if (d.hf) { loadFont(d.hf); st.setProperty('--hf', "'" + d.hf + "',system-ui,sans-serif"); }
    if (d.bf) { loadFont(d.bf); st.setProperty('--bf', "'" + d.bf + "',system-ui,sans-serif"); }
  }
  function texts(rt) { var T = S.text || {}; q('[data-t]', rt).forEach(function (el) { var k = el.getAttribute('data-t'); if (T[k] != null && T[k] !== '') { el.textContent = T[k]; el.classList.add('custom'); } }); }
  function sections(rt) { var X = S.sections || {}; q('[data-sec]', rt).forEach(function (el) { el.hidden = X[el.getAttribute('data-sec')] === false; }); }
  function logo() {
    var L = S.logo || {}; q('[data-logo]').forEach(function (el) {
      if (L.src) { if (!el.querySelector('img.lg')) { var i = document.createElement('img'); i.className = 'lg'; i.alt = (S.text && S.text['brand_name']) || ''; i.src = L.src; el.insertBefore(i, el.firstChild); } el.classList.add('has-img'); }
      else el.classList.remove('has-img');
    });
  }
  function favicon() { if (!S.favicon) return; q('link[rel*=icon]').forEach(function (l) { var h = l.getAttribute('href') || ''; if (h.indexOf('?') < 0) l.setAttribute('href', h + '?v=' + S.favicon); }); }
  function seo() { if (S.seo && S.seo.desc) { var m = document.querySelector('meta[name=description]'); if (m) m.content = S.seo.desc; } }
  function all(rt) { texts(rt); sections(rt); logo(); }
  design(S.design); favicon(); seo(); all(document);
  document.addEventListener('DOMContentLoaded', function () { all(document); });
  var prev = window.SiteReinit; window.SiteReinit = function (rt) { if (prev) prev(rt); all(rt || document); };
  window.StudioApply = function (cfg) { S = cfg; design(cfg.design); all(document); };
  /* live preview from the admin (same address only) */
  window.addEventListener('message', function (e) { if (e.origin !== location.origin || !e.data || e.data.type !== 'studio-design') return; design(e.data.design); });
})();
