#!/usr/bin/env python3
"""Draws the pictures in guidelines/img/: each one is an HTML page built here, rendered by headless Chrome at 2x
with the real fonts, flattened on Night and saved as WebP.

    python3 scripts/artwork/build_artwork.py                  draw everything
    python3 scripts/artwork/build_artwork.py social web       draw only these (names as in KINDS below)
    python3 scripts/artwork/build_artwork.py --png out/       also keep the transparent 2x PNGs, for decks

Needs Chrome or Chromium (set CHROME=/path if it is not found), Pillow, and a connection for the fonts.

Inputs, next to this file: base.css (the drawing stylesheet) and sprite.svg (symbols, icons, the isotype).
The Lightning illustration is read from components/index.html so the two stay the same.
The network backdrops follow the Android wallet (HomeBackdrop and PageWatermark in ui/screens/Home.kt).
"""
import json, os, random, re, shutil, subprocess, sys, tempfile
S = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(S, '..', '..'))
style = open(S + '/base.css', encoding='utf-8').read()
sprite = open(S + '/sprite.svg', encoding='utf-8').read()
ISO1 = re.search(r'<symbol id="lw-iso-a"[^>]*>(.*?)</symbol>', sprite, re.S).group(1)
ISO1M = re.search(r'<symbol id="lw-iso-mono"[^>]*>(.*?)</symbol>', sprite, re.S).group(1)
fonts = '<link href="https://fonts.googleapis.com/css2?family=Geist:wght@100..900&family=Geist+Mono:wght@100..900&display=swap" rel="stylesheet">'

# HomeBackdrop: dome glow(tone, a, 50% 20%, r 1.05w) + pool glow(lighter, a, left|right 66%, r .85w); stops a, .35a @55%, 0
WALLET = '''
.tone::before{background:
 radial-gradient(85cqw circle at var(--px) 66%,rgb(var(--pool)/var(--pa)),rgb(var(--pool)/calc(var(--pa)*.35)) 55%,transparent),
 radial-gradient(105cqw circle at 50% 20%,rgb(var(--tone)/var(--ta)),rgb(var(--tone)/calc(var(--ta)*.35)) 55%,transparent)}
.t-btc{--tone:247 147 26;--ta:.34;--pool:255 181 71;--pa:.14;--px:0%}
.t-ln{--tone:76 141 255;--ta:.32;--pool:56 189 248;--pa:.12;--px:100%}
.t-usdt{--tone:0 147 147;--ta:.42;--pool:80 175 149;--pa:.14;--px:100%}
.t-bank{--tone:148 163 184;--ta:.22;--pool:203 213 225;--pa:.06;--px:100%}
.scan{--c:#4C8DFF;--g:76 141 255;flex:none;width:1em;height:1em;border-radius:50%;display:grid;place-items:center;color:#fff;
 background:linear-gradient(rgba(255,255,255,.28),transparent 50%),linear-gradient(color-mix(in srgb,var(--c) 86%,#fff),var(--c) 50%,color-mix(in srgb,var(--c) 62%,#000));
 box-shadow:inset 0 .02em 0 rgba(255,255,255,.45),inset 0 0 0 .017em rgba(255,255,255,.14)}
.scan .ic{font-size:.41em}
.dg{background:linear-gradient(135deg,#222224 0%,#141415 38%,#070707 100%)!important;border-radius:26px!important}.dg::before{background:linear-gradient(135deg,rgba(255,255,255,.2),rgba(255,255,255,.07) 45%,rgba(255,255,255,.04))!important}
.scan.s-btc{--c:#F7931A;--g:247 147 26}.scan.s-usdt{--c:#009393;--g:0 147 147}
.nav{display:flex;align-items:stretch;height:1em;padding:.073em;box-sizing:border-box;border-radius:999px;background:rgba(30,30,30,.72);box-shadow:inset 0 0 0 1px rgba(255,255,255,.1),0 .1em .4em rgba(0,0,0,.6);line-height:1}
.nav .act{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.06em;border-radius:999px;background:linear-gradient(rgba(255,255,255,.14),rgba(255,255,255,.06));box-shadow:inset 0 1px 0 rgba(255,255,255,.22);color:#F4F4F4}
.nav .act .ic{font-size:.27em}
.nav .act b{font:500 .15em/1 var(--lw-sans)}
.nav .gap{flex:none;width:1.17em}
.nav .scan{position:absolute;left:50%;bottom:0;font-size:1.06em;transform:translateX(-50%)}
.wm{-webkit-mask-image:linear-gradient(135deg,#000,rgba(0,0,0,.3) 50%,transparent);mask-image:linear-gradient(135deg,#000,rgba(0,0,0,.3) 50%,transparent)}
'''
#        rgb            hex        class     element   watermark tilt
TONE = {'ln': ('76 141 255', '#4C8DFF', 't-ln', 'bolt', -10), 'btc': ('247 147 26', '#F7931A', 't-btc', 'btc', 0),
        'usdt': ('0 147 147', '#009393', 't-usdt', 'stable', -8), 'swap': ('76 141 255', '#4C8DFF', 't-ln', 'swap', -10), 'bank': ('203 213 225', '#CBD5E1', 't-bank', 'bank', -8)}
MARKS = '<svg class="gl c-btc"><use href="#g-btc"/></svg><svg class="gl c-ln"><use href="#g-bolt"/></svg><svg class="gl c-usdt"><use href="#g-stable"/></svg>'
IN, OUT = 'i-arrow-down-right', 'i-arrow-up-right'     # received: top-left to bottom-right
def watermark(tone, h):   # PageWatermark: 500dp on a 411dp screen, centre +120dp/+30dp, tone wash .17 fading to bottom right
    rgb, hx, tcls, el, tilt = TONE[tone]
    return f'<svg class="gl wm" style="left:18cqw;top:{h / 2 - 54}cqw;width:122cqw;transform:rotate({tilt}deg);color:rgb({rgb});opacity:.17"><use href="#g-{el}"/></svg>'
def row(i, inc, name, sub, amt, top, step, small=False):
    disc = 'background:rgba(34,197,94,.14);color:var(--lw-success)' if inc else 'background:rgba(255,255,255,.08);color:var(--lw-text)'
    sm = 'font-size:14px;gap:10px;padding:8px 10px;' if small else ''
    dsm = 'width:34px;height:34px;font-size:17px;' if small else ''
    return (f'<span class="row" style="left:{3 if small else 4}%;right:{3 if small else 4}%;top:{top + i * step}%;{sm}box-shadow:none"><i class="disc" style="{dsm}{disc}"><svg class="ic"><use href="#{IN if inc else OUT}"/></svg></i>'
            f'<span>{name}<small>{sub}</small></span><span class="end amt" style="{"color:var(--lw-success)" if inc else ""}">{amt}</span></span>')

# ── social ────────────────────────────────────────────────────────────────────
def post(tone, eyebrow, head, size):
    rgb, hx, tcls, el, tilt = TONE[tone]
    if eyebrow == 'nfc cards': el = 'tap'
    if eyebrow == 'onchain': el, tilt = 'btc', 0   # bitcoin symbol, already tilted
    return f'''<div class="art tone {tcls}" style="aspect-ratio:4/5">
  <svg class="gl" style="right:-22%;bottom:-10%;width:84%;transform:rotate({tilt}deg);color:rgb({rgb});opacity:.1"><use href="#g-{el}"/></svg>
  <span style="left:8.33%;top:6.67%;color:#fff">{L(23)}</span>
  <span class="eyebrow" style="left:8.33%;top:31%;font-size:2.8cqw;line-height:1;color:{hx}"><span style="opacity:.45">//</span> {eyebrow}</span>
  <span style="left:8.33%;right:8.33%;top:37%;font:800 {size + 1}cqw/.93 var(--lw-sans);letter-spacing:-.04em">{head}</span>
  <span class="m" style="left:8.33%;bottom:6.67%;font-size:2.6cqw;color:rgba(255,255,255,.6)">lawallet.io</span></div>'''
POSTS = [('btc', 'onchain', 'Private onchain bitcoin.', 11, 'onchain', 'bitcoin symbol'),
         ('ln', 'lightning', 'Sats in<br>a second.', 13, 'lightning', 'bolt'),
         ('usdt', 'usdt', 'Sats and dollars.<br>One wallet.', 10.5, 'usdt', 'tether mark'),
         ('bank', 'bank', 'Pay any bank.<br>No KYC.', 11.5, 'bank', 'no kyc, neutral tone')]
def social():
    out = ''
    for i, (tone, eb, head, size, name, note) in enumerate(POSTS):
        x = i * 422
        out += f'<div class="b" style="left:{x}px;top:0;width:398px">{post(tone, eb, head, size)}</div>'
        out += f'<p class="b m" style="left:{x}px;top:522px;width:398px;font-size:15px;line-height:1.5;color:var(--lw-text-2)"><span style="color:var(--lw-lightning-l)">{name}</span> · {note}</p>'
    return out + lockjs()

# ── type ──────────────────────────────────────────────────────────────────────
WEIGHTS = [300, 400, 600, 800, 900]
def spec(t): return f'<p class="m" style="font-size:13px;line-height:1.4;color:var(--lw-lightning-l);margin:0 0 8px">{t}</p>'
def typ():
    w = 800
    ws = ''.join(f'<span style="text-align:center"><span style="display:block;font:{x} 40px/1 var(--lw-sans);color:#fff">Aa</span><span class="m" style="font-size:12px;color:var(--lw-text-3)">{x}</span></span>' for x in WEIGHTS)
    return f'''<div class="b" style="left:0;top:0;width:600px;height:600px"><div class="art tone t-ln" style="height:100%">
  <span class="m" style="left:7%;top:7%;font-size:13px;color:var(--lw-lightning-l)">display · {w} · −4% tracking · 0.93 line</span>
  <span style="left:7%;top:20%;font:{w} 168px/.93 var(--lw-sans);letter-spacing:-.04em">Tap.<br><span class="hgrad">Paid.</span></span>
  <span style="left:7%;bottom:7%;display:flex;gap:10px;font-size:26px">{MARKS}</span></div></div>
<div class="b glass" style="left:624px;top:0;width:560px;height:600px;box-sizing:border-box;padding:36px;display:flex;flex-direction:column;justify-content:space-between">
  <div>{spec(f'headline · {w} · 44 / 46 · −3% tracking')}<p style="font:{w} 44px/46px var(--lw-sans);letter-spacing:-.03em;color:#fff;margin:0">Lightning addresses for everyone.</p></div>
  <div>{spec('body · 400 · 20 / 30')}<p style="font:400 20px/30px var(--lw-sans);color:var(--lw-text-2);margin:0">A Lightning wallet built for communities: an address, a card and your own server.</p></div>
  <div>{spec('label · mono · 14 · +14% tracking · uppercase')}<p class="eyebrow" style="font-size:14px;margin:0"><span style="opacity:.45">//</span> nfc cards</p></div>
  <div>{spec('data · mono · 18')}<p class="m" style="font-size:18px;line-height:1.5;color:var(--lw-text);margin:0">you@lawallet.io<br>&gt; docker compose up -d</p></div>
</div>
<div class="b glass" style="left:1208px;top:0;width:456px;height:600px;box-sizing:border-box;padding:36px;display:flex;flex-direction:column;justify-content:space-between">
  <div>{spec('balance · 600 · 72 · tabular figures')}<p style="font:600 72px/1 var(--lw-sans);letter-spacing:-.03em;font-variant-numeric:tabular-nums;color:#fff;margin:0">147,714<span style="font:400 20px/1 var(--lw-sans);letter-spacing:0;color:var(--lw-n-400);margin-left:10px">sats</span></p></div>
  <div>{spec('amounts · 600 · 18 · tabular figures')}<div class="fig" style="font-size:18px;font-variant-numeric:tabular-nums"><span>ana@lawallet.io</span><span style="color:var(--lw-success)">+2,100</span><span>Coffee</span><span>−350</span><span>Network fee</span><span>−111</span><span>Savings</span><span>+21,000</span></div></div>
  <div>{spec('weights in use')}<div style="display:flex;justify-content:space-between">{ws}</div></div>
</div>'''

# ── web + app ─────────────────────────────────────────────────────────────────
BWEB = '<span class="btn b-web" style="position:relative;height:5.4cqw;font-size:1.8cqw;padding:0 3.2cqw">Download for Android</span>'
def hero():
    return f'''<div class="art tone t-ln" style="height:100%">
  <span style="right:-7%;top:-21%;font:800 74cqw/1 var(--lw-sans);letter-spacing:0;transform:rotate(-10deg);background:linear-gradient(140deg,#82AFFF 12%,#4C8DFF 42%,#009393 78%);-webkit-background-clip:text;background-clip:text;color:transparent;opacity:.34;-webkit-mask-image:linear-gradient(200deg,#000 30%,transparent 82%);mask-image:linear-gradient(200deg,#000 30%,transparent 82%)">@</span><span style="left:5%;top:6%;color:#fff">{L(27)}</span>
  <span style="left:0;right:0;top:28%;text-align:center;font:800 9cqw/.92 var(--lw-sans);letter-spacing:-.04em">Lightning addresses<br>for everyone.</span>
  <span style="left:0;right:0;top:66%;display:flex;justify-content:center">{BWEB}</span></div>'''
