# Guidelines

The LaWallet brand manual, one topic per page. Read [foundation](foundation.md) first; the rest can be read in any order.

| Page | What it settles | Status |
| --- | --- | --- |
| [Foundation](foundation.md) | What LaWallet is, the four pillars, who we talk to, product names | carried |
| [Logo](logo.md) | Construction, versions, clear space, sizes, the app icon, misuse | final |
| [Colour](colour.md) | Night, the three network tones, the backdrop light, state colours, contrast | final |
| [Typography](typography.md) | Geist and Geist Mono, the scale, numbers | final |
| [Symbols and icons](symbols-and-icons.md) | The twelve symbols, the sat sign, the icon set | final |
| [Illustration and imagery](illustration.md) | Glass scenes, screenshots, card art, photography | final + carried |
| [Voice](voice.md) | Traits, lines, word list, interface copy, Spanish | carried |
| [Motion](motion.md) | Durations, curves, signature moments, where animations go | final + carried |
| [Web and app](web-and-app.md) | The hero, page rhythm, the wallet screen, the scan button, spacing | final + carried |
| [Social media](social-media.md) | The post, formats and safe zones, writing and export | final + carried |
| [Print and physical](print.md) | NFC cards, stickers, apparel, colour in print | carried |
| [Accessibility](accessibility.md) | The checklist to run before anything ships, measured contrast | carried + measured |

## Status

Every page, and every section that differs from its page, carries one of these:

- **final**: from the brand manual of December 2026 (the rebrand: Geist, the network tones, the new logo).
- **carried**: from the v2 manual (2026). Still the rule, with fonts and colours updated to the rebrand, but not yet reviewed against it.
- **measured**: computed from the token values in this repository.
- **open**: not decided. Do not invent a value; ask in an issue.

## Adding a page

1. Add `guidelines/<topic>.md`, with a status line under the title and rules written as rules ("The logo sits top left"), not as history.
2. Put its pictures in `guidelines/img/` as WebP on Night (`#0A0A0A`). The existing ones are drawn by [`scripts/artwork/build_artwork.py`](../scripts/artwork/build_artwork.py): add a function there and an entry in its `KINDS`, so the picture can be redrawn when a rule changes.
3. Add a row to the table above and a line to [`llms.txt`](../llms.txt). If the page changes a value, change the token in [`tokens/lawallet.tokens.json`](../tokens/lawallet.tokens.json) and [`DESIGN.md`](../DESIGN.md) in the same pull request.

Topics that are expected and have no page yet: sound, data visualisation, email, partner lockups, native (Android and iOS) tokens.
