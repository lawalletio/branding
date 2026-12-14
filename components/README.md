# Components

- [`index.html`](index.html): every component, live. Hover, press and tab through them; the switch at the top recolours the page in each network tone. Open the file in a browser.
- [`components.css`](components.css): the styles, built on [`tokens/tokens.css`](../tokens/tokens.css).

![Buttons](../guidelines/img/buttons.webp)

## Using them

```html
<link rel="stylesheet" href="tokens/tokens.css">
<link rel="stylesheet" href="components/components.css">

<body data-tone="ln">
  <button class="btn primary">Send</button>
  <button class="btn glass sm">Cancel</button>
</body>
```

The class names are short and unprefixed (`.btn`, `.field`, `.card`), and the file sets a few page-level rules (`body`, `main`, `h1`). It is a **reference implementation**: load it whole for a prototype; in a product, copy the blocks you need into your own components (React, Compose, SwiftUI) and keep the values. The markup for each component, and the small scripts for the interactive ones, are in `index.html`.

Everything coloured follows the page tone through three variables set by `data-tone`: `--c` (the tone), `--g` (the same as `r g b`, for alpha mixes) and `--l` (its light step).

## Catalogue

| Component | Classes | Notes |
| --- | --- | --- |
| Button | `btn` + `primary` · `glass` · `outline` · `text` · `danger`; `icon`; sizes `lg` 56, default 46, `sm` 34; `loading` | Pill. Label 600. Icon first, 8 px gap. Hover +12% light, press scale 96%, focus ring 2 px in the light tone at 3 px, disabled 36% |
| Text field | `field` › `box`, `msg`; states `ok`, `no` | 50 px, radius 15, glass. Focus: 1.5 px line in the light tone and a 4 px halo. Suggestions in a `menu` |
| Network switch | `seg` › `pill` | Segmented pill. The active segment takes the tone and slides on the `pop` curve |
| Toggle | `toggle` | 50 × 30. The thumb stretches while pressed |
| Address chip | `chip` | Tap to copy; confirms for 1.5 s |
| Card | `card` (+ `wide`) | Diagonal gradient lit top-left, 1 px rim, radius 28, padding 28 |
| Wallet deck | `deck` › `wcard`, `wtotal` | Card radius 24, tile 44 px radius 14. Primary lit in the tone, others at 70% |
| Profile | `pf`, `pf-cover`, `pf-av`, `pf-name`, `pf-bio`, `pf-stats` | Editable photo, cover, name and bio |
| Progress | `prog`, `ring`, `steps` | A bar, a ring and steps driven by one number |
| Tabs · accordion | `tabs` › `ink`; `acc` › `acc-h`, `acc-b` | The line slides to the tab; sections open with their height |
| Checkbox · radio · slider | `check` › `bx`; `rgroup` › `rcard`; `slider` | The tick draws itself; the chosen option lights up; the thumb grows a halo |
| Menu · dropdown | `dd` › `menu` | Scales in from where it was opened |
| Alert | `alert` (+ `ok`, `warn`, `bad`) | Radius 16. Always with an icon |
| Badge | `badge` (+ `tone`, `solid`, `ok`, `bad`), `dot` | 24 px pill |
| Avatar | `av`, `avs` | Stack with a tooltip |
| Skeleton | `sk`, `skrow` | Placeholder shimmer |
| Popover · hover card · context menu · menubar | `panel`, `hc` › `hcard`, `ctx`, `menubar` | Each scales in from its origin and fades out |
| Toggle group · pagination · breadcrumb | `tg` › `tgl`; `pg`; `crumb` | Pressed toggles keep their tone |
| Textarea · combobox | `ta`; `combo` | Type to filter |
| Table · scroll area | `scroll` | The header stays while rows scroll |
| Calendar | `cal` › `days` | Changing month slides the grid in |
| Carousel · resizable | `car` › `slide`, `dots`; `split` › `grip` | Swipe, scroll or use the arrows |
| Dialog · drawer · sheet | opened from `index.html`'s script; `sheet`, `drawer`, `side` | The dialog pops, the drawer rises, the sheet slides in from the right. Esc or a click outside closes |
| PIN input | `otp` | Moves on as you type |
| List rows | `list` › `lrow`, `chev` | Hover shows the chevron, press sinks the row |
| Toast | `toast` | Slides down from the top, leaves after 3 s |

Rules behind them (states, motion, the scan button, the wallet screen): [guidelines/web-and-app.md](../guidelines/web-and-app.md) and [guidelines/motion.md](../guidelines/motion.md).

![Components](../guidelines/img/components.webp)

## Adding a component

Styles in `components.css` using tokens only (no new hex values), a live example with every state in `index.html`, a row in the table above. If it needs a value that is not a token yet, add the token first.