def nav(tone, style):   # Receive · brand scan button · Send
    return (f'<span class="nav" style="{style}"><span class="act"><svg class="ic"><use href="#{IN}"/></svg><b>Receive</b></span><i class="gap"></i>'
            f'<span class="act"><svg class="ic"><use href="#{OUT}"/></svg><b>Send</b></span><span class="scan s-{tone}"><svg class="ic"><use href="#i-scan-qr-code"/></svg></span></span>')
def phone(tone, label, bal, fiat, rows, addr=None):
    rgb, hx, tcls, el, tilt = TONE[tone]
    lab = f'<span style="left:0;right:0;top:{"38.5%" if addr else "7%"};display:flex;justify-content:center;gap:7px">' + ''.join(f'<i style="width:{18 if t == tone else 7}px;height:7px;border-radius:4px;background:{TONE[t][1] if t == tone else "rgba(255,255,255,.22)"}"></i>' for t in ('btc', 'ln', 'usdt')) + '</span>'
    adr = '' if not addr else f'<span style="left:50%;top:4.2%;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center;gap:5px;padding:7px 13px 8px;border-radius:13px;background:rgb({rgb}/.14);box-shadow:inset 0 0 0 1px rgb({rgb}/.38);white-space:nowrap"><small class="m" style="font-size:8.5px;line-height:1;letter-spacing:.1em;text-transform:uppercase;color:{hx}">{addr[0]}</small><span style="display:flex;align-items:center;gap:6px;font:500 13px/1 var(--lw-sans);color:#fff">{addr[1]}<svg class="ic" style="font-size:11px;opacity:.6"><use href="#i-copy"/></svg></span></span>'
    rr = ''.join(row(i, *r, 52, 12, small=True) for i, r in enumerate(rows))
    return f'''<div class="art tone {tcls}" style="height:100%;border-radius:28px">{watermark(tone, 240)}{lab}
  <span style="left:0;right:0;top:19%;text-align:center;font:600 {15 if len(bal) < 8 else 12.5}cqw/1.05 var(--lw-sans);letter-spacing:-.03em;font-variant-numeric:tabular-nums">{bal}</span>
  <span style="left:0;right:0;top:31%;text-align:center;font:400 14px/1 var(--lw-sans);color:var(--lw-n-400)">{fiat}</span>{adr}
  <span style="left:8%;top:46%;font:600 11px/1 var(--lw-sans);letter-spacing:.05em;text-transform:uppercase;color:var(--lw-n-400)">Today</span>{rr}
  {nav(tone, 'left:5%;right:5%;bottom:3.5%;font-size:50px')}</div>'''
def web():   # the wallet's page order: Onchain, Lightning, USDT
    return (f'<div class="b" style="left:0;top:0;width:850px;height:600px">{hero()}</div>'
      f'<div class="b" style="left:874px;top:0;width:250px;height:600px">{phone("btc", "onchain", "1,480,000", "≈ $ 1,423.50", [(1, "Savings", "3 confirmations", "+500,000"), (0, "bc1q…7x4k", "Yesterday", "−21,000")], ("silent payments", "ana@lawallet.io"))}</div>'
      f'<div class="b" style="left:1144px;top:0;width:250px;height:600px">{phone("ln", "lightning", "147,714", "≈ $ 142.08", [(1, "ana@lawallet.io", "Just now", "+2,100"), (0, "Coffee", "Settled · 2h ago", "−350")], ("lightning address", "ana@lawallet.io"))}</div>'
      f'<div class="b" style="left:1414px;top:0;width:250px;height:600px">{phone("usdt", "usdt", "250.00", "USDT", [(1, "ana@lawallet.io", "Just now", "+50.00"), (0, "Rent", "Yesterday", "−120.00")], ("tether address", "ana@lawallet.io"))}</div>'
      + lockjs())

LN, BTC, USDT = '#4C8DFF', '#F7931A', '#009393'

# ── isologotype ───────────────────────────────────────────────────────────────
ISO = {  # neutral parts are currentColor; --i1/2/3 = Lightning, Bitcoin, Tether (set all three to currentColor for one colour)
 1: ('981.4 0.97 63.49 132.14', ISO1),
 2: ('0 0 100 100', '<rect x="44" y="3" width="12" height="16" rx="3" fill="currentColor"/><rect x="12" y="25" width="76" height="13" rx="6.5" fill="var(--i1,#4C8DFF)"/><rect x="12" y="43.5" width="76" height="13" rx="6.5" fill="var(--i2,#F7931A)"/><rect x="12" y="62" width="76" height="13" rx="6.5" fill="var(--i3,#009393)"/><rect x="44" y="81" width="12" height="16" rx="3" fill="currentColor"/>'),
 # QR finder eye: ring cut at 12 o'clock and in the two lower corners, one third per network
 3: ('0 0 100 100', '<g fill="none" stroke-width="12">' + ''.join(f'<rect x="14" y="14" width="72" height="72" rx="20" pathLength="300" stroke="var(--i{i},{c})" stroke-dasharray="89.4 210.6" stroke-dashoffset="{o}"/>' for i, c, o in ((2, BTC, -24.2), (3, USDT, -124.2), (1, LN, -224.2))) + '</g><rect x="32" y="32" width="36" height="36" rx="9" fill="currentColor"/>'),
}
def iso(n, h, mono=False, style=''):
    vb, body = ISO[n]
    if mono: body = ISO1M if n == 1 else body; style += ';--i1:currentColor;--i2:currentColor;--i3:currentColor;fill:currentColor'
    return f'<svg viewBox="{vb}" style="height:{h};width:auto;flex:none;{style}">{body}</svg>'

# ── bitcoin and sats ──────────────────────────────────────────────────────────
def sat(col='currentColor', h='.72em'): return f'<svg class="gl" style="width:{h};height:{h};color:{col};display:inline-block;vertical-align:-.04em;margin-right:.1em"><use href="#g-sat"/></svg>'
SET = [('btc', 'bitcoin', BTC), ('sat', 'sat', '#fff'), ('bolt', 'lightning', LN), ('blocks', 'onchain', BTC), ('stable', 'dollars', USDT), ('swap', 'swap', LN),
       ('scan', 'scan', '#fff'), ('tap', 'tap', '#fff'), ('at', 'address', '#fff'), ('key', 'your keys', '#fff'), ('node', 'your server', '#fff'), ('half', 'halving', '#fff')]
def symbols():
    big = lambda g, col, x, t: f'<svg class="gl" style="left:{x}px;top:96px;width:176px;color:{col}"><use href="#g-{g}"/></svg><span class="m" style="left:{x}px;top:290px;font-size:13px;color:var(--lw-text-2)">{t}</span>'
    grid = ''.join(f'<span style="display:flex;flex-direction:column;align-items:center;gap:12px"><svg class="gl" style="width:58px;color:{c};--a:{LN};--b:#fff"><use href="#g-{g}"/></svg><small class="m" style="font-size:12px;color:var(--lw-text-2)">{t}</small></span>' for g, t, c in SET)
    return f'''<div class="b" style="left:0;top:0;width:560px;height:600px"><div class="art tone t-btc" style="height:100%">
  <span class="eyebrow" style="left:42px;top:42px;font-size:14px;line-height:1;color:{BTC}"><span style="opacity:.45">//</span> the unit</span>
  {big('sat', '#fff', 42, 'sat · every amount')}{big('btc', BTC, 300, 'bitcoin · the network')}
  <span style="left:42px;top:356px;font:600 92px/1 var(--lw-sans);letter-spacing:-.03em;font-variant-numeric:tabular-nums">{sat()}147,714</span>
  <span style="left:42px;top:470px;font:400 20px/1 var(--lw-sans);color:var(--lw-n-400)">≈ $ 142.08</span>
  <span class="m" style="left:42px;bottom:42px;font-size:13px;color:rgba(255,255,255,.6)">1 bitcoin = 100,000,000 sats</span></div></div>
<div class="b glass" style="left:584px;top:0;width:500px;height:600px;box-sizing:border-box;padding:36px;display:flex;flex-direction:column;justify-content:space-between">
  <div>{spec('balance · symbol before the figure, cap height')}<p style="font:600 52px/1 var(--lw-sans);letter-spacing:-.03em;font-variant-numeric:tabular-nums;color:#fff;margin:0">{sat()}147,714</p></div>
  <div>{spec('rows · the symbol replaces the word sats')}<div class="fig" style="font-size:18px;font-variant-numeric:tabular-nums"><span>ana@lawallet.io</span><span style="color:var(--lw-success)">+{sat()}2,100</span><span>Coffee</span><span>−{sat()}350</span></div></div>
  <div>{spec('buttons and chips')}<div class="kit" style="gap:14px"><span class="btn b-web">Pay {sat('currentColor', '.8em')}350</span><span class="chip" style="height:32px;font-size:14px">{sat('currentColor', '.8em')}2,100 received</span></div></div>
  <div>{spec('which symbol when')}<p style="font:400 16px/1.6 var(--lw-sans);color:var(--lw-text-2);margin:0"><b style="color:#fff">sat</b> for every amount in the app.<br><b style="color:#fff">₿</b> for the network and the asset, not for prices.<br><b style="color:#fff">$</b> always on the second line.</p></div>
</div>
<div class="b glass" style="left:1108px;top:0;width:556px;height:600px;box-sizing:border-box;padding:36px;display:flex;flex-direction:column;">
  {spec('symbol set · solid, 100 grid, network colour or white')}
  <div style="display:grid;grid-template-columns:repeat(4,1fr);flex:1;align-content:space-evenly;margin-top:10px">{grid}</div>
</div>'''

# ── icons ─────────────────────────────────────────────────────────────────────
ICONS = [('money', [('arrow-down-right', 'receive'), ('arrow-up-right', 'send'), ('scan-qr-code', 'scan'), ('arrow-left-right', 'swap'), ('sat', 'sats *'), ('bitcoin', 'bitcoin'), ('zap', 'lightning'), ('stable', 'dollars *')]),
         ('identity', [('blocks', 'onchain *'), ('at-sign', 'address'), ('credit-card', 'card'), ('nfc', 'tap'), ('wallet', 'wallet'), ('key-round', 'keys'), ('shield-check', 'safe'), ('lock', 'lock')]),
         ('actions', [('copy', 'copy'), ('share-2', 'share'), ('qr-code', 'show code'), ('link', 'link'), ('history', 'activity'), ('check', 'done'), ('x', 'close'), ('plus', 'add')]),
         ('system', [('settings', 'settings'), ('bell', 'alerts'), ('eye-off', 'hide'), ('fingerprint-pattern', 'unlock'), ('users', 'people'), ('globe', 'web'), ('server', 'server'), ('terminal', 'terminal')])]
def ic(name, px, style=''): return f'<svg class="ic" style="font-size:{px}px;{style}"><use href="#i-{name}"/></svg>'
def icons():
    rows = ''.join(f'<div><p class="m" style="font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--lw-lightning-l);margin:0 0 14px"><span style="opacity:.45">//</span> {g}</p><div style="display:grid;grid-template-columns:repeat(8,1fr)">'
                   + ''.join(f'<span style="display:flex;flex-direction:column;align-items:center;gap:10px;color:#fff">{ic(n, 30)}<small class="m" style="font-size:11px;color:var(--lw-text-3)">{t}</small></span>' for n, t in items) + '</div></div>' for g, items in ICONS)
    disc = lambda n, bg, col: f'<i class="disc" style="background:{bg};color:{col}">{ic(n, 20)}</i>'
    return f'''<div class="b glass" style="left:0;top:0;width:400px;height:600px;box-sizing:border-box;padding:36px;display:flex;flex-direction:column;justify-content:space-between">
  {spec('construction')}
  <div style="position:relative;width:328px;height:328px;border-radius:16px;background:
     linear-gradient(rgba(76,141,255,.16) 1px,transparent 1px) 0 0/13.667px 13.667px,linear-gradient(90deg,rgba(76,141,255,.16) 1px,transparent 1px) 0 0/13.667px 13.667px,rgba(10,10,10,.5);box-shadow:inset 0 0 0 1px rgba(76,141,255,.4)">
    <span style="position:absolute;inset:13.667px;border:1px dashed rgba(130,175,255,.6);border-radius:6px"></span>{ic('scan-qr-code', 328, 'position:absolute;inset:0;color:#fff')}</div>
  <p class="m" style="font-size:13px;line-height:1.75;color:var(--lw-text-2);margin:0">24 grid · 2 px stroke<br>round caps, round joins<br>1 px clear edge, no fills<br>lucide base · * drawn to match</p>
</div>
<div class="b glass" style="left:424px;top:0;width:820px;height:600px;box-sizing:border-box;padding:36px;display:flex;flex-direction:column;justify-content:space-between">{rows}</div>
<div class="b glass" style="left:1268px;top:0;width:396px;height:600px;box-sizing:border-box;padding:36px;display:flex;flex-direction:column;justify-content:space-between">
  <div>{spec('sizes · 16, 20, 24, 36')}<div style="display:flex;align-items:flex-end;gap:26px;color:#fff">{ic('scan-qr-code', 16)}{ic('scan-qr-code', 20)}{ic('scan-qr-code', 24)}{ic('scan-qr-code', 36)}</div></div>
  <div>{spec('in a disc · 40 px, icon 20')}<div style="display:flex;gap:12px">{disc(IN[2:], 'rgba(34,197,94,.14)', 'var(--lw-success)')}{disc(OUT[2:], 'rgba(255,255,255,.08)', '#fff')}{disc('blocks', 'rgba(247,147,26,.16)', BTC)}{disc('zap', 'rgba(76,141,255,.16)', LN)}{disc('stable', 'rgba(0,147,147,.2)', '#4CB3B3')}</div></div>
  <div>{spec('in a button · icon first, 8 px gap')}<div class="kit" style="gap:12px"><span class="btn b-web">{ic('scan-qr-code', 18)}Scan</span><span class="btn b-sec">{ic('copy', 18)}Copy address</span></div></div>
  <div>{spec('colour')}<p style="font:400 16px/1.6 var(--lw-sans);color:var(--lw-text-2);margin:0">White by default. Green only for money in. A network colour only when the icon names that network.</p></div>
</div>'''

