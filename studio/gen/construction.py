"""Construction, roofing and architecture templates (8 sites)."""
import sys; sys.path.insert(0, '/home/user/Efotos/studio/gen')
from core import *
CREW = [8961064, 10202856, 4956920, 8961030, 34670929, 8961007, 28196526]; CRANE = [13227041, 5504388, 7108780, 5505119, 4513940, 34911458, 13832413]
PLANS = [6615235, 6614757, 6614747, 6615095]; MACH = [11973725, 14651, 14484405, 5125782, 15363869]; GLASS = [8529658, 2020156, 210680, 5258586, 532569, 11511828, 8704354, 7396896, 6565123, 439379]
WELD = [29543207, 31436895, 31349535, 14539151, 14539147, 31349534]; MEN = [7821736, 4183527, 12311542, 33844626, 6757964]; WOMEN = [29852895, 30004322, 34381970, 40062811, 1181686, 13801483]
SERVICE_COPY = {
 'build': ('hardhat', 'Residential building', 'Homes built on time and on budget, from foundation to finishing.'),
 'comm': ('building', 'Commercial construction', 'Offices, retail and mixed-use buildings delivered to a high standard.'),
 'reno': ('tool', 'Renovation and remodelling', 'Careful upgrades that add space, value and comfort to existing buildings.'),
 'plan': ('ruler', 'Design and planning', 'Drawings, permits and cost plans so there are no surprises on site.'),
 'steel': ('wrench', 'Steel and structural work', 'Certified welding and fabrication for frames, roofs and heavy structures.'),
 'roof': ('home', 'Roofing', 'New roofs, repairs and waterproofing that keep every building dry.'),
 'mach': ('truck', 'Equipment and earthworks', 'Excavation, grading and site preparation with our own heavy equipment.'),
 'mgmt': ('layers', 'Project management', 'One accountable team managing schedules, suppliers and safety.'),
}
def quote_card(p):
    return f'<div class="qcard reveal"><h3>{T(p+"_qt", "Get a free quote", "span", "Hero form heading")}</h3><p>{T(p+"_qs", "Tell us about your project. We reply within one working day.", "span", "Hero form text")}</p>' + form_html('quote', [('name', 'text', 'Your name', True), ('phone', 'tel', 'Phone', True), ('email', 'email', 'Email', True), ('service', 'select', 'Service', False, ['Building', 'Renovation', 'Roofing', 'Design']), ('message', 'textarea', 'Project details')], 'Request my quote', 'Thank you! We will call you within one working day.') + '</div>'

