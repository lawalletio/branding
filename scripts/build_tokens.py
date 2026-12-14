#!/usr/bin/env python3
"""Builds every file in tokens/, and the front matter of DESIGN.md, from tokens/lawallet.tokens.json
(Design Tokens Format Module 2025.10).

    python3 scripts/build_tokens.py           write the generated files
    python3 scripts/build_tokens.py --check   fail if a generated file is out of date (CI)

Standard library only. To add an output format, add one function and one line in OUTPUTS.
"""
import json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tokens')
SRC = os.path.join(ROOT, 'lawallet.tokens.json')
NOTE = 'Generated from tokens/lawallet.tokens.json by scripts/build_tokens.py. Do not edit.'


def walk(node, path=(), typ=None):
    """Yields (path, type, token) for every token, with $type inherited from its groups."""
    typ = node.get('$type', typ)
    if '$value' in node:
        yield path, typ, node
        return
    for k, v in node.items():
        if not k.startswith('$'):
            yield from walk(v, path + (k,), typ)


def load():
    tree = json.load(open(SRC, encoding='utf-8'))
    toks = {'.'.join(p): (t, tok) for p, t, tok in walk(tree)}

    def resolve(v):   # an alias is a whole value written as {group.token}
        while isinstance(v, str) and re.fullmatch(r'\{[^}]+\}', v):
            v = toks[v[1:-1]][1]['$value']
        return v

    out = {}
    for name, (typ, tok) in toks.items():
        v = resolve(tok['$value'])
        if typ == 'color':   # the hex is what people edit; components must say the same colour
            want = [round(int(v['hex'][i:i + 2], 16) / 255, 4) for i in (1, 3, 5)]
            if '--fix' in sys.argv: v['components'] = want
            assert v['components'] == want, f'{name}: components do not match hex {v["hex"]} (run with --fix)'
        out[name] = (typ, v, tok)
    if '--fix' in sys.argv:
        json.dump(tree, open(SRC, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
    return out, resolve


def rgb(v): return ' '.join(str(int(v['hex'][i:i + 2], 16)) for i in (1, 3, 5))


def css_value(typ, v, tok, resolve):
    if typ == 'color':
        a = v.get('alpha', 1)
        return v['hex'].upper() if a == 1 else f'rgb({rgb(v)} / {a:g})'
    if typ in ('dimension', 'duration'): return f'{v["value"]:g}{v["unit"]}'
    if typ == 'fontFamily': return ', '.join(f"'{f}'" if ' ' in f else f for f in v)
    if typ == 'cubicBezier': return 'cubic-bezier(' + ', '.join(f'{n:g}' for n in v) + ')'
    if typ == 'gradient':
        angle = tok['$extensions']['io.lawallet']['angle']
        return f'linear-gradient({angle}, ' + ', '.join(f'{s["color"]["hex"].upper()} {s["position"] * 100:g}%' for s in v) + ')'
    if typ == 'typography':
        fam = css_value('fontFamily', resolve(v['fontFamily']), None, resolve)
        return f'{v["fontWeight"]} {v["fontSize"]["value"]:g}px/{v["lineHeight"]:g} {fam}'
    return f'{v:g}' if isinstance(v, (int, float)) else str(v)


def flat(toks, resolve):
    """name -> CSS-ready string. Typography also gets a -tracking entry, in em."""
    out = {}
    for name, (typ, v, tok) in toks.items():
        if name.startswith('tone.'): continue
        key = name.replace('.', '-')
        out[key] = css_value(typ, v, tok, resolve)
        if typ == 'typography': out[key + '-tracking'] = f'{tok["$extensions"]["io.lawallet"]["trackingEm"]:g}em'
    return out


def tones(toks):
    names = sorted({n.split('.')[1] for n in toks if n.startswith('tone.')}, key=['ln', 'btc', 'usdt', 'bank'].index)
    for t in names:
        g = lambda k: toks[f'tone.{t}.{k}'][1]
        yield t, {'tone': g('color')['hex'].upper(), 'tone-rgb': rgb(g('color')), 'tone-light': g('light')['hex'].upper(), 'tone-pool-rgb': rgb(g('pool')),
                  'tone-dome-alpha': f'{g("dome-alpha"):g}', 'tone-pool-alpha': f'{g("pool-alpha"):g}', 'tone-pool-x': f'{g("pool-x"):g}%'}


def out_css(toks, resolve):
    lines = [f'/* LaWallet brand tokens. {NOTE} */', ':root {']
    group = None
    for k, v in flat(toks, resolve).items():
        if k.split('-')[0] != group:
            group = k.split('-')[0]; lines.append(f'  /* {group} */')
        lines.append(f'  --lw-{k}: {v};')
    lines.append('}\n\n/* One tone per page. Lightning is the default; set data-tone on any element to change it for everything inside. */')
    for t, vals in tones(toks):
        sel = ':root,\n[data-tone="ln"]' if t == 'ln' else f'[data-tone="{t}"]'
        lines.append(sel + ' {\n' + '\n'.join(f'  --lw-{k}: {v};' for k, v in vals.items()) + '\n}')
    return '\n'.join(lines) + '\n'


def out_tailwind4(toks, resolve):
    f = flat(toks, resolve)
    ns = {'color': 'color-lw', 'font': 'font-lw', 'radius': 'radius-lw', 'ease': 'ease-lw', 'space': 'spacing-lw'}
    lines = [f'/* Tailwind CSS v4 theme. {NOTE}', '   Use: @import "tailwindcss"; @import "@lawallet/branding/tokens/tailwind.css";',
             '   Then: bg-lw-night text-lw-lightning font-lw-sans rounded-lw-card ease-lw-pop p-lw-4 */', '@theme {']
    for k, v in f.items():
        g, _, rest = k.partition('-')
        if g in ns: lines.append(f'  --{ns[g]}-{rest}: {v};')
    return '\n'.join(lines) + '\n}\n'


def out_tailwind3(toks, resolve):
    f = flat(toks, resolve)
    pick = lambda g: {k.partition('-')[2]: v for k, v in f.items() if k.startswith(g + '-')}
    theme = {'colors': {'lw': pick('color')}, 'fontFamily': {'lw-' + k: [s.strip().strip("'") for s in v.split(',')] for k, v in pick('font').items()},
             'borderRadius': {'lw-' + k: v for k, v in pick('radius').items()}, 'spacing': {'lw-' + k: v for k, v in pick('space').items()},
             'transitionDuration': {'lw-' + k: v for k, v in pick('duration').items()}, 'transitionTimingFunction': {'lw-' + k: v for k, v in pick('ease').items()}}
    return (f'// Tailwind CSS v3 preset. {NOTE}\n// Use: presets: [require("@lawallet/branding/tokens/tailwind.preset.cjs")]\n'
            f'module.exports = {{ theme: {{ extend: {json.dumps(theme, indent=2)} }} }};\n')


def out_json(toks, resolve):
    data = {'$note': NOTE, **flat(toks, resolve), 'tones': dict(tones(toks))}
    return json.dumps(data, indent=2, ensure_ascii=False) + '\n'


def out_js(toks, resolve):
    return f'// {NOTE}\nexport const tokens = {out_json(toks, resolve).strip()};\nexport default tokens;\n'


def out_dts(toks, resolve):
    keys = ' | '.join(f"'{k}'" for k in flat(toks, resolve))
    return (f'// {NOTE}\nexport type TokenName = {keys};\nexport type ToneName = \'ln\' | \'btc\' | \'usdt\' | \'bank\';\n'
            'export declare const tokens: Record<TokenName, string> & { tones: Record<ToneName, Record<string, string>> };\nexport default tokens;\n')


def yaml(d, depth=0):
    """Enough YAML for nested dicts of strings and numbers. JSON strings are valid YAML strings."""
    pad = '  ' * depth
    return ''.join(f'{pad}{k}:\n{yaml(v, depth + 1)}' if isinstance(v, dict) else f'{pad}{k}: {json.dumps(v, ensure_ascii=False)}\n' for k, v in d.items())


# DESIGN.md names a motion by its purpose: (duration token, easing token or CSS keyword)
MOTION = {'press': ('press', 'ease-out'), 'control': ('in', 'ui'), 'enter': ('fast', 'out'), 'exit': ('fast', 'in'),
          'screen': ('base', 'out'), 'overlay': ('base', 'pop'), 'reveal': ('reveal', 'out')}


def out_design(toks, resolve):
    """Rewrites the front matter of DESIGN.md (https://github.com/google-labs-code/design.md); the prose below it is written by hand."""
    f = flat(toks, resolve)
    pick = lambda g: {k.partition('-')[2]: v for k, v in f.items() if k.startswith(g + '-')}
    colors = pick('color')
    colors = {'primary': colors['lightning'], 'secondary': colors['bitcoin'], 'tertiary': colors['tether'], 'neutral': colors['night'], **colors}
    typo = {}
    for name, (typ, v, tok) in toks.items():
        if typ == 'typography':
            typo[name.split('.')[1]] = {'fontFamily': resolve(v['fontFamily'])[0], 'fontSize': f'{v["fontSize"]["value"]:g}px', 'fontWeight': v['fontWeight'],
                                        'lineHeight': v['lineHeight'], 'letterSpacing': f'{tok["$extensions"]["io.lawallet"]["trackingEm"]:g}em'}
    motion = {k: {'duration': f['duration-' + d], 'timingFunction': f.get('ease-' + e, e)} for k, (d, e) in MOTION.items()}
    front = {'version': 'alpha', 'name': 'LaWallet', 'description': 'Near-black canvas, one network colour of light at a time, heavy tight Geist headlines, glass controls.',
             'colors': colors, 'typography': typo, 'rounded': pick('radius'), 'spacing': pick('space'), 'motion': motion}
    path = os.path.join(ROOT, '..', 'DESIGN.md')
    body = open(path, encoding='utf-8').read().split('\n---\n', 1)[1]
    return f'---\n# {NOTE} Edit the prose below this block by hand.\n{yaml(front)}---\n{body}'


OUTPUTS = {'tokens.css': out_css, 'tailwind.css': out_tailwind4, 'tailwind.preset.cjs': out_tailwind3, 'tokens.json': out_json, 'tokens.js': out_js, 'tokens.d.ts': out_dts, '../DESIGN.md': out_design}

if __name__ == '__main__':
    toks, resolve = load()
    stale = []
    for name, fn in OUTPUTS.items():
        text, path = fn(toks, resolve), os.path.join(ROOT, name)
        if '--check' in sys.argv:
            if not os.path.exists(path) or open(path, encoding='utf-8').read() != text: stale.append(name)
        else:
            open(path, 'w', encoding='utf-8').write(text)
    if stale:
        sys.exit('Out of date: ' + ', '.join(stale) + '. Run: python3 scripts/build_tokens.py')
    print(f'{len(toks)} tokens ->', ', '.join(os.path.basename(n) for n in OUTPUTS))