# ── illustration ──────────────────────────────────────────────────────────────
def qrmods():   # 11 x 11 modules, pitch 20, three eyes of 4 modules: 215 px square
    random.seed(21); out = ''
    eyes = [(0, 0), (7, 0), (0, 7)]
    for r in range(11):
        for c in range(11):
            if any(ex <= c < ex + 4 and ey <= r < ey + 4 for ex, ey in eyes) or random.random() < .42: continue
            out += f'<rect x="{c * 20}" y="{r * 20}" width="15" height="15" rx="4" fill="{random.choice(["#fff"] * 9 + [BTC, "#82AFFF", "#4CB3B3"])}"/>'
    for ex, ey in eyes:
        out += f'<rect x="{ex * 20 + 5}" y="{ey * 20 + 5}" width="65" height="65" rx="14" fill="none" stroke="#fff" stroke-width="10"/><rect x="{ex * 20 + 25}" y="{ey * 20 + 25}" width="25" height="25" rx="6" fill="#fff"/>'
    return out
def coin(x, y, g, col, rgb): return f'<circle cx="{x}" cy="{y}" r="36" fill="rgb({rgb}/.2)" stroke="{col}" stroke-width="2"/><use href="#g-{g}" x="{x - 18}" y="{y - 18}" width="36" height="36" fill="{col}" style="color:{col}"/>'
SCAN = f'''<svg viewBox="0 0 600 600" style="inset:0;width:100%;height:100%">
 <defs><linearGradient id="sl" x1="0" x2="1"><stop offset="0" stop-color="#82AFFF" stop-opacity="0"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#82AFFF" stop-opacity="0"/></linearGradient>
 <linearGradient id="sg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#4C8DFF" stop-opacity="0"/><stop offset="1" stop-color="#4C8DFF" stop-opacity=".3"/></linearGradient>
 <linearGradient id="sm" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="smk"><rect x="108" y="190" width="384" height="84" fill="url(#sm)"/></mask></defs>
 <g transform="rotate(-8 300 262)"><rect x="160" y="122" width="280" height="280" rx="36" fill="rgba(255,255,255,.07)" stroke="rgba(255,255,255,.28)" stroke-width="2"/><g transform="translate(192.5 154.5)">{qrmods()}</g></g>
 <rect x="108" y="196" width="384" height="74" fill="url(#sg)" mask="url(#smk)"/><rect x="108" y="268" width="384" height="4" rx="2" fill="url(#sl)"/>
 <g fill="none" stroke="#82AFFF" stroke-width="7" stroke-linecap="round"><path d="M124 136v-24a26 26 0 0 1 26-26h24"/><path d="M426 86h24a26 26 0 0 1 26 26v24"/><path d="M476 388v24a26 26 0 0 1-26 26h-24"/><path d="M174 438h-24a26 26 0 0 1-26-26v-24"/></g>
 <g fill="none" stroke="rgba(255,255,255,.35)" stroke-width="2" stroke-linecap="round" stroke-dasharray="1 8"><path d="M300 446C300 476 170 462 170 490"/><path d="M300 446V490"/><path d="M300 446C300 476 430 462 430 490"/></g>
 {coin(170, 530, 'btc', BTC, '247 147 26')}{coin(300, 530, 'bolt', '#82AFFF', '76 141 255')}{coin(430, 530, 'stable', '#4CB3B3', '0 147 147')}</svg>'''
TAP = f'''<svg viewBox="0 0 332 420" style="inset:0;width:100%;height:100%">
 <defs><linearGradient id="cg" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity=".04"/></linearGradient></defs>
 <g fill="none" stroke="{LN}" stroke-width="7" stroke-linecap="round" transform="translate(214 128) rotate(-42)"><path d="M20 -16a26 26 0 0 1 0 32"/><path d="M40 -30a48 48 0 0 1 0 60" opacity=".65"/><path d="M60 -44a70 70 0 0 1 0 88" opacity=".35"/></g>
 <g transform="rotate(-12 150 220)"><rect x="34" y="150" width="226" height="142" rx="18" fill="url(#cg)" stroke="rgba(255,255,255,.34)" stroke-width="2"/>
  <use href="#g-bolt" x="54" y="170" width="36" height="36" fill="#82AFFF"/><rect x="54" y="254" width="92" height="10" rx="5" fill="rgba(255,255,255,.75)"/><rect x="154" y="254" width="36" height="10" rx="5" fill="rgba(255,255,255,.3)"/>
  <g fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" transform="translate(214 172)"><path d="M0 8a10 10 0 0 1 0 14"/><path d="M8 3a17 17 0 0 1 0 24"/><path d="M16 -2a24 24 0 0 1 0 34"/></g></g></svg>'''
CHAIN = f'''<svg viewBox="0 0 332 420" style="inset:0;width:100%;height:100%"><g transform="rotate(-8 166 200)">
 <g fill="rgba(255,255,255,.4)"><rect x="236" y="92" width="12" height="12" rx="3"/><rect x="262" y="112" width="12" height="12" rx="3" opacity=".7"/><rect x="246" y="134" width="12" height="12" rx="3"/><rect x="272" y="76" width="12" height="12" rx="3" opacity=".5"/></g>
 <rect x="104" y="192" width="22" height="14" fill="{BTC}"/><rect x="206" y="192" width="22" height="14" fill="rgba(255,255,255,.3)"/>
 <rect x="26" y="160" width="80" height="80" rx="16" fill="rgb(247 147 26/.24)" stroke="{BTC}" stroke-width="2"/><rect x="126" y="160" width="80" height="80" rx="16" fill="rgb(247 147 26/.24)" stroke="{BTC}" stroke-width="2"/>
 <rect x="226" y="160" width="80" height="80" rx="16" fill="rgba(255,255,255,.05)" stroke="rgba(255,255,255,.5)" stroke-width="2" stroke-dasharray="7 7"/>
 <g fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M52 201l10 10 18-20"/><path d="M152 201l10 10 18-20"/></g></g></svg>'''
SWAP = f'''<svg viewBox="0 0 332 420" style="inset:0;width:100%;height:100%">
 <use href="#g-swap" x="128" y="60" width="76" height="76" style="--a:#fff;--b:#4CB3B3"/>
 <circle cx="118" cy="232" r="70" fill="rgba(255,255,255,.08)" stroke="rgba(255,255,255,.6)" stroke-width="2"/><use href="#g-sat" x="84" y="198" width="68" height="68" fill="#fff"/>
 <circle cx="222" cy="252" r="70" fill="{USDT}" stroke="#4CB3B3" stroke-width="2"/><use href="#g-stable" x="184" y="214" width="76" height="76" fill="#fff"/></svg>'''
def illus():
    wm = lambda g, rgb, tilt: f'<svg class="gl" style="right:-22%;bottom:-10%;width:84%;transform:rotate({tilt}deg);color:rgb({rgb});opacity:.1"><use href="#g-{g}"/></svg>'
    cap = lambda a, b: f'<span class="m" style="left:22px;bottom:20px;font-size:13px;color:rgba(255,255,255,.6)"><span style="color:#fff">{a}</span> · {b}</span>'
    small = lambda i, tcls, g, rgb, tilt, svg, a, b: f'<div class="b" style="left:{624 + i * 354}px;top:0;width:332px;height:420px"><div class="art tone {tcls}" style="height:100%">{wm(g, rgb, tilt)}{svg}{cap(a, b)}</div></div>'
    rule = lambda t, d: f'<div style="flex:1">{spec(t)}<p style="font:400 16px/1.45 var(--lw-sans);color:var(--lw-text-2);margin:0">{d}</p></div>'
    return f'''<div class="b" style="left:0;top:0;width:600px;height:600px"><div class="art tone t-ln" style="height:100%">{wm('scan', '76 141 255', -10)}{SCAN}
  <span class="m" style="left:30px;top:28px;font-size:13px;color:rgba(255,255,255,.6)"><span style="color:#fff">scan</span> · one code, any network</span></div></div>
{small(0, 't-ln', 'bolt', '76 141 255', -10, TAP, 'tap', 'nfc cards')}{small(1, 't-btc', 'btc', '247 147 26', 0, CHAIN, 'confirm', 'onchain')}{small(2, 't-usdt', 'stable', '0 147 147', -8, SWAP, 'swap', 'sats and dollars')}
<div class="b glass" style="left:624px;top:444px;width:1040px;height:156px;box-sizing:border-box;padding:26px 30px;display:flex;gap:30px">
  {rule('objects', 'Glass shapes with a 2 px line: a card, a code, a coin, a block.')}{rule('one tone', 'Each scene takes the colour of its network, lit from above.')}{rule('element behind', 'One large element, tilted and at 10%, as in the app.')}{rule('accent', 'Solid colour only on what moves: money and signal.')}</div>'''

# ── scan button ───────────────────────────────────────────────────────────────
READS = [('zap', LN, 'Lightning', 'invoices, LNURL, Lightning addresses'), ('bitcoin', BTC, 'Bitcoin onchain', 'addresses and bitcoin: links'), ('stable', '#4CB3B3', 'Dollars', 'USDT addresses'),
         ('nfc', '#fff', 'Cards', 'LaWallet NFC cards'), ('at-sign', '#fff', 'Sign-in', 'email login links'), ('key-round', '#fff', 'Wallets', 'keys and seed codes to import')]
def qr():
    sb = lambda cls, px, t: f'<span style="display:flex;flex-direction:column;align-items:center;gap:14px"><span class="scan {cls}" style="font-size:{px}px">{ic("scan-qr-code", 0, "font-size:.41em")}</span><small class="m" style="font-size:12px;color:var(--lw-text-2)">{t}</small></span>'
    reads = ''.join(f'<span style="display:flex;align-items:center;gap:14px"><i class="disc" style="background:rgba(255,255,255,.08);color:{c}">{ic(n, 20)}</i><span style="font:600 17px/1.25 var(--lw-sans);color:#fff">{a}<small style="display:block;font:400 14px/1.3 var(--lw-sans);color:var(--lw-text-2)">{b}</small></span></span>' for n, c, a, b in READS)
    return f'''<div class="b" style="left:0;top:0;width:600px;height:600px"><div class="art tone t-ln" style="height:100%"><svg class="gl" style="right:-22%;top:-6%;width:84%;transform:rotate(-10deg);color:rgba(76,141,255,.10)"><use href="#g-scan"/></svg>
  <span class="eyebrow" style="left:42px;top:42px;font-size:14px;line-height:1"><span style="opacity:.45">//</span> the scan button</span>
  <span style="left:42px;top:84px;font:800 78px/.93 var(--lw-sans);letter-spacing:-.04em">Scan.<br>Pay anything.</span>
  <span style="left:42px;right:120px;top:268px;font:400 20px/1.45 var(--lw-sans);color:rgba(255,255,255,.8)">One button reads every code, whichever wallet or network made it.</span>
  {nav('ln', 'left:36px;right:36px;bottom:44px;font-size:114px')}</div></div>
<div class="b glass" style="left:624px;top:0;width:500px;height:600px;box-sizing:border-box;padding:36px;display:flex;flex-direction:column;justify-content:space-between">
  <div>{spec('it takes the colour of the page')}<div style="display:flex;gap:34px;margin-top:6px">{sb('s-btc', 87, 'onchain')}{sb('', 87, 'lightning')}{sb('s-usdt', 87, 'usdt')}</div></div>
  <div>{spec('sizes')}<div style="display:flex;gap:34px;align-items:flex-end;margin-top:6px">{sb('', 87, '87 · app bar')}{sb('', 56, '56 · web')}{sb('', 40, '40 · inline')}</div></div>
  <div>{spec('anatomy')}<p class="m" style="font-size:13px;line-height:1.7;color:var(--lw-text-2);margin:0">fill · tone +14% white, tone, tone −38% black<br>top light · white 28% fading by the middle<br>rim 1.5 px · white 45% to 10%<br>icon · 41% of the button, white</p></div>
</div>
<div class="b glass" style="left:1148px;top:0;width:516px;height:600px;box-sizing:border-box;padding:36px;display:flex;flex-direction:column;justify-content:space-between">
  {spec('what it reads')}{reads}
  <div>{spec('sign-off for posts and print')}<div style="display:flex;align-items:center;gap:14px;padding:10px 22px 10px 10px;border-radius:999px;background:rgba(255,255,255,.06);box-shadow:inset 0 0 0 1px rgba(255,255,255,.12);width:fit-content"><span class="scan" style="font-size:44px">{ic("scan-qr-code", 0, "font-size:.41em")}</span><span style="font:700 18px/1 var(--lw-sans);color:#fff">Scan to pay</span></div></div>
</div>'''

