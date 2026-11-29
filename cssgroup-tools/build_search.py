#!/usr/bin/env python3
"""Builds 'css group/search-data.js' (the website search index) from the site's HTML pages.
Run again whenever page wording in the HTML changes:  python3 cssgroup-tools/build_search.py"""
import glob, html, json, os, re
from html.parser import HTMLParser
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'css group')
SKIP = {'admin.html', 'article.html', 'maintenance.html'}
GROUP = {'agriculture.html': 'Service', 'construction.html': 'Service', 'energy.html': 'Service', 'aviation.html': 'Service', 'real-estate.html': 'Service', 'ict.html': 'Service', 'services.html': 'Service'}
class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.in_main = 0; s.skip = 0; s.title = ''; s.in_title = 0; s.h1 = ''; s.in_h1 = 0; s.parts = []; s.desc = ''; s.cur = None
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == 'title': s.in_title = 1
        if t == 'meta' and a.get('name') == 'description': s.desc = a.get('content', '')
        if t == 'main': s.in_main += 1
        if t in ('script', 'style', 'noscript', 'svg'): s.skip += 1
        if s.in_main and t == 'h1': s.in_h1 = 1
        if s.in_main and t in ('h1', 'h2', 'h3', 'h4', 'p', 'li', 'blockquote', 'span', 'a', 'em', 'strong', 'b'): s.cur = t
    def handle_endtag(s, t):
        if t == 'title': s.in_title = 0
        if t == 'main': s.in_main = max(0, s.in_main - 1)
        if t in ('script', 'style', 'noscript', 'svg'): s.skip = max(0, s.skip - 1)
        if t == 'h1': s.in_h1 = 0
    def handle_data(s, d):
        if s.in_title: s.title += d
        if s.skip: return
        d = re.sub(r'\s+', ' ', d).strip()
        if not d: return
        if s.in_h1: s.h1 += (' ' if s.h1 else '') + d
        if s.in_main: s.parts.append(d)
docs = []
for f in sorted(glob.glob(os.path.join(SITE, '*.html'))):
    n = os.path.basename(f)
    if n in SKIP: continue
    p = P(); p.feed(open(f, encoding='utf-8').read())
    title = p.h1 or html.unescape(p.title).split('–')[0].strip() or n
    if n == 'index.html': title = 'Home – CSS Group of Companies'
    text = ' '.join(dict.fromkeys(p.parts)); text = re.sub(r'\s+', ' ', text)[:1800]
    docs.append({'g': GROUP.get(n, 'Page'), 't': re.sub(r'\s+', ' ', title)[:120], 'u': n, 'd': html.unescape(p.desc)[:220], 'x': text})
open(os.path.join(SITE, 'search-data.js'), 'w', encoding='utf-8').write('/* website search index - built by cssgroup-tools/build_search.py */\nwindow.SITE_SEARCH = ' + json.dumps(docs, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(len(docs), 'pages indexed')
