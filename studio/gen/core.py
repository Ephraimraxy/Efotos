"""Studio site generator: component library + site builder.
Every editable text carries data-t (key), every photo data-media (key), every optional section data-sec.
The admin panel reads those attributes straight from the pages, so a new site needs no extra configuration."""
import os, re, json, html, shutil, zipfile, hashlib, urllib.request, concurrent.futures as cf
from icons import ico
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SHARED = os.path.join(ROOT, 'shared'); ADMIN = os.path.join(ROOT, 'admin'); DIST = os.path.join(ROOT, 'dist'); CACHE = os.path.join(ROOT, 'cache')
def esc(s): return html.escape(str(s), quote=True)

# ---------- editable primitives ----------
def T(key, text, tag='span', label=None, cls='', attrs=''):
    c = f' class="{cls}"' if cls else ''
    return f'<{tag}{c} data-t="{key}" data-label="{esc(label or key.replace("_", " ").title())}" {attrs}>{esc(text)}</{tag}>'
def M(key, label, cls='', alt='', attrs=''):
    return f'<div class="ph {cls}" data-media="{key}" data-label="{esc(label)}" role="img" aria-label="{esc(alt or label)}" {attrs}></div>'
def sec(key, name, inner, cls='', fixed=False, wrap=True, attrs=''):
    f = ' data-fixed="1"' if fixed else ''
    body = f'<div class="wrap">{inner}</div>' if wrap else inner
    return f'<section class="sec {cls}" data-sec="{key}" data-secname="{esc(name)}"{f} {attrs}>{body}</section>'
def btn(key, text, href='contact.html', cls='', arrow=True, label=None):
    ex = ' data-site-href="phone:tel:"' if href == 'tel:' else ''
    return f'<a class="btn {cls}" href="{href}"{ex}>{T(key, text, "span", label or "Button text")}{"<i>→</i>" if arrow else ""}</a>'
def head(p, small, title, sub='', cls='', L=''):
    s = f'<small>{T(p+"_small", small, "span", L+" small heading")}</small>' if small else ''
    d = f'<p>{T(p+"_sub", sub, "span", L+" intro")}</p>' if sub else ''
    return f'<div class="sh {cls} reveal">{s}<h2>{T(p+"_title", title, "span", L+" heading")}</h2>{d}</div>'

# ---------- header / footer ----------
def logo(brand, icon_name='hardhat'):
    return f'<a href="index.html" class="logo" data-logo><i>{ico(icon_name, 22)}</i><span class="logo-txt">{T("brand_name", brand, "span", "Business name")}</span></a>'
def nav(items):
    def li(i):
        label, href = i[0], i[1]; subs = i[2] if len(i) > 2 else []
        if subs: return f'<li class="has-sub"><a href="{href}">{esc(label)}</a><ul class="sub">{"".join(li(s) for s in subs)}</ul></li>'
        return f'<li><a href="{href}">{esc(label)}</a></li>'
    return f'<nav class="nav" id="nav"><ul>{"".join(li(i) for i in items)}</ul></nav>'
BURGER = '<button class="burger" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>'
def header(brand, items, cta=('Get a quote', 'contact.html'), kind='classic', icon_name='hardhat', strip=True):
    lg = logo(brand, icon_name); ct = f'<a class="btn sm hd-cta" href="{cta[1]}">{T("hd_cta", cta[0], "span", "Header button")}</a>' if cta else ''
    tb = (f'<div class="tb"><div class="wrap"><span>{ico("phone",14)} <a data-site="phone" data-site-href="phone:tel:" href="tel:"></a></span><span class="tb-m">{ico("mail",14)} <a data-site="email" data-site-href="email:mailto:" href="mailto:"></a></span><span class="tb-h">{ico("clock",14)} <span data-site="hours"></span></span><span class="tb-s">{social()}</span></div></div>') if kind in ('strip', 'strip-dark') and strip else ''
    nv = nav(items)
    if cta: nv = nv.replace('</ul></nav>', f'<li class="navcta"><a class="btn sm" href="{cta[1]}">{T("hd_cta", cta[0], "span", "Header button")}</a></li></ul></nav>')
    return f'<header class="hd hv-{kind}" data-shared="1">{tb}<div class="wrap row">{lg}{nv}<div class="hd-actions">{ct}{BURGER}</div></div></header>'
def social(names=('facebook:fb', 'instagram:ig', 'twitter:tw', 'youtube:yt')):
    return ''.join(f'<a href="#" data-site-href="{n.split(":")[0]}:" aria-label="{n.split(":")[0]}" rel="noopener" target="_blank">{ico(n.split(":")[1], 16)}</a>' for n in names)
