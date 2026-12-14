# Colour

> Status: **final**. Values live in [`tokens/lawallet.tokens.json`](../tokens/lawallet.tokens.json); every other file is generated from it.

LaWallet is near-black with one colour of light at a time. The colour says which money you are looking at.

## Canvas and text

| Name | Value | Token | Use |
| --- | --- | --- | --- |
| Night | `#0A0A0A` | `--lw-color-night` | The canvas. Also the ink for logo and text on light |
| Paper | `#F4F4F4` | `--lw-color-paper` | Light surface for print and on-light layouts |
| Text | `#FFFFFF` | `--lw-color-text` | Headlines, figures, labels on Night |
| Text 2 | white 60% | `--lw-color-text-2` | Sentences. Never lower than this for body copy |
| Text 3 | white 50% | `--lw-color-text-3` | Captions. The floor for any text |

## The three network tones

| Network | Tone | Light | Dark | Token |
| --- | --- | --- | --- | --- |
| Lightning | `#4C8DFF` | `#82AFFF` | `#3660AC` | `--lw-color-lightning` |
| Bitcoin onchain | `#F7931A` | `#FFB547` | `#A66415` | `--lw-color-bitcoin` |
| Dollars (USDT) | `#009393` | `#4CB3B3` | `#036464` | `--lw-color-tether` |
| Bank (neutral, not a network) | `#94A3B8` | `#CBD5E1` | | `--lw-color-bank` |

- **One tone per page**, post or screen. Lightning is the default when the subject is LaWallet itself.
- The **tone** fills buttons, the scan button, active pills and progress. The **light** step is for text in the tone: labels, links, focus rings. The **dark** step is for pressed and deep fills.
- A tone other than the page's appears only when an element *names* that network (a Bitcoin icon, a network switch, the isotype).
- The bank tone is for bank and fiat topics, where no network colour applies.

In code, set the tone once and use the tone variables; never hard-code a network colour in a component:

```html
<body data-tone="btc">  <!-- ln (default) | btc | usdt | bank -->
```

```css
.cta   { background: var(--lw-tone); }
.label { color: var(--lw-tone-light); }
.tint  { background: rgb(var(--lw-tone-rgb) / .12); }
```

## The backdrop

The tone arrives as light, not as a fill: a dome from above and a softer pool low on one side.

```css
.backdrop {
  background:
    radial-gradient(85vw circle at var(--lw-tone-pool-x) 66%,
      rgb(var(--lw-tone-pool-rgb) / var(--lw-tone-pool-alpha)),
      rgb(var(--lw-tone-pool-rgb) / calc(var(--lw-tone-pool-alpha) * .35)) 55%, transparent),
    radial-gradient(105vw circle at 50% 20%,
      rgb(var(--lw-tone-rgb) / var(--lw-tone-dome-alpha)),
      rgb(var(--lw-tone-rgb) / calc(var(--lw-tone-dome-alpha) * .35)) 55%, transparent),
    var(--lw-color-night);
}
```

Sizes are relative to the width of the surface (`vw` for a page, `cqw` or pixels for a card or an artboard). The numbers per tone are in `tokens.css`.

## Surfaces

| Surface | Value | Token |
| --- | --- | --- |
| Card | `linear-gradient(135deg, #222224 0%, #141415 38%, #070707 100%)`, 1 px inner rim white 9%, radius 28 | `--lw-gradient-card`, `--lw-color-rim` |
| Glass (fields, quiet buttons) | white 5% fill, 1 px rim white 14% | `--lw-color-glass`, `--lw-color-rim-strong` |
| Neutral ramp | 900 `#171717` · 800 `#262626` · 700 `#404040` · 500 `#737373` · 400 `#A3A3A3` · 200 `#E5E5E5` · 100 `#F5F5F5` | `--lw-color-neutral-*` |

Cards are lit from the top left and fall to black at the bottom right. There are no drop shadows under cards on Night; the rim does the work.

## State colours

| State | Value | Token | Rule |
| --- | --- | --- | --- |
| Success, money in | `#4ADE80` | `--lw-color-success` | Green confirms |
| Error | `#F87171` | `--lw-color-danger` | Red blocks |
| Destructive button | `#EF4444` | `--lw-color-danger-strong` | Fill only |
| Warning | `#FBBF24` | `--lw-color-warning` | |

State colours always come with an icon, a sign (+ / −) or a word. They are not network tones and never light a backdrop.

## Gradients

| Gradient | Value | Use |
| --- | --- | --- |
| Headline | `linear-gradient(90deg, #82AFFF, #4C8DFF 40%, #4CB3B3)` | One phrase in a headline, at most once per page |
| Hero watermark | `linear-gradient(140deg, #82AFFF 12%, #4C8DFF 42%, #009393 78%)` at 34% | The giant `@` behind the web hero |

Gradients run blue to teal. Orange is never blended into them.

## Contrast

**measured** from the tokens (WCAG 2 contrast ratio).

| Foreground | On Night | |
| --- | --- | --- |
| Text | 19.8 : 1 | |
| Text 2 (60%) | 7.3 : 1 | |
| Text 3 (50%) | 5.3 : 1 | |
| Lightning / light | 6.2 / 9.0 | |
| Bitcoin / light | 8.6 / 11.3 | |
| Tether / light | 5.3 / 7.9 | Use the light step for small teal text |
| Success · Error · Warning | 11.4 · 7.2 · 11.9 | |

| Label on a tone fill | White | Night |
| --- | --- | --- |
| Lightning `#4C8DFF` | 3.2 : 1 | 6.2 : 1 |
| Bitcoin `#F7931A` | 2.3 : 1 | 8.6 : 1 |
| Tether `#009393` | 3.8 : 1 | 5.3 : 1 |
| Destructive `#EF4444` | 3.8 : 1 | 5.3 : 1 |

White labels on a tone fill pass only as large text (24 px, or 19 px bold) on blue, teal and red, and do not pass on orange. See the open item in [accessibility](accessibility.md).

## Not defined

**open.** CMYK and Pantone values for the network tones; a light theme for interfaces; colours for Nostr. The v2 palette (Mint, Sun, Coral, Sky, Guita, Prism) is retired.
