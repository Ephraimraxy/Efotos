import sys, os, shutil, subprocess
sys.path.insert(0, '/home/user/Efotos/studio/gen')
from publish_portfolio import publish
CATS = {'construction': ('Construction', 'brickline constructoor architeck roofsm poket buildincraft konstro struct'), 'logistics': ('Logistics & Transport', 'bankar rapido transportlogistic drivex marlin drivenest'), 'solar': ('Solar & Energy', 'sunify solaraclean sunvex ecoriz'), 'homeservices': ('Home Services', 'chemplink proline fixflow cosperf donetoday creativepaints franktree carwashpro'), 'agriculture': ('Agriculture & Landscaping', 'ecofarm focofirm agrinova gardenify'), 'charity': ('Non-profit', 'lightreach gainlove oxpitan orphancharity newhope openheart infiniti donority')}
extra = os.environ.get('CATS_EXTRA')
if extra:
    import json; CATS.update({k: tuple(v) for k, v in json.loads(extra).items()})
R = '/home/user/Efotos/studio'
for k, (cn, sl) in CATS.items():
    slugs = sl.split(); b = f'/tmp/rb/{k}/studio-templates-{k}'; shutil.rmtree(f'/tmp/rb/{k}', ignore_errors=True); os.makedirs(b)
    for s in slugs:
        if os.path.isdir(f'{R}/dist/{s}'): publish(s, s, '', cn, []); shutil.copy(f'{R}/dist/{s}.zip', b)
    shutil.copy(f'{R}/README.md', b); out = f'/home/user/Efotos/studio-templates-{k}.zip'
    if os.path.exists(out): os.remove(out)
    subprocess.run(f'cd /tmp/rb/{k} && zip -qr {out} studio-templates-{k}', shell=True)
print('republished', sum(len(v[1].split()) for v in CATS.values()), 'templates')