def footer(brand, blurb, cols, kind='cols', icon_name='hardhat', cta=None):
    cs = ''.join(f'<div class="fcol"><h4>{T(f"ft_c{i}", t, "span", f"Footer column {i+1} title")}</h4><ul>{"".join(f"<li><a href={chr(34)}{h}{chr(34)}>{esc(l)}</a></li>" for l, h in links)}</ul></div>' for i, (t, links) in enumerate(cols))
    top = f'<div class="ftcta"><div class="wrap"><h3>{T("ft_cta", cta[0], "span", "Footer banner text")}</h3>{btn("ft_cta_btn", cta[1], cta[2], "light", label="Footer banner button")}</div></div>' if cta else ''
    return f'<footer class="ft ft-{kind}" data-shared="1">{top}<div class="wrap"><div class="fgrid"><div class="fabout">{logo(brand, icon_name)}<p>{T("ft_blurb", blurb, "span", "Footer description")}</p><div class="soc">{social()}</div></div>{cs}<div class="fcol fct"><h4>{T("ft_contact", "Contact", "span", "Footer contact title")}</h4><ul><li>{ico("pin",15)} <span data-site="address"></span></li><li>{ico("phone",15)} <a data-site="phone" data-site-href="phone:tel:" href="tel:"></a></li><li>{ico("mail",15)} <a data-site="email" data-site-href="email:mailto:" href="mailto:"></a></li><li>{ico("clock",15)} <span data-site="hours"></span></li></ul></div></div><div class="fbot"><span>© <span data-year></span> <span data-site="name"></span>. {T("ft_rights", "All rights reserved.", "span", "Copyright text")}</span><span>{T("ft_note", "Sample photos from Pexels. Replace them in the admin.", "span", "Footer small note")}</span></div></div></footer>'

# ---------- heroes ----------
def _btns(p, bs, L):
    return ''.join(btn(f'{p}_b{i}', t, h, c, label=f'{L} button {i+1}') for i, (t, h, c) in enumerate(bs))
def hero(kind, p='hero', pre='', title='', text='', btns=(), img='hero', stats=(), extra='', L='Hero'):
    pre_h = f'<span class="pre">{T(p+"_pre", pre, "span", L+" small label")}</span>' if pre else ''
    st = ''.join(f'<div><b data-count="{n}" data-suffix="{suf}">0</b><span>{T(f"{p}_s{i}", lab, "span", f"{L} stat {i+1} label")}</span></div>' for i, (n, suf, lab) in enumerate(stats))
    stats_h = f'<div class="hstats">{st}</div>' if st else ''
    txt = f'<div class="htx">{pre_h}<h1>{T(p+"_title", title, "span", L+" heading")}</h1><p>{T(p+"_text", text, "span", L+" paragraph")}</p><div class="hbt">{_btns(p, btns, L)}</div>{stats_h if kind in ("split","center") else ""}</div>'
    pic = M(img, L + ' photo', 'himg')
    if kind == 'split': inner = f'<div class="wrap hgrid">{txt}<div class="hpic">{pic}{extra}</div></div>'
    elif kind == 'full': inner = f'{pic}<div class="wrap hgrid">{txt}{extra}</div>'
    elif kind == 'center': inner = f'<div class="wrap">{txt}</div><div class="wrap hpicw">{pic}</div>'
    elif kind == 'angle': inner = f'<div class="hangle"><div class="wrap hgrid">{txt}</div></div><div class="hang-pic">{pic}</div>{extra}'
    else: inner = f'{pic}<div class="wrap hgrid">{txt}{extra}</div>'
    return f'<section class="hero h-{kind}" data-sec="{p}" data-secname="{esc(L)}" data-fixed="1">{inner}</section>'
def page_title(p, title, sub, img=None, crumbs='Home'):
    bg = M(img, 'Page banner photo', 'ptimg') if img else ''
    return f'<section class="pt" data-sec="{p}" data-secname="Page banner" data-fixed="1">{bg}<div class="wrap"><h1>{T(p+"_title", title, "span", "Page heading")}</h1><p>{T(p+"_sub", sub, "span", "Page intro")}</p></div></section>'

# ---------- sections ----------
def features(p, name, items, small='', title='', sub='', cols=4, kind='card', L=None):
    L = L or name
    cs = ''.join(f'<div class="fcard reveal"><span class="ic">{ico(ic, 26)}</span><h3>{T(f"{p}_{i}_t", t, "span", f"{L} {i+1} title")}</h3><p>{T(f"{p}_{i}_d", d, "span", f"{L} {i+1} text")}</p></div>' for i, (ic, t, d) in enumerate(items))
    return sec(p, name, (head(p, small, title, sub, L=L) if title else '') + f'<div class="fg c{cols} fk-{kind}">{cs}</div>')
