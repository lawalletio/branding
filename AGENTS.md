# AGENTS.md

Instructions for AI agents. There are two cases: you are **using** this kit to build something that should look like LaWallet, or you are **editing** this repository.

## Using the kit

Read in this order and stop when you have enough:

1. [`DESIGN.md`](DESIGN.md): the whole look in one file, with machine-readable tokens in its front matter. Enough for most UI work.
2. [`llms.txt`](llms.txt): the index of every file in the kit, with one line each.
3. The guideline for your task in [`guidelines/`](guidelines/README.md).

Pick by task:

| Task | Use |
| --- | --- |
| A web page or web app | `tokens/tokens.css` (or `tokens/tailwind.css`), `components/components.css`, `examples/landing.html`, `guidelines/web-and-app.md` |
| A wallet or app screen | `examples/wallet.html`, `components/index.html`, `guidelines/web-and-app.md` |
| A social post, story, Open Graph image | `social/template.html` with query parameters, rendered by `social/render.sh`. Rules in `guidelines/social-media.md` |
| Copy, a headline, an error message | `guidelines/voice.md` |
| Placing the logo | Files in `logo/`, rules in `guidelines/logo.md` |
| Print, a card, a sticker | `logo/pdf/`, `guidelines/print.md` |

Rules that hold everywhere:

- **Never draw, retype or approximate the logo.** Reference a file from `logo/`. The wordmark is outlined artwork, not text.
- **Never hard-code a colour, font, radius or duration.** Use a token (`var(--lw-*)`, the Tailwind theme, or `tokens/tokens.json`).
- **One tone per page.** Set `data-tone="ln | btc | usdt | bank"` on the root and use `--lw-tone`, `--lw-tone-light`, `--lw-tone-rgb`. Lightning (`ln`) is the default.
- The canvas is `#0A0A0A`. There is no light theme for interfaces.
- Icons are Lucide by the names in `guidelines/symbols-and-icons.md`; one meaning per icon.
- Write the name **LaWallet**. Follow the word list and the "never claim" list in `guidelines/voice.md`.
- Use demo data only: `ana@lawallet.io`, 21,000 sats. Never real names, addresses or balances.
- Where a guideline says **open**, the value is not decided. Say so and ask; do not invent one.
- The logo and the name are not covered by the MIT licence: read [`TRADEMARKS.md`](TRADEMARKS.md) before making something that carries them.

To import the kit into a project:

```bash
npm install github:lawalletio/branding
```

```css
@import "@lawallet/branding/tokens.css";      /* CSS variables */
@import "@lawallet/branding/tokens/tailwind.css"; /* or: Tailwind v4 theme */
```

Or reference files directly: `https://raw.githubusercontent.com/lawalletio/branding/main/<path>`.

## Editing this repository

- `tokens/lawallet.tokens.json` is the only source of values. After changing it run `python3 scripts/build_tokens.py`; it regenerates the other files in `tokens/` and the front matter of `DESIGN.md`. Never edit generated files by hand.
- Before committing run `python3 scripts/build_tokens.py --check`, `python3 scripts/check_links.py` and `python3 scripts/site/build_site.py`. CI runs all three.
- A changed value must be changed in the guideline that states it, in the same commit.
- New files follow `lawallet-<asset>-<variant>.<ext>`, lowercase with hyphens, no version numbers in names.
- Every new file gets a line in `llms.txt`; every user-visible change a line in `CHANGELOG.md`.
- Guidelines are written as rules in the present tense, with a status (final, carried, measured, open). Do not write rules the maintainers have not decided: mark them **open**.
- `components/components.css` and `components/index.html` are one unit: a class used in one exists in the other.
- No build tools. The Python standard library is enough for the checks, the token build and the site build; `social/render.sh` needs Chrome, and `scripts/artwork/build_artwork.py` (which redraws the pictures in `guidelines/img/`) needs Chrome and Pillow.
- Do not edit a picture in `guidelines/img/` by hand: change its function in `scripts/artwork/build_artwork.py` and run it for that picture.
- The site is generated: `python3 scripts/site/build_site.py` writes it to `_site/` from the Markdown files, the folders and `tokens/tokens.json`. Never edit `_site/`, and never write a page of the site by hand. A new guideline, logo file, symbol, token, example or post appears on its own; a new top-level folder needs a line in `navigation()` and, if it should have a gallery, a `@page` function in that script. The build fails on a link to a file that is not there, and CI runs it.
- How to add a guideline, an asset type or animations: [`CONTRIBUTING.md`](CONTRIBUTING.md).
