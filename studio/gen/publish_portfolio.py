"""Copies built templates into the portfolio (public/templates/<slug>) and registers them in the catalog."""
import os, re, shutil, sys, json
BB = '/home/user/burst_brain'; DIST = '/home/user/Efotos/studio/dist'
def _shrink(root):
    from PIL import Image
    for dp, _, fs in os.walk(root):
        for f in fs:
            if f.lower().endswith(('.jpg', '.jpeg')):
                fp = os.path.join(dp, f)
                try:
                    im = Image.open(fp)
                    if im.width > 1100: im = im.resize((1100, round(im.height * 1100 / im.width)), Image.LANCZOS)
                    im.convert('RGB').save(fp, quality=66, optimize=True, progressive=True)
                except Exception: pass
def publish(slug, name, typ, category, tags, pages=5):
    src = os.path.join(DIST, slug); dst = os.path.join(BB, 'public/templates', slug)
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('admin', 'forms.php', 'README.md', '.htaccess', 'uploads'))
    _shrink(dst)
    cfg = open(dst + '/config.js').read().replace('"formEndpoint": "forms.php"', '"formEndpoint": "/api/forms"'); open(dst + '/config.js', 'w').write(cfg)
    os.makedirs(dst + '/images/uploads', exist_ok=True)
    jsx = os.path.join(BB, 'app/routes/websites/websites.jsx'); s = open(jsx).read(); sid = f'tpl-{slug}'
    if f"id: '{sid}'" not in s:
        entry = f"  {{\n    id: '{sid}',\n    href: '/templates/{slug}/',\n    badge: 'Customisable template',\n    name: {json.dumps(name)},\n    type: {json.dumps(typ)},\n    pages: {pages},\n    tags: {json.dumps(tags)},\n  }},\n"
        s = s.replace('];\n\n\n// Catalog categories', entry + '];\n\n\n// Catalog categories', 1)
        s = s.replace("const CATEGORY_OF = {\n", "const CATEGORY_OF = {\n  '" + sid + "': " + json.dumps(category) + ",\n", 1)
        open(jsx, 'w').write(s)
def patch_jsx_once():
    jsx = os.path.join(BB, 'app/routes/websites/websites.jsx'); s = open(jsx).read()
    if 'site.href ||' in s: return
    s = s.replace("number: Number(site.id.replace('web', ''))", "number: site.id.startsWith('web') ? Number(site.id.replace('web', '')) : 0")
    s = s.replace("href={`/${site.id}/`}", "href={site.href || `/${site.id}/`}")
    s = s.replace("aria-label={`Open website ${site.number}: ${site.name} (opens in a new tab)`}", "aria-label={`Open ${site.badge ? 'template' : 'website ' + site.number}: ${site.name} (opens in a new tab)`}")
    s = s.replace("{`Website ${site.number}`}", "{site.badge || `Website ${site.number}`}")
    s = s.replace("{`Open live /${site.id}`} ↗", "{`Open live ${site.href || '/' + site.id}`} ↗")
    s = s.replace("`${s.name} ${s.type} ${s.category} ${s.tags.join(' ')} web${s.number}`", "`${s.name} ${s.type} ${s.category} ${s.tags.join(' ')} ${s.number ? 'web' + s.number : 'template'}`")
    open(jsx, 'w').write(s)
if __name__ == '__main__': patch_jsx_once(); print('catalog code patched')
