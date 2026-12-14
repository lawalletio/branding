# Typography

> Status: **final**. Loading the fonts: [`fonts/README.md`](../fonts/README.md).

![The type scale](img/type.webp)

Two families, both open source (SIL Open Font License):

- **Geist** for everything people read.
- **Geist Mono** for labels, addresses, amounts in data and code.

```css
font-family: var(--lw-font-sans); /* Geist, ui-sans-serif, system-ui, sans-serif */
font-family: var(--lw-font-mono); /* 'Geist Mono', ui-monospace, Menlo, monospace */
```

## Scale

| Style | Spec | Token | Use |
| --- | --- | --- | --- |
| Display | 800 · tracking −4% · line 0.93 | `--lw-type-display` | The one big line of a hero or a post. 96 px on desktop, 48 on mobile; on an artboard, sized to the width |
| Headline | 800 · 44 / 46 · tracking −3% | `--lw-type-headline` | Section titles |
| Body | 400 · 20 / 30 | `--lw-type-body` | Marketing paragraphs, at Text 2 |
| UI | 400 · 16 / 24 | `--lw-type-ui` | Interface text |
| Label | Mono 500 · 14 · tracking +14% · uppercase | `--lw-type-label` | Eyebrows and tags |
| Data | Mono 400 · 18 | `--lw-type-data` | Addresses, commands, hashes |
| Balance | 600 · 72 · tabular figures | `--lw-type-balance` | The balance on the home screen |
| Amount | 600 · 18 · tabular figures | `--lw-type-amount` | Amounts in rows |

Each `--lw-type-*` variable is a CSS `font` shorthand; its tracking is in `--lw-type-*-tracking`:

```css
h1 { font: var(--lw-type-display); letter-spacing: var(--lw-type-display-tracking); }
```

Weights in use: 300, 400, 500, 600, 800, 900. Display and headlines are 800, the same weight as the logo.

## Rules

- **Tight and heavy at the top, open and regular below.** Big type is 800 with negative tracking and a line height under 1. Body is 400 with no tracking.
- **Labels** are mono, uppercase, +14% tracking, in the light step of the page tone, with a `//` prefix at 45% opacity: `// LIGHTNING`.
- **Sentence case** everywhere else: headlines, buttons, menus. No all-caps headlines; let the weight do the work.
- **Headlines made of sentences end in full stops**: "Sats in a second."
- **Left aligned.** Only the web hero and single-element screens are centred.
- **Text measure**: lead paragraphs 672 px at most, body 65 characters.
- **Smallest sizes** (carried): 14 px on web, 11 sp in the app, 2.4% of the short side on social.

## Numbers

- Balances and amounts use **tabular figures** (`font-variant-numeric: tabular-nums`) so digits do not move when they change.
- The **sat symbol leads every amount** and replaces the word "sats" in the interface: see [symbols](symbols-and-icons.md). In running text write `21,000 sats`.
- The dollar value always goes on the second line, smaller, at Text 2.
- Digits with units, thousands separated: `21,000 sats`, `2 minutes`, `Android 9+`. In Spanish: `21.000 sats`, `$ 20,16`.
- Received amounts carry `+`, sent amounts `−` (a real minus sign, not a hyphen).

## When Geist is not available

Email clients and some office tools cannot load it. Fall back to the system sans (`system-ui`, Arial or Helvetica) at the same sizes; do not substitute another display face. The logo is always a file, so it is never affected.