def about(p, name, small, title, text, checks, img, img2=None, badge=None, btnx=None, flip=False, L='About', extra=''):
    ck = ''.join(f'<li>{ico("check", 16)}{T(f"{p}_c{i}", c, "span", f"{L} point {i+1}")}</li>' for i, c in enumerate(checks))
    bd = f'<div class="abb"><b data-count="{badge[0]}" data-suffix="{badge[1]}">0</b><span>{T(p+"_badge", badge[2], "span", L+" badge text")}</span></div>' if badge else ''
    im2 = M(img2, L + ' second photo', 'abimg2') if img2 else ''
    b = btn(p + '_btn', btnx[0], btnx[1], 'c1', label=L + ' button') if btnx else ''
    pic = f'<div class="abpic reveal">{M(img, L + " photo", "abimg")}{im2}{bd}</div>'
    tx = f'<div class="abtx reveal"><small>{T(p+"_small", small, "span", L+" small heading")}</small><h2>{T(p+"_title", title, "span", L+" heading")}</h2><p class="lead">{T(p+"_text", text, "span", L+" paragraph")}</p><ul class="checks">{ck}</ul>{extra}{b}</div>'
    return sec(p, name, f'<div class="split ab{" flip" if flip else ""}">{pic}{tx}</div>')
def cards_img(p, name, items, small='', title='', sub='', cols=3, kind='cardimg', L=None, more='Read more'):
    """items: (media_key, title, text, href)"""
    L = L or name
    cs = ''.join(f'<a class="svc reveal" href="{h}">{M(k, f"{L} {i+1} photo", "svcimg")}<div class="svcb"><h3>{T(f"{p}_{i}_t", t, "span", f"{L} {i+1} title")}</h3><p>{T(f"{p}_{i}_d", d, "span", f"{L} {i+1} text")}</p><span class="more">{T(p+"_more", more, "span", L+" link text")} <i>→</i></span></div></a>' for i, (k, t, d, h) in enumerate(items))
    return sec(p, name, (head(p, small, title, sub, L=L) if title else '') + f'<div class="sg c{cols} sk-{kind}">{cs}</div>')
def stats_band(p, name, items, cls='', L='Stats'):
    cs = ''.join(f'<div class="stt"><b data-count="{n}" data-suffix="{s}">0</b><span>{T(f"{p}_{i}", lab, "span", f"{L} {i+1} label")}</span></div>' for i, (n, s, lab) in enumerate(items))
    return sec(p, name, f'<div class="stats {cls}">{cs}</div>', 'sm statsec')
def steps(p, name, items, small='', title='', sub='', L='Steps'):
    cs = ''.join(f'<div class="stp reveal"><span class="num">{i+1:02d}</span><h3>{T(f"{p}_{i}_t", t, "span", f"{L} {i+1} title")}</h3><p>{T(f"{p}_{i}_d", d, "span", f"{L} {i+1} text")}</p></div>' for i, (t, d) in enumerate(items))
    return sec(p, name, head(p, small, title, sub, L=L) + f'<div class="stps c{len(items)}">{cs}</div>', 'alt')
def projects(p, name, items, cats, small='', title='', sub='', L='Projects'):
    """items: (media_key, title, category_id, place)"""
    chips = '<div class="chips"><button class="on" data-filter="all">All</button>' + ''.join(f'<button data-filter="{c}">{esc(n)}</button>' for c, n in cats) + '</div>'
    cs = ''.join(f'<div class="pji reveal" data-cat="{c}">{M(k, f"{L} {i+1} photo", "pjimg")}<div class="pjo"><h3>{T(f"{p}_{i}_t", t, "span", f"{L} {i+1} title")}</h3><span>{T(f"{p}_{i}_p", pl, "span", f"{L} {i+1} location")}</span></div></div>' for i, (k, t, c, pl) in enumerate(items))
    return sec(p, name, head(p, small, title, sub, L=L) + f'<div data-filters>{chips}<div class="pjg">{cs}</div></div>')
def testimonials(p, name, items, small='', title='', sub='', L='Testimonial', cls=''):
    """items: (quote, who, role, avatar_key)"""
    cs = ''.join(f'<figure class="tm reveal"><div class="stars">★★★★★</div><blockquote>“{T(f"{p}_{i}_q", q, "span", f"{L} {i+1} quote")}”</blockquote><figcaption>{M(a, f"{L} {i+1} photo", "tmav") if a else ""}<div><b>{T(f"{p}_{i}_n", n, "span", f"{L} {i+1} name")}</b><span>{T(f"{p}_{i}_r", r, "span", f"{L} {i+1} role")}</span></div></figcaption></figure>' for i, (q, n, r, a) in enumerate(items))
    return sec(p, name, head(p, small, title, sub, L=L) + f'<div class="tms c{min(3, len(items))}">{cs}</div>', cls)
