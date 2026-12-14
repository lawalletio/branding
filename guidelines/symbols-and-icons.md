# Symbols and icons

> Status: **final**. Files: [`symbols/svg/`](../symbols/svg), [`icons/`](../icons).

Two sets with two jobs. **Symbols** are solid shapes that stand for a network or an idea, used large. **Icons** are line drawings that label an action, used small.

## Symbols

![The twelve symbols](img/symbols.webp)

Solid, on a 100 × 100 grid, in the network colour or in white. Files are `lawallet-symbol-<name>.svg` and take the surrounding text colour (`fill="currentColor"`).

| Symbol | File name | Stands for |
| --- | --- | --- |
| Bitcoin | `bitcoin` | The network and the asset. Not for prices |
| Sat | `sat` | The unit. Leads every amount |
| Lightning | `lightning` | The Lightning network |
| Onchain | `onchain` | Bitcoin onchain payments |
| Dollars | `dollars` | USDT balances |
| Swap | `swap` | Moving between sats and dollars. Its two halves can be coloured with `--a` and `--b` |
| Scan | `scan` | One code, any network |
| Tap | `tap` | NFC cards |
| Address | `address` | Lightning addresses |
| Your keys | `keys` | Self-custody |
| Your server | `server` | Self-hosting |
| Halving | `halving` | Bitcoin's schedule; milestones |
| Bank | `bank` | Bank and fiat topics, with the neutral tone |

The first twelve are the set in the picture. Bank was added for the neutral tone.

### The sat symbol

- It **leads every amount** at cap height and replaces the word "sats" in the interface.
- `₿` is for the network or the asset, never for a price.
- `$` values always go on the second line.
- The relationship is stated once where people learn it: *1 bitcoin = 100,000,000 sats*.

### As a watermark

One symbol, large, behind the content: the symbol of the page's network, in the tone colour at 10% opacity, tilted between 0° and −10°, bleeding off the bottom right. See [social media](social-media.md).

## Icons

![The icon set](img/icons.webp)

Icons are [Lucide](https://lucide.dev) (ISC licence), plus three drawn for LaWallet in the same style.

| Rule | Value |
| --- | --- |
| Grid | 24 × 24, 1 px clear at the edge |
| Stroke | 2 px, round caps and joins, no fills |
| Sizes | 16 · 20 · 24 · 36 |
| In a disc | 40 px disc, 20 px icon |
| In a button | Icon first, 8 px gap |
| Colour | White by default. Green only for money in. A network colour only when the icon names that network |

### The set

| Group | Lucide name → what it means here |
| --- | --- |
| Money | `arrow-down-right` receive · `arrow-up-right` send · `scan-qr-code` scan · `arrow-left-right` swap · `sat`* sats · `bitcoin` bitcoin · `zap` lightning · `stable`* dollars |
| Identity | `blocks`* onchain · `at-sign` address · `credit-card` card · `nfc` tap · `wallet` wallet · `key-round` keys · `shield-check` safe · `lock` lock |
| Actions | `copy` copy · `share-2` share · `qr-code` show code · `link` link · `history` activity · `check` done · `x` close · `plus` add |
| System | `settings` settings · `bell` alerts · `eye-off` hide · `fingerprint-pattern` unlock · `users` people · `globe` web · `server` server · `terminal` terminal |

\* drawn for LaWallet: `icons/svg/lawallet-icon-sats.svg`, `-onchain.svg`, `-dollars.svg`. In the sprite they are `i-sat`, `i-blocks` and `i-stable`; every other icon is `i-<lucide name>`.

One meaning per icon: `arrow-down-right` is always *receive*, never *download*.

### Using them

In a project that already has Lucide (`lucide-react`, `lucide`), import by the names above. Anywhere else, use the sprite:

```html
<svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2"
     stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <use href="icons/sprite.svg#i-scan-qr-code"/>
</svg>
```

An icon without a visible label needs an accessible name (`aria-label` on the button). A decorative icon is `aria-hidden`.

### Adding an icon

Take it from Lucide first. Draw one only when Lucide has nothing for a LaWallet idea, on the same grid and stroke, add it to `icons/svg/` and to the sprite, and add it to the table above.
