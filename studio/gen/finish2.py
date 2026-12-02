"""finish2.py <module> <bundle-slug> : QA, thumbs, publish (per spec category), bundle, commit+push"""
import sys, os, subprocess, importlib, shutil
sys.path.insert(0, '/home/user/Efotos/studio/gen')
from publish_portfolio import publish, patch_jsx_once
ROOT = '/home/user/Efotos/studio'; BB = '/home/user/burst_brain'
def sh(c, **k): return subprocess.run(c, shell=True, capture_output=True, text=True, **k)
mod = importlib.import_module(sys.argv[1]); bslug = sys.argv[2]; SP = mod.SPECS; slugs = [s['slug'] for s in SP]
env = dict(os.environ, NODE_PATH=sh('npm root -g').stdout.strip())
subprocess.run('/tmp/serve_dist.sh ' + ' '.join(slugs), shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
import concurrent.futures as cf
def chunk(i0):
    sub = slugs[i0:i0 + 8]; e = dict(env, OFF=str(i0))
    q = subprocess.run('node /tmp/qa_generic.js ' + ' '.join(sub), shell=True, capture_output=True, text=True, env=e, cwd='/tmp').stdout.strip()
    subprocess.run('node /tmp/thumbs2.js ' + ' '.join(sub), shell=True, capture_output=True, text=True, env=e, cwd='/tmp')
    return q
with cf.ThreadPoolExecutor(5) as ex: outs = list(ex.map(chunk, range(0, len(slugs), 8)))
for o in outs: print(o[-1500:])
from PIL import Image
for s in slugs: Image.open(f'/tmp/th-{s}.png').convert('RGB').resize((960, 600), Image.LANCZOS).save(f'{BB}/public/websites/tpl-{s}.jpg', quality=80, optimize=True, progressive=True)
patch_jsx_once()
for sp in SP:
    pre = sp['hero']['pre'] or sp['cat']
    publish(sp['slug'], sp['brand'], pre[0].upper() + pre[1:], sp['cat'], ['Customisable template', 'Admin panel'], 4)
b = f'/tmp/bundle_{bslug}/studio-templates-{bslug}'; shutil.rmtree(os.path.dirname(b), ignore_errors=True); os.makedirs(b)
for s in slugs: shutil.copy(f'{ROOT}/dist/{s}.zip', b)
shutil.copy(f'{ROOT}/README.md', b); out = f'/home/user/Efotos/studio-templates-{bslug}.zip'
if os.path.exists(out): os.remove(out)
sh(f'cd {os.path.dirname(b)} && zip -qr {out} studio-templates-{bslug}')
msg = 'Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_018hcNaw4h5D9v4awg8KK1Lw'
sh(f'cd /home/user/Efotos && git add studio/gen studio/shared && git commit -q -m "Studio: {bslug} templates ({len(SP)})\n\n{msg}" && git push -q origin claude/modest-dirac-y278op')
sh(f'cd {BB} && git add app/routes/websites/websites.jsx public/templates public/websites/tpl-*.jpg && git commit -q -m "Websites catalogue: {len(SP)} {bslug} templates\n\n{msg}"')
p = sh(f'cd {BB} && git push origin main 2>&1 | tail -2')
if 'hint' in p.stdout or 'rejected' in p.stdout or 'failed' in p.stdout: print(sh(f'cd {BB} && git fetch -q origin main && git merge --no-edit FETCH_HEAD 2>&1 | tail -1 && git push -q origin main 2>&1 | tail -1').stdout)
print('bundle', out, round(os.path.getsize(out) / 1e6, 1), 'MB;', sh(f'cd {BB} && git status -sb | head -1').stdout.strip())
