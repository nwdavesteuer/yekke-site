#!/usr/bin/env python3
"""Build public/songs/<slug>/index.html from songs.json and journal/<slug>.md.

--private SLUG builds one page behind the password, at public/private/<slug>/.
--preview DIR builds every page into DIR and marks missing entries.
"""
import html, json, re, sys
from pathlib import Path

HERE = Path(__file__).parent
preview = sys.argv[1:2] == ['--preview']
private = sys.argv[2] if sys.argv[1:2] == ['--private'] else ''
out = Path(sys.argv[2]) if preview else HERE.parent / 'public' / ('private' if private else 'songs')
e = html.escape


def inline(t):
    t = e(t)
    t = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)', r'<img src="\2" alt="\1" loading="lazy">', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2">\1</a>', t)
    return re.sub(r'\*([^*]+)\*', r'<em>\1</em>', t)


def entry(slug):
    raw = (HERE / 'journal' / f'{slug}.md').read_text(encoding='utf-8').strip()
    date = ''
    if m := re.match(r'date:\s*(.+)\n?', raw):
        date, raw = m[1].strip(), raw[m.end():].strip()
    if not raw:
        if not preview:
            return ''
        return '<div class="todo">Your entry goes here. Any length works.</div>'
    body = ''.join(f'<h2>{inline(b[3:])}</h2>' if b.startswith('## ') else f'<p>{inline(b)}</p>'
                   for b in re.split(r'\n\s*\n', raw))
    return (f'<p class="date">{e(date)}</p>' if date else '') + body + '<p class="sig">David</p>'


songs = json.loads((HERE / 'songs.json').read_text(encoding='utf-8'))
template = (HERE / 'template.html').read_text(encoding='utf-8')
for s in songs:
    if private and s['slug'] != private:
        continue
    if not private and not preview and 'locked' in s:  # not public yet: only the page behind the password
        continue
    if private:
        s = {**s, 'video': '/private' + s['video'], 'poster': '/private' + s['poster'],
             **({'phone': '/private' + s['phone']} if 'phone' in s else {})}
    text = entry(s['slug'])
    values = {k: e(v) for k, v in s.items()}
    values['journal'] = f'<article class="journal">{text}</article>' if text else ''
    small = f'<source src="{e(s["phone"])}" media="(max-width: 760px)" type="video/mp4">' if 'phone' in s else ''
    values['sources'] = f'{small}<source src="{e(s["video"])}" type="video/mp4">'
    values['others'] = ''.join(
        f'<a href="{e(o.get("locked") or "/songs/" + o["slug"])}"><img src="{e("/attention_still.jpg?v=tree1" if "locked" in o else o["poster"])}" alt="" loading="lazy">'
        f'<b>{e(o["title"])}</b><span>{"Coming soon" if "locked" in o else e(o["album"])}</span></a>'
        for o in songs if o['slug'] != s['slug'])
    page = re.sub(r'\{\{(\w+)\}\}', lambda m: values[m[1]], template)
    if private:  # other song pages aren't public yet, and nothing should index or preview this one
        page = re.sub(r'<section class="more">.*?</section>\n', '', page, flags=re.S)
        page = re.sub(r'<(?:meta property="og:|link rel="canonical")[^>]*>\n', '', page)
        page = page.replace('<title>', '<meta name="robots" content="noindex">\n<title>', 1)
    dest = out / s['slug'] / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding='utf-8')
    print(dest)