# ── bitcoin symbol alternatives ───────────────────────────────────────────────

# variations of the classic B (BS[2])


# ── Receive · scan · Send: three alternative bars ─────────────────────────────
GL = 'background:linear-gradient(rgba(255,255,255,.14),rgba(255,255,255,.06));box-shadow:inset 0 1px 0 rgba(255,255,255,.22),inset 0 0 0 1px rgba(255,255,255,.08);color:#F4F4F4'

# more bars: shape, colour and finish
TG = {'ln': ('76 141 255', '#4C8DFF', '#82AFFF'), 'btc': ('247 147 26', '#F7931A', '#FFB547'), 'usdt': ('0 147 147', '#009393', '#4CB3B3')}

# ── components: buttons with states ───────────────────────────────────────────
TG['red'] = ('239 68 68', '#EF4444', '#FCA5A5')
CUR = '<svg viewBox="0 0 20 20" style="position:absolute;right:-6px;bottom:-12px;width:22px;height:22px;filter:drop-shadow(0 2px 3px rgba(0,0,0,.6))"><path d="M4 2.5l12 6.2-5.2 1.6-1.9 5.2z" fill="#fff" stroke="#0A0A0A" stroke-width="1.2" stroke-linejoin="round"/></svg>'
SPIN = '<svg viewBox="0 0 20 20" style="width:1.1em;height:1.1em"><circle cx="10" cy="10" r="7.5" fill="none" stroke="currentColor" stroke-opacity=".28" stroke-width="2.5"/><path d="M10 2.5a7.5 7.5 0 0 1 7.5 7.5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/></svg>'
def btn(label, var='primary', st='default', tone='ln', h=46, icon='arrow-up-right', w=None):
    g, c, lt = TG['red' if var == 'danger' else tone]
    solid = f'background:linear-gradient(rgba(255,255,255,.28),transparent 50%),linear-gradient(color-mix(in srgb,{c} 86%,#fff),{c} 50%,color-mix(in srgb,{c} 62%,#000));color:#fff;'
    V = {'primary': {'default': solid + f'box-shadow:inset 0 1px 0 rgba(255,255,255,.45),inset 0 0 0 1px rgba(255,255,255,.14)',
                     'hover': solid + f'filter:brightness(1.12);box-shadow:inset 0 1px 0 rgba(255,255,255,.55),inset 0 0 0 1px rgba(255,255,255,.2),0 6px 14px rgba(0,0,0,.4)',
                     'pressed': solid + 'filter:brightness(.82);transform:scale(.96);box-shadow:inset 0 2px 6px rgba(0,0,0,.4)'},
         'glass': {'default': GL, 'hover': 'background:linear-gradient(rgba(255,255,255,.24),rgba(255,255,255,.11));box-shadow:inset 0 1px 0 rgba(255,255,255,.34),inset 0 0 0 1px rgba(255,255,255,.16),0 6px 16px rgba(0,0,0,.35);color:#fff',
                   'pressed': 'background:rgba(255,255,255,.05);box-shadow:inset 0 2px 5px rgba(0,0,0,.45),inset 0 0 0 1px rgba(255,255,255,.07);color:#D4D4D4;transform:scale(.96)'},
         'outline': {'default': f'box-shadow:inset 0 0 0 1.5px rgb({g}/.75);color:{lt}', 'hover': f'background:rgb({g}/.16);box-shadow:inset 0 0 0 1.5px {lt};color:#fff',
                     'pressed': f'background:rgb({g}/.3);box-shadow:inset 0 0 0 1.5px rgb({g}/.75);color:#fff;transform:scale(.96)'},
         'text': {'default': f'color:{lt}', 'hover': f'background:rgba(255,255,255,.08);color:#fff', 'pressed': f'background:rgba(255,255,255,.14);color:#fff;transform:scale(.96)'}}
    V['danger'] = V['primary']
    base = V[var]['default' if st in ('focus', 'disabled', 'loading') else st]
    if st == 'focus': base += f';outline:2px solid {lt};outline-offset:3px'
    if st == 'disabled': base += ';opacity:.36;filter:saturate(.4)'
    if st == 'loading': base += ';opacity:.62'   # disabled while it loads, as on the live page
    inner = (SPIN if st == 'loading' else ic(icon, 0, 'font-size:1.05em') if icon else '') + (f'<b style="font-weight:600">{label}</b>' if label else '')
    size = f'width:{w or h}px;padding:0' if not label or w else f'padding:0 {h * .48:.0f}px'
    return f'<span style="position:relative;display:inline-flex;align-items:center;justify-content:center;gap:.5em;height:{h}px;{size};box-sizing:border-box;border-radius:999px;font:600 {max(12, h * .34):.0f}px/1 var(--lw-sans);white-space:nowrap;{base}">{inner}{CUR if st == "hover" else ""}</span>'
STATES = ['default', 'hover', 'pressed', 'focus', 'disabled', 'loading']
def buttons():
    rows = [('primary', 'Send', 'primary', 'arrow-up-right'), ('secondary', 'Receive', 'glass', 'arrow-down-right'), ('outline', 'Copy', 'outline', 'copy'), ('text', 'Cancel', 'text', None), ('destructive', 'Delete', 'danger', 'x'), ('icon', '', 'glass', 'scan-qr-code')]
    cell = lambda x: f'<span style="display:grid;place-items:center">{x}</span>'
    grid = '<i></i>' + ''.join(f'<small class="m" style="text-align:center;font-size:12px;color:var(--lw-lightning-l)">{s}</small>' for s in STATES)
    for name, lab, var, i in rows:
        grid += f'<small class="m" style="align-self:center;font-size:12px;color:var(--lw-text-2)">{name}</small>' + ''.join(cell(btn(lab, var, s, icon=i)) for s in STATES)
    tones = ''.join(btn(l, 'primary', 'default', t, 42, i) for t, l, i in (('btc', 'Send bitcoin', 'arrow-up-right'), ('ln', 'Pay invoice', 'zap'), ('usdt', 'Send USDT', 'arrow-up-right')))
    sizes = ''.join(f'<span style="display:flex;flex-direction:column;align-items:center;gap:10px">{btn("Send", "primary", "default", "ln", h)}<small class="m" style="font-size:11px;color:var(--lw-text-3)">{h} · {n}</small></span>' for h, n in ((56, 'main action'), (46, 'default'), (34, 'inline')))
    fx = [('hover', '+12% light, soft black shadow, stays in place'), ('pressed', '−18% light, scales to 96%, inner shadow'), ('focus', '2 px ring in the light tone, 3 px gap'), ('disabled', '36% opacity, no pointer'), ('loading', 'spinner replaces the icon, disabled until it ends'), ('motion', '140 ms ease-out in, 80 ms on press')]
    return f'''<div class="b glass dg" style="left:0;top:0;width:1100px;height:600px;box-sizing:border-box;padding:30px 34px 26px;display:grid;grid-template-columns:112px repeat(6,1fr);grid-template-rows:26px repeat(6,1fr);align-items:center">{grid}</div>
<div class="b glass dg" style="left:1124px;top:0;width:540px;height:600px;box-sizing:border-box;padding:32px 34px;display:flex;flex-direction:column;justify-content:space-between">
  <div>{spec('the primary button takes the colour of the page')}<div style="display:flex;gap:12px;margin-top:6px">{tones}</div></div>
  <div>{spec('sizes')}<div style="display:flex;gap:26px;align-items:flex-end;margin-top:6px">{sizes}</div></div>
  <div>{spec('states and effects')}<div style="display:grid;grid-template-columns:84px 1fr;gap:7px 0;font:400 14px/1.35 var(--lw-sans);color:var(--lw-text-2)">{''.join(f'<span class="m" style="font-size:12px;color:#fff;line-height:1.6">{a}</span><span>{b}</span>' for a, b in fx)}</div></div>
</div>'''

# ── components: fields, controls, feedback ────────────────────────────────────
OK, BAD = '#4ADE80', '#F87171'
def field(st, val, note=''):
    ring = {'default': 'box-shadow:inset 0 0 0 1px rgba(255,255,255,.14)', 'hover': 'box-shadow:inset 0 0 0 1px rgba(255,255,255,.3);background:rgba(255,255,255,.08)', 'focus': 'box-shadow:inset 0 0 0 1.5px #82AFFF,0 0 0 4px rgb(76 141 255/.25);background:rgb(76 141 255/.08)',
            'valid': f'box-shadow:inset 0 0 0 1.5px {OK}99', 'error': f'box-shadow:inset 0 0 0 1.5px {BAD},0 0 0 4px rgb(248 113 113/.18)'}[st]
    end = {'valid': f'<span style="color:{OK}">{ic("check", 18)}</span>', 'error': f'<span style="color:{BAD}">{ic("x", 18)}</span>', 'focus': '', 'hover': ''}.get(st, f'<span style="color:var(--lw-text-3)">{ic("scan-qr-code", 18)}</span>')
    caret = '<i style="width:2px;height:20px;margin-left:1px;background:#82AFFF;border-radius:1px"></i>' if st == 'focus' else ''
    col = 'var(--lw-text-3)' if st in ('default', 'hover') else '#fff'
    return f'''<span style="display:flex;flex-direction:column;gap:7px"><small class="m" style="font-size:11px;color:var(--lw-text-3)">{st}</small>
  <span style="position:relative;display:flex;align-items:center;gap:8px;height:50px;padding:0 16px;border-radius:15px;background:rgba(255,255,255,.05);{ring}"><span style="color:var(--lw-text-3)">{ic("at-sign", 17)}</span><span style="flex:1;display:flex;align-items:center;font:500 16px/1 var(--lw-sans);color:{col}">{val}{caret}</span>{end}{CUR if st == "hover" else ""}</span>
  <small style="font:400 12.5px/1 var(--lw-sans);height:13px;color:{BAD if st == "error" else OK if st == "valid" else "var(--lw-text-3)"}">{note}</small></span>'''
def seg(active, tone, w='100%'):
    g, c, lt = TG[tone]
    it = lambda n, on: f'<span style="flex:1;display:grid;place-items:center;height:36px;border-radius:999px;font:600 13.5px/1 var(--lw-sans);{f"background:linear-gradient(rgba(255,255,255,.22),transparent 55%),{c};color:#fff;box-shadow:inset 0 1px 0 rgba(255,255,255,.35)" if on else "color:var(--lw-text-2)"}">{n}</span>'
    return f'<span style="display:flex;width:{w};padding:4px;box-sizing:border-box;border-radius:999px;background:rgba(255,255,255,.06);box-shadow:inset 0 0 0 1px rgba(255,255,255,.1)">{"".join(it(n, n == active) for n in ("Onchain", "Lightning", "USDT"))}</span>'
def toggle(on, tone='ln'):
    g, c, lt = TG[tone]
    return f'<span style="display:flex;align-items:center;width:50px;height:30px;padding:3px;box-sizing:border-box;border-radius:999px;justify-content:{"flex-end" if on else "flex-start"};background:{c if on else "rgba(255,255,255,.12)"};box-shadow:inset 0 0 0 1px rgba(255,255,255,.12)"><i style="width:24px;height:24px;border-radius:50%;background:#fff;box-shadow:0 2px 4px rgba(0,0,0,.4)"></i></span>'
def chipc(st):
    g, c, lt = TG['ln']
    sty = {'default': f'background:rgb({g}/.14);box-shadow:inset 0 0 0 1px rgb({g}/.38)', 'hover': f'background:rgb({g}/.26);box-shadow:inset 0 0 0 1px {lt}', 'copied': f'background:rgb(74 222 128/.14);box-shadow:inset 0 0 0 1px {OK}99'}[st]
    end = f'<span style="color:{OK}">{ic("check", 13)}</span>' if st == 'copied' else f'<span style="opacity:.6">{ic("copy", 13)}</span>'
    return f'<span style="position:relative;display:flex;flex-direction:column;align-items:center;gap:5px;padding:8px 14px 9px;border-radius:13px;white-space:nowrap;{sty}"><small class="m" style="font-size:9px;line-height:1;letter-spacing:.1em;text-transform:uppercase;color:{OK if st == "copied" else c}">{"copied" if st == "copied" else "lightning address"}</small><span style="display:flex;align-items:center;gap:6px;font:500 14px/1 var(--lw-sans);color:#fff">ana@lawallet.io{end}</span>{CUR if st == "hover" else ""}</span>'
