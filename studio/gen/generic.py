"""Generic category builder: spec-driven pages (Home, About, Services, Projects?, Pricing?, Contact) used by most categories."""
import sys; sys.path.insert(0, '/home/user/Efotos/studio/gen')
from core import *
MEN = [7821736, 4183527, 12311542, 33844626, 6757964]; WOMEN = [29852895, 30004322, 34381970, 40062811, 1181686, 13801483]
TM_DEFAULT = [('Professional, friendly and on time. The result exceeded what we expected.', 'Daniel Okoro', 'Customer'), ('Clear communication from the first call to the last day. Highly recommended.', 'Sarah Mitchell', 'Customer'), ('Great value and a team that genuinely cares. We will use them again.', 'Michael Adeyemi', 'Customer')]
def build(sp):
    s = Site(sp['slug'], sp['brand'], sp['cat'], sp['design'], sp['fonts'], sp['icon'], sp['hd'], dict(css=sp.get('css', '')), sp.get('site'), desc=sp['tagline']); P = s.photo; b = sp['brand']
    has_pj = bool(sp.get('projects')); has_pl = bool(sp.get('plans'))
    pages = [('Home', 'index.html'), ('About', 'about.html'), (sp.get('svc_nav', 'Services'), 'services.html')] + ([(sp.get('pj_nav', 'Projects'), 'projects.html')] if has_pj else []) + ([('Pricing', 'pricing.html')] if has_pl else []) + [('Contact', 'contact.html')]
    s.header_html = header(b, pages, (sp['cta'], 'contact.html'), sp['hd'], sp['icon'])
    s.footer_html = footer(b, sp['blurb'], [('Company', [('About us', 'about.html'), (sp.get('svc_nav', 'Services'), 'services.html'), ('Contact', 'contact.html')]), (sp.get('svc_nav', 'Services'), [(x[1], 'services.html') for x in sp['services'][:4]])], 'cols', sp['icon'], (sp['ftcta'], sp['cta'], 'contact.html'))
    P('hero', sp['hero_pid'], 1800, None, 'Hero photo'); P('banner', sp['banner_pid'], 1600, None, 'Banner'); P('about1', sp['about_pid'], 1000, 760, 'About photo'); P('about2', sp['about_pid2'], 700, 520, 'About photo 2')
    svc = []
    for i, (ic, t, d, pid) in enumerate(sp['services']): P(f'svc_{i}', pid, 900, 640, t); svc.append((f'svc_{i}', t, d, 'services.html'))
    pj = []
    for i, (t, c, pl, pid) in enumerate(sp.get('projects', [])): P(f'pj_{i}', pid, 900, 680, t); pj.append((f'pj_{i}', t, c, pl))
    for i, g in enumerate(sp.get('avs', 'mfm')): P(f'av_{i}', (MEN if g == 'm' else WOMEN)[(i + sp['seed']) % (5 if g == 'm' else 6)], 160, 160, f'Customer {i+1}')
    for i, g in enumerate('mfmf'): P(f'team_{i}', (MEN if g == 'm' else WOMEN)[(i + sp['seed'] + 2) % (5 if g == 'm' else 6)], 600, 760, f'Team {i+1}')
    h = sp['hero']
    extra = search_card('hero', h['box'], h['fields'], h['boxbtn'], 'quote', 'Thank you! We will contact you shortly.') if h.get('box') else ''
    HERO = hero(h['kind'], 'hero', h['pre'], h['title'], h['text'], [(h['b1'], 'contact.html', ''), (h['b2'], 'services.html', 'line' + (' light' if h['kind'] in ('full', 'search') else ''))], 'hero', sp['stats'][:3] if h['kind'] in ('split', 'center') else (), extra)
    TM = sp.get('tms', TM_DEFAULT)
    S = {
     'features': lambda: features('why', 'Why choose us', sp['why'], 'WHY CHOOSE US', sp['why_title'], sp['why_sub'], len(sp['why']) if len(sp['why']) in (2, 3, 4) else 4, sp.get('fk', 'card')),
     'services': lambda: cards_img('svc', 'Services', svc[:sp.get('svc_home', 6)], sp.get('svc_small', 'OUR SERVICES'), sp['svc_title'], sp['svc_sub'], 3, sp.get('sk', 'cardimg')),
     'about': lambda: about('abt', 'About us', 'ABOUT ' + b.upper(), sp['about_title'], sp['about_text'], sp['checks'], 'about1', 'about2', (sp['stats'][0][0], sp['stats'][0][1] or '+', sp['stats'][0][2].lower()), ('About us', 'about.html'), sp.get('flip', False)),
     'stats': lambda: stats_band('stats', 'Numbers', sp['stats']),
     'steps': lambda: steps('proc', 'How it works', sp['steps'], 'HOW IT WORKS', sp['steps_title']),
     'projects': lambda: projects('pj', 'Projects', pj[:6], sp['cats'], sp.get('pj_small', 'OUR WORK'), sp['pj_title'], sp.get('pj_sub', '')),
     'tms': lambda: testimonials('tm', 'Reviews', [(t[0], t[1], t[2], f'av_{i}') for i, t in enumerate(TM)], 'REVIEWS', sp.get('tm_title', 'What our customers say')),
     'cta': lambda: cta('cta', 'Call to action', sp['cta_title'], sp['cta_text'], (sp['cta'], 'contact.html'), ('Call us', 'tel:'), 'banner'),
     'faq': lambda: faq('faq', 'Questions', sp['faq'], 'FAQ', 'Questions we hear most'),
     'logos': lambda: logos('logos', 'Partners', sp.get('logos', ['NORTHGATE', 'Urban Core', 'METROLINE', 'Cedar & Co', 'ALTUS', 'Bluepeak']), sp.get('logos_title', 'Trusted by customers and partners')),
     'team': lambda: team('team', 'Our team', [(f'team_{i}', n, r) for i, (n, r) in enumerate(sp.get('team', [('Samuel Bright', 'Founder'), ('Amara Okonkwo', 'Operations lead'), ('Idris Yusuf', 'Lead specialist'), ('Lena Park', 'Customer care')]))], 'OUR TEAM', sp.get('team_title', 'The people behind the work')),
     'newsletter': lambda: newsletter('nl', 'Newsletter', 'News and offers in your inbox', 'One short email a month with updates and tips.'),
     'pricing': lambda: pricing('pl', 'Pricing', sp['plans'], 'PRICING', sp.get('pl_title', 'Simple, transparent pricing'), sp.get('pl_sub', '')) if has_pl else '',
     'bars': lambda: sec('skills', 'Our expertise', f'<div class="split"><div class="reveal">{M("about2", "Photo", "abimg")}</div><div class="reveal"><div class="sh left"><small>{T("skills_small", "OUR EXPERTISE", "span", "Expertise small heading")}</small><h2>{T("skills_title", sp.get("bars_title", "Skills you can rely on"), "span", "Expertise heading")}</h2></div>{bars("sk", sp.get("bars", [("Quality", 95), ("Service", 92), ("Experience", 90)]), "Skill")}</div></div>', 'alt'),
    }
    s.page('index.html', f'{b} – {sp["tagline"]}', sp['tagline'], HERO + ''.join(S[k]() for k in sp['home']))
    P('bio', sp['about_pid2'], 1000, 720, 'Our story')
    s.page('about.html', f'About – {b}', f'About {b}', page_title('ab_pt', 'About ' + b, sp['about_sub'], 'banner') + about('story', 'Our story', 'OUR STORY', sp['about_title'], sp['about_text'] + ' ' + sp['about_more'], sp['checks'], 'bio', 'about1', (sp['stats'][1][0], sp['stats'][1][1] or '+', sp['stats'][1][2].lower()), None, True) + stats_band('ab_stats', 'Numbers', sp['stats']) + S['team']() + S['tms']() + S['cta']())
    sv = ''.join(sec(f'sv_{i}', t, f'<div class="split ab{" flip" if i % 2 else ""}"><div class="abpic reveal">{M(f"svc_{i}", t + " photo", "abimg")}</div><div class="abtx reveal"><small>{T(f"sv_{i}_s", "SERVICE", "span", t + " small heading")}</small><h2>{T(f"sv_{i}_h", t, "span", t + " heading")}</h2><p class="lead">{T(f"sv_{i}_p", d + " We tailor every job to your needs and explain the cost before we start.", "span", t + " text")}</p><ul class="checks"><li>{ico("check",16)}<span>{T(f"sv_{i}_c1", "Clear, upfront pricing", "span", t + " point 1")}</span></li><li>{ico("check",16)}<span>{T(f"sv_{i}_c2", "Qualified, insured specialists", "span", t + " point 2")}</span></li><li>{ico("check",16)}<span>{T(f"sv_{i}_c3", "Satisfaction guaranteed", "span", t + " point 3")}</span></li></ul>{btn(f"sv_{i}_b", sp["cta"], "contact.html", "c1", label=t + " button")}</div></div>', 'alt' if i % 2 == 0 else '') for i, (ic, t, d, pid) in enumerate(sp['services']))
    s.page('services.html', f'{sp.get("svc_nav", "Services")} – {b}', 'Our services', page_title('sv_pt', sp.get('svc_nav', 'Our services'), sp['svc_sub'], 'banner') + sv + S['steps']() + S['faq']())
    if has_pj: s.page('projects.html', f'{sp.get("pj_nav", "Projects")} – {b}', 'Projects', page_title('pj_pt', sp.get('pj_nav', 'Projects'), sp.get('pj_sub', 'A selection of recent work.'), 'banner') + projects('pjp', 'All projects', pj, sp['cats'], '', sp['pj_title'], '') + S['tms']() + S['cta']())
    if has_pl: s.page('pricing.html', f'Pricing – {b}', 'Pricing', page_title('pl_pt', 'Pricing', sp.get('pl_sub', 'Simple, transparent pricing.'), 'banner') + S['pricing']() + S['faq']() + S['cta']())
    s.page('contact.html', f'Contact – {b}', 'Contact us', page_title('ct_pt', 'Contact us', 'We reply within one working day.', 'banner') + contact_block('ct', 'Contact form', 'How can we help?', 'Send a message, call us or visit the office.', sp.get('fields', [('name', 'text', 'Your name', True), ('email', 'email', 'Email', True), ('phone', 'tel', 'Phone', False), ('message', 'textarea', 'Message', True)]), 'contact', 'Send us a message', 'Get in touch', sp.get('map', (40.7128, -74.006))))
    return s
def run(SPECS, argv):
    only = argv
    for sp in SPECS:
        if only and sp['slug'] not in only: continue
        s = build(sp); s.build(); z = s.zip(); print('built', sp['slug'], len(s.pages), 'pages', len(s.jobs), 'photos', round(os.path.getsize(z) / 1e6, 1), 'MB')