def team(p, name, items, small='', title='', sub='', L='Team'):
    cs = ''.join(f'<div class="tmb reveal">{M(k, f"{L} {i+1} photo", "tmbimg")}<h3>{T(f"{p}_{i}_n", n, "span", f"{L} {i+1} name")}</h3><span>{T(f"{p}_{i}_r", r, "span", f"{L} {i+1} role")}</span></div>' for i, (k, n, r) in enumerate(items))
    return sec(p, name, head(p, small, title, sub, L=L) + f'<div class="tmbs c{len(items)}">{cs}</div>')
def faq(p, name, items, small='', title='', sub='', L='Question'):
    a = '<div class="acc" data-one>' + ''.join(f'<details{" open" if i == 0 else ""}><summary>{T(f"{p}_{i}_q", q, "span", f"{L} {i+1}")}</summary><p>{T(f"{p}_{i}_a", ans, "span", f"{L} {i+1} answer")}</p></details>' for i, (q, ans) in enumerate(items)) + '</div>'
    return sec(p, name, head(p, small, title, sub, L=L) + f'<div class="faqw">{a}</div>')
def cta(p, name, title, text, b1, b2=None, img=None, L='Call to action'):
    bg = M(img, L + ' background photo', 'ctaimg') if img else ''
    bs = btn(p + '_b1', b1[0], b1[1], 'light', label=L + ' button') + (btn(p + '_b2', b2[0], b2[1], 'line light', label=L + ' second button') if b2 else '')
    return sec(p, name, f'<div class="ctab reveal">{bg}<div class="ctain"><h2>{T(p+"_title", title, "span", L+" heading")}</h2><p>{T(p+"_text", text, "span", L+" text")}</p><div class="hbt">{bs}</div></div></div>', 'ctasec')
def pricing(p, name, plans, small='', title='', sub='', L='Plan'):
    """plans: (name, price, per, features[], featured)"""
    cs = ''.join(f'<div class="prc reveal{" ft" if f else ""}"><h3>{T(f"{p}_{i}_n", n, "span", f"{L} {i+1} name")}</h3><div class="pr"><b>{T(f"{p}_{i}_p", pr, "span", f"{L} {i+1} price")}</b><span>{T(f"{p}_{i}_u", per, "span", f"{L} {i+1} period")}</span></div><ul>{"".join(f"<li>{ico(chr(99)+chr(104)+chr(101)+chr(99)+chr(107),15)}{T(f'{p}_{i}_f{j}', x, 'span', f'{L} {i+1} feature {j+1}')}</li>" for j, x in enumerate(fs))}</ul>{btn(f"{p}_{i}_b", "Choose plan", "contact.html", "c1" if not f else "light", label=f"{L} {i+1} button")}</div>' for i, (n, pr, per, fs, f) in enumerate(plans))
    return sec(p, name, head(p, small, title, sub, L=L) + f'<div class="prcs c{len(plans)}">{cs}</div>', 'alt')
def bars(p, items, L='Skill'):
    return '<div class="bars">' + ''.join(f'<div class="bar"><div><span>{T(f"{p}_{i}", n, "span", f"{L} {i+1} name")}</span><b>{v}%</b></div><i style="--p:{v}"></i></div>' for i, (n, v) in enumerate(items)) + '</div>'
def logos(p, name, names, title='Trusted by', L='Partner'):
    cs = ''.join(f'<span>{T(f"{p}_{i}", n, "span", f"{L} {i+1} name")}</span>' for i, n in enumerate(names))
    return sec(p, name, f'<p class="lgt">{T(p+"_title", title, "span", L+" heading")}</p><div class="lgs">{cs}</div>', 'sm lgsec')
def form_html(kind, fields, btnt='Send message', success='Thank you! We will get back to you shortly.'):
    out = ''; i = 0
    while i < len(fields):
        f = fields[i]
        if i + 1 < len(fields) and f[1] != 'textarea' and fields[i + 1][1] != 'textarea' and f[1] != 'select' and fields[i + 1][1] != 'select': out += f'<div class="row2">{_fld(f)}{_fld(fields[i+1])}</div>'; i += 2
        else: out += _fld(f); i += 1
    return f'<form class="f" data-form="{kind}" data-success="{esc(success)}" novalidate><input class="hp" name="website" tabindex="-1" autocomplete="off">{out}<button class="btn c1" type="submit"><span>{esc(btnt)}</span><i>→</i></button><p class="form-msg"></p></form>'