def lrow(st):
    sty = {'default': '', 'hover': 'background:linear-gradient(135deg,rgba(255,255,255,.12),rgba(255,255,255,.03) 70%);box-shadow:inset 0 0 0 1px rgba(255,255,255,.1)', 'pressed': 'background:rgba(255,255,255,.12);transform:scale(.985)'}[st]
    return f'<span style="position:relative;display:flex;align-items:center;gap:13px;padding:9px 12px;border-radius:16px;{sty}"><i style="flex:none;width:38px;height:38px;border-radius:50%;display:grid;place-items:center;background:rgb(74 222 128/.14);color:{OK}">{ic("arrow-down-right", 17)}</i><span style="flex:1;font:500 15.5px/1.25 var(--lw-sans);color:#fff">ana@lawallet.io<small style="display:block;font:400 13px/1.2 var(--lw-sans);color:var(--lw-text-2)">Just now</small></span><span style="font:500 15.5px/1 var(--lw-sans);color:{OK};font-variant-numeric:tabular-nums">+2,100</span>{f"<span style=color:var(--lw-text-3)>{ic(chr(99)+chr(104)+chr(101)+chr(118)+chr(114)+chr(111)+chr(110)+chr(45)+chr(114)+chr(105)+chr(103)+chr(104)+chr(116), 16)}</span>" if st != "default" else ""}{CUR if st == "hover" else ""}</span>'
def toast(col, i, a, b):
    return f'<span style="display:flex;align-items:center;gap:12px;padding:11px 16px 11px 11px;border-radius:17px;background:linear-gradient(135deg,#2A2A2D,#131314 55%,#0A0A0A);box-shadow:inset 0 0 0 1px rgba(255,255,255,.12),0 10px 28px rgba(0,0,0,.55)"><i style="flex:none;width:32px;height:32px;border-radius:50%;display:grid;place-items:center;background:{col}26;color:{col}">{ic(i, 16)}</i><span style="font:600 14.5px/1.25 var(--lw-sans);color:#fff">{a}<small style="display:block;font:400 12.5px/1.2 var(--lw-sans);color:var(--lw-text-2)">{b}</small></span></span>'
# the Lightning illustration behind the Send sheet, taken from the live page so both stay the same
_MASK = 'linear-gradient(135deg,#000 18%,rgba(0,0,0,.4) 52%,transparent 82%)'
ILL_LN = re.search(r'<svg class="ill i-ln".*?</svg>', open(REPO + '/components/index.html', encoding='utf-8').read(), re.S).group(0).replace(
    '<svg ', f'<svg style="position:absolute;right:-24%;bottom:-9%;width:98%;aspect-ratio:1;opacity:.3;transform:rotate(-10deg);-webkit-mask-image:{_MASK};mask-image:{_MASK}" ', 1)
def comps():
    lab = lambda t: f'<small class="m" style="font-size:11px;color:var(--lw-text-3)">{t}</small>'
    under = lambda x, t: f'<span style="display:flex;flex-direction:column;align-items:center;gap:9px">{x}{lab(t)}</span>'
    line = lambda a, b: f'<span style="display:flex;justify-content:space-between;font:400 15px/1 var(--lw-sans);color:var(--lw-text-2)">{a}<span style="color:#fff">{b}</span></span>'
    fx = [('card', 'diagonal: lit at the top left, black at the bottom right, 1 px rim'), ('colour', 'the page tone fills the main action and the network mark behind the sheet'), ('press', 'brighter on hover, 96% scale on press'), ('focus', '1.5 px line in the light tone and a 4 px halo'), ('feedback', 'green confirms, red blocks, always with an icon')]
    return f'''<div class="b" style="left:0;top:0;width:400px;height:600px"><div class="art tone t-ln" style="height:100%;border-radius:28px">{ILL_LN}
  <span style="left:26px;right:26px;top:26px;display:flex;align-items:center;justify-content:space-between"><span style="font:700 22px/1 var(--lw-sans)">Send</span>{btn('', 'glass', 'default', h=36, icon='x')}</span>
  <span style="left:26px;right:26px;top:84px">{seg('Lightning', 'ln')}</span>
  <span style="left:0;right:0;top:156px;text-align:center;font:600 68px/1 var(--lw-sans);letter-spacing:-.03em;font-variant-numeric:tabular-nums">21,000</span>
  <span style="left:0;right:0;top:232px;text-align:center;font:400 15px/1 var(--lw-sans);color:var(--lw-n-400)">sats · ≈ $ 20.19</span>
  <span style="left:26px;right:26px;top:276px;display:flex;align-items:center;gap:8px;height:50px;padding:0 16px;box-sizing:border-box;border-radius:15px;background:rgba(255,255,255,.05);box-shadow:inset 0 0 0 1.5px {OK}99"><span style="color:var(--lw-text-3)">{ic('at-sign', 17)}</span><span style="flex:1;font:500 16px/1 var(--lw-sans)">ana@lawallet.io</span><span style="color:{OK}">{ic('check', 18)}</span></span>
  <span style="left:26px;right:26px;top:352px;display:flex;flex-direction:column;gap:16px">{line('Network fee', '12 sats')}{line('Arrives', 'in a second')}<span style="display:flex;justify-content:space-between;align-items:center;font:400 15px/1 var(--lw-sans);color:var(--lw-text-2)">Save contact{toggle(True)}</span></span>
  <span style="left:26px;right:26px;bottom:26px;display:flex;gap:10px">{btn('Cancel', 'glass', 'default', h=50, icon=None)}<span style="flex:1;display:grid;min-width:0">{btn('Send 21,000 sats', 'primary', 'default', h=50, w=1).replace('width:1px', 'width:auto')}</span></span></div></div>
<div class="b glass dg" style="left:424px;top:0;width:600px;height:600px;box-sizing:border-box;padding:30px 32px;display:flex;flex-direction:column;justify-content:space-between">
  <div>{spec('text field')}<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 20px">{field('default', 'Address or invoice')}{field('hover', 'Address or invoice')}{field('focus', 'ana@lawa')}{field('valid', 'ana@lawallet.io', 'Lightning address found')}{field('error', 'ana@lawalet.io', 'No wallet answers at this address')}<span style="display:flex;flex-direction:column;gap:7px;opacity:.4">{lab('disabled')}<span style="display:flex;align-items:center;height:50px;padding:0 16px;border-radius:15px;background:rgba(255,255,255,.04);box-shadow:inset 0 0 0 1px rgba(255,255,255,.1);font:500 16px/1 var(--lw-sans);color:var(--lw-text-3)">Locked while sending</span></span></div></div>
  <div>{spec('network switch · the active pill takes the tone')}<div style="display:flex;gap:14px">{seg('Onchain', 'btc')}{seg('USDT', 'usdt')}</div></div>
  <div style="display:flex;gap:30px;align-items:flex-end">{under(toggle(False), 'off')}{under(toggle(True), 'on')}{under(toggle(True, 'btc'), 'onchain')}{under(toggle(True, 'usdt'), 'usdt')}<span style="flex:1"></span>{under(chipc('default'), 'chip')}</div>
</div>
<div class="b glass dg" style="left:1048px;top:0;width:616px;height:600px;box-sizing:border-box;padding:30px 32px;display:flex;flex-direction:column;justify-content:space-between">
  <div>{spec('address chip · tap to copy')}<div style="display:flex;gap:18px;margin-top:4px">{under(chipc('hover'), 'hover')}{under(chipc('copied'), 'copied, 1.5 s')}</div></div>
  <div>{spec('list row')}<div style="display:flex;flex-direction:column;gap:4px;margin:0 -12px">{lrow('default')}{lrow('hover')}{lrow('pressed')}</div></div>
  <div>{spec('toast · slides down from the top, leaves after 3 s')}<div style="display:flex;gap:12px">{toast(OK, 'check', 'Received 2,100 sats', 'from ana@lawallet.io')}{toast(BAD, 'x', 'Payment failed', 'No route. Try again.')}</div></div>
  <div style="display:grid;grid-template-columns:78px 1fr;gap:5px 0;font:400 13.5px/1.35 var(--lw-sans);color:var(--lw-text-2)">{''.join(f'<span class="m" style="font-size:12px;color:#fff;line-height:1.5">{a}</span><span>{b}</span>' for a, b in fx)}</div>
</div>'''

# ── wallet deck (after android-wallet: RevealDeck, RemoteWalletCard, WalletTile, WalletsTotal, HomeWalletPill) ──
LUC = {'cloud': '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>', 'phone': '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M12 18h.01"/>',
       'eye-off': '<path d="M10.7 5.1A10.7 10.7 0 0 1 22 12a10.8 10.8 0 0 1-1.4 2.5M14.1 14.1a3 3 0 0 1-4.2-4.2M17.5 17.5A10.8 10.8 0 0 1 2 12a10.8 10.8 0 0 1 4.4-5.5M2 2l20 20"/>'}
def luc(n, px, style=''): return f'<svg viewBox="0 0 24 24" style="width:{px}px;height:{px}px;flex:none;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;{style}">{LUC[n]}</svg>'
NWC, LNC, MUT = ('147 122 255', '#937AFF'), ('155 232 138', '#9BE88A'), ('163 163 163', '#A3A3A3')
def wcard(name, sub, bal, acc=MUT, mark='', st='rest', tone='ln', cust='cp', unit=''):
    g, c, lt = TG[tone]; ag, ac = acc
    lit = st in ('primary', 'hidden', 'loading')
    box = {'rest': 'opacity:.72;background:linear-gradient(135deg,rgba(255,255,255,.085),rgba(255,255,255,.012) 70%);box-shadow:inset 0 0 0 1px rgba(255,255,255,.06)',
           'primary': f'background:linear-gradient(135deg,rgb({g}/.3),rgb({g}/.1) 45%,rgb({g}/.03));box-shadow:inset 0 0 0 1px rgb({g}/.55),inset 0 1px 0 rgba(255,255,255,.14)',
           'hover': 'background:linear-gradient(135deg,rgba(255,255,255,.16),rgba(255,255,255,.04) 70%);box-shadow:inset 0 0 0 1px rgba(255,255,255,.2),0 8px 20px rgba(0,0,0,.35);transform:translateY(-1.5px)',
           'pressed': 'background:rgba(255,255,255,.11);box-shadow:inset 0 0 0 1px rgba(255,255,255,.16),inset 0 2px 6px rgba(0,0,0,.4);transform:scale(.975)',
           'pending': 'background:rgba(255,255,255,.03);box-shadow:none;outline:1.5px dashed rgba(255,255,255,.22);outline-offset:-1.5px',
           'add': 'background:linear-gradient(135deg,rgba(255,255,255,.1),rgba(255,255,255,.02) 70%);box-shadow:inset 0 0 0 1px rgba(255,255,255,.09)'}
    box['hidden'] = box['loading'] = box['primary']
    fg = '#fff' if lit or st in ('hover', 'pressed', 'add') else '#A3A3A3'
    tg = ag if lit or st in ('hover', 'pressed') else MUT[0]
    tile = f'<i style="flex:none;width:44px;height:44px;border-radius:14px;display:grid;place-items:center;background:linear-gradient(135deg,rgb({tg}/{.36 if lit else .18}),rgb({tg}/{.1 if lit else .06}));color:{ac if lit or st in ("hover", "pressed") else "#A3A3A3"};font:700 15px/1 var(--lw-mono);font-style:normal">{mark}</i>'
    if st == 'add': return f'<span style="display:flex;align-items:center;gap:14px;height:64px;padding:0 16px;box-sizing:border-box;border-radius:24px;{box["add"]}"><i style="flex:none;width:44px;height:44px;border-radius:14px;display:grid;place-items:center;background:rgba(255,255,255,.06);color:#fff">{ic("plus", 20)}</i><b style="font:600 16px/1 var(--lw-sans);color:#D4D4D4">Add wallet</b></span>'
    icons = ''.join(luc({'c': 'cloud', 'p': 'phone'}[x], 12) for x in cust)
    fig = {'loading': f'<span style="color:#A3A3A3;font-size:15px">{SPIN}</span>', 'hidden': '•••••', 'pending': '—'}.get(st, bal)
    if st == 'pending': sub, icons = 'Setting up…', ''
    return f'''<span style="position:relative;display:flex;align-items:center;gap:14px;height:64px;padding:0 16px;box-sizing:border-box;border-radius:24px;{box[st]}">{tile}
  <span style="flex:1;min-width:0;font:600 16px/1.2 var(--lw-sans);color:{fg}">{name}<small style="display:flex;align-items:center;gap:6px;margin-top:3px;font:400 13px/1 var(--lw-sans);color:#A3A3A3;white-space:nowrap">{sub}{icons}</small></span>
  <span style="font:600 18px/1 var(--lw-sans);font-variant-numeric:tabular-nums;color:{fg if st != "pending" else "#A3A3A3"}">{fig}{f'<small style="font:400 12px/1 var(--lw-sans);color:#A3A3A3;margin-left:4px">{unit}</small>' if unit and st not in ("loading", "hidden", "pending") else ""}</span>{CUR if st == "hover" else ""}</span>'''
def wpill(name, acc, mark, tone='ln'):
    return f'<span style="display:inline-flex;align-items:center;gap:8px;height:30px;padding:0 14px 0 3px;border-radius:15px;background:rgba(255,255,255,.04);box-shadow:inset 0 0 0 1px rgba(255,255,255,.08)"><i style="width:24px;height:24px;border-radius:50%;display:grid;place-items:center;background:rgb({acc[0]}/.14);color:{acc[1]};font:700 9px/1 var(--lw-mono);font-style:normal">{mark}</i><span style="font:500 14px/1 var(--lw-sans);color:rgba(255,255,255,.62)">{name}</span></span>'
