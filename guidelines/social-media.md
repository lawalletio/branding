# Social media

> Status: the post is **final**. Sizes, safe zones, post types, writing and export are **carried** from the v2 manual. To make a post now: [`social/README.md`](../social/README.md).

![Four posts, one per tone](img/social.webp)

## The post

**One tone per post, the network's symbol as a watermark, one short headline.**

Drawn at 1080 × 1350 (4 : 5). The margin is M = the short side ÷ 12 = 90 px.

| Element | Spec |
| --- | --- |
| Canvas | Night with the tone's backdrop: a dome from above, a softer pool low on one side |
| Watermark | The network's symbol in the tone colour at 10%, 84% of the width, bleeding off the bottom right, tilted 0° to −10° |
| Logo | On-dark version, top left on the margin, 5.8% of the short side tall |
| Eyebrow | Geist Mono, 2.8% of the short side, uppercase, +14% tracking, in the tone colour, with a `//` prefix at 45% |
| Headline | Geist 800, line 0.93, tracking −4%, white, starting 37% down. Two or three lines |
| Footer | `lawallet.io` in Geist Mono, 2.6% of the short side, white 60%, bottom left on the margin |

| Topic | Tone | Symbol | Example |
| --- | --- | --- | --- |
| Lightning, addresses, cards, the product in general | `ln` | lightning | Sats in a second. |
| Onchain, self-custody, keys | `btc` | bitcoin | Private onchain bitcoin. |
| Dollars, swaps | `usdt` | dollars | Sats and dollars. One wallet. |
| Banks and fiat | `bank` | bank | Pay any bank. No KYC. |

Rendered examples of every format are in [`social/examples/`](../social/examples).

## Formats and safe zones

| Platform | Asset | Size (px) | Keep clear |
| --- | --- | --- | --- |
| Instagram | Feed post (default) | 1080 × 1350 | The profile grid crops to 3 : 4; the margin already covers it |
| | Square | 1080 × 1080 | M on all sides |
| | Story | 1080 × 1920 | 250 top, 250 bottom |
| | Reel | 1080 × 1920 | Top 270 · bottom 670 · sides 65 |
| TikTok | Video | 1080 × 1920 | Top 240 · bottom 660 · left 120 · right 180 |
| X | Post image | 1600 × 900 (1080 × 1350 also displays in full) | M on all sides |
| | Header | 1500 × 500 | 70 top and bottom; the avatar covers the lower left |
| Nostr | Banner · avatar | 1500 × 500 · 400 × 400 | As X. Clients crop differently, so keep content centred |
| LinkedIn | Post | 1200 × 627, or 1080 × 1350 | M on all sides |
| YouTube | Thumbnail | 1280 × 720 | Lower right 200 × 80 (duration) |
| Link previews | Open Graph image | 1200 × 630 | M = 52. Keep logo and headline within the middle 630 px when possible |
| GitHub | Social preview | 1280 × 640, under 1 MB | 80 px on all sides |
| Google Play | Feature graphic | 1024 × 500, no transparency | Focus in the centre third |
| All | Avatar | 400 × 400 minimum, upload at 1024 | Circular crop: the isotype stays inside the middle 61% |

The template renders `post`, `square`, `story`, `wide` (1600 × 900) and `og` (1200 × 630). Platforms change their overlays without notice: check a test upload before a campaign.

## Layout rules

- **M = the short side ÷ 12.** Everything that matters stays inside M. Only the backdrop, the watermark and a bleeding phone may cross it.
- Text aligns left.
- One focal point per layout: a headline, a phone or a number, not all three at full size.
- Leave at least 40% of the live area empty. The dark is part of the design.
- Every post has exactly one logo.

## Kinds of post

**carried**, and only the first is drawn in the rebrand so far. The others follow the same canvas, margin, logo and type.

1. **Statement**: one idea, two beats. The post above. The workhorse.
2. **Product**: headline above, one real screen bleeding off the bottom, the screen's network as the tone.
3. **Feature**: the statement with a mono eyebrow naming what is new.
4. **Number**: one figure at 20 to 46% of the width, tabular, with a short label.
5. **Voice**: a community's words. Real quotes only, with permission, attribution in mono.
6. **Release**: the builder's post, a mono changelog for versions, docs and self-hosting.

Rotate: never the same kind three posts in a row, and no more than one product post in every three.

**Carousels**: slide 1 is a statement that sets the hook. Middle slides carry one idea each, with a mono counter (`02 / 05`) top right. The last slide is the centred logo plus one link. One tone for the whole carousel.

## Writing a post

- **In the image**: six words in the headline, forty in total. If it needs more, it is a carousel or a thread.
- **In the caption**: the first line is the whole message in under 80 characters. Then one short paragraph, then one link.
- **Hashtags**: three at most, at the end, lowercase: `#bitcoin #lightning #nostr`.
- **Alt text** on every image, under 140 characters, describing the content, not starting with "image of".
- Tag the community whose card, quote or event appears. Ask before posting their people.
- Voice, word list and what never to claim: [voice](voice.md).

## Export

| | Setting |
| --- | --- |
| Graphics | PNG, sRGB, at 1× of the sizes above |
| Photos | JPG quality 90, sRGB |
| Video | MP4 H.264, 30 fps (60 for screen recordings), AAC, under 60 s for feeds |
| Animated | MP4 over GIF. Loop cleanly; end on the end card. See [motion](motion.md) |
| File name | `lw_social_{platform}_{type}_{topic}_{yyyymmdd}_v1.png` |

## Profiles

- Avatar: `lawallet-avatar-round` from [`logo/`](../logo/README.md).
- Header (X, Nostr): the Lightning backdrop, one line, content in the middle band and right of the avatar.
- Bio: the one-liner from [voice](voice.md), then `lawallet.io`.