def _fld(f):
    name, typ, label = f[0], f[1], f[2]; req = ' required' if (len(f) > 3 and f[3]) else ''
    if typ == 'textarea': return f'<label>{esc(label)}<textarea name="{name}" rows="4"{req}></textarea></label>'
    if typ == 'select': return f'<label>{esc(label)}<select name="{name}">' + ''.join(f'<option>{esc(o)}</option>' for o in f[4]) + '</select></label>'
    return f'<label>{esc(label)}<input name="{name}" type="{typ}"{req}></label>'
def contact_block(p, name, title, sub, fields, kind='contact', form_title='Send us a message', info_title='Get in touch', map_ll=None):
    mp = ''
    if map_ll: lat, lon = map_ll; d = .03; mp = f'<iframe class="map" title="Map" loading="lazy" src="https://www.openstreetmap.org/export/embed.html?bbox={lon-d}%2C{lat-d/1.6}%2C{lon+d}%2C{lat+d/1.6}&amp;layer=mapnik&amp;marker={lat}%2C{lon}"></iframe>'
    info = f'<div class="cinfo"><h3>{T(p+"_it", info_title, "span", "Contact info heading")}</h3><ul><li><span class="ic">{ico("pin",20)}</span><div><b>{T(p+"_a", "Address", "span", "Address label")}</b><span data-site="address"></span></div></li><li><span class="ic">{ico("phone",20)}</span><div><b>{T(p+"_p", "Phone", "span", "Phone label")}</b><a data-site="phone" data-site-href="phone:tel:" href="tel:"></a></div></li><li><span class="ic">{ico("mail",20)}</span><div><b>{T(p+"_e", "Email", "span", "Email label")}</b><a data-site="email" data-site-href="email:mailto:" href="mailto:"></a></div></li><li><span class="ic">{ico("clock",20)}</span><div><b>{T(p+"_h", "Opening hours", "span", "Hours label")}</b><span data-site="hours"></span></div></li></ul><div class="soc">{social()}</div></div>'
    fm = f'<div class="cform"><h3>{T(p+"_ft", form_title, "span", "Form heading")}</h3>{form_html(kind, fields)}</div>'
    return sec(p, name, head(p, '', title, sub, L='Contact') + f'<div class="cgrid reveal">{fm}{info}</div>' + (f'<div class="mapw reveal">{mp}</div>' if mp else ''))
def newsletter(p, name, title, text):
    return sec(p, name, f'<div class="nl reveal"><div><h3>{T(p+"_title", title, "span", "Newsletter heading")}</h3><p>{T(p+"_text", text, "span", "Newsletter text")}</p></div>{form_html("newsletter", [("email", "email", "Your email", True)], "Subscribe", "Subscribed! Thank you.")}</div>', 'sm')
def richtext_section(p, name, title, paras, L='Text'):
    return sec(p, name, f'<div class="prose reveal"><h2>{T(p+"_title", title, "span", L+" heading")}</h2>' + ''.join(f'<p>{T(f"{p}_{i}", t, "span", f"{L} paragraph {i+1}")}</p>' for i, t in enumerate(paras)) + '</div>')

# ---------- palette bank for the one-click styles in the admin ----------
BANK = [
 ('Ocean', dict(c1='#0b5cab', c2='#f59e0b', dark='#0b1f3a', ink='#0f1a2b', muted='#5b6b80', bg='#ffffff', alt='#f1f6fc')),
 ('Forest', dict(c1='#15803d', c2='#eab308', dark='#0f2a1a', ink='#14231a', muted='#5a6b60', bg='#ffffff', alt='#f0f7f2')),
 ('Sunset', dict(c1='#e8590c', c2='#f59f00', dark='#2b1a14', ink='#2a1d16', muted='#7a6558', bg='#fffaf5', alt='#fdf0e4')),
 ('Royal', dict(c1='#5b34d6', c2='#f43f5e', dark='#17123a', ink='#1a1738', muted='#68648a', bg='#ffffff', alt='#f3f1fd')),
 ('Slate', dict(c1='#334155', c2='#f97316', dark='#0f172a', ink='#0f172a', muted='#64748b', bg='#ffffff', alt='#f1f5f9')),
 ('Rose', dict(c1='#be185d', c2='#fb923c', dark='#2a0f1d', ink='#2a1520', muted='#7d6070', bg='#fffafc', alt='#fdeff5')),
 ('Teal', dict(c1='#0f766e', c2='#f59e0b', dark='#08302c', ink='#102724', muted='#587672', bg='#ffffff', alt='#eef8f6')),
 ('Mono', dict(c1='#111111', c2='#e11d48', dark='#0a0a0a', ink='#111111', muted='#666666', bg='#ffffff', alt='#f5f5f5')),
]
PRESET_FONTS = [('Poppins', 'Inter'), ('Montserrat', 'Inter'), ('Playfair Display', 'DM Sans'), ('Outfit', 'Inter'), ('Space Grotesk', 'DM Sans'), ('Fraunces', 'Manrope'), ('Barlow Condensed', 'Barlow'), ('Plus Jakarta Sans', 'Inter')]