def wtotal(fig, unit, lock=True):
    return f'<span style="display:flex;align-items:flex-end;justify-content:space-between;font:600 13px/1 var(--lw-sans);color:#fff"><span style="display:flex;align-items:center;gap:6px">{ic("lock", 13, "opacity:.7") if lock else ""}{"Lock wallet" if lock else ""}</span><span style="font:400 13px/1 var(--lw-sans);color:#A3A3A3">Total <b style="font:600 18px/1 var(--lw-sans);color:#fff;margin:0 3px 0 5px;font-variant-numeric:tabular-nums">{fig}</b>{unit}</span></span>'
GB, GT = ('<svg class="gl" style="width:20px;height:20px;color:inherit;fill:currentColor"><use href="#g-btc"/></svg>', '<svg class="gl" style="width:20px;height:20px;color:inherit;fill:currentColor"><use href="#g-stable"/></svg>')
def wdeck():
    lab = lambda t: f'<small class="m" style="font-size:11px;color:var(--lw-text-3)">{t}</small>'
    st = lambda s, t, *a, **kw: f'<span style="display:flex;flex-direction:column;gap:7px">{lab(t)}{wcard(*a, st=s, **kw)}</span>'
    sats = lambda n: f'<span style="left:0;right:0;text-align:center">{n}</span>'
    cur = ''.join(f'<span style="display:grid;place-items:center;height:26px;padding:0 12px;border-radius:13px;font:600 12px/1 var(--lw-sans);{"background:rgba(255,255,255,.16);box-shadow:inset 0 1px 0 rgba(255,255,255,.2);color:#fff" if i == 0 else "color:#A3A3A3"}">{c}</span>' for i, c in enumerate(('SAT', 'USD', 'ARS')))
    dots = ''.join(f'<i style="width:{18 if t == "ln" else 6}px;height:6px;border-radius:3px;background:{"#4C8DFF" if t == "ln" else "rgba(255,255,255,.22)"}"></i>' for t in ('btc', 'ln', 'usdt'))
    spec2 = [('card', 'radius 24, padding 16, diagonal gradient, 1 px rim'), ('tile', '44 px rounded square, radius 14, in the wallet’s own colour'), ('primary', 'lit: rim in the page tone at 55%, 9% tint, full white text'), ('others', 'stepped back to 70%, grey text and tile'), ('gestures', 'tap makes it primary, hold opens its menu'), ('reveal', 'swipe down: cards fan out of the balance, nearest first')]
    return f'''<div class="b" style="left:0;top:0;width:330px;height:600px"><div class="art tone t-ln" style="height:100%;border-radius:30px"><svg class="gl" style="right:-46%;bottom:-2%;width:120%;transform:rotate(-10deg);color:rgb(76 141 255);opacity:.08"><use href="#g-bolt"/></svg>
  <span style="left:16px;right:16px;top:18px;display:flex;align-items:center;gap:8px"><i style="flex:none;width:38px;height:38px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#82AFFF,#009393);font:700 15px/1 var(--lw-sans);font-style:normal">A</i>
    <span style="flex:1;display:flex;align-items:center;gap:8px;height:38px;padding:0 12px;border-radius:19px;background:rgba(255,255,255,.07);box-shadow:inset 0 0 0 1px rgba(255,255,255,.12),inset 0 1px 0 rgba(255,255,255,.14)"><span style="color:#4C8DFF">{ic('zap', 15)}</span><span style="flex:1;text-align:center;font:500 14.5px/1 var(--lw-sans)">ana<span style="color:#A3A3A3">@lawallet.io</span></span>{ic('chevron-right', 14, 'transform:rotate(90deg);color:#A3A3A3')}</span>
    <i style="flex:none;width:38px;height:38px;border-radius:50%;display:grid;place-items:center;background:rgba(255,255,255,.07);box-shadow:inset 0 0 0 1px rgba(255,255,255,.12)">{ic('settings', 17)}</i></span>
  <span style="left:20px;top:72px;display:flex;align-items:center;gap:3px;font:500 14px/1 var(--lw-sans);color:#A3A3A3">Remote wallets{ic('chevron-right', 13)}</span>
  <span style="left:14px;right:14px;top:98px;display:flex;flex-direction:column;gap:8px">{wcard('', '', '', st='add')}{wcard('Node', 'NWC', '261,058', NWC, 'N')}{wcard('Shop', 'Plugin', '4,155', MUT, 'S', cust='p')}{wcard('Daily', 'LNCurl', '147,714', LNC, 'LN', 'primary')}</span>
  <span style="left:20px;right:20px;top:394px">{wtotal('412,927', 'sats')}</span>
  <span style="left:0;right:0;top:446px;text-align:center;font:600 54px/1 var(--lw-sans);letter-spacing:-.02em;font-variant-numeric:tabular-nums">147,714</span>
  <span style="left:50%;top:514px;transform:translateX(-50%);display:flex;padding:3px;border-radius:16px;background:rgba(255,255,255,.05);box-shadow:inset 0 0 0 1px rgba(255,255,255,.1)">{cur}</span>
  <span style="left:0;right:0;top:566px;display:flex;justify-content:center;gap:6px">{dots}</span></div></div>
<div class="b glass dg" style="left:354px;top:0;width:600px;height:600px;box-sizing:border-box;padding:28px 30px;display:flex;flex-direction:column;justify-content:space-between">
  <div>{spec('wallet card · states')}<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px 18px">
    {st('rest', 'in the deck', 'Node', 'NWC', '261,058', NWC, 'N')}{st('primary', 'primary', 'Daily', 'LNCurl', '147,714', LNC, 'LN')}
    {st('hover', 'hover', 'Node', 'NWC', '261,058', NWC, 'N')}{st('pressed', 'pressed', 'Node', 'NWC', '261,058', NWC, 'N')}
    {st('loading', 'loading balance', 'Daily', 'LNCurl', '', LNC, 'LN')}{st('hidden', 'balance hidden', 'Daily', 'LNCurl', '', LNC, 'LN')}
    {st('pending', 'being set up', 'New wallet', '', '', MUT, '')}{st('add', 'add', '', '', '')}</div></div>
  <div style="display:flex;align-items:center;gap:22px">{spec('collapsed · the wallet in use, above the balance')}</div>
  <div style="display:flex;align-items:center;gap:12px;margin-top:-14px">{wpill('Daily', LNC, 'LN')}{wpill('Node', NWC, 'N')}{wpill('Savings', ('247 147 26', '#F7931A'), GB.replace('20px', '13px'))}{wpill('Dollars', ('0 147 147', '#4CB3B3'), GT.replace('20px', '13px'))}</div>
</div>
<div class="b glass dg" style="left:978px;top:0;width:686px;height:600px;box-sizing:border-box;padding:28px 30px;display:flex;flex-direction:column;justify-content:space-between">
  <div>{spec('one deck per network · the primary takes the page tone')}<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px 16px">
    {wcard('Savings', 'Silent payments', '1,480,000', ('247 147 26', '#F7931A'), GB, 'primary', 'btc', '')}{wcard('Dollars', '12 transfers left', '250.00', ('0 147 147', '#4CB3B3'), GT, 'primary', 'usdt', '')}
    {wcard('Cold', 'Watch only', '3,200,000', MUT, GB, cust='')}{wcard('Shop', '3 transfers left', '1,040.00', MUT, GT, cust='')}
    <span style="padding:4px 6px 0">{wtotal('4,680,000', 'sats', False)}</span><span style="padding:4px 6px 0">{wtotal('1,290.00', 'USDT', False)}</span></div></div>
  <div>{spec('custody · where the keys are kept')}<div style="display:flex;gap:26px;font:400 14px/1 var(--lw-sans);color:var(--lw-text-2)"><span style="display:flex;align-items:center;gap:8px;color:#fff">{luc('phone', 15)}<span style="color:var(--lw-text-2)">this phone</span></span><span style="display:flex;align-items:center;gap:8px;color:#fff">{luc('cloud', 15)}<span style="color:var(--lw-text-2)">your LaWallet instance</span></span><span style="display:flex;align-items:center;gap:6px;color:#fff">{luc('cloud', 15)}{luc('phone', 15)}<span style="color:var(--lw-text-2);margin-left:2px">both</span></span></div></div>
  <div style="display:grid;grid-template-columns:84px 1fr;gap:6px 0;font:400 14px/1.35 var(--lw-sans);color:var(--lw-text-2)">{''.join(f'<span class="m" style="font-size:12px;color:#fff;line-height:1.6">{a}</span><span>{b}</span>' for a, b in spec2)}</div>
</div>'''

