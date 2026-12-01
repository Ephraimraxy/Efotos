import os, json, shutil
SCR = '/tmp/claude-0/-home-user-Efotos/301f5eb9-22be-5645-9bfd-c95e5273aa72/scratchpad/'
ROOT = '/home/user/Efotos/'
GOOD = json.load(open(SCR + 'good.json')) + json.load(open(SCR + 'good2.json')) + json.load(open(SCR + 'good3.json'))
SAMPLE_VIDEO = 'https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4'

def uid(i): return GOOD[i]

def ph(key, cls='', attrs=''):
    return f'<div class="ph {cls}" data-media="{key}" {attrs}></div>'

def im(key, cls='', attrs=''):
    return f'<img class="{cls}" data-media="{key}" alt="" {attrs}>'

def config_js(title, site, media, videos, fx=None):
    lines = [f'''/* =====================================================================
   {title} – EDIT THIS FILE TO CHANGE CONTENT & MEDIA SITE-WIDE
   ---------------------------------------------------------------------
   SITE   -> company name, phone, email, address, hours, social links
   MEDIA  -> every photo. Replace one by changing its `src`:
              • local file:  src: 'images/my-photo.jpg'   (put the file in /images)
              • any web URL: src: 'https://example.com/photo.jpg'
             The page refers to the key (e.g. data-media="hero"), nothing else to edit.
   VIDEOS -> pop-up videos. `src` = YouTube link, Vimeo link, or a .mp4/.webm file.
   Stock photos: Unsplash (free licence, https://unsplash.com/license)
   ===================================================================== */
''']
    lines.append('window.SITE = ' + json.dumps(site, indent=2, ensure_ascii=False) + ';\n')
    lines.append('/* MOTION: turn effects on/off here (see fx.js). Set a value to \'\' to disable it. */\nwindow.FX = ' + json.dumps(fx or {}, indent=2) + ';\n')
    lines.append("const u = (id, w = 1400) => `https://images.unsplash.com/photo-${id}?auto=format&fit=crop&w=${w}&q=80`;\n")
    lines.append('window.MEDIA = {')
    for k, v in media.items():
        idx, w, alt = v[0], v[1], v[2]
        pos = f", pos: '{v[3]}'" if len(v) > 3 else ''
        lines.append(f"  '{k}': {{ src: u('{uid(idx)}', {w}), alt: {json.dumps(alt)}{pos} }},")
    lines.append('};\n')
    lines.append(f"const SAMPLE = '{SAMPLE_VIDEO}';")
    lines.append('window.VIDEOS = {')
    for k, t in videos.items():
        lines.append(f"  '{k}': {{ src: SAMPLE, title: {json.dumps(t)} }},")
    lines.append('};\n')
    return '\n'.join(lines)

HTML = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png"><link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="theme-color" content="#0b3a20">
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{fonts}" rel="stylesheet">
<link rel="stylesheet" href="base.css">
<link rel="stylesheet" href="theme.css">
<link rel="stylesheet" href="fx.css">
<link rel="stylesheet" href="fx-pack.css">
<link rel="stylesheet" href="fx-pack2.css">
</head>
<body{battrs}>
{header}
<main>
{body}
</main>
{footer}
<script src="config.js"></script>
<script src="engine.js"></script>
<script src="fx.js"></script>
<script src="fx-pack.js"></script>
<script src="fx-pack2.js"></script>
<script src="pjax.js"></script>
</body>
</html>
'''

def build(folder, brand, fonts, header, footer, pages, theme, site, media, videos, battrs='', note='', fx=None):
    d = os.path.join(ROOT, folder)
    os.makedirs(os.path.join(d, 'images'), exist_ok=True)
    for f in ('base.css', 'engine.js', 'server.js', 'admin.html', 'fx.js', 'fx.css', 'fx-pack.js', 'fx-pack.css', 'fx-pack2.js', 'fx-pack2.css', 'pjax.js'):
        shutil.copy(SCR + 'shared/' + f, os.path.join(d, f))
    open(os.path.join(d, 'theme.css'), 'w').write(theme)
    open(os.path.join(d, 'config.js'), 'w').write(config_js(brand, site, media, videos, fx))
    open(os.path.join(d, 'package.json'), 'w').write(json.dumps({
        'name': folder.replace(' ', '-').lower(), 'version': '1.0.0', 'private': True,
        'description': f'{brand} multi-page website with a zero-dependency Node server',
        'scripts': {'start': 'node server.js'}, 'engines': {'node': '>=16'}}, indent=2) + '\n')
    open(os.path.join(d, '.gitignore'), 'w').write('data/\n')
    open(os.path.join(d, 'images', '.gitkeep'), 'w').write('')
    names = ', '.join(f'`{n}`' for n in pages)
    open(os.path.join(d, 'README.md'), 'w').write(f'''# {folder.title()} – {brand}