# ---------- site builder ----------
class Site:
    def __init__(s, slug, brand, cat, design, fonts, icon='hardhat', hd='classic', data_attrs=None, site=None, fx=None, desc=''):
        s.slug, s.brand, s.cat = slug, brand, cat; s.design = dict(design); s.design.update(hf=fonts[0], bf=fonts[1]); s.design.setdefault('radius', '14'); s.design.setdefault('btn', 'pill')
        s.pages = {}; s.media = {}; s.jobs = []; s.icon = icon; s.hd = hd; s.attrs = data_attrs or {}; s.desc = desc
        s.site = dict(name=brand, phone='+1 555 010 2030', email=f'hello@{slug}.example', address='12 Market Street, Sample City', hours='Mon–Sat: 8:00 AM – 6:00 PM', whatsapp='', facebook='#', instagram='#', twitter='#', youtube='#', linkedin='#')
        s.site.update(site or {}); s.fx = fx or {'reveal': 'up', 'page': 'fade'}; s.header_html = ''; s.footer_html = ''
    def photo(s, key, pid, w=1400, h=None, alt='', pos='center'):
        fn = f'images/{key}.jpg'; s.jobs.append((pid, w, h, fn)); s.media[key] = dict(src=fn, alt=alt or key.replace('_', ' '), pos=pos); return key
    def page(s, fname, title, desc, body, body_attrs=''): s.pages[fname] = (title, desc, body, body_attrs)
    def presets(s):
        out = [dict(name='Original', design=dict(s.design))]
        for i, (n, c) in enumerate(BANK):
            if len(out) >= 6: break
            if c['c1'].lower() == s.design.get('c1', '').lower(): continue
            f = PRESET_FONTS[(i + hash(s.slug)) % len(PRESET_FONTS)] if False else PRESET_FONTS[i % len(PRESET_FONTS)]
            d = dict(c); d.update(hf=f[0], bf=f[1], radius=s.design['radius'], btn=s.design['btn']); out.append(dict(name=n, design=d))
        return out
    def _fetch(s, job):
        pid, w, h, fn = job; os.makedirs(CACHE, exist_ok=True); ck = os.path.join(CACHE, f'{pid}_{w}_{h or 0}.jpg')
        if not (os.path.exists(ck) and os.path.getsize(ck) > (1500 if w <= 400 else 6000)):
            url = f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w={w}' + (f'&h={h}&fit=crop' if h else '')
            err = 'too small'
            for t in range(3):
                try:
                    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}); d = urllib.request.urlopen(req, timeout=40).read()
                    if len(d) > (1500 if w <= 400 else 6000): open(ck, 'wb').write(d); break
                except Exception as e: err = e
            else: raise RuntimeError(f'photo {pid} failed: {err}')
        return ck, fn
    def build(s):
        d = os.path.join(DIST, s.slug); shutil.rmtree(d, ignore_errors=True); os.makedirs(d + '/images', exist_ok=True)
        with cf.ThreadPoolExecutor(8) as ex:
            for ck, fn in ex.map(s._fetch, s.jobs): shutil.copy(ck, os.path.join(d, fn))
        for f in ('base.css', 'components.css', 'studio.css', 'engine.js', 'fx.js', 'fx.css', 'fx-pack.js', 'fx-pack.css', 'fx-pack2.js', 'fx-pack2.css', 'pjax.js', 'studio.js'): shutil.copy(os.path.join(SHARED, f), d)
        c = s.design
        def _on(h):
            h = h.lstrip('#'); v = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]; v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]; return '#10131a' if .2126 * v[0] + .7152 * v[1] + .0722 * v[2] > .42 else '#ffffff'
        def _lum(h):
            h = h.lstrip('#'); v = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]; v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]; return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
        def _cr(a, b): x, y = _lum(a), _lum(b); return (max(x, y) + .05) / (min(x, y) + .05)
        _ac = c['c2'] if _cr(c['c2'], c['bg']) >= 3 else (c['c1'] if _cr(c['c1'], c['bg']) >= 3 else c['ink'])
        theme = f":root{{--card:{c['alt'] if _lum(c['bg']) < .2 else '#ffffff'};--ac:{_ac};--on1:{_on(c['c1'])};--on2:{_on(c['c2'])};--c1:{c['c1']};--c2:{c['c2']};--dark:{c['dark']};--ink:{c['ink']};--muted:{c['muted']};--bg:{c['bg']};--alt:{c['alt']};--hf:'{c['hf']}',system-ui,sans-serif;--bf:'{c['bf']}',system-ui,sans-serif;--r:{c['radius']}px;--rb:{ {'pill':'999px','solid':'8px','square':'0px'}[c['btn']] }}}\n" + s.attrs.get('css', '')
        open(d + '/theme.css', 'w').write(theme)
        fonts = sorted({c['hf'], c['bf']}); furl = 'https://fonts.googleapis.com/css2?' + '&'.join('family=' + f.replace(' ', '+') + ':wght@400;500;600;700;800' for f in fonts) + '&display=swap'
        body_attr = f' data-hd="{s.hd}"'
        for fn, (title, desc, body, battr) in s.pages.items():
            doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="{c['dark']}">