# ── logo presentation: one lockup with its construction, measured from the font itself ──
FACE = ('Geist', 800, -.06, '03 · geist 800', 1)   # last: 1 = open the first l so it meets the a the way the l meets the e
PVAR = ('C · ascender', 'The mark stands from the baseline to the top of the l. The largest and boldest of the three.')
PRES_JS = r'''
(async () => {
let k = 0; const {fam, wt, ls, v, iso, isom} = CFG, $ = i => document.getElementById(i);
await Promise.all([document.fonts.load(`${wt} 100px "${fam}"`, 'lawallet'), document.fonts.load('500 12px "Geist Mono"'), document.fonts.load('400 15px "Geist"')]);
// 1. measure: draw the letters on a canvas and read the ink, row by row (all results in em, heights above the baseline)
const P = 400, OX = 100, OY = 520, up = y => (OY - y) / P;
function scan(txt, dx = 0) {
  const c = document.createElement('canvas'); c.width = 2600; c.height = 700;
  const x = c.getContext('2d', {willReadFrequently: true}); x.font = `${wt} ${P}px "${fam}"`; x.letterSpacing = ls * P + 'px';
  if (k && txt[1]) { x.fillText(txt[0], OX, OY); x.fillText(txt.slice(1), OX + x.measureText(txt.slice(0, 2)).width - x.measureText(txt[1]).width + k * P, OY); } else x.fillText(txt, OX + dx, OY);
  const d = x.getImageData(0, 0, c.width, c.height).data, rows = [];
  for (let y = 0; y < c.height; y++) { let a = -1, b = -1; for (let i = 0; i < c.width; i++) if (d[(y * c.width + i) * 4 + 3] > 127) { if (a < 0) a = i; b = i; } rows.push([a, b]); }
  return rows;
}
// how deep letter b cuts into letter a at this tracking (px, negative = a gap); the first l is opened until it meets the a as the l meets the e
const mc = document.createElement('canvas').getContext('2d'); mc.font = `${wt} ${P}px "${fam}"`; mc.letterSpacing = ls * P + 'px';
const bite = (a, b) => { const A = scan(a), B = scan(b, mc.measureText(a + b).width - mc.measureText(b).width); return Math.max(...A.map((r, y) => r[1] >= 0 && B[y][0] >= 0 ? r[1] - B[y][0] + 1 : -P)); };
if (CFG.k) { const la = bite('l', 'a'), le = bite('l', 'e'); k = (la - le) / P; document.title = JSON.stringify({la, le, k}); }
const ink = scan('lawallet').map((r, y) => [y, ...r]).filter(r => r[1] >= 0);
const inkL = (Math.min(...ink.map(r => r[1])) - OX) / P, asc = up(ink[0][0]);
const R = (lo, hi) => Math.max(...ink.filter(r => up(r[0]) > lo && up(r[0] + 1) < hi).map(r => (r[2] + 1 - OX) / P));   // right edge of the word between two heights
const xh = up(scan('x').findIndex(r => r[0] >= 0));
const lrow = scan('l')[OY - P * .3 | 0], stem = (lrow[1] - lrow[0] + 1) / P;
const T = scan('t').map((r, y) => [y, r[1] - r[0] + 1]).filter(r => r[1] > 1 && up(r[0]) > .3), tw = Math.max(...T.map(r => r[1])), bar = T.filter(r => r[1] > tw * .9);
const cTop = up(bar[0][0]), cBot = up(bar.at(-1)[0] + 1), cW = tw / P;
// 2. the mark: 63.49 x 132.14, bar and ring both 33.3 thick (= u), bar from y 49.41 to 82.72, wedges start at x 22.13
const MW = 63.49, MH = 132.14, U = 33.3, BX = 22.13, B0 = 49.41, B1 = 82.72;
const [s, mt] = v == 'a' ? [(cTop - cBot) / U, (cTop + cBot) / 2 + MH / 2 * (cTop - cBot) / U] : v == 'b' ? [xh / MH, xh] : [asc / MH, asc];
const u = U * s, g = u / 4, mb = mt - MH * s;
const tR = R(Math.max(mb, 0), mt), ml = tR + g, wEm = ml + MW * s - inkL, hi = Math.max(asc, mt);
const lock = (x, y, S, fill = '#fff', mono) => `<text x="${x - inkL * S}" y="${y}" fill="${fill}" style="font:${wt} ${S}px '${fam}';letter-spacing:${ls}em">l<tspan dx="${k * S}">awallet</tspan></text><g transform="translate(${x + (ml - inkL) * S} ${y - mt * S}) scale(${s * S}) translate(-981.4 -.97)" ${mono ? `fill="${fill}"` : ''}>${mono ? isom : iso}</g>`;
// any page: fill every <svg data-l="height of the l in px|fill|mono"> with the lockup, then say so
document.querySelectorAll('svg[data-l]').forEach(el => { const [h, fill, mono] = el.dataset.l.split('|'), S = h / hi; el.setAttribute('width', wEm * S); el.setAttribute('height', h); el.style.overflow = 'visible'; el.style.flex = 'none'; el.innerHTML = lock(0, +h, S, fill, +mono); });
window.LK = {wEm, hi, markX: ml - inkL, markW: MW * s}; document.dispatchEvent(new Event('lk'));
// drawing helpers
const G = '#82AFFF', ln = (x1, y1, x2, y2, o = .45, d = '') => `<path d="M${x1} ${y1}L${x2} ${y2}" stroke="${G}" stroke-opacity="${o}" ${d && 'stroke-dasharray="' + d + '"'}/>`;
const tx = (x, y, t, a = 'start', o = .95, sz = 11) => `<text x="${x}" y="${y}" text-anchor="${a}" fill="${G}" fill-opacity="${o}" style="font:500 ${sz}px 'Geist Mono'">${t}</text>`;
const dimV = (x, y1, y2, t, side = 1) => ln(x, y1, x, y2, .8) + ln(x - 4, y1, x + 4, y1, .8) + ln(x - 4, y2, x + 4, y2, .8) + tx(x + 9 * side, (y1 + y2) / 2 + 4, t, side > 0 ? 'start' : 'end');
const dimH = (x1, x2, y, t) => ln(x1, y, x2, y, .8) + ln(x1, y - 4, x1, y + 4, .8) + ln(x2, y - 4, x2, y + 4, .8) + tx((x1 + x2) / 2, y + 16, t, 'middle');
const f2 = n => n.toFixed(2);

// 3. construction
{ const S = Math.min(165 / hi, 1040 / wEm), x0 = 150 + (1150 - wEm * S) / 2, y0 = 232, Y = h => y0 - h * S, mx = x0 + (ml - inkL) * S, mr = mx + MW * s * S;
  let o = '';
  for (const [h, a, b] of [[asc, 'ascender', f2(asc / xh) + ' x'], [xh, 'x-height', '1 x'], [0, 'baseline', '0']]) o += ln(28, Y(h), 1372, Y(h), .4, '5 5') + tx(28, Y(h) - 7, a) + tx(1372, Y(h) - 7, b, 'end');
  o += lock(x0, y0, S);
  if (v == 'a') { const a = x0 + (R(cBot, cTop) - cW - inkL) * S - 16, d = (y) => `<path d="M${a} ${y}H${mr + 10}" stroke="#F7931A" stroke-dasharray="5 4"/>`; o += d(Y(cTop)) + d(Y(cBot)); }
  o += `<rect x="${mx}" y="${Y(mt)}" width="${MW * s * S}" height="${MH * s * S}" fill="none" stroke="${G}" stroke-opacity=".7" stroke-dasharray="3 4"/>`;
  o += ln(mr + 18, Y(mt), mr + 18, Y(mb), .8); for (let k = 0; k < 4; k++) o += ln(mr + 14, Y(mt - k * u), mr + 22, Y(mt - k * u), .8); o += ln(mr + 14, Y(mb), mr + 22, Y(mb), .8);
  o += tx(mr + 30, Y(mt - 1.5 * u) + 4, 'u') + tx(mr + 30, Y(mb) - 9, f2(MH / U) + ' u', 'start', .7);
  const tr = x0 + (tR - inkL) * S;   // gap between the t and the mark
  o += ln(tr, y0 + 12, tr, y0 + 24, .8) + ln(mx, y0 + 12, mx, y0 + 24, .8) + tx((tr + mx) / 2, y0 + 39, 'gap ¼ u', 'middle');
  o += dimH(x0, mr, y0 + 58, f2(wEm / xh) + ' x');
  $('p0').innerHTML = o;
  $('kv').innerHTML = [['mark', f2(MH * s / xh) + ' x-height'], ['u (bar)', f2(u / (cTop - cBot)) + ' crossbar'], ['', f2(u / stem) + ' stem of the l'], ['gap', '¼ u'], ...(k ? [['l · a', '+' + f2(k) + ' em']] : []), ['lockup', '1 : ' + f2(wEm / hi)]].map(([a, b]) => `<i style="color:var(--lw-text-3);font-style:normal">${a}</i><b style="font-weight:500;color:#fff">${b}</b>`).join(''); }

// 4. the isotype alone
{ const k = 128 / MH, X = 92, Y = 64, c = (cx, cy, r) => `<circle cx="${X + cx * k}" cy="${Y + cy * k}" r="${r * k}" fill="none" stroke="${G}" stroke-opacity=".6" stroke-dasharray="3 4"/>`;
  let o = `<g transform="translate(${X} ${Y}) scale(${k}) translate(-981.4 -.97)">${iso}</g>`;
  o += c(BX, 41.36, 41.36) + c(BX, 90.78, 41.36) + c(BX, 41.36, 8.06) + c(BX, 90.78, 8.06);
  o += ln(X - 44, Y + B0 * k, X + MW * k + 12, Y + B0 * k, .5, '3 4') + ln(X - 44, Y + B1 * k, X + MW * k + 12, Y + B1 * k, .5, '3 4');
  o += dimV(X - 36, Y + B0 * k, Y + B1 * k, 'u', -1) + dimV(X + MW * k + 22, Y, Y + MH * k, f2(MH / U) + ' u') + dimH(X, X + MW * k, Y + MH * k + 16, f2(MW / U) + ' u');
  $('p1').innerHTML = o; }

// 5. clear space: one x-height on every side
{ const S = 210 / wEm, m = xh * S, w = 210, h = hi * S, X = (398 - w) / 2, Y = 52 + (188 - h) / 2 - 6;
  let o = `<path fill-rule="evenodd" d="M${X - m} ${Y - m}h${w + 2 * m}v${h + 2 * m}h${-w - 2 * m}zM${X} ${Y}h${w}v${h}h${-w}z" fill="${G}" fill-opacity=".1"/>`;
  o += `<rect x="${X - m}" y="${Y - m}" width="${w + 2 * m}" height="${h + 2 * m}" fill="none" stroke="${G}" stroke-opacity=".7" stroke-dasharray="3 4"/><rect x="${X}" y="${Y}" width="${w}" height="${h}" fill="none" stroke="${G}" stroke-opacity=".35"/>`;
  o += lock(X, Y + h, S) + tx(X + w / 2, Y - m / 2 + 4, 'x', 'middle') + tx(X + w / 2, Y + h + m / 2 + 4, 'x', 'middle') + tx(X - m / 2, Y + h / 2 + 4, 'x', 'middle') + tx(X + w + m / 2, Y + h / 2 + 4, 'x', 'middle');
  $('p2').innerHTML = o; }

// 6. on light, one colour
{ const S = 200 / wEm, h = hi * S, chip = (y, bg, mono) => `<rect x="24" y="${y}" width="350" height="78" rx="12" fill="${bg}"/>` + lock(99, y + 39 + h / 2, S, '#0A0A0A', mono);
  $('p3').innerHTML = chip(52, '#F4F4F4') + chip(142, '#F7931A', 1); }

// 7. small sizes, by the height of the l
{ let o = ''; [[32, 100], [20, 152], [12, 194]].forEach(([px, y]) => o += lock(28, y, px / asc) + tx(374, y, px + ' px', 'end', .8));
  $('p4').innerHTML = o; }
})();
'''
def construction():
    fam, wt, ls, tag, k = FACE; vname, why = PVAR
    cfg = json.dumps(dict(fam=fam, wt=wt, ls=ls, k=k, v="c", iso=ISO1, isom=ISO1M))
    def card(i, x, y, w, h, title, extra=''):
        return f'<div class="b" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="art tone t-ln" style="height:100%;--ta:.13;--pa:.04"><svg id="p{i}" width="{w}" height="{h}" style="left:0;top:0"></svg><span class="m" style="left:24px;top:18px;font-size:12px;color:var(--lw-lightning-l)">{title}</span>{extra}</div></div>'
    legend = f'''<span style="left:1410px;top:54px;width:230px;display:flex;flex-direction:column;gap:12px">
  <b class="m" style="font-size:13px;font-weight:500;color:var(--lw-lightning-l)">{vname}</b>
  <span style="font:400 15px/1.42 var(--lw-sans);color:var(--lw-text-2)">{why}</span>
  <span id="kv" class="m" style="display:grid;grid-template-columns:70px 1fr;gap:5px 0;font-size:11.5px"></span></span>'''
    parts = ''.join(f'<span style="display:flex;align-items:center;gap:8px"><i style="width:9px;height:9px;border-radius:3px;background:{c}"></i>{t}</span>' for c, t in ((USDT, 'tether'), (BTC, 'bitcoin'), (LN, 'lightning')))
    geo = f'''<span style="left:246px;top:62px;width:132px;display:flex;flex-direction:column;gap:9px;font:400 13px/1.35 var(--lw-sans);color:var(--lw-text-2)">
  <span>Bar and ring are one thickness, <b class="m" style="color:#fff;font-weight:500">u</b>.</span><span>Two circles of radius 1.24 u.</span>
  <span class="m" style="display:flex;flex-direction:column;gap:5px;font-size:11px;color:var(--lw-text-3);margin-top:2px">{parts}</span></span>'''
    return (card(0, 0, 0, 1664, 336, f'{tag} · construction', legend) + card(1, 0, 360, 398, 240, 'isotype · built on u', geo)
        + card(2, 422, 360, 398, 240, 'clear space · 1 x on every side') + card(3, 844, 360, 398, 240, 'on light · one colour') + card(4, 1266, 360, 398, 240, 'small sizes · height of the l')
        + f'<script>const CFG={cfg};{PRES_JS}</script>')

# ── final logo: Geist 800 with the evolve mark, variation C (mark as tall as the l) ──
LOCK_JS = PRES_JS.split('// drawing helpers')[0] + '})();'
def L(h, fill='currentColor', mono=0): return f'<svg data-l="{h}|{fill}|{mono}"></svg>'
def lockjs():
    fam, wt, ls, tag, k = FACE
    return f'<script>const CFG={json.dumps(dict(fam=fam, wt=wt, ls=ls, k=k, v="c", iso=ISO1, isom=ISO1M))};{LOCK_JS}</script>'
def _cap(t, col='var(--lw-lightning-l)'): return f'<span class="m" style="left:24px;top:18px;font-size:12px;color:{col};z-index:2">{t}</span>'
NETS = ((BTC, 'bitcoin'), (LN, 'lightning'), (USDT, 'dollars'))
_ICONBG = 'display:grid;place-items:center;background:radial-gradient(120% 120% at 50% 0%,rgba(76,141,255,.45),#0A0A0A 75%)'
_ICON = _ICONBG + ';box-shadow:inset 0 0 0 1px rgba(255,255,255,.16),0 12px 28px rgba(0,0,0,.5)'

def logo3():
    dots = ''.join(f'<span style="display:flex;align-items:center;gap:9px"><i style="width:10px;height:10px;border-radius:3px;background:{c}"></i>{t}</span>' for c, t in NETS)
    tile = lambda i, cls, style, inner, cap, col='var(--lw-lightning-l)': f'<div class="b" style="left:{1024 + (i % 2) * 332}px;top:{(i // 2) * 312}px;width:308px;height:288px"><div class="art {cls}" style="height:100%;{style}">{_cap(cap, col)}<span style="inset:0;display:grid;place-items:center;padding-top:14px">{inner}</span></div></div>'
    icons = ''.join(f'<span style="width:{w}px;height:{w}px;border-radius:{w * .23}px;{_ICON}">{iso(1, f"{w * .6}px")}</span>' for w in (112, 64, 36))
    return (f'''<div class="b" style="left:0;top:0;width:1000px;height:600px"><div class="art tone t-ln" style="height:100%;--ta:.2;--pa:.07">{_cap('lawallet · final logo')}
  <span style="left:0;right:0;top:0;bottom:70px;display:grid;place-items:center;color:#fff">{L(150)}</span>
  <span class="m" style="left:0;right:0;bottom:98px;display:flex;justify-content:center;gap:30px;font-size:12px;color:var(--lw-text-2)">{dots}</span>
  <span style="left:24px;right:24px;bottom:26px;font:400 16px/1.45 var(--lw-sans);color:var(--lw-text-2);text-align:center">Geist 800 beside the mark people already know. The mark is as tall as the l, and its orange bar is as thick as the stem of the l.</span></div></div>'''
      + tile(0, 'tone t-ln', '--ta:.18;--pa:.06', iso(1, '150px'), 'isotype')
      + tile(1, '', 'background:#F4F4F4', L(44, '#0A0A0A'), 'on light', '#6B7280')
      + tile(2, '', f'background:{BTC}', L(44, '#0A0A0A', 1), 'one colour', 'rgba(10,10,10,.62)')
      + tile(3, 'tone t-ln', '--ta:.12;--pa:.04', f'<span style="display:flex;align-items:flex-end;gap:18px">{icons}</span>', 'app icon')
      + lockjs())

