"""Logistics, freight, car rental and taxi templates."""
import sys; sys.path.insert(0, '/home/user/Efotos/studio/gen')
from core import *
from construction import MEN, WOMEN
PORT = [36652842, 25381526, 28438290, 1554646, 3856440]; WH = [4487361, 4481260, 4484073, 4487383, 6169643, 4481328, 4487360]; TRUCK = [5410923, 13520550, 14005602, 12196579]
CARS = [3786091, 12590851, 8416941, 18346535, 32512194]; TAXI = [3924728, 15067166, 15509461, 9389043, 2360562, 175764]; COURIER = [7363098, 6868175, 6868160, 6869065, 7843968, 6407446, 6407568, 13456097]; DRIVER = [9878865, 24981306, 12555019, 6271668]
def build(sp):
    s = Site(sp['slug'], sp['brand'], 'logistics', sp['design'], sp['fonts'], sp['icon'], sp['hd'], dict(css=sp.get('css', '')), sp.get('site'), desc=sp['tagline']); P = s.photo; b = sp['brand']; mode = sp['mode']
    pages = [('Home', 'index.html'), ('About', 'about.html'), ('Services', 'services.html')] + ([('Fleet', 'fleet.html')] if mode in ('rental', 'market') else []) + ([('Track', 'track.html')] if mode == 'freight' else []) + [('Contact', 'contact.html')]
    s.header_html = header(b, pages, (sp['cta'], 'contact.html'), sp['hd'], sp['icon'])
    s.footer_html = footer(b, sp['blurb'], [('Company', [('About us', 'about.html'), ('Services', 'services.html'), ('Contact', 'contact.html')]), ('Services', [(x[1], 'services.html') for x in sp['services'][:4]])], 'cols', sp['icon'], (sp['ftcta'], sp['cta'], 'contact.html'))
    P('hero', sp['hero_pid'], 1800, None, 'Hero photo'); P('banner', sp['banner_pid'], 1600, None, 'Banner'); P('about1', sp['about_pid'], 1000, 760, 'About photo'); P('about2', sp['about_pid2'], 700, 520, 'About photo 2')
    svc = []
    for i, (ic, t, d, pid) in enumerate(sp['services']): P(f'svc_{i}', pid, 900, 640, t); svc.append((f'svc_{i}', t, d, 'services.html'))
    veh = []
    for i, (t, spec, pr, un, pid) in enumerate(sp.get('fleet', [])): P(f'veh_{i}', pid, 900, 600, t); veh.append((f'veh_{i}', t, spec, pr, un))
    for i, g in enumerate('mfm'): P(f'av_{i}', (MEN if g == 'm' else WOMEN)[(i + sp['seed']) % (5 if g == 'm' else 6)], 160, 160, f'Customer {i+1}')
    for i, g in enumerate('mfmf'): P(f'team_{i}', (MEN if g == 'm' else WOMEN)[(i + sp['seed'] + 2) % (5 if g == 'm' else 6)], 600, 760, f'Team {i+1}')
    h = sp['hero']; fields = h.get('fields')
    if mode == 'freight': extra = search_card('hero', 'Track or get a quote', [('code', 'text', 'Tracking number', False), ('from', 'text', 'From (city)', False), ('to', 'text', 'To (city)', False), ('email', 'email', 'Email', True)], 'Track / quote', 'quote', 'Thank you! We will send your tracking update and quote by email.')
    else: extra = search_card('hero', h['box'], fields, h['boxbtn'], 'booking', 'Thank you! We will confirm your booking shortly.')
    HERO = hero(h['kind'], 'hero', h['pre'], h['title'], h['text'], [(h['b1'], 'contact.html', ''), (h['b2'], 'services.html', 'line' + (' light' if h['kind'] in ('full', 'search') else ''))], 'hero', sp['stats'][:3] if h['kind'] in ('split', 'center') else (), extra if h.get('box') or mode == 'freight' else '')
    TM = [('Our shipment arrived a day early and the tracking was spot on. A genuinely reliable partner.', 'Daniel Okoro', 'Operations manager'), ('Friendly, fast and fairly priced. They solved a customs problem we had given up on.', 'Sarah Mitchell', 'Retail owner'), ('Clean vehicles, polite staff and no surprises on the bill. We use them every month.', 'Michael Adeyemi', 'Regular customer')]
    S = {
     'features': lambda: features('why', 'Why choose us', sp['why'], 'WHY CHOOSE US', sp['why_title'], sp['why_sub'], 4, sp.get('fk', 'card')),
     'services': lambda: cards_img('svc', 'Services', svc, 'OUR SERVICES', sp['svc_title'], sp['svc_sub'], 3, sp.get('sk', 'cardimg')),
     'about': lambda: about('abt', 'About us', 'ABOUT ' + b.upper(), sp['about_title'], sp['about_text'], sp['checks'], 'about1', 'about2', (sp['stats'][0][0], '+', sp['stats'][0][2].lower()), ('About us', 'about.html'), sp.get('flip', False)),
     'stats': lambda: stats_band('stats', 'Numbers', sp['stats']),
     'steps': lambda: steps('proc', 'How it works', sp['steps'], 'HOW IT WORKS', sp['steps_title']),
     'fleet': lambda: fleet('fl', 'Our fleet', veh[:sp.get('fleet_home', 3)], sp.get('fleet_small', 'OUR FLEET'), sp.get('fleet_title', 'Choose your vehicle'), sp.get('fleet_sub', ''), 3),
     'tms': lambda: testimonials('tm', 'Customer reviews', [(q, n, r, f'av_{i}') for i, (q, n, r) in enumerate(TM)], 'REVIEWS', 'What our customers say'),
     'cta': lambda: cta('cta', 'Call to action', sp['cta_title'], sp['cta_text'], (sp['cta'], 'contact.html'), ('Call us', 'tel:'), 'banner'),
     'faq': lambda: faq('faq', 'Questions', sp['faq'], 'FAQ', 'Questions we hear most'),
     'logos': lambda: logos('logos', 'Partners', ['NORTHGATE', 'Urban Core', 'METROLINE', 'Cedar & Co', 'ALTUS', 'Bluepeak'], 'Trusted by businesses worldwide'),
     'team': lambda: team('team', 'Our team', [(f'team_{i}', n, r) for i, (n, r) in enumerate([('Samuel Bright', 'Founder'), ('Amara Okonkwo', 'Operations lead'), ('Idris Yusuf', 'Fleet manager'), ('Lena Park', 'Customer care')])], 'OUR TEAM', 'The people behind the wheel'),
     'newsletter': lambda: newsletter('nl', 'Newsletter', 'News and offers in your inbox', 'One short email a month with offers and updates.'),
    }
    s.page('index.html', f'{b} – {sp["tagline"]}', sp['tagline'], HERO + ''.join(S[k]() for k in sp['home']))
    P('bio', sp['about_pid2'], 1000, 720, 'Our story')
    s.page('about.html', f'About – {b}', f'About {b}', page_title('ab_pt', 'About ' + b, sp['about_sub'], 'banner') + about('story', 'Our story', 'OUR STORY', sp['about_title'], sp['about_text'] + ' ' + sp['about_more'], sp['checks'], 'bio', 'about1', (sp['stats'][1][0], '+', sp['stats'][1][2].lower()), None, True) + stats_band('ab_stats', 'Numbers', sp['stats']) + S['team']() + S['tms']() + S['cta']())
    sv = ''.join(sec(f'sv_{i}', t, f'<div class="split ab{" flip" if i % 2 else ""}"><div class="abpic reveal">{M(f"svc_{i}", t + " photo", "abimg")}</div><div class="abtx reveal"><small>{T(f"sv_{i}_s", "SERVICE", "span", t + " small heading")}</small><h2>{T(f"sv_{i}_h", t, "span", t + " heading")}</h2><p class="lead">{T(f"sv_{i}_p", d + " Talk to our team and we will tailor it to your needs.", "span", t + " text")}</p><ul class="checks"><li>{ico("check",16)}<span>{T(f"sv_{i}_c1", "Clear, upfront pricing", "span", t + " point 1")}</span></li><li>{ico("check",16)}<span>{T(f"sv_{i}_c2", "Real-time updates", "span", t + " point 2")}</span></li><li>{ico("check",16)}<span>{T(f"sv_{i}_c3", "Friendly support, any time", "span", t + " point 3")}</span></li></ul>{btn(f"sv_{i}_b", sp["cta"], "contact.html", "c1", label=t + " button")}</div></div>', 'alt' if i % 2 == 0 else '') for i, (ic, t, d, pid) in enumerate(sp['services']))
    s.page('services.html', f'Services – {b}', 'Our services', page_title('sv_pt', 'Our services', sp['svc_sub'], 'banner') + sv + S['steps']() + S['faq']())
    if mode in ('rental', 'market'):
        s.page('fleet.html', f'Fleet – {b}', 'Our fleet', page_title('fl_pt', sp.get('fleet_title', 'Our fleet'), sp.get('fleet_sub', 'Choose the vehicle that fits your trip.'), 'banner') + fleet('flp', 'All vehicles', veh, '', '', '', 3) + S['features']() + S['cta']())
    if mode == 'freight':
        s.page('track.html', f'Track a shipment – {b}', 'Track a shipment', page_title('tr_pt', 'Track a shipment', 'Enter your tracking number for the latest status.', 'banner') + sec('trk', 'Tracking', f'<div class="prose reveal"><h2>{T("trk_title", "Where is my shipment?", "span", "Tracking heading")}</h2><p>{T("trk_text", "Enter your tracking number and your email. We reply with the latest status and the expected delivery date.", "span", "Tracking text")}</p>{form_html("track", [("code", "text", "Tracking number", True), ("email", "email", "Email", True)], "Check status", "Thank you! We will email the latest status shortly.")}</div>') + S['steps']() + S['cta']())
    s.page('contact.html', f'Contact – {b}', 'Contact us', page_title('ct_pt', 'Contact us', 'We reply within one working hour.', 'banner') + contact_block('ct', 'Contact form', 'How can we help?', 'Send a message, call us or visit the office.', [('name', 'text', 'Your name', True), ('email', 'email', 'Email', True), ('phone', 'tel', 'Phone', False), ('message', 'textarea', 'Message', True)], 'contact', 'Send us a message', 'Get in touch', sp.get('map', (40.7128, -74.006))))
    return s