<link rel="icon" href="favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png"><link rel="icon" type="image/png" sizes="16x16" href="favicon-16x16.png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{furl}" rel="stylesheet">
<link rel="stylesheet" href="base.css"><link rel="stylesheet" href="components.css"><link rel="stylesheet" href="studio.css"><link rel="stylesheet" href="theme.css"><link rel="stylesheet" href="fx.css"><link rel="stylesheet" href="fx-pack.css"><link rel="stylesheet" href="fx-pack2.css">
</head>
<body{body_attr} {battr}>
{s.header_html}
<main>
{body}
</main>
{s.footer_html}
<script src="config.js"></script>
<script src="studio-config.js"></script>
<script src="engine.js"></script>
<script src="fx.js"></script>
<script src="fx-pack.js"></script>
<script src="fx-pack2.js"></script>
<script src="studio.js"></script>
<script src="pjax.js"></script>
</body>
</html>
'''
            open(os.path.join(d, fn), 'w').write(doc)
        # contact details / media defaults, editable later in the admin
        cfg = '/* Generated defaults. After the admin is set up, this file is rewritten by the admin. */\nwindow.SITE = ' + json.dumps(dict(s.site, formEndpoint='forms.php'), indent=2) + ';\nwindow.FX = ' + json.dumps(s.fx) + ';\nwindow.MEDIA = ' + json.dumps(s.media, indent=2) + ';\nwindow.VIDEOS = {};\n'
        open(d + '/config.js', 'w').write(cfg); open(d + '/studio-config.js', 'w').write('window.STUDIO = {};\n')
        # admin
        ad = d + '/admin'; os.makedirs(ad + '/data', exist_ok=True)
        for f in ('index.php', 'lib.php', 'lib_base.php', 'admin.css', 'admin.js', 'VERSION'): shutil.copy(os.path.join(ADMIN, f), ad)
        json.dump(dict(brand=s.brand, site=s.site, fx=s.fx, media=s.media, videos={}, design=s.design, presets=s.presets()), open(ad + '/defaults.json', 'w'), indent=1)
        open(ad + '/data/.htaccess', 'w').write('Require all denied\n<IfModule !mod_authz_core.c>\n  Order allow,deny\n  Deny from all\n</IfModule>\n')
        open(ad + '/data/index.html', 'w').write('')
        open(ad + '/data/config.php', 'w').write("<?php return ['timezone' => 'UTC', 'max_image_px' => 2000];\n")
        open(ad + '/.htaccess', 'w').write('Options -Indexes\nDirectoryIndex index.php\n<FilesMatch "^(lib|lib_base)\\.php$|\\.(json|log|jsonl|key)$|^VERSION$">\n  Require all denied\n</FilesMatch>\n')
        open(ad + '/index.html', 'w').write('<meta http-equiv="refresh" content="0;url=index.php">')
        shutil.copy(os.path.join(HERE, 'forms_template.php'), d + '/forms.php')
        open(d + '/.htaccess', 'w').write(HTACCESS)
        os.makedirs(d + '/images/uploads', exist_ok=True); open(d + '/images/uploads/index.html', 'w').write('')
        make_default_favicons(d, s.brand, c['c1'])
        open(d + '/README.md', 'w').write(README.format(brand=s.brand, slug=s.slug))
        return d
    def zip(s):
        d = os.path.join(DIST, s.slug); z = os.path.join(DIST, s.slug + '.zip')
        if os.path.exists(z): os.remove(z)
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
            for r, _, fs in os.walk(d):
                for f in fs:
                    p = os.path.join(r, f); zf.write(p, os.path.join(s.slug, os.path.relpath(p, d)))
        return z

HTACCESS = '''# Website settings (Apache / LiteSpeed / cPanel)
Options -Indexes
DirectoryIndex index.html
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteCond %{HTTP:X-Forwarded-Proto} !https
RewriteCond %{HTTP_HOST} !^(localhost|127\\.)
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml
</IfModule>
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType text/css "access plus 1 week"
  ExpiresByType application/javascript "access plus 1 week"
  ExpiresByType image/jpeg "access plus 1 month"
  ExpiresByType image/png "access plus 1 month"
  ExpiresByType text/html "access plus 0 seconds"
