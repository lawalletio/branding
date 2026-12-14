# Social media kit

[`template.html`](template.html) makes the statement post and [`product.html`](product.html) the post that shows a screen. The rules they apply are in [guidelines/social-media.md](../guidelines/social-media.md).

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

## Product posts

A post that announces a feature and shows the screen it lives on. [`product.html`](product.html) draws it. LaWallet is more than one product, so the product decides the look and nobody has to read to know which one the post is about.

<p>
  <img src="examples/android-post-usdt-wallet.png" alt="Android post: Dollars. Your keys." width="24%">
  <img src="examples/android-post-pesos-sent.png" alt="Android post: Send pesos. To any bank." width="24%">
  <img src="examples/backoffice-post-integrations.png" alt="Backoffice post: Integrations. One page." width="24%">
  <img src="examples/backoffice-post-nostr-claim.png" alt="Backoffice post: Your address. Claimed on Nostr." width="24%">
</p>

| | Android app | Backoffice (the web admin of lawallet-nwc) |
| --- | --- | --- |
| `product` | `android` | `web` |
| Screen | A phone on the right, bleeding off the bottom | A browser window with its address bar, bleeding off the right and the bottom |
| Backdrop | The tone's dome and pool, as in the app | A grid, with a glow of the tone behind the window |
| Tag, top right | Filled and round: a phone, `ANDROID` | Outlined and square: a monitor, `BACKOFFICE` |
| Footer | `lawallet.io` | `github.com/lawalletio/lawallet-nwc` |

```bash
./render.sh "product=android&tone=usdt&eyebrow=new in 1.10 · usdt wallets&head=Dollars.|Your keys.&sub=Self-custody USDT wallets on Tron and Polygon.&shot=screens/android-usdt-wallet.png" usdt-wallets.png
```

`tone`, `eyebrow`, `head` and `footer` work as above. The rest:

| Parameter | Values | Default |
| --- | --- | --- |
| `product` | `android` · `web`. Its presence is what makes `render.sh` use `product.html` | `android` |
| `shot` | The screen, as a path from this folder. Phone screens are 393 : 852 | |
| `format` | `post` 1080 × 1350 for Instagram · `wide` 1600 × 900 for X | `post` |
| `sub` | One sentence under the headline | none |
| `size` | Headline size, as a percentage of the short side. Keep the headline to two lines: a wide backoffice post needs 8 to 10 | `11` |
| `tag` | The text of the product tag | `Android` · `Backoffice` |
| `url` | `web` only: the address in the window's bar | `your-domain.com/admin` |
| `shift` | `web` only: how much of the screen to skip from its top, as a percentage of its height, so the part that matters is not lost in the fade at the bottom | `0` |

The tone is still the network of the feature, never the product: a USDT feature is green on Android and in the backoffice.

| Files | Query for the post | The wide one adds `format=wide` and |
| --- | --- | --- |
| [`android-post-usdt-wallet.png`](examples/android-post-usdt-wallet.png) · [`wide`](examples/android-wide-usdt-wallet.png) | `product=android&tone=usdt&eyebrow=new in 1.10 · usdt wallets&head=Dollars.\|Your keys.&sub=Self-custody USDT wallets on Tron and Polygon.&shot=screens/android-usdt-wallet.png` | `size=13` |
| [`android-post-pesos-sent.png`](examples/android-post-pesos-sent.png) · [`wide`](examples/android-wide-pesos-sent.png) | `product=android&tone=bank&eyebrow=new in 1.10 · bank cash-out&head=Send pesos.\|To any bank.&sub=Pay an Argentine alias or CBU from onchain bitcoin or USDT.&shot=screens/android-pesos-sent.png` | `size=12` |
| [`android-post-payjoin.png`](examples/android-post-payjoin.png) · [`wide`](examples/android-wide-payjoin.png) | `product=android&tone=btc&eyebrow=new in 1.10 · payjoin&head=Payjoin.\|On by default.&sub=Onchain payments to a bank hide who paid whom.&shot=screens/android-payjoin.png` | `size=12` |
| [`backoffice-post-integrations.png`](examples/backoffice-post-integrations.png) · [`wide`](examples/backoffice-wide-integrations.png) | `product=web&tone=bank&eyebrow=new in 2.11 · integrations&head=Integrations.\|One page.&sub=Search, set up and configure providers from the backoffice.&shot=screens/backoffice-integrations.png` | `size=10` |
| [`backoffice-post-usdt-receive.png`](examples/backoffice-post-usdt-receive.png) · [`wide`](examples/backoffice-wide-usdt-receive.png) | `product=web&tone=usdt&eyebrow=new in 2.12 · usdt receive&head=One address.\|Sats and dollars.&sub=A Lightning address can now receive USDT on Polygon.&shot=screens/backoffice-usdt-receive.png&size=10&shift=30` | `size=9&shift=16` |
| [`backoffice-post-nostr-claim.png`](examples/backoffice-post-nostr-claim.png) · [`wide`](examples/backoffice-wide-nostr-claim.png) | `product=web&tone=ln&eyebrow=new in 2.12 · nip-39 claim&head=Your address.\|Claimed on Nostr.&sub=Members publish a NIP-39 claim, so relays can list the whole community.&shot=screens/backoffice-nostr-claim.png&size=10&shift=13` | `size=8&shift=0` |

### Screens

[`screens/`](screens) holds the six screens the examples use.

- **Android**: from the app's own screenshot tests (`app/src/test/screenshots` in `android-wallet`), 393 × 852. A post enlarges them by about 20%; for a campaign, capture the screen at twice that size or more.
- **Backoffice**: captured from `lawallet-nwc` v2.12.0 running on its end-to-end seed data, 1120 × 820 at 2×. The development banner is hidden and the development host is written `your-domain`.
- Both products still show the previous logo inside their screens.
- Use test or demo data. Never post a screen that shows a real person's address, balance or contacts.

## Profile assets

Avatar: [`logo/png/lawallet-avatar-round-800.png`](../logo/png/lawallet-avatar-round-800.png). App icon: [`logo/png/`](../logo/png).

## Not here yet

Templates for the other kinds of post (number, quote, release notes), carousels and animated posts. Product posts for the iOS app and the web wallet: add them to `PRODUCTS` in `product.html` with their own look. Their rules are in the guideline; add a template next to this one when you build it.
