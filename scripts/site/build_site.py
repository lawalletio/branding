#!/usr/bin/env python3
"""Builds the brand site into _site/. Standard library only.

    python3 scripts/site/build_site.py
    python3 -m http.server -d _site 4311      # then open http://localhost:4311

Nothing on the site is written by hand. Pages come from the Markdown files, galleries from the folders and the
token page from tokens/tokens.json, so a file added to the kit appears on the site. .github/workflows/site.yml
rebuilds and publishes it on every push to main. The build fails if a page links to a file that is not there."""
import html, json, os, re, shutil, struct, subprocess, sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
HERE, OUT = Path(__file__).parent, ROOT / '_site'
REPO = 'https://github.com/lawalletio/branding'
SKIP = {'.git', '.github', 'node_modules', '_site', '__pycache__', 'scripts', '.claude', '.DS_Store'}
SOURCE = {'.py', '.sh', '.json', '.cjs', '.ts', '.js', '.css', '.yml', ''}   # linked on GitHub, where they read better
STATUS = 'final|carried|measured|open'
E = html.escape
read = lambda p: (ROOT / p).read_text(encoding='utf-8')
files = lambda pattern: sorted(p.relative_to(ROOT).as_posix() for p in ROOT.glob(pattern))

# ---------------------------------------------------------------- where everything goes

def find_pages():
    """Markdown file → its page. A README becomes the page of its folder."""
    fixed = {'README.md': 'index.html', 'CLAUDE.md': 'agents.html', 'guidelines/README.md': 'guidelines/index.html'}
    pages = {}
    for src in files('**/*.md'):
        if SKIP & set(src.split('/')): continue
        folder, name = os.path.split(src)
        pages[src] = fixed.get(src) or (folder + '.html' if name == 'README.md' else src[:-3].lower() + '.html')
    return pages

PAGES = find_pages()
# A link to a folder goes to the page that shows it. Folders that are not here link to GitHub.
DIRS = {'guidelines': 'guidelines/index.html', 'logo': 'logo.html', 'tokens': 'tokens.html', 'symbols': 'symbols.html',
        'icons': 'symbols.html', 'components': 'components.html', 'social': 'social.html', 'examples': 'examples.html'}

def url(link, src, out):
    """A link as written in the file `src`, as it must read on the page `out`."""
    if re.match(r'[a-z]+:|#|//', link): return link
    path, tail = re.match(r'([^?#]*)(.*)', link).groups()
    target = os.path.normpath(os.path.join(os.path.dirname(src), path))
    if target.startswith('..'): return link
    if target in PAGES: target = PAGES[target]
    elif (ROOT / target).is_dir():
        if target.split('/')[0] not in DIRS: return f'{REPO}/tree/main/{target}'
        target = DIRS[target.split('/')[0]]
    elif not (ROOT / target).exists(): return link          # the check at the end reports it
    elif Path(target).suffix in SOURCE: return f'{REPO}/blob/main/{target}{tail}'
    return os.path.relpath(target, os.path.dirname(out) or '.') + tail

def size(path):
    """Pixel size of a PNG or WebP of the kit, so a page keeps its layout while pictures load. None for anything else."""
    b = (ROOT / path).read_bytes()[:32] if (ROOT / path).is_file() else b''
    if b[:8] == b'\x89PNG\r\n\x1a\n': return struct.unpack('>II', b[16:24])
    if b[8:16] == b'WEBPVP8X': return 1 + int.from_bytes(b[24:27], 'little'), 1 + int.from_bytes(b[27:30], 'little')
    if b[8:16] == b'WEBPVP8 ': return tuple(n & 0x3FFF for n in struct.unpack('<HH', b[26:30]))
    if b[8:16] == b'WEBPVP8L': return 1 + (n := int.from_bytes(b[21:25], 'little')) % 16384, 1 + (n >> 14) % 16384

# ---------------------------------------------------------------- Markdown, the subset the kit writes

