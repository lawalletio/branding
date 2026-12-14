# Social media kit

One template makes every LaWallet post. The rules it applies are in [guidelines/social-media.md](../guidelines/social-media.md).

<p>
  <img src="examples/post-lightning.png" alt="Sats in a second." width="24%">
  <img src="examples/post-onchain.png" alt="Private onchain bitcoin." width="24%">
  <img src="examples/post-dollars.png" alt="Sats and dollars. One wallet." width="24%">
  <img src="examples/post-bank.png" alt="Pay any bank. No KYC." width="24%">
</p>

## Make a post

```bash
./render.sh "tone=btc&eyebrow=self-custody&head=Your keys.|Your sats.&size=14" your-keys.png
```

It needs Chrome or Chromium (set `CHROME=/path/to/chrome` if it is not found), Python 3 and an internet connection for the fonts. The PNG comes out at the exact pixel size of the format.

Or open [`template.html`](template.html) in a browser with the same parameters after a `?` and take a screenshot.

| Parameter | Values | Default |
| --- | --- | --- |
| `format` | `post` 1080 × 1350 · `square` 1080 × 1080 · `story` 1080 × 1920 · `wide` 1600 × 900 · `og` 1200 × 630 | `post` |
| `tone` | `ln` Lightning · `btc` onchain · `usdt` dollars · `bank` | `ln` |
| `eyebrow` | The mono label above the headline. Pass it empty to remove it | `lightning` |
| `head` | The headline. `\|` breaks the line | |
| `size` | Headline size, as a percentage of the short side. 14 suits two short lines; long lines need 10 to 12; a story with two words takes 20 | `14` |
| `symbol` | The watermark: any name in [`symbols/svg`](../symbols/svg), or `none` | The tone's own |
| `footer` | Bottom-left line | `lawallet.io` |

## Which tone

| The post is about | `tone` |
| --- | --- |
| Lightning, addresses, cards, LaWallet in general | `ln` |
| Onchain, self-custody, keys | `btc` |
| Dollars, swaps | `usdt` |
| Banks and fiat | `bank` |

## Before you publish

- Six words in the headline, two beats, each ending in a full stop.
- Check the headline does not run under the platform's interface (the template keeps the story's top and bottom 250 px clear).
- Alt text under 140 characters. One link in the caption. Three hashtags at most.
- Name the file `lw_social_<platform>_<type>_<topic>_<yyyymmdd>_v1.png`.

## Examples

| File | Command |
| --- | --- |
| [`post-lightning.png`](examples/post-lightning.png) | `tone=ln&eyebrow=lightning&head=Sats in\|a second.&size=14` |
| [`post-onchain.png`](examples/post-onchain.png) | `tone=btc&eyebrow=onchain&head=Private\|onchain\|bitcoin.&size=12` |
| [`post-dollars.png`](examples/post-dollars.png) | `tone=usdt&eyebrow=usdt&head=Sats and\|dollars.\|One wallet.&size=11.5` |
| [`post-bank.png`](examples/post-bank.png) | `tone=bank&eyebrow=bank&head=Pay any bank.\|No KYC.&size=12.5` |
| [`story-tap-paid.png`](examples/story-tap-paid.png) | `format=story&tone=ln&eyebrow=nfc cards&head=Tap.\|Paid.&size=20` |
| [`square-your-keys.png`](examples/square-your-keys.png) | `format=square&tone=btc&eyebrow=self-custody&head=Your keys.\|Your sats.&size=14` |
| [`og-lightning-addresses.png`](examples/og-lightning-addresses.png) | `format=og&tone=ln&eyebrow=lightning addresses&head=Lightning addresses\|for everyone.&size=13&symbol=address` |
| [`wide-dollars.png`](examples/wide-dollars.png) | `format=wide&tone=usdt&eyebrow=dollars&head=Sats and dollars.\|One wallet.&size=13` |

In the table the line break is written `\|`; type a plain `|` in the command.

## Profile assets

Avatar: [`logo/png/lawallet-avatar-round-800.png`](../logo/png/lawallet-avatar-round-800.png). App icon: [`logo/png/`](../logo/png).

## Not here yet

Templates for the other kinds of post (product screenshot, number, quote, release notes), carousels and animated posts. Their rules are in the guideline; add a template next to this one when you build it.
