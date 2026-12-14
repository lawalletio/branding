<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="logo/svg/lawallet-logo-on-dark.svg">
    <img src="logo/svg/lawallet-logo-on-light.svg" alt="LaWallet" width="320">
  </picture>
</p>

# LaWallet branding

Everything you need to make something look, read and feel like LaWallet: a service, an app, a web page, a social post, a card or a sticker. Logo files, design tokens, components, guidelines and social templates, readable by people and ready to hand to an AI.

![The LaWallet logo on a dark background lit in blue](guidelines/img/logo-hero.webp)

## What is in the kit

| Folder | What | For |
| --- | --- | --- |
| [`guidelines/`](guidelines/README.md) | The brand manual, one topic per page | Everyone. Start with [foundation](guidelines/foundation.md) |
| [`logo/`](logo/README.md) | Logo, isotype, app icon, avatar, favicon as SVG, PNG and PDF | Anything that shows the mark |
| [`tokens/`](tokens) | Colours, type, spacing, corners, motion as CSS variables, Tailwind, JSON, JS | Code |
| [`components/`](components/README.md) | Stylesheet and a live page with every component and state | Web and app UI |
| [`symbols/`](symbols/svg) · [`icons/`](icons) | The network symbols and the icon set | UI, posts, illustration |
| [`social/`](social/README.md) | One post template for every format and tone, with a renderer | Social media |
| [`examples/`](examples) | A landing hero and the wallet home screen, built only from the kit | A starting point |
| [`DESIGN.md`](DESIGN.md) · [`AGENTS.md`](AGENTS.md) · [`llms.txt`](llms.txt) | The design system for AI tools | Agents and assistants |

## The look in one minute

- **Night** (`#0A0A0A`) is the canvas. Always.
- **One colour of light at a time**, and it means something: blue `#4C8DFF` is Lightning, orange `#F7931A` is Bitcoin onchain, teal `#009393` is dollars.
- **Geist 800**, tight, for headlines. **Geist Mono** uppercase for labels. White text, grey sentences.
- **Glass** controls, pill buttons, cards lit from the top left.
- **Two short beats** in the copy: *Your keys. Your sats.*

<p>
  <img src="social/examples/post-lightning.png" alt="Post on a blue backdrop: Sats in a second." width="24%">
  <img src="social/examples/post-onchain.png" alt="Post on an orange backdrop: Private onchain bitcoin." width="24%">
  <img src="social/examples/post-dollars.png" alt="Post on a teal backdrop: Sats and dollars. One wallet." width="24%">
  <img src="social/examples/post-bank.png" alt="Post on a grey backdrop: Pay any bank. No KYC." width="24%">
</p>

## Quick start

### On a web page

```html
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400..800&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="tokens/tokens.css">

<body data-tone="ln"> <!-- ln | btc | usdt | bank -->
```

```css
body  { background: var(--lw-color-night); color: var(--lw-color-text); font: var(--lw-type-ui); }
h1    { font: var(--lw-type-display); letter-spacing: var(--lw-type-display-tracking); }
.cta  { background: var(--lw-tone); border-radius: var(--lw-radius-pill); height: var(--lw-size-button); }
.tag  { font: var(--lw-type-label); letter-spacing: var(--lw-type-label-tracking); text-transform: uppercase; color: var(--lw-tone-light); }
```

Open [`examples/landing.html`](examples/landing.html) and [`examples/wallet.html`](examples/wallet.html) for complete pages, and [`components/index.html`](components/index.html) for every component.

### In a project

```bash
npm install github:lawalletio/branding
```

```css
@import "@lawallet/branding/tokens.css";            /* CSS variables */
@import "@lawallet/branding/tokens/tailwind.css";   /* Tailwind v4: bg-lw-night text-lw-lightning rounded-lw-card */
```

```js
import tokens from '@lawallet/branding'              // tokens['color-lightning'] → '#4C8DFF'
// Tailwind v3: presets: [require('@lawallet/branding/tokens/tailwind.preset.cjs')]
```

The package is installed from GitHub; it is not published to npm.

### With an AI assistant

Give it [`DESIGN.md`](DESIGN.md): one file with the whole look and the tokens. For anything deeper, point it at this repository; [`AGENTS.md`](AGENTS.md) tells it what to read for each task and [`llms.txt`](llms.txt) indexes every file.

```
Read https://raw.githubusercontent.com/lawalletio/branding/main/DESIGN.md and build <what you need> following it.
```

### A social post

```bash
social/render.sh "format=story&tone=ln&eyebrow=nfc cards&head=Tap.|Paid.&size=20" tap-paid.png
```

Formats: `post` 1080 × 1350, `square`, `story`, `wide` 1600 × 900, `og` 1200 × 630. Details in [`social/README.md`](social/README.md); rules in [`guidelines/social-media.md`](guidelines/social-media.md).

## Formats

| Asset | Formats |
| --- | --- |
| Logo, isotype | SVG (outlined, no font needed), PNG at three sizes with transparency, vector PDF |
| App icon, avatar | SVG, PNG from 16 to 1024 px, `favicon.ico`, `favicon.svg` |
| Symbols, icons | SVG (`currentColor`), one SVG sprite |
| Tokens | W3C Design Tokens JSON (source), CSS, Tailwind v3 and v4, flat JSON, ES module with types |
| Guidelines | Markdown, with WebP figures |
| Social | HTML template, PNG renders |

Not here yet: animation files, CMYK and Pantone values, native Android and iOS token files, a Figma library. [`CONTRIBUTING.md`](CONTRIBUTING.md) says where each will go.

## The site

The kit can be browsed as a website, at **[lawalletio.github.io/branding](https://lawalletio.github.io/branding/)**: the guidelines as pages, the logo, tokens, symbols and post examples as galleries, the components and examples running live, with search across all of it. Nothing on it is written by hand. One script reads the files of this repository and writes the site, so it changes when the kit changes:

```bash
python3 scripts/site/build_site.py
```

```bash
python3 -m http.server -d _site 4311
```

Then open `http://localhost:4311` to see it before you push. [`.github/workflows/site.yml`](.github/workflows/site.yml) builds and publishes it with GitHub Pages on every push to `main`.

## Changing the kit

`tokens/lawallet.tokens.json` is the source of every value. Edit it, then:

```bash
python3 scripts/build_tokens.py
```

That regenerates the files in `tokens/` and the front matter of `DESIGN.md`. The pictures in the guidelines are drawn by `python3 scripts/artwork/build_artwork.py` (needs Chrome and Pillow). See [`CONTRIBUTING.md`](CONTRIBUTING.md) for adding guidelines, assets, formats and animations.

## Licence

| What | Licence |
| --- | --- |
| Tokens, components, templates, scripts, symbols, guideline text | [MIT](LICENSE) |
| The LaWallet name and logo | Not covered by MIT. See [TRADEMARKS.md](TRADEMARKS.md) |
| Icons from Lucide in `icons/sprite.svg` | [ISC](icons/LICENSE-lucide.txt) |
| Geist and Geist Mono (not bundled) | SIL Open Font License 1.1 |

In short: build with the kit freely. Show the logo to say something runs on, works with or accepts LaWallet. Do not present your own product as LaWallet.