def plain(s):
    return re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', s).replace('`', '').replace('*', '').replace('\\|', '|')

def slug(s, seen=None):
    s = re.sub(r'[^\w\- ]', '', plain(s).lower()).replace(' ', '-')      # the ids GitHub gives headings
    if seen is not None:
        seen[s] = seen.get(s, -1) + 1
        if seen[s]: s += f'-{seen[s]}'
    return s

def inline(s, src, out):
    codes, held = [], []
    def hold(h):
        held.append(h); return f'\x00{len(held) - 1}\x00'
    def keep_code(m):
        codes.append(m.group(1).replace('\\|', '|')); return f'\x01{len(codes) - 1}\x01'
    def code(i, link):
        t = codes[int(i)]
        h = '<code>' + (f'<i class="sw" style="background:{t}"></i>' if re.fullmatch(r'#[0-9A-Fa-f]{6}', t) else '') + E(t) + '</code>'
        # a path to a file of the kit becomes a link to it
        if link and re.fullmatch(r'[\w./-]+', t) and ('/' in t or t.endswith('.md')):
            for base in ('', os.path.dirname(src)):
                p = os.path.normpath(os.path.join(base, t))
                if not p.startswith('..') and (ROOT / p).exists():
                    return f'<a class="path" href="{E(url(os.path.relpath(p, os.path.dirname(src) or "."), src, out))}">{h}</a>'
        return h
    def emph(s):
        s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
        return re.sub(r'(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', s)
    def image(m):
        alt, link = m.group(1).replace('"', '&quot;'), html.unescape(m.group(2))
        wh = size(os.path.normpath(os.path.join(os.path.dirname(src), link)))
        return hold(f'<img src="{E(url(link, src, out))}" alt="{alt}"' + (' width="%d" height="%d"' % wh if wh else '') + ' loading="lazy">')
    def anchor(m):
        text = emph(re.sub(r'\x01(\d+)\x01', lambda c: code(c.group(1), False), m.group(1)))
        href = url(html.unescape(m.group(2)), src, out)
        new = ' target="_blank" rel="noopener"' if href.startswith('http') else ''
        return hold(f'<a href="{E(href)}"{new}>{text}</a>')
    s = re.sub(r'`([^`]+)`', keep_code, s)
    s = E(s, quote=False)
    s = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)', image, s)
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', anchor, s)
    s = re.sub(r'(?<![\w/"=])(https://[^\s<)]+[\w/])', lambda m: hold(f'<a href="{m.group(1)}" target="_blank" rel="noopener">{m.group(1)}</a>'), s)
    s = emph(s)
    s = re.sub(r'\x01(\d+)\x01', lambda c: code(c.group(1), True), s)
    while '\x00' in s: s = re.sub(r'\x00(\d+)\x00', lambda h: held[int(h.group(1))], s)
    return s

def markdown(text, src, out, seen=None):
    """→ (html, [(level, id, title)])"""
    lines, body, heads, i = text.split('\n'), [], [], 0
    seen = {} if seen is None else seen
    inl = lambda s: inline(s, src, out)
    block = r'```|#{1,4} |\||>|[-*] |\d+\. |<'
    def take(test):
        nonlocal i
        got = []
        while i < len(lines) and test(lines[i]): got.append(lines[i]); i += 1
        return got
    while i < len(lines):
        l = lines[i]
        if not l.strip(): i += 1
        elif l.startswith('```'):
            i += 1
            code = '\n'.join(take(lambda x: not x.startswith('```'))); i += 1
            body.append(f'<div class="code" data-lang="{E(l[3:].strip())}"><pre><code>{E(code)}</code></pre></div>')
        elif m := re.match(r'(#{1,4}) (.+)', l):
            i += 1
            n, id = len(m[1]), slug(m[2], seen)
            heads.append((n, id, plain(m[2])))
            body.append(f'<h{n} id="{id}">{inl(m[2])}<a class="anchor" href="#{id}" aria-label="Link to this section">#</a></h{n}>')
        elif l.startswith('|'):
            rows = [[c.strip() for c in re.split(r'(?<!\\)\|', r.strip().strip('|'))] for r in take(lambda x: x.startswith('|'))]
            head = rows.pop(0) if len(rows) > 1 and all(re.fullmatch(r':?-+:?', c) for c in rows[1]) else None
            if head is not None: rows.pop(0)
            tr = lambda cells, tag: '<tr>' + ''.join(f'<{tag}>{inl(c)}</{tag}>' for c in cells) + '</tr>'
            body.append('<div class="table"><table>' + (f'<thead>{tr(head, "th")}</thead>' if head and any(head) else '')
                        + '<tbody>' + ''.join(tr(r, 'td') for r in rows) + '</tbody></table></div>')
        elif l.startswith('>'):
            quote_lines = [re.sub(r'^> ?', '', x) for x in take(lambda x: x.startswith('>'))]
            inner, _ = markdown('\n'.join(quote_lines), src, out, seen)
            if quote_lines[0].startswith('Status:'):
                inner = re.sub(rf'<strong>({STATUS})</strong>', r'<b class="st \1">\1</b>', inner)
                body.append(f'<blockquote class="status">{inner}</blockquote>')
            else: body.append(f'<blockquote>{inner}</blockquote>')
        elif m := re.match(r'([-*]|(\d+)\.) ', l):
            mark = r'\d+\. ' if m[2] else r'[-*] '
            items = []
            while i < len(lines) and (re.match(mark, lines[i]) or (items and lines[i].startswith('  ') and lines[i].strip())):
                if re.match(mark, lines[i]): items.append(re.sub(mark, '', lines[i], count=1))
                else: items[-1] += ' ' + lines[i].strip()
                i += 1
            tag = f'ol start="{m[2]}"' if m[2] else 'ul'
            body.append(f'<{tag}>' + ''.join(f'<li>{inl(x)}</li>' for x in items) + f'</{tag[:2]}>')
        elif l.startswith('<'):
            raw = '\n'.join(take(lambda x: x.strip()))
            body.append(re.sub(r'\b(src|srcset|href)="([^"]+)"', lambda m: f'{m[1]}="{E(url(m[2], src, out))}"', raw))
        else:
            i += 1
            para = [l] + take(lambda x: x.strip() and not re.match(block, x))
            body.append(f'<p>{inl(" ".join(p.strip() for p in para))}</p>')
    return '\n'.join(body), heads

def section(text, name):
    """The body of a `## name` section of a Markdown file, or '' when there is none."""
    m = re.search(rf'^## {re.escape(name)}\n(.*?)(?=^## |\Z)', text, re.S | re.M)
    return m.group(1) if m else ''

def about(src):
    """What a card needs to know about a Markdown page: its title, statuses, first sentence and first picture."""
    text = re.sub(r'\A---\n.*?\n---\n', '', read(src), flags=re.S)
    title = re.search(r'^# (.+)', text, re.M)
    status = re.search(r'^> Status: (.*)', text, re.M)
    blocks = [b for b in re.split(r'\n\s*\n', text) if re.match(r'[A-Za-z*`"\[]', b)]
    picture = re.search(r'!\[[^\]]*\]\(([^)\s]+)\)', text)
    return {'src': src, 'out': PAGES[src], 'title': plain(title[1]) if title else src,
            'status': re.findall(rf'\*\*({STATUS})\*\*', status[1]) if status else [],
            'summary': plain(blocks[0].replace('\n', ' ')) if blocks else '',
            'picture': os.path.normpath(os.path.join(os.path.dirname(src), picture[1])) if picture else None}

def guidelines():
    """The guideline pages, in the order guidelines/README.md lists them; pages it does not list come last."""
    listed = [f'guidelines/{name}' for name in re.findall(r'\]\(([\w-]+\.md)\)', read('guidelines/README.md'))]
    every = [p for p in PAGES if re.fullmatch(r'guidelines/[\w-]+\.md', p) and p != 'guidelines/README.md']
    return [about(p) for p in dict.fromkeys([p for p in listed if p in every] + every)]

# ---------------------------------------------------------------- the frame around every page

BESPOKE = {}   # page → the function that draws it, filled in by @page

def page(out):
    def register(fn): BESPOKE[out] = fn; return fn
    return register

def navigation():
    groups = [
        ('', [('Overview', 'index.html')]),
        ('Guidelines', [('All guidelines', 'guidelines/index.html')] + [(g['title'], g['out']) for g in guidelines()]),
        ('Assets', [('Logo', 'logo.html'), ('Symbols and icons', 'symbols.html'), ('Fonts', 'fonts.html')]),
        ('Build', [('Tokens', 'tokens.html'), ('Components', 'components.html')]),
        ('Use cases', [('By task', 'use.html'), ('Social posts', 'social.html'), ('Web and app', 'examples.html')]),
        ('For AI', [('DESIGN.md', 'design.html'), ('AGENTS.md', 'agents.html'), ('llms.txt', 'llms.txt')]),
        ('Project', [('Changelog', 'changelog.html'), ('Contributing', 'contributing.html'), ('Trademarks', 'trademarks.html')]),
    ]
    listed = {u for _, items in groups for _, u in items}
    # a Markdown file nobody put in a group still gets a page and a place in the menu
    more = [(about(src)['title'], out) for src, out in PAGES.items() if out not in listed and out not in BESPOKE]
    return groups + ([('More', more)] if more else [])

# The bar across the top: label, page, and the menu group it stands for (None: that page only).
TOP = [('Guidelines', 'guidelines/index.html', 'Guidelines'), ('Logo', 'logo.html', None), ('Tokens', 'tokens.html', None),
       ('Components', 'components.html', None), ('Use cases', 'use.html', 'Use cases')]
TONES = [('ln', 'Lightning'), ('btc', 'Onchain'), ('usdt', 'Dollars'), ('bank', 'Bank')]

def tone_picker():
    return '<div class="tones" role="radiogroup" aria-label="Network tone">' + ''.join(
        f'<button role="radio" data-tone="{t}" aria-checked="false" title="{name}" aria-label="{name}"></button>' for t, name in TONES) + '</div>'

def layout(out, title, body, heads=(), src=None, lead='', kind='doc'):
    root = '../' * out.count('/')
    nav = navigation()
    group = next((g for g, items in nav for _, u in items if u == out), '')
    here = lambda yes: ' aria-current="page"' if yes else ''
    side = ''.join((f'<h2>{g}</h2>' if g else '') + '<ul>' + ''.join(
        f'<li><a href="{root}{u}"{here(u == out)}>{E(t)}</a></li>' for t, u in items) + '</ul>' for g, items in nav)
    top = ''.join(f'<a href="{root}{u}"{here(u == out or (g and g == group))}>{t}</a>' for t, u, g in TOP)
    flat = [(t, u) for _, items in nav for t, u in items if u.endswith('.html')]
    at = next((n for n, (_, u) in enumerate(flat) if u == out), None)
    pager = ''
    if kind != 'home' and at is not None:
        prev, nxt = flat[at - 1] if at else None, flat[at + 1] if at + 1 < len(flat) else None
        pager = '<nav class="pager">' + (f'<a href="{root}{prev[1]}"><small>Previous</small>{E(prev[0])}</a>' if prev else '<span></span>') \
            + (f'<a class="next" href="{root}{nxt[1]}"><small>Next</small>{E(nxt[0])}</a>' if nxt else '') + '</nav>'
    toc = ''
    links = [(n, id, t) for n, id, t in heads if n in (2, 3)]
    if kind != 'home' and links:
        toc = '<aside class="toc"><h2>On this page</h2>' + ''.join(f'<a class="l{n}" href="#{id}">{E(t)}</a>' for n, id, t in links) \
            + (f'<a class="edit" href="{REPO}/edit/main/{src}" target="_blank" rel="noopener">Edit this page</a>' if src else '') + '</aside>'
    return f'''<!DOCTYPE html>
<html lang="en" data-tone="ln">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0A0A0A">
<title>{E(title)} · LaWallet brand</title>
<meta name="description" content="{E(lead or 'The LaWallet brand kit: logo, design tokens, components, guidelines and social templates.')}">
<link rel="icon" href="{root}logo/favicon.svg">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400..800&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}tokens/tokens.css">
<link rel="stylesheet" href="{root}site.css">
<script>try{{document.documentElement.dataset.tone=localStorage.lwTone||'ln'}}catch(e){{}}</script>
</head>
<body class="{kind}{'' if toc else ' no-toc'}" data-root="{root}">
<a class="skip" href="#content">Skip to the content</a>
<header class="top">
  <button class="menu" aria-label="Menu" aria-expanded="false"><i></i></button>
  <a class="brand" href="{root}index.html"><img src="{root}logo/svg/lawallet-logo-on-dark.svg" alt="LaWallet" height="22"><span>brand</span></a>
  <nav aria-label="Sections">{top}</nav>
  <button class="find" aria-label="Search"><span>Search</span><kbd>/</kbd></button>
  {tone_picker()}
  <a class="gh" href="{REPO}" target="_blank" rel="noopener">GitHub</a>
</header>
<div class="shell">
<aside class="side"><nav aria-label="All pages">{side}</nav></aside>
<main id="content">{body}{pager}</main>
{toc}
</div>
<footer class="foot">
  <span>LaWallet brand kit{BUILD}</span>
  <span><a href="{root}trademarks.html">The name and the logo are trademarks</a> · code and tokens are MIT · <a href="{root}llms.txt">llms.txt</a> · <a href="{REPO}" target="_blank" rel="noopener">GitHub</a></span>
</footer>
<div class="scrim"></div>
<dialog id="search" aria-label="Search"><input type="search" placeholder="Search guidelines, tokens, files…" autocomplete="off" spellcheck="false"><ul></ul><p>↑ ↓ to move · Enter to open · Esc to close</p></dialog>
<dialog id="zoom" aria-label="Picture"><img alt=""></dialog>
<div id="toast" role="status" aria-live="polite"></div>
<script src="{root}search.js" defer></script>
<script src="{root}site.js" defer></script>
</body>
</html>
'''

def build_stamp():
    try:
        sha, day = subprocess.run(['git', 'log', '-1', '--format=%h %cs'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
        return f' · built from <a href="{REPO}/commit/{sha}" target="_blank" rel="noopener">{sha}</a>, {day}'
    except Exception: return ''

BUILD = build_stamp()

def head(eyebrow, title, lead='', actions=''):
    return f'<header class="title"><p class="eyebrow">// {eyebrow}</p><h1>{title}</h1>' \
        + (f'<p class="lead">{lead}</p>' if lead else '') + (f'<div class="actions">{actions}</div>' if actions else '') + '</header>'

def badges(status):
    return ''.join(f'<b class="st {s}">{s}</b>' for s in status)

def card(href, title, text, picture='', extra=''):
    return f'<a class="card" href="{E(href)}">' + (f'<span class="thumb">{picture}</span>' if picture else '') \
        + f'<span class="body"><strong>{E(title)}</strong><span>{E(text)}</span>{extra}</span></a>'

def prose(src, out, drop_title=False):
    """A Markdown file as HTML. Front matter (DESIGN.md) is folded away under the title."""
    text = read(src)
    front = re.match(r'---\n(.*?)\n---\n', text, re.S)
    if front: text = text[front.end():]
    if drop_title: text = re.sub(r'\A\s*# .+\n', '', text)
    body, heads = markdown(text, src, out)
    if front:
        fold = f'<details class="front"><summary>The tokens in this file\'s front matter (YAML)</summary><div class="code"><pre><code>{E(front[1])}</code></pre></div></details>'
        body = body.replace('</h1>', '</h1>' + fold, 1)
    return body, heads

# ---------------------------------------------------------------- the pages that are more than a Markdown file

@page('index.html')
def home(out):
    readme = read('README.md')
    lead = about('README.md')['summary']
    g, tokens = guidelines(), json.loads(read('tokens/tokens.json'))
    counts = [(len(g), 'guidelines', 'guidelines/index.html'), (sum(not k.startswith(('$', 'tones')) for k in tokens), 'tokens', 'tokens.html'),
              (len(files('symbols/svg/*.svg')), 'symbols', 'symbols.html'), (len(re.findall('<symbol ', read('icons/sprite.svg'))), 'icons', 'symbols.html#icons'),
              (len(files('logo/svg/*.svg')), 'logo files', 'logo.html'), (len(files('social/examples/*.png')), 'post examples', 'social.html')]
    pic = lambda name: f'<img src="guidelines/img/{name}.webp" alt="" loading="lazy">'
    swatches = '<span class="mini">' + ''.join(f'<i data-tone="{t}"></i>' for t, _ in TONES) + '</span>'
    cards = [
        card('guidelines/index.html', 'Guidelines', f'The brand manual, one topic per page. {len(g)} pages, from logo to print.', pic('type')),
        card('logo.html', 'Logo', 'Every version as SVG, PNG and PDF, ready to download.', pic('logo')),
        card('tokens.html', 'Tokens', 'Colours, type, spacing, corners and motion. Click one to copy it.', swatches),
        card('symbols.html', 'Symbols and icons', 'The network symbols and the icon set.', pic('symbols')),
        card('components.html', 'Components', 'Buttons, fields, cards and the rest, live, with every state.', pic('components')),
        card('social.html', 'Social posts', 'Templates for every format, with rendered examples.', pic('social')),
        card('examples.html', 'Web and app', 'A landing hero and the wallet screen, built only from the kit.', pic('web-and-app')),
        card('use.html', 'By task', 'Pick what you are making and get the files and the rules for it.', pic('logo-in-use')),
        card('design.html', 'For AI', 'DESIGN.md, AGENTS.md and llms.txt: hand the whole look to an assistant.',
             '<span class="mini prompt">Read DESIGN.md and build a landing page following it.</span>'),
    ]
    body = f'''<section class="hero">
  <p class="eyebrow">// LaWallet · brand kit</p>
  <h1>One look.<br><em>Every surface.</em></h1>
  <p class="lead">{E(lead)}</p>
  <div class="actions"><a class="btn primary lg" href="guidelines/index.html">Read the guidelines</a><a class="btn glass lg" href="logo.html">Get the logo</a></div>
  <div class="pick"><span>One tone at a time. Pick one:</span>{tone_picker()}</div>
</section>
<ul class="counts">{''.join(f'<li><a href="{u}"><b>{n}</b>{label}</a></li>' for n, label, u in counts)}</ul>
<section class="band"><h2>What is in the kit</h2><div class="cards">{''.join(cards)}</div></section>'''
    for name in ('The look in one minute', 'Quick start', 'Formats', 'Licence'):
        text = section(readme, name)
        if text:
            inner, _ = markdown(text, 'README.md', out)
            body += f'<section class="band"><h2 id="{slug(name)}">{name}</h2><div class="prose">{inner}</div></section>'
    return {'title': 'Brand kit', 'body': body, 'kind': 'home', 'lead': lead}

@page('guidelines/index.html')
def guidelines_index(out):
    here = os.path.dirname(out)
    cards = ''.join(card(os.path.relpath(g['out'], here), g['title'], g['summary'],
                         f'<img src="{os.path.relpath(g["picture"], here)}" alt="" loading="lazy">' if g['picture'] else f'<span class="mini word">{E(g["title"])}</span>',
                         f'<span class="sts">{badges(g["status"])}</span>') for g in guidelines())
    rest, heads = markdown('## Status\n' + section(read('guidelines/README.md'), 'Status'), 'guidelines/README.md', out)
    body = head('guidelines', 'The brand manual', about('guidelines/README.md')['summary']) + f'<div class="cards">{cards}</div><div class="prose">{rest}</div>'
    return {'title': 'Guidelines', 'body': body, 'kind': 'doc wide'}

@page('logo.html')
def logo(out):
    order = ['logo-on-dark', 'logo-', 'isotype', 'app-icon', 'avatar', 'favicon']
    rank = lambda p: next(n for n, key in enumerate(order + ['']) if key in p)
    tiles = ''
    for svg in sorted(files('logo/svg/*.svg') + files('logo/favicon.svg'), key=lambda p: (rank(p), p)):
        base = Path(svg).stem
        pngs = sorted((int(m[1]), p) for p in files('logo/png/*.png') if (m := re.fullmatch(re.escape(base) + r'-(\d+)[wh]?\.png', os.path.basename(p))))
        get = [('SVG', svg)] + [(f'PNG {n}', p) for n, p in pngs] + [('PDF', p) for p in files(f'logo/pdf/{base}.pdf')] \
            + ([('ICO', 'logo/favicon.ico')] if base == 'favicon' else [])
        light = ' light' if 'on-light' in base or 'mono-ink' in base else ''
        tiles += f'<figure class="asset" id="{base}"><div class="stage{light}"><img src="{svg}" alt="{base}" loading="lazy"></div><figcaption><code>{base}</code><span>' \
            + ''.join(f'<a href="{p}" download>{label}</a>' for label, p in get) + '</span></figcaption></figure>'
    readme, heads = prose('logo/README.md', out, drop_title=True)
    body = head('assets', 'Logo', 'Never redraw it. Take a file: the wordmark is outlined in every one, so nothing here needs a font installed.',
                '<a class="btn primary" href="lawallet-logo.zip" download>Download all (.zip)</a><a class="btn glass" href="guidelines/logo.html">Rules for using it</a>') \
        + f'<div class="assets">{tiles}</div><div class="prose">{readme}</div>'
    return {'title': 'Logo', 'body': body, 'heads': heads, 'src': 'logo/README.md'}

@page('symbols.html')
def symbols(out):
    strip = lambda p: re.sub(r'<\?xml.*?\?>|<!--.*?-->', '', read(p), flags=re.S).strip()
    tiles = ''.join(f'<a class="glyph" href="{p}" download title="Download the SVG">{strip(p)}<span>{Path(p).stem.replace("lawallet-symbol-", "")}</span></a>'
                    for p in files('symbols/svg/*.svg'))
    sprite = read('icons/sprite.svg')
    icons = ''.join(f'<button class="glyph icon" data-copy="{id}" title="Copy the id"><svg viewBox="0 0 24 24"><use href="#{id}"/></svg><span>{id[2:]}</span></button>'
                    for id in re.findall(r'<symbol id="([\w-]+)"', sprite))
    body = head('assets', 'Symbols and icons', 'Symbols are solid shapes on a 100 grid, for the networks and the ideas of the brand. Icons are Lucide, 2 px strokes on a 24 grid.',
                '<a class="btn glass" href="guidelines/symbols-and-icons.html">Rules for using them</a>') \
        + f'<h2 id="symbols">Symbols</h2><p class="note">Click one to download its SVG. They take <code>currentColor</code>.</p><div class="glyphs">{tiles}</div>' \
        + f'<h2 id="icons">Icons</h2><p class="note">Click one to copy its id in <a href="icons/sprite.svg">icons/sprite.svg</a>: <code>&lt;svg&gt;&lt;use href="icons/sprite.svg#i-zap"/&gt;&lt;/svg&gt;</code>.</p>' \
        + f'{sprite}<div class="glyphs small">{icons}</div>'
    return {'title': 'Symbols and icons', 'body': body, 'heads': [(2, 'symbols', 'Symbols'), (2, 'icons', 'Icons')]}

@page('tokens.html')
def tokens(out):
    data = json.loads(read('tokens/tokens.json'))
    names = {'color': 'Colour', 'gradient': 'Gradients', 'font': 'Typefaces', 'weight': 'Weights', 'type': 'Type scale', 'space': 'Spacing',
             'radius': 'Corners', 'size': 'Sizes', 'duration': 'Durations', 'ease': 'Curves'}
    groups = {}
    for name, value in data.items():
        if isinstance(value, str) and not name.startswith('$'): groups.setdefault(name.split('-')[0], []).append((name, value))
    def preview(kind, name):
        v = f'var(--lw-{name})'
        if kind in ('color', 'gradient'): return f'<i class="pv sw" style="background:{v}"></i>'
        if kind == 'type' and not name.endswith('-tracking'): return f'<i class="pv text" style="font:{v};letter-spacing:var(--lw-{name}-tracking)">Sats in a second.</i>'
        if kind == 'font': return f'<i class="pv text" style="font:500 22px/1.2 {v}">Aa Bb 0123 @</i>'
        if kind == 'weight': return f'<i class="pv text" style="font:22px/1.2 var(--lw-font-sans);font-weight:{v}">Your keys.</i>'
        if kind in ('space', 'size'): return f'<i class="pv bar" style="width:{v}"></i>'
        if kind == 'radius': return f'<i class="pv corner" style="border-radius:{v}"></i>'
        if kind == 'duration': return f'<i class="pv run" style="--d:{v}"><b></b></i>'
        if kind == 'ease': return f'<i class="pv run" style="--e:{v}"><b></b></i>'
        return ''
    body, heads = '', []
    for kind, rows in groups.items():
        title = names.get(kind, kind.capitalize())
        heads.append((2, kind, title))
        body += f'<h2 id="{kind}">{title}</h2><div class="toks {kind}">' + ''.join(
            f'<button class="tok" id="{name}" data-copy="var(--lw-{name})">{preview(kind, name)}<code>--lw-{name}</code><span>{E(value)}</span></button>' for name, value in rows) + '</div>'
    tones = data.get('tones', {})
    if tones:
        heads.append((2, 'tones', 'Tones'))
        body += '<h2 id="tones">Tones</h2><p class="note">One tone per page. Set <code>data-tone</code> on the root and use the tone variables; the dots in the bar above do exactly that to this site.</p><div class="tonecards">' \
            + ''.join(f'<div class="tonecard" data-tone="{t}"><strong>data-tone="{t}"</strong>' + ''.join(f'<span><code>--lw-{k}</code>{E(v)}</span>' for k, v in vals.items()) + '</div>'
                      for t, vals in tones.items()) + '</div>'
    heads.append((2, 'files', 'Files'))
    body += '<h2 id="files">Files</h2><p class="note">The same values in every format. <code>lawallet.tokens.json</code> is the source; the rest are generated from it.</p><div class="downloads">' \
        + ''.join(f'<a href="{p}" download><code>{os.path.basename(p)}</code></a>' for p in files('tokens/*')) + '</div>'
    intro = head('build', 'Tokens', 'Every value of the brand, as a variable. Never hard-code a colour, a size or a duration: click a token to copy it.',
                 '<a class="btn glass" href="guidelines/colour.html">Colour rules</a><a class="btn glass" href="guidelines/typography.html">Type rules</a>')
    return {'title': 'Tokens', 'body': intro + body, 'heads': heads}

@page('components.html')
def components(out):
    readme, heads = prose('components/README.md', out, drop_title=True)
    body = head('build', 'Components', 'Every component with all its states and motion. This is the real stylesheet, running: hover, press and tab through it.',
                '<a class="btn primary" href="components/index.html">Open the live page</a>') \
        + '<div class="frame"><iframe src="components/index.html" title="LaWallet components, live" loading="lazy"></iframe></div>' \
        + f'<div class="prose">{readme}</div>'
    return {'title': 'Components', 'body': body, 'heads': heads, 'src': 'components/README.md'}

@page('social.html')
def social(out):
    readme = read('social/README.md')
    # the command of each example, from the tables of the README: | [`name.png`](examples/name.png) | `query` |
    queries = {m[1]: m[2].replace('\\|', '|') for m in re.finditer(r'\(examples/([\w.-]+)\)\s*\|\s*`([^`]+)`', readme)}
    groups = {'Statement posts': [], 'Product posts for the Android app': [], 'Product posts for the backoffice': []}
    for p in files('social/examples/*.png'):
        name = os.path.basename(p)
        key = [k for k in groups if name.split('-')[0] in k.lower()]
        groups[key[0] if key else 'Statement posts'].append(p)
    gallery, heads = '', []
    for title, posts in groups.items():
        if not posts: continue
        heads.append((2, slug(title), title))
        gallery += f'<h2 id="{slug(title)}">{title}</h2><div class="gallery">'
        for p in posts:
            name = os.path.basename(p)
            w, h = size(p)
            q = queries.get(name)
            live = f'social/{"product" if "product=" in q else "template"}.html?{quote(q, safe="=&")}' if q else ''
            command = E(f'./render.sh "{q}" {name}')
            gallery += f'<figure style="--w:{w};--h:{h}"><a class="zoom" href="{p}"><img src="{p}" alt="{E(name)}" width="{w}" height="{h}" loading="lazy"></a>' \
                f'<figcaption><code>{name[:-4]}</code><span>{w} × {h}' \
                + (f' · <a href="{E(live)}" target="_blank" rel="noopener">live</a> · <button data-copy="{command}">copy command</button>' if q else '') \
                + '</span></figcaption></figure>'
        gallery += '</div>'
    text, more = prose('social/README.md', out, drop_title=True)
    body = head('use cases', 'Social posts', 'Posts are drawn by two HTML templates and rendered to PNG at the exact size of each format. Every example below shows the command that made it.',
                '<a class="btn primary" href="social/template.html?tone=btc&eyebrow=self-custody&head=Your%20keys.%7CYour%20sats.">Open the template</a><a class="btn glass" href="guidelines/social-media.html">Rules for posts</a>') \
        + gallery + f'<div class="prose">{text}</div>'
    return {'title': 'Social posts', 'body': body, 'heads': heads + more, 'src': 'social/README.md'}

@page('examples.html')
def examples(out):
    body, heads = '', []
    for p in files('examples/*.html'):
        text = read(p)
        title = re.sub(r' · .*', '', re.search(r'<title>(.*?)</title>', text)[1])
        note = re.search(r'<!--(.*?)-->', text, re.S)
        heads.append((2, Path(p).stem, title))
        body += f'<h2 id="{Path(p).stem}">{E(title)}</h2>' + (f'<p class="note">{inline(" ".join(note[1].split()), "README.md", out)}</p>' if note else '') \
            + f'<div class="frame"><iframe src="{p}" title="{E(title)}, live" loading="lazy"></iframe></div>' \
            + f'<p class="links"><a href="{p}">Open it full size</a> · <a href="{REPO}/blob/main/{p}" target="_blank" rel="noopener">Read the source</a></p>'
    intro = head('use cases', 'Web and app', 'Complete screens built only from the kit: the tokens, the components and the logo files. They run here; copy them as a starting point.',
                 '<a class="btn glass" href="guidelines/web-and-app.html">Rules for web and app</a>')
    return {'title': 'Web and app', 'body': intro + body, 'heads': heads}

@page('use.html')
def use(out):
    pic = lambda p: f'<img src="{p}" alt="" loading="lazy">'
    cards = ''.join([
        card('social.html', 'A social post', 'A statement in two beats, on the tone of its network.', pic('guidelines/img/social.webp')),
        card('social.html#product-posts-for-the-android-app', 'A feature announcement', 'A product post: the feature with the screen it lives on.', pic('social/examples/backoffice-wide-usdt-receive.png')),
        card('examples.html#landing', 'A landing page', 'The hero, the backdrop, one primary button.', pic('guidelines/img/web-and-app.webp')),
        card('examples.html#wallet', 'A wallet or app screen', 'The balance, the address, the scan button.', pic('guidelines/img/wallet-deck.webp')),
        card('logo.html', 'Something that carries the logo', 'A partner page, a sticker, a slide.', pic('guidelines/img/logo-in-use.webp')),
        card('guidelines/print.html', 'A card or a sticker', 'NFC cards, stickers, apparel, colour in print.', pic('guidelines/img/logo-construction.webp')),
    ])
    text, heads = markdown('## The files for each task\n' + section(read('AGENTS.md'), 'Using the kit'), 'AGENTS.md', out)
    body = head('use cases', 'What are you making?', 'Start from the thing you are building. Each one names the files to take and the rules that apply.') \
        + f'<div class="cards">{cards}</div><div class="prose">{text}</div>'
    return {'title': 'By task', 'body': body, 'heads': heads, 'src': 'AGENTS.md'}

# ---------------------------------------------------------------- build

def build():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT, OUT, ignore=lambda folder, names: [n for n in names if n in SKIP or n.startswith('.')])
    shutil.copy(HERE / 'site.css', OUT); shutil.copy(HERE / 'site.js', OUT)
    shutil.make_archive(str(OUT / 'lawallet-logo'), 'zip', ROOT / 'logo')
    nav = navigation()
    where = {u: g or 'Start' for g, items in nav for _, u in items}
    search, written = [], []
    for out in list(BESPOKE) + [o for o in dict.fromkeys(PAGES.values()) if o not in BESPOKE]:
        if out in BESPOKE: made = BESPOKE[out](out)
        else:
            src = next(s for s, o in PAGES.items() if o == out)
            body, heads = prose(src, out)
            made = {'title': about(src)['title'], 'body': f'<p class="eyebrow">// {where.get(out, "More").lower()}</p><div class="prose">{body}</div>',
                    'heads': heads, 'src': src, 'lead': about(src)['summary'][:200]}
        heads = made.get('heads', ())
        (OUT / out).parent.mkdir(parents=True, exist_ok=True)
        (OUT / out).write_text(layout(out, made['title'], made['body'], heads, made.get('src'), made.get('lead', ''), made.get('kind', 'doc')), encoding='utf-8')
        written.append(out)
        search.append([made['title'], where.get(out, 'More'), out])
        search += [[t, made['title'], f'{out}#{id}'] for n, id, t in heads if n in (2, 3)]
    search += [[f'--lw-{k}', f'Token · {v}', f'tokens.html#{k}'] for k, v in json.loads(read('tokens/tokens.json')).items() if isinstance(v, str) and not k.startswith('$')]
    (OUT / 'search.js').write_text('window.SEARCH=' + json.dumps(search, ensure_ascii=False), encoding='utf-8')
    return written

def check(written):
    """Every link and picture on a generated page points at a file that is in the site.
    ponytail: files only, not #fragments; check the ids too if broken anchors start to appear."""
    bad = []
    for out in written:
        for link in re.findall(r'\b(?:href|src)="([^"]+)"', (OUT / out).read_text(encoding='utf-8')):
            link = html.unescape(link)
            if re.match(r'[a-z]+:|#|//', link): continue
            if not (OUT / os.path.dirname(out) / re.split(r'[?#]', link)[0]).exists(): bad.append(f'{out}: {link}')
    return bad

if __name__ == '__main__':
    written = build()
    bad = check(written)
    print('\n'.join(bad) or f'site ok: {len(written)} pages in {OUT.relative_to(ROOT)}/')
    sys.exit(1 if bad else 0)