{note}

Pages: {names} · `admin.html` (form inbox)

## Run
```bash
cd "{folder}"
npm start                              # http://localhost:3000 (Node 16+, nothing to install)
ADMIN_TOKEN=choose-a-secret npm start  # also enables /admin.html
```

## Replace photos, videos, text – ONE file: `config.js`
- Photos: change a key's `src` to `images/your-file.jpg` (drop the file in `images/`) or any URL.
- Videos: edit `window.VIDEOS` (YouTube/Vimeo link or .mp4).
- Contact details, social links: `window.SITE`.
- Colours / fonts: variables at the top of `theme.css`.

## Forms
All forms POST to `/api/forms` (saved in `data/submissions.json`, readable at `/admin.html` with your token).
On static hosting set `SITE.formEndpoint` in `config.js` (e.g. Formspree).
''')
    for fname, (title, desc, body) in pages.items():
        open(os.path.join(d, fname), 'w').write(HTML.format(title=title, desc=desc, fonts=fonts, header=header, footer=footer, body=body, battrs=battrs))
    print('built', folder, len(pages), 'pages')

def ico(name, size=18):
    P = {
     'pin': '<path d="M21 10c0 7-9 13-9 13S3 17 3 10a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
     'cal': '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
     'phone': '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.900.7 2.800a2 2 0 0 1-.5 2.100L8.100 9.900a16 16 0 0 0 6 6l1.300-1.300a2 2 0 0 1 2.100-.5c.9.3 1.800.6 2.800.7a2 2 0 0 1 1.700 2z"/>',
     'mail': '<path d="M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/><path d="m22 6-10 7L2 6"/>',
     'clock': '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
     'search': '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
     'users': '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.900M16 3.100a4 4 0 0 1 0 7.800"/>',
     'video': '<path d="m23 7-7 5 7 5z"/><rect x="1" y="5" width="15" height="14" rx="2"/>',
     'chat': '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
     'share': '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.600 13.500 6.800 4M15.400 6.500l-6.800 4"/>',
     'book': '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
     'gift': '<rect x="3" y="8" width="18" height="4"/><path d="M12 8v13M19 12v9H5v-9M7.500 8a2.500 2.500 0 0 1 0-5C11 3 12 8 12 8s1-5 4.500-5a2.500 2.500 0 0 1 0 5"/>',
     'mic': '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M19 10v1a7 7 0 0 1-14 0v-1M12 18v4M8 22h8"/>',
     'star': '<path d="m12 2 3.100 6.300 6.900 1-5 4.900 1.200 6.800L12 17.800 5.800 21l1.200-6.800-5-4.900 6.900-1z"/>',
     'check': '<path d="M20 6 9 17l-5-5"/>',
     'arrow': '<path d="M5 12h14M13 5l7 7-7 7"/>',
     'heart': '<path d="M20.800 4.600a5.500 5.500 0 0 0-7.800 0L12 5.700l-1-1.100a5.500 5.500 0 0 0-7.800 7.800l1 1.100L12 21.200l7.800-7.700 1-1.100a5.500 5.500 0 0 0 0-7.800z"/>',
     'globe': '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20 15 15 0 0 1 0-20z"/>',
     'plane': '<path d="M17.800 19.200 16 11l3.500-3.500C21 6 21.500 4 21 3c-1-.5-3 0-4.500 1.500L13 8 4.800 6.200l-1.100 1.100 6.400 3.700-3.100 3.100-3-.5L3 14.800l3.700 1 1 3.700 1.100-1.100-.5-3 3.100-3.100 3.700 6.400z"/>',
     'play': '<path d="M5 3l14 9-14 9z" fill="currentColor"/>',
     'bag': '<path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4zM3 6h18M16 10a4 4 0 0 1-8 0"/>',
     'shield': '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
     'trend': '<path d="m23 6-9.500 9.500-5-5L1 18"/><path d="M17 6h6v6"/>',
     'target': '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
     'pen': '<path d="M12 20h9M16.500 3.500a2.100 2.100 0 0 1 3 3L7 19l-4 1 1-4z"/>',
     'box': '<path d="M21 16V8l-9-5-9 5v8l9 5z"/><path d="m3.300 7 8.700 5 8.700-5M12 22V12"/>',
     'layers': '<path d="m12 2 10 5-10 5L2 7zM2 17l10 5 10-5M2 12l10 5 10-5"/>',
     'cube': '<path d="M21 16V8l-9-5-9 5v8l9 5zM3.300 7 12 12l8.700-5M12 22V12"/>',
     'film': '<rect x="2" y="2" width="20" height="20" rx="2.200"/><path d="M7 2v20M17 2v20M2 12h20M2 7h5M2 17h5M17 17h5M17 7h5"/>',
     'leaf': '<path d="M11 20A7 7 0 0 1 9.800 6.100C15.500 5 17 4.500 19 2c1 2 2 4.200 2 8 0 5.500-4.800 10-10 10zM2 21c0-3 1.900-5.500 5-6.500"/>',
     'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.900 4.900l1.400 1.400M17.700 17.700l1.400 1.400M2 12h2M20 12h2M4.900 19.100l1.400-1.400M17.700 6.300l1.400-1.400"/>',
     'brain': '<path d="M9.500 2A2.500 2.500 0 0 0 7 4.500 3 3 0 0 0 4 7.500c0 1 .5 2 1.300 2.500A3 3 0 0 0 5 14a3 3 0 0 0 2 2.800A2.500 2.500 0 0 0 9.500 20a2.500 2.500 0 0 0 2.500-2V4.500A2.500 2.500 0 0 0 9.500 2zM14.500 2A2.500 2.500 0 0 1 17 4.500a3 3 0 0 1 3 3c0 1-.5 2-1.300 2.500A3 3 0 0 1 19 14a3 3 0 0 1-2 2.800 2.500 2.500 0 0 1-2.500 3.200 2.500 2.500 0 0 1-2.500-2"/>',
     'eye': '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8S1 12 1 12z"/><circle cx="12" cy="12" r="3"/>',
     'wifi': '<path d="M5 12.600a10 10 0 0 1 14 0M1.400 9a15 15 0 0 1 21.200 0M8.500 16.400a5 5 0 0 1 7 0M12 20h.01"/>',
     'dumb': '<path d="M6.500 6.500 17.500 17.500M21 21l-1-1M3 3l1 1M18 22l4-4M2 6l4-4M3 10l7-7M14 21l7-7"/>',
     'swim': '<path d="M2 18c1.500 0 1.500 1 3 1s1.500-1 3-1 1.500 1 3 1 1.500-1 3-1 1.500 1 3 1 1.500-1 3-1M2 14c1.500 0 1.500 1 3 1s1.500-1 3-1 1.500 1 3 1 1.500-1 3-1 1.500 1 3 1 1.500-1 3-1"/><circle cx="16" cy="6" r="2"/><path d="m8 12 4-3 3 2"/>',
     'fb': '<path d="M14 8V6.500c0-.7.2-1 1.200-1H17V2h-2.700C11.500 2 10 3.700 10 6v2H7.500v3.500H10V22h4V11.500h2.800L17.300 8z" fill="currentColor" stroke="none"/>',
     'tw': '<path d="M22 5.900a8 8 0 0 1-2.300.6 4 4 0 0 0 1.800-2.200 8 8 0 0 1-2.600 1 4 4 0 0 0-6.900 3.700A11.400 11.400 0 0 1 3.800 4.800a4 4 0 0 0 1.200 5.400 4 4 0 0 1-1.800-.5 4 4 0 0 0 3.200 4 4 4 0 0 1-1.800.1 4 4 0 0 0 3.800 2.800A8 8 0 0 1 2 18.300 11.400 11.400 0 0 0 8.200 20c7.500 0 11.700-6.300 11.400-12A8 8 0 0 0 22 5.900z" fill="currentColor" stroke="none"/>',
     'ig': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.500" cy="6.500" r=".8" fill="currentColor"/>',
     'yt': '<path d="M21.600 7.200a2.500 2.500 0 0 0-1.800-1.800C18.200 5 12 5 12 5s-6.200 0-7.800.4A2.500 2.500 0 0 0 2.400 7.200C2 8.800 2 12 2 12s0 3.200.4 4.800a2.500 2.500 0 0 0 1.800 1.800C5.800 19 12 19 12 19s6.200 0 7.800-.4a2.500 2.500 0 0 0 1.800-1.800c.4-1.600.4-4.800.4-4.800s0-3.200-.4-4.800zM10 15V9l5.200 3z" fill="currentColor" stroke="none"/>',
     'in': '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6zM2 9h4v12H2zM4 2a2 2 0 1 1 0 4 2 2 0 0 1 0-4z" fill="currentColor" stroke="none"/>',
     'gp': '<path d="M8 12h8M12 8v8"/><circle cx="12" cy="12" r="10"/>',
    }
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{P.get(name, "")}</svg>'
