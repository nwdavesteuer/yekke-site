#!/usr/bin/env python3
"""Build public/songs/<slug>/index.html from songs.json and journal/<slug>.md."""
import html, json, re, sys
from pathlib import Path

HERE = Path(__file__).parent
preview = sys.argv[1:2] == ['--preview']
out = Path(sys.argv[2]) if preview else HERE.parent / 'public' / 'songs'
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
    text = entry(s['slug'])
    values = {k: e(v) for k, v in s.items()}
    values['journal'] = f'<article class="journal">{text}</article>' if text else ''
    values['others'] = ''.join(
        f'<a href="/songs/{o["slug"]}"><img src="{e(o["poster"])}" alt="" loading="lazy"><b>{e(o["title"])}</b><span>{e(o["album"])}</span></a>'
        for o in songs if o is not s)
    page = re.sub(r'\{\{(\w+)\}\}', lambda m: values[m[1]], template)
    dest = out / s['slug'] / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding='utf-8')
    print(dest)
