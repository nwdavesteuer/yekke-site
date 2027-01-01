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
    # the still with a quote in it stays off public pages until the person quoted has agreed ("quote_public": true)
    quoted = 'quote' in s and (private or preview or s['quote_public'])
    if quoted:
        s = {**s, 'poster': s['quote_poster'], 'tall_poster': s['quote_tall_poster']}
    if private:
        s = {**s, 'video': '/private' + s['video'], 'poster': '/private' + s['poster'],
             **{k: '/private' + s[k] for k in ('phone', 'tall', 'tall_poster') if k in s}}
    text = entry(s['slug'])
    values = {k: e(v) for k, v in s.items() if isinstance(v, str)}
    values['quote_label'] = f'. On the still: {e(s["quote"])}' if quoted else ''
    values['journal'] = f'<article class="journal">{text}</article>' if text else ''
    ded = [(t, a) for k, a in (('dedication', ' lang="en"'), ('dedication_ar', ' lang="ar" dir="rtl"')) if (t := s.get(k))]
    values['dedication'] = ('<section class="ded" aria-label="Dedication">' + ''.join(f'<div{a}>' + ''.join(f'<p>{e(x)}</p>' for x in t) + '</div>' for t, a in ded)
                            + '</section>\n') if ded else ''
    values['note'] = f'{e(s["length"])}. A work in progress. {e(s["about"])} ' if s['about'] else ''  # no "about": only the listen link
    # an upright phone gets the vertical cut; the still follows by script, since poster can't be chosen in HTML
    tall = f'<source src="{e(s["tall"])}" media="(max-width: 760px) and (orientation: portrait)" type="video/mp4">' if 'tall' in s else ''
    values['tall'] = ' tall' if tall else ''
    values['tall_script'] = ("<script>if(matchMedia('(max-width: 760px) and (orientation: portrait)').matches)"
                             f"document.querySelector('video').poster='{s['tall_poster']}'</script>\n") if tall else ''
    small = f'<source src="{e(s["phone"])}" media="(max-width: 760px)" type="video/mp4">' if 'phone' in s else ''
    values['sources'] = f'{tall}{small}<source src="{e(s["video"])}" type="video/mp4">'
    values['others'] = ''.join(
        f'<a href="{e(o.get("locked") or "/songs/" + o["slug"])}"><img src="{e("/attention_still.jpg?v=tree1" if "locked" in o else o["poster"])}" alt="" loading="lazy">'
        f'<b>{e(o["title"])}</b><span>{"Coming soon" if "locked" in o else e(o["album"])}</span></a>'
        for o in songs if o['slug'] != s['slug'])
    page = re.sub(r'\{\{(\w+)\}\}', lambda m: values[m[1]], template)
    if private:  # other song pages aren't public yet, and nothing should index or preview this one
        page = re.sub(r'<section class="more">.*?</section>\n', '', page, flags=re.S)
        page = re.sub(r'<(?:meta property="og:|link rel="canonical")[^>]*>\n', '', page)
        # someone already unlocked can still arrive by a link with the password in it: clear the address bar
        page = page.replace('</body>', "<script>if(location.hash.startsWith('#k='))history.replaceState(null,'',location.pathname)</script>\n</body>", 1)
        page = page.replace('<title>', '<meta name="robots" content="noindex">\n<title>', 1)
    dest = out / s['slug'] / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding='utf-8')
    print(dest)