def build(sp):
    s = Site(sp['slug'], sp['brand'], 'construction', sp['design'], sp['fonts'], sp.get('icon', 'hardhat'), sp['hd'], dict(css=sp.get('css', '')), sp.get('site'), desc=sp['tagline'])
    P = s.photo; b = sp['brand']; crew = sp['crew']; 
    nav_items = [('Home', 'index.html'), ('About', 'about.html'), ('Services', 'services.html', [(SERVICE_COPY[k][1], f'services.html#{k}') for k in sp['services'][:4]] if sp.get('dropdown') else []), ('Projects', 'projects.html'), ('Contact', 'contact.html')]
    s.header_html = header(b, nav_items, (sp.get('cta', 'Get a quote'), 'contact.html'), sp['hd'], sp.get('icon', 'hardhat'))
    s.footer_html = footer(b, sp['blurb'], [('Company', [('About us', 'about.html'), ('Projects', 'projects.html'), ('Contact', 'contact.html')]), ('Services', [(SERVICE_COPY[k][1], f'services.html#{k}') for k in sp['services'][:4]])], sp.get('ftkind', 'cols'), sp.get('icon', 'hardhat'), (sp['ftcta'], 'Start your project', 'contact.html') if sp.get('ftcta') else None)
    # photos
    P('hero', sp['hero_pid'], 1800, None, 'Hero photo'); P('about1', crew[0], 1000, None, 'Team on site'); P('about2', crew[1], 700, 520, 'Site meeting'); P('banner', sp['banner_pid'], 1600, None, 'Banner')
    svc = []
    for i, k in enumerate(sp['services']):
        P(f'svc_{k}', sp['svc_pids'][i % len(sp['svc_pids'])], 900, 640, SERVICE_COPY[k][1]); svc.append((f'svc_{k}', SERVICE_COPY[k][1], SERVICE_COPY[k][2], f'services.html#{k}'))
    pj = []
    for i, (t, c, pl) in enumerate(sp['projects']):
        P(f'pj_{i}', sp['pj_pids'][i % len(sp['pj_pids'])], 900, 680, t); pj.append((f'pj_{i}', t, c, pl))
    tm = []; people = []
    for i, g in enumerate('mfm'): P(f'av_{i}', (MEN if g == 'm' else WOMEN)[(i + sp['seed']) % (5 if g == 'm' else 6)], 160, 160, f'Client {i+1}'); tm.append(i)
    TMS = [('They finished two weeks early and the quality is outstanding. Communication was clear from day one.', 'Daniel Okoro', 'Homeowner'), ('A professional crew that respects the site, the schedule and the budget. We will hire them again.', 'Sarah Mitchell', 'Property developer'), ('Safety and neatness stood out. Every milestone was reported before we had to ask.', 'Michael Adeyemi', 'Operations director')]
    testi = [(q, n, r, f'av_{i}') for i, (q, n, r) in enumerate(TMS)]
    TEAM = [('Samuel Bright', 'Founder and lead builder'), ('Amara Okonkwo', 'Project manager'), ('Idris Yusuf', 'Site engineer'), ('Lena Park', 'Design lead')]
    team_items = []
    for i, (n, r) in enumerate(TEAM): g = 'mfmf'[i]; P(f'team_{i}', (MEN if g == 'm' else WOMEN)[(i + sp['seed'] + 1) % (5 if g == 'm' else 6)], 600, 760, n); team_items.append((f'team_{i}', n, r))
    stats = [(sp['yrs'], '+', 'Years of experience'), (sp['proj'], '+', 'Projects completed'), (sp['crewn'], '+', 'Skilled workers'), (98, '%', 'Client satisfaction')]
    h = sp['hero']
    extra = quote_card('hero') if h.get('quote') else ''
    home = []
    HERO = hero(h['kind'], 'hero', h['pre'], h['title'], h['text'], [(h['b1'], 'contact.html', ''), (h['b2'], 'projects.html', 'line' + (' light' if h['kind'] in ('full', 'search') else ''))], 'hero', stats[:3] if h['kind'] in ('split', 'center') else (), extra)
    SEC = {
     'logos': lambda: logos('logos', 'Trusted by', ['NORTHGATE', 'Urban Core', 'METROLINE', 'Cedar & Co', 'ALTUS', 'Bluepeak'], 'Trusted by developers, councils and homeowners'),
     'features': lambda: features('why', 'Why choose us', [('shield', 'Safety first', 'Certified crews, daily toolbox talks and zero-compromise site rules.'), ('award', 'Proven quality', 'Independent inspections at every stage before hand-over.'), ('clock', 'On-time delivery', 'Clear schedules with weekly progress reports you can rely on.'), ('coin', 'Fair, fixed pricing', 'Transparent quotes with no hidden extras once we start.')], 'WHY CHOOSE US', sp['why_title'], 'A builder you can trust from the first sketch to the final handshake.', 4, sp.get('fk', 'card')),
     'about': lambda: about('abt', 'About us', 'ABOUT ' + b.upper(), sp['about_title'], sp['about_text'], ['Licensed, insured and fully certified crews', 'Fixed-price contracts with weekly reporting', 'Quality checks and a written warranty on every job', 'Local suppliers and responsible waste handling'], 'about1', 'about2', (sp['yrs'], '+', 'years building trust'), ('Read our story', 'about.html'), sp.get('flip', False)),
     'services': lambda: cards_img('svc', 'Our services', svc[:6], 'WHAT WE DO', 'Construction services for every stage', 'From the first drawing to the last coat of paint, we handle it all.', 3, sp.get('sk', 'cardimg')),
     'stats': lambda: stats_band('stats', 'Numbers', stats),
     'steps': lambda: steps('proc', 'How we work', [('Free consultation', 'We visit, listen and measure so the plan fits your needs.'), ('Plan and quote', 'Drawings, schedule and a fixed price you can approve.'), ('Build', 'Our crews deliver with daily updates and strict safety.'), ('Hand-over', 'Final inspection, clean site and a written warranty.')], 'OUR PROCESS', 'A simple process, from idea to keys'),
     'projects': lambda: projects('pj', 'Recent projects', pj[:6], sp['cats'], 'OUR WORK', 'Projects we are proud of', 'A selection of recent work across homes, offices and industrial sites.'),
     'tms': lambda: testimonials('tm', 'Client reviews', testi, 'TESTIMONIALS', 'What our clients say'),
     'bars': lambda: sec('skills', 'Our expertise', f'<div class="split"><div class="reveal">{M("about2", "Site meeting", "abimg")}</div><div class="reveal"><div class="sh left"><small>{T("skills_small", "OUR EXPERTISE", "span", "Expertise small heading")}</small><h2>{T("skills_title", "Skills that build things to last", "span", "Expertise heading")}</h2><p>{T("skills_text", "Engineering, craft and careful planning come together on every site we run.", "span", "Expertise text")}</p></div>{bars("sk", [("Engineering", 92), ("Architecture", 84), ("Construction", 96), ("Safety management", 98)], "Skill")}</div></div>', 'alt'),
     'cta': lambda: cta('cta', 'Call to action', sp['cta_title'], 'Tell us about your project and get a free, no-obligation quote.', ('Request a quote', 'contact.html'), ('Call us', 'tel:'), 'banner'),
     'team': lambda: team('team', 'Our team', team_items, 'OUR TEAM', 'The people behind the work'),
     'faq': lambda: faq('faq', 'Questions', [('Do you offer free quotes?', 'Yes. We visit the site, discuss your goals and send a written fixed-price quote at no cost.'), ('How long does a typical project take?', 'It depends on size. We give a clear schedule with the quote and report progress every week.'), ('Are you insured and licensed?', 'Fully. Our certificates are available on request and our crews are trained and certified.'), ('Do you give a warranty?', 'Yes, a written warranty covers workmanship and materials after hand-over.')], 'FAQ', 'Questions we hear most'),
     'newsletter': lambda: newsletter('nl', 'Newsletter', 'Building tips in your inbox', 'One short email a month with project news and maintenance tips.'),
    }
    s.page('index.html', f'{b} – {sp["tagline"]}', sp['tagline'], HERO + ''.join(SEC[k]() for k in sp['home']))
    # about
    P('bio', crew[2], 1000, 720, 'Our story')
    s.page('about.html', f'About us – {b}', f'About {b}', page_title('ab_pt', 'About ' + b, 'Builders, engineers and craftspeople with one goal: great buildings, delivered right.', 'banner') + about('story', 'Our story', 'OUR STORY', sp['about_title'], sp['about_text'] + ' We grew from a small crew into a full construction company by treating every project like our own home.', ['Founded on honest quotes and clear communication', 'Own equipment, own crews, no surprise subcontractors', 'Safety record better than the industry average', 'Aftercare team that answers the phone'], 'bio', 'about2', (sp['yrs'], '+', 'years of building'), None, True) + stats_band('ab_stats', 'Numbers', stats) + SEC['features']() + SEC['team']() + SEC['cta']())
    # services
    sv_secs = ''
    for i, k in enumerate(sp['services']):
        ic, t, d = SERVICE_COPY[k]
        sv_secs += sec(f'sv_{k}', t, f'<div class="split ab{" flip" if i % 2 else ""}" id="{k}"><div class="abpic reveal">{M(f"svc_{k}", t + " photo", "abimg")}</div><div class="abtx reveal"><small>{T(f"sv_{k}_s", "SERVICE", "span", t + " small heading")}</small><h2>{T(f"sv_{k}_h", t, "span", t + " heading")}</h2><p class="lead">{T(f"sv_{k}_p", d + " Every job starts with a site visit and a written, fixed-price plan.", "span", t + " text")}</p><ul class="checks"><li>{ico("check",16)}<span>{T(f"sv_{k}_c1", "Free assessment and quote", "span", t + " point 1")}</span></li><li>{ico("check",16)}<span>{T(f"sv_{k}_c2", "Qualified, insured crews", "span", t + " point 2")}</span></li><li>{ico("check",16)}<span>{T(f"sv_{k}_c3", "Written warranty on completion", "span", t + " point 3")}</span></li></ul>{btn(f"sv_{k}_b", "Request a quote", "contact.html", "c1", label=t + " button")}</div></div>', 'alt' if i % 2 == 0 else '')
    s.page('services.html', f'Services – {b}', 'Our construction services', page_title('sv_pt', 'Our services', 'Everything you need to plan, build and maintain.', 'banner') + sv_secs + SEC['steps']() + SEC['faq']())
    # projects
    s.page('projects.html', f'Projects – {b}', 'Recent projects', page_title('pj_pt', 'Our projects', 'A selection of recent work.', 'banner') + projects('pjp', 'All projects', pj, sp['cats'], 'PORTFOLIO', 'Work across every sector') + SEC['tms']() + SEC['cta']())
    # contact
    s.page('contact.html', f'Contact – {b}', 'Contact us', page_title('ct_pt', 'Contact us', 'Tell us about your project. We reply within one working day.', 'banner') + contact_block('ct', 'Contact form', 'Let us talk about your project', 'Use the form, call or visit our office.', [('name', 'text', 'Your name', True), ('email', 'email', 'Email', True), ('phone', 'tel', 'Phone', False), ('service', 'select', 'Service', False, ['Building', 'Renovation', 'Roofing', 'Design', 'Other']), ('message', 'textarea', 'Project details', True)], 'contact', 'Send us a message', 'Get in touch', sp.get('map', (40.7128, -74.0060))))
    return s