</IfModule>
<FilesMatch "^(config|studio-config)\\.js$">
  <IfModule mod_headers.c>
    Header set Cache-Control "no-cache"
  </IfModule>
</FilesMatch>
ErrorDocument 404 /index.html
'''
README = '''# {brand} – customisable website template

## Install (about 5 minutes, no coding)
1. In cPanel open **File Manager** → `public_html` (or the folder of your domain) → **Upload** `{slug}.zip` → right-click → **Extract**.
   Move the files out of the `{slug}` folder so `index.html` sits directly in `public_html`.
2. Open `https://your-domain/admin/`. The first time, open **File Manager → admin/data/setup.key**, copy the text, paste it on the page and create your owner account.
3. Open **Health check** in the admin: everything should be green.

## What you can change in the admin (no code)
Colours, fonts and shape with a live preview · logo and favicon (icons are generated for you) · every text · every photo · show/hide sections · phone, email, address and social links · form messages inbox.

## Notes
* Needs PHP 8.0+ with the `gd` and `dom` extensions (standard on cPanel).
* Photos are free-licence samples from Pexels; replace them with your own before launching a business site.
* Contact forms are saved in the admin (Form messages) and emailed to the address in Contact details.
'''
def make_default_favicons(d, brand, color):
    from PIL import Image, ImageDraw, ImageFont
    S = 512; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); dr.rounded_rectangle((0, 0, S - 1, S - 1), radius=110, fill=color)
    try: f = ImageFont.truetype('DejaVuSans-Bold.ttf', 300)
    except Exception: f = ImageFont.load_default(size=300)
    ch = (brand.strip()[:1] or 'S').upper(); bb = dr.textbbox((0, 0), ch, font=f); dr.text(((S - (bb[2] - bb[0])) / 2 - bb[0], (S - (bb[3] - bb[1])) / 2 - bb[1]), ch, font=f, fill='white')
    for n, sz in (('favicon-16x16.png', 16), ('favicon-32x32.png', 32), ('favicon-48x48.png', 48), ('icon-192.png', 192), ('icon-512.png', 512)): im.resize((sz, sz), Image.LANCZOS).save(os.path.join(d, n))
    bg = Image.new('RGBA', (180, 180), color); bg.alpha_composite(im.resize((180, 180), Image.LANCZOS)); bg.convert('RGB').save(os.path.join(d, 'apple-touch-icon.png'))
    im.resize((48, 48), Image.LANCZOS).save(os.path.join(d, 'favicon.ico'), format='ICO', sizes=[(16, 16), (32, 32), (48, 48)])

# ---------- extra components (vehicles, booking cards) ----------
def fleet(p, name, items, small='', title='', sub='', cols=3, L='Vehicle'):
    """items: (media_key, title, spec, price, unit)"""
    cs = ''.join(f'<div class="vh reveal">{M(k, f"{L} {i+1} photo", "vhimg")}<div class="vhb"><h3>{T(f"{p}_{i}_t", t, "span", f"{L} {i+1} name")}</h3><p>{T(f"{p}_{i}_s", sp, "span", f"{L} {i+1} details")}</p><div class="vhp"><b>{T(f"{p}_{i}_p", pr, "span", f"{L} {i+1} price")}</b><span>{T(f"{p}_{i}_u", un, "span", f"{L} {i+1} price unit")}</span>{btn(f"{p}_{i}_b", "Book", "contact.html", "c1 sm", False, f"{L} {i+1} button")}</div></div></div>' for i, (k, t, sp, pr, un) in enumerate(items))
    return sec(p, name, (head(p, small, title, sub, L=L) if title else '') + f'<div class="vhg c{cols}">{cs}</div>')
def search_card(p, title, fields, btnt, kind='booking', ok='Thank you! We will confirm your request shortly.'):
    return f'<div class="sbox reveal"><h3>{T(p+"_bt", title, "span", "Booking box heading")}</h3>{form_html(kind, fields, btnt, ok)}</div>'