def hero3():
    rings = ''.join(f'<circle r="{r}" fill="none" stroke="#fff" stroke-opacity="{o}" stroke-width="1.5"/>' for r, o in ((230, .13), (400, .1), (600, .075), (830, .055), (1090, .04), (1380, .03)))
    dots = ''.join(f'<span style="display:flex;align-items:center;gap:12px"><i style="width:11px;height:11px;border-radius:3px;background:{c}"></i>{t}</span>' for c, t in NETS)
    return f'''<div class="b" style="left:0;top:0;width:1920px;height:1080px;overflow:hidden;background:
 radial-gradient(900px circle at 88% 100%,rgba(247,147,26,.2),transparent 70%),
 radial-gradient(1150px circle at 4% 96%,rgba(0,147,147,.42),transparent 70%),
 radial-gradient(1000px circle at 96% 4%,rgba(56,189,248,.24),transparent 70%),
 radial-gradient(1500px circle at 50% 34%,rgba(76,141,255,.46),rgba(76,141,255,.14) 55%,transparent),#060A13">
  <svg width="1920" height="1080" style="position:absolute;left:0;top:0"><g id="rings">{rings}</g></svg>
  <span style="position:absolute;inset:0;display:grid;place-items:center;color:#fff">{L(190)}</span>
  <span class="m" style="position:absolute;left:0;right:0;bottom:92px;display:flex;justify-content:center;gap:44px;font-size:16px;letter-spacing:.06em;color:rgba(255,255,255,.62)">{dots}</span>
</div><script>document.addEventListener('lk', () => {{ const S = 190 / LK.hi; document.getElementById('rings').setAttribute('transform', `translate(${{960 - LK.wEm * S / 2 + (LK.markX + LK.markW * .35) * S}} 540)`); }});</script>''' + lockjs()

def uses():
    card = lambda i, cap, inner, cls='tone t-ln', style='--ta:.14;--pa:.05', col='var(--lw-lightning-l)': f'<div class="b" style="left:{(i % 4) * 422}px;top:{(i // 4) * 312}px;width:398px;height:288px"><div class="art {cls}" style="height:100%;{style}">{_cap(cap, col)}{inner}</div></div>'
    A = 'position:absolute;'
    ghost = '<span style="display:flex;flex-direction:column;align-items:center;gap:12px;opacity:.5"><i style="width:84px;height:84px;border-radius:20px;background:rgba(255,255,255,.1)"></i><i style="width:46px;height:7px;border-radius:4px;background:rgba(255,255,255,.14)"></i></span>'
    app = f'''<span style="left:0;right:0;top:84px;display:flex;justify-content:center;align-items:flex-end;gap:30px">{ghost}
  <span style="display:flex;flex-direction:column;align-items:center;gap:11px"><span style="width:108px;height:108px;border-radius:25px;{_ICON}">{iso(1, "64px")}</span><b style="font:500 13px/1 var(--lw-sans);color:#fff">lawallet</b></span>{ghost}</span>'''
    phone = f'''<span style="left:114px;top:58px;width:170px;height:320px;border-radius:30px;overflow:hidden;background:radial-gradient(170% 60% at 50% 12%,rgba(76,141,255,.6),transparent 72%),#0A0A0A;box-shadow:0 0 0 2px rgba(255,255,255,.2),0 0 0 8px #101012,0 0 0 9px rgba(255,255,255,.1),0 22px 44px rgba(0,0,0,.6)">
  <i style="{A}left:50%;top:10px;width:52px;height:15px;margin-left:-26px;border-radius:9px;background:#000"></i>
  <span style="{A}left:0;right:0;top:96px;display:flex;justify-content:center;color:#fff">{L(24)}</span></span>'''
    nfc = f'''<span style="left:60px;top:70px;width:278px;height:174px;border-radius:17px;transform:rotate(-7deg);background:radial-gradient(120% 150% at 100% 0%,rgba(76,141,255,.6),transparent 60%),radial-gradient(100% 130% at 0% 100%,rgba(0,147,147,.4),transparent 60%),#0C1018;box-shadow:inset 0 0 0 1px rgba(255,255,255,.18),0 26px 46px rgba(0,0,0,.6)">
  <span style="{A}left:24px;bottom:22px;color:#fff;display:flex">{L(28)}</span><span style="{A}right:22px;top:20px;color:rgba(255,255,255,.85);display:flex">{ic('nfc', 28)}</span>
  <small class="m" style="{A}left:24px;top:26px;font-size:10px;letter-spacing:.14em;color:rgba(255,255,255,.6)">TAP TO PAY</small></span>'''
    lights = ''.join('<i style="width:8px;height:8px;border-radius:50%;background:rgba(255,255,255,.2)"></i>' for _ in range(3))
    web = f'''<span style="left:28px;right:28px;top:58px;height:260px;border-radius:12px 12px 0 0;overflow:hidden;background:#0A0A0A;box-shadow:0 0 0 1px rgba(255,255,255,.16),0 18px 40px rgba(0,0,0,.55);display:flex;flex-direction:column">
  <span style="height:36px;flex:none;background:#1C1C1F;display:flex;align-items:flex-end;padding:0 12px;gap:12px"><span style="display:flex;gap:6px;align-self:center">{lights}</span>
    <span style="height:27px;padding:0 13px;border-radius:9px 9px 0 0;background:#0A0A0A;display:flex;align-items:center;gap:8px;font:500 11.5px/1 var(--lw-sans);color:#E5E5E5">{iso(1, "15px")}lawallet</span></span>
  <span style="height:48px;flex:none;display:flex;align-items:center;justify-content:space-between;padding:0 18px;box-shadow:0 1px 0 rgba(255,255,255,.08);color:#fff">{L(19)}
    <span style="display:flex;align-items:center;gap:14px;font:400 10.5px/1 var(--lw-sans);color:var(--lw-text-2)">Wallet<span>Docs</span><b style="font-weight:600;color:#0A0A0A;background:#fff;border-radius:99px;padding:7px 11px">Get the app</b></span></span>
  <span style="flex:1;padding:26px 18px;background:radial-gradient(120% 120% at 50% 0%,rgba(76,141,255,.3),transparent 70%)"><b style="font:800 34px/1 var(--lw-sans);letter-spacing:-.045em;color:#fff">Tap. <span style="color:#82AFFF">Paid.</span></b></span></span>'''
    social = f'''<i style="left:0;right:0;top:0;height:112px;background:linear-gradient(100deg,#009393,#4C8DFF 70%,#82AFFF)"></i>
  <span style="left:28px;top:66px;width:88px;height:88px;border-radius:50%;border:5px solid #0A0A0A;{_ICONBG}">{iso(1, "48px")}</span>
  <b style="right:28px;top:128px;font:600 12px/1 var(--lw-sans);color:#0A0A0A;background:#fff;border-radius:99px;padding:9px 16px">Follow</b>
  <span style="left:30px;right:28px;top:176px;display:flex;flex-direction:column;gap:7px"><b style="font:700 18px/1 var(--lw-sans);letter-spacing:-.02em;color:#fff">lawallet</b><small class="m" style="font-size:11.5px;color:var(--lw-text-3)">@lawallet</small>
    <span style="font:400 13px/1.4 var(--lw-sans);color:var(--lw-text-2);margin-top:3px">Bitcoin, Lightning and dollars in one wallet.</span></span>'''
    pay = f'''<span style="left:50%;top:70px;transform:translateX(-50%);height:56px;padding:0 28px;border-radius:99px;background:#fff;color:#0A0A0A;display:flex;align-items:center;gap:11px;font:500 17px/1 var(--lw-sans);white-space:nowrap;box-shadow:0 12px 30px rgba(0,0,0,.45)">Pay with {L(23, "#0A0A0A")}</span>
  <span style="left:40px;top:164px;padding:15px 22px 17px;border-radius:16px;background:#F4F4F4;transform:rotate(-5deg);display:flex;flex-direction:column;gap:10px;box-shadow:0 14px 30px rgba(0,0,0,.5)"><small class="m" style="font-size:9.5px;letter-spacing:.16em;color:#52525B">ACCEPTED HERE</small>{L(27, "#0A0A0A")}</span>
  <span style="right:42px;top:160px;width:88px;height:88px;border-radius:50%;background:#F4F4F4;transform:rotate(9deg);display:grid;place-items:center;box-shadow:0 14px 30px rgba(0,0,0,.5)">{iso(1, "52px")}</span>'''
    printc = f'''<span style="left:62px;top:74px;width:274px;height:160px;border-radius:10px;background:#fff;box-shadow:0 1px 0 rgba(0,0,0,.04),0 18px 36px rgba(15,23,42,.18)">
  <span style="{A}left:24px;top:24px;display:flex">{L(27, "#0A0A0A")}</span>
  <span class="m" style="{A}left:24px;bottom:22px;display:flex;flex-direction:column;gap:6px;font-size:11px;color:#52525B"><b style="font:600 14px/1 var(--lw-sans);color:#0A0A0A;letter-spacing:-.01em">ana@lawallet.io</b>lawallet.io</span>
  <span style="{A}right:22px;bottom:22px;display:flex">{iso(1, "30px")}</span></span>'''
    mono = f'''<span style="left:0;right:0;top:0;height:144px;background:{BTC};display:grid;place-items:center;padding-top:16px;box-sizing:border-box">{L(40, "#0A0A0A", 1)}</span>
  <span style="left:0;right:0;top:144px;height:144px;background:#0A0A0A;display:grid;place-items:center">{L(40, "#fff", 1)}</span>'''
    return (card(0, 'app icon', app, style='--ta:.3;--pa:.12') + card(1, 'launch screen', phone) + card(2, 'nfc card', nfc, style='--ta:.1;--pa:.04') + card(3, 'web · favicon and header', web)
      + card(4, 'social profile', social, '', '', '#fff') + card(5, 'checkout and stickers', pay, style='--ta:.2;--pa:.08') + card(6, 'print · on light', printc, '', 'background:linear-gradient(160deg,#F4F4F4,#DDE3EA)', '#6B7280') + card(7, 'one colour', mono, '', '', 'rgba(10,10,10,.62)')
      + lockjs())

#        output name            function       width  height
KINDS = {'logo':              (logo3,        1664,  600),
         'logo-construction': (construction, 1664,  600),
         'logo-in-use':       (uses,         1664,  600),
         'logo-hero':         (hero3,        1920, 1080),
         'type':              (typ,          1664,  600),
         'symbols':           (symbols,      1664,  600),
         'icons':             (icons,        1664,  600),
         'illustration':      (illus,        1664,  600),
         'scan-button':       (qr,           1664,  600),
         'buttons':           (buttons,      1664,  600),
         'components':        (comps,        1664,  600),
         'wallet-deck':       (wdeck,        1664,  600),
         'social':            (social,       1664,  600),
         'web-and-app':       (web,          1664,  600)}

PAD = 16   # Chrome's last pixel rows vary slightly from run to run: draw a little more and crop it off


def chrome():
    for c in (os.environ.get('CHROME'), '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', 'google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser'):
        if c and (os.path.exists(c) or shutil.which(c)): return c
    sys.exit('Chrome not found. Set CHROME=/path/to/chrome')

if __name__ == '__main__':
    from PIL import Image
    args = sys.argv[1:]
    keep = args.pop(args.index('--png') + 1) if '--png' in args else None
    names = [a for a in args if a != '--png'] or list(KINDS)
    unknown = [n for n in names if n not in KINDS]
    if unknown: sys.exit(f'Unknown: {", ".join(unknown)}. Choose from: {", ".join(KINDS)}')
    if keep: os.makedirs(keep, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name in names:
            fn, w, h = KINDS[name]
            page, png = f'{tmp}/{name}.html', f'{keep or tmp}/{name}.png'
            open(page, 'w', encoding='utf-8').write(f'''<!DOCTYPE html><html><head><meta charset="utf-8">
{fonts}<style>{style}
{WALLET}
html,body{{background:transparent!important;margin:0;width:{w}px;height:{h}px;overflow:hidden}}body::before{{display:none!important}}
.b{{position:absolute;margin:0}}</style></head><body class="fb">{sprite}{fn()}</body></html>''')
            if os.path.exists(png): os.remove(png)
            for _ in range(3):   # headless Chrome sometimes exits before writing the file
                subprocess.run([chrome(), '--headless=new', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=9000', '--force-device-scale-factor=2',
                                '--default-background-color=00000000', f'--window-size={w},{h + PAD}', '--screenshot=' + png, 'file://' + page], stderr=subprocess.DEVNULL)
                if os.path.exists(png): break
            else: sys.exit(f'{name}: Chrome wrote no picture')
            art = Image.open(png).convert('RGBA').crop((0, 0, w * 2, h * 2))
            if keep: art.save(png)
            night = Image.new('RGBA', art.size, (10, 10, 10, 255)); night.alpha_composite(art)
            out = f'{REPO}/guidelines/img/{name}.webp'
            night.convert('RGB').save(out, quality=88, method=6)
            print(name, f'{os.path.getsize(out) // 1024} KB')
