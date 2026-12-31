# Logo files

Rules for using them: [guidelines/logo.md](../guidelines/logo.md). Who may use them: [TRADEMARKS.md](../TRADEMARKS.md).

The wordmark is outlined in every file, so nothing here needs the Geist font installed.

| File | SVG | PNG | PDF | Use |
| --- | --- | --- | --- | --- |
| `lawallet-logo-on-dark` | ✓ | 600, 1200, 2400 px wide | ✓ | **The default.** White wordmark, colour isotype, for dark backgrounds |
| `lawallet-logo-on-light` | ✓ | 600, 1200, 2400 px wide | ✓ | Ink wordmark, colour isotype, for light backgrounds |
| `lawallet-logo-mono-white` | ✓ | 600, 1200, 2400 px wide | ✓ | One colour, white |
| `lawallet-logo-mono-ink` | ✓ | 600, 1200, 2400 px wide | ✓ | One colour, ink `#0A0A0A` |
| `lawallet-isotype-color` | ✓ | 256, 512, 1024 px tall | ✓ | The isotype alone, three colours |
| `lawallet-isotype-mono-white` · `-mono-ink` | ✓ | 256, 512, 1024 px tall | ✓ | The isotype in one colour |
| `lawallet-app-icon` | ✓ | 16, 32, 48, 64, 180, 192, 512, 1024 px | | Square app icon. The platform rounds the corners |
| `lawallet-app-icon-rounded` | ✓ | 192, 512, 1024 px | | The icon with its own 23% corners, for places that do not round it |
| `lawallet-avatar-round` | ✓ | 400, 800 px | | Social avatar; safe for a circular crop |
| `favicon.svg` · `favicon.ico` | ✓ | 16, 32, 48 inside the `.ico` | | Browser tab |

PNG files are named `<file>-<size>w.png` for logos, `-<size>h.png` for isotypes and `-<size>.png` for icons. All have a transparent background except the app icon and the avatar.

## Which format

- **SVG** on screens, always.
- **PNG** only where SVG is refused: store listings, social uploads, email.
- **PDF** for print and for design tools. The PDFs are vector and RGB; there is no CMYK set yet ([guidelines/print.md](../guidelines/print.md)).
- Never JPG for a logo.

## Sizes

The logo is 5.43 : 1. Its SVG is `552.23 × 101.7` units: 100 is the height of the `l`, and the last 1.7 is the overshoot of the round letters below the baseline. Keep one x-height (about 76 units) clear on every side. The isotype is `63.49 × 132.14` units.

## In a web page

```html
<a href="/"><img src="lawallet-logo-on-dark.svg" alt="LaWallet" height="26"></a>

<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="lawallet-app-icon-180.png">
```
