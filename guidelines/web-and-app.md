# Web and app

> Status: the hero, the wallet screen, the scan button and the components are **final**. Spacing, grids and page rhythm are **carried** from the v2 manual. Working examples: [`examples/landing.html`](../examples/landing.html), [`examples/wallet.html`](../examples/wallet.html), [`components/index.html`](../components/index.html).

![The web hero and the app](img/web-and-app.webp)

## Start a page

```html
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="lawallet-app-icon-180.png">
<meta name="theme-color" content="#0A0A0A">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400..800&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="tokens.css">
```

```html
<body data-tone="ln" style="background:var(--lw-color-night);color:var(--lw-color-text);font:var(--lw-type-ui)">
```

Title pattern: `Page · LaWallet`. Description under 155 characters. Open Graph image: 1200 × 630 from the [social template](../social/README.md) (`format=og`).

## The hero

| Layer, back to front | Spec |
| --- | --- |
| Canvas | Night with the Lightning backdrop |
| Watermark | A giant `@`, Geist 800, 74% of the width, rotated −10°, in the hero gradient (`#82AFFF` 12% → `#4C8DFF` 42% → `#009393` 78%) at 34%, fading out |
| Logo | Top left, 5% from the left edge |
| Headline | Display: 800, 9% of the width (96 px desktop, 48 mobile), line 0.92, tracking −4%, centred |
| Lead | Body at Text 2, 672 px at most, two lines |
| Action | **One** primary button |
| Fact line | Mono 12 px lowercase at Text 3 |

The hero is the only centred block on a page.

## Page rhythm

- Each section: mono eyebrow, headline, lead, then one content pattern (card grid, phone plus list, tiles). One pattern per section.
- Colour by topic, not by taste: a section about onchain takes the Bitcoin tone (`data-tone="btc"` on the section), one about dollars the teal. Everything else stays Lightning.
- One primary action per viewport; repeat it at the end of the page.
- A 1 px hairline (white 6%) separates sections.

## Spacing and grid

A 4-point scale. Every gap, padding and size is a step on it (`--lw-space-1` to `--lw-space-10`).

| Step | px | Use |
| --- | --- | --- |
| 1 | 4 | Icon to its label inside a chip |
| 2 | 8 | Icon to button label, tight stacks |
| 3 | 12 | Between rows |
| 4 | 16 | Screen padding, card padding, grid gap |
| 5 | 24 | Between groups, web gutter |
| 6 | 32 | Between blocks in a section |
| 7 | 48 | Header to content |
| 8 | 64 | Hero padding, large breaks |
| 9 | 96 | Between web sections (80 on mobile) |
| 10 | 128 | Around a hero |

- Inside is tighter than outside: padding within a component is at least one step smaller than the gap around it.
- Related things sit 8 or 12 apart; separate groups 24 or more.
- In the app, 1 step = 1 dp. On web, 1 px.

| Web | Value |
| --- | --- |
| Container | 1152 px max, centred |
| Side padding | 16 px mobile · 24 px from 640 · 32 px from 1024 |
| Columns | 4 mobile · 8 tablet · 12 desktop, gutter 24 px (16 on mobile) |
| Breakpoints | 640 · 768 · 1024 · 1280 |

## Corners

| Token | px | Use |
| --- | --- | --- |
| `--lw-radius-small` | 10 | Menu items, small controls |
| `--lw-radius-tile` | 14 | Wallet tiles and icon squares |
| `--lw-radius-control` | 16 | Fields, alerts, toasts |
| `--lw-radius-panel` | 24 | Wallet cards and inner panels |
| `--lw-radius-card` | 28 | Cards, dialogs |
| `--lw-radius-sheet` | 30 | Drawers and side sheets, on the open edges |
| `--lw-radius-pill` | 999 | Buttons, chips, badges, the app bar |

## The wallet screen

- **Colour marks the network.** The backdrop takes the tone of the page; three dots under the balance show which of the three pages you are on (onchain, Lightning, dollars). Swiping changes page and tone together.
- **The address sits at the top** in a pill: a silent-payments address on the onchain page, a Lightning address on the Lightning page, a tether address on the dollar page. Tap to copy.
- **The balance** is the largest thing on the screen: Geist 600, tabular figures, the fiat value on the line below.
- **The bar** at the bottom is a glass pill: Receive · scan · Send.
- Touch targets are 48 × 48 dp at least. Screen padding 16 dp.

### The scan button

![The scan button](img/scan-button.webp)

One button reads everything: Lightning invoices, LNURL and Lightning addresses; Bitcoin addresses and `bitcoin:` links; USDT addresses; LaWallet NFC cards; email sign-in links; wallet keys and seed codes. Copy: *Scan. Pay anything.*

| Part | Spec |
| --- | --- |
| Colour | It takes the page tone |
| Sizes | 87 in the app bar · 56 on web · 40 inline |
| Fill | Tone + 14% white → tone → tone − 38% black, top to bottom |
| Top light | White 28%, fading out by the middle |
| Rim | 1.5 px, white 45% → 10% |
| Icon | `scan-qr-code`, 41% of the button, white |
| Glow | None |

### The wallet deck

![The wallet deck](img/wallet-deck.webp)

The cards behind the balance. Card radius 24, padding 16; tile 44 px, radius 14. The primary wallet is lit (rim in the page tone at 55%, 9% tint); the others step back to 70%. Tap makes a wallet primary, hold opens its menu, swipe down fans the cards out.

## Components

Buttons, fields, the network switch, toggles, chips, rows, toasts, sheets and the rest: [`components/README.md`](../components/README.md).

## README, email, favicon

**carried.**

- **README**: header image, one-line description, then content. Screenshots in the neutral phone frame, three per row at most. The GitHub social preview is 1280 × 640, under 1 MB, 80 px clear on all sides.
- **Email**: 600 px wide, Night background with a Paper fallback for clients that force light mode. System sans 16 px. One button, 48 px tall, radius 24 px.
- **Favicon set**: SVG plus `favicon.ico` (16, 32, 48), apple-touch 180, PWA 192 and 512. All in [`logo/`](../logo/README.md).
- **Display banners**: three elements only (logo, one line, one button), 20 px margins, a 1 px border in white 10% so the banner shows on dark sites.
