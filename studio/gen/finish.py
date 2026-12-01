"""finish.py <category-slug> <Catalogue category> slug:Name:Type:pages:tag1|tag2 ...  -> QA, thumbnails, publish, bundle, commit+push"""
import sys, os, subprocess, json, shutil
sys.path.insert(0, '/home/user/Efotos/studio/gen')
from publish_portfolio import publish, patch_jsx_once
ROOT = '/home/user/Efotos/studio'; BB = '/home/user/burst_brain'
def sh(c, **k): return subprocess.run(c, shell=True, capture_output=True, text=True, **k)
cat_slug, cat_name = sys.argv[1], sys.argv[2]; items = [a.split(':') for a in sys.argv[3:]]; slugs = [i[0] for i in items]
env = dict(os.environ, NODE_PATH=sh('npm root -g').stdout.strip())
subprocess.run('/tmp/serve_dist.sh ' + ' '.join(slugs), shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
r = subprocess.run('node /tmp/qa_generic.js ' + ' '.join(slugs), shell=True, capture_output=True, text=True, env=env, cwd='/tmp'); print(r.stdout.strip()[-1500:])
subprocess.run('node /tmp/thumbs2.js ' + ' '.join(slugs), shell=True, capture_output=True, text=True, env=env, cwd='/tmp')
from PIL import Image
for s in slugs: Image.open(f'/tmp/th-{s}.png').convert('RGB').resize((960, 600), Image.LANCZOS).save(f'{BB}/public/websites/tpl-{s}.jpg', quality=84, optimize=True, progressive=True)
patch_jsx_once()
for slug, name, typ, pg, tags in items: publish(slug, name, typ, cat_name, tags.split('|'), int(pg))
b = f'/tmp/bundle_{cat_slug}/studio-templates-{cat_slug}'; shutil.rmtree(os.path.dirname(b), ignore_errors=True); os.makedirs(b)
for s in slugs: shutil.copy(f'{ROOT}/dist/{s}.zip', b)
shutil.copy(f'{ROOT}/README.md', b); out = f'/home/user/Efotos/studio-templates-{cat_slug}.zip'
if os.path.exists(out): os.remove(out)
sh(f'cd {os.path.dirname(b)} && zip -qr {out} studio-templates-{cat_slug}')
sh(f'cd /home/user/Efotos && git add studio/gen studio/shared && git commit -q -m "Studio: {cat_name} templates ({len(items)})\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_018hcNaw4h5D9v4awg8KK1Lw" && git push -q origin claude/modest-dirac-y278op')
p = sh(f'cd {BB} && git add app/routes/websites/websites.jsx public/templates public/websites/tpl-*.jpg && git commit -q -m "Websites catalogue: {len(items)} {cat_name} templates\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_018hcNaw4h5D9v4awg8KK1Lw" && git push origin main 2>&1 | tail -2')
if 'rejected' in p.stdout: sh(f'cd {BB} && git fetch -q origin main && git merge --no-edit FETCH_HEAD && git push -q origin main'); print('merged remote changes, pushed')
print('bundle', out, round(os.path.getsize(out) / 1e6, 1), 'MB;', sh(f'cd {BB} && git status -sb | head -1').stdout.strip())
