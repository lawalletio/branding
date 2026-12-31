# Changelog

Versions follow [semantic versioning](https://semver.org): a major version changes or removes a token, a file name or a rule; a minor version adds; a patch fixes.

## Unreleased

- Fixed: the logo was cropped at the bottom. The `viewBox` of its four versions stopped at the baseline and cut the round letters flat; it is now `552.23 × 101.7`, and the PNG and PDF files were exported again. The artwork and the file names did not change.
- The site: `scripts/site/build_site.py` turns the kit into a website with a page per guideline, galleries for the logo, tokens, symbols and posts, the components and examples running live, a page that starts from what you are making, and search. It is generated from the files of the kit and published by `.github/workflows/site.yml` on every push to `main`.
- Product posts: `social/product.html` draws a feature announcement with the screen it lives on, with one look for the Android app (phone, dome, filled round tag) and another for the backoffice (browser window, grid, outlined square tag). Twelve examples in `social/examples/`, their screens in `social/screens/`, and the rule, still open, in `guidelines/social-media.md`.
- The artwork generator: `scripts/artwork/build_artwork.py` draws the fourteen pictures in `guidelines/img/`, with its stylesheet and sprite beside it. The pictures were redrawn with it; nothing visible changed.

## 0.1.0 · 2026-12-14

First version of the kit, from the brand manual of December 2026 (the rebrand).

- Logo: the Geist 800 wordmark with the three-colour isotype, in four versions, plus isotype, app icon, avatar and favicon, as SVG, PNG and PDF.
- Tokens: colours, network tones, type, spacing, corners and motion in the W3C Design Tokens format, generated to CSS variables, Tailwind v3 and v4, JSON and an ES module.
- Thirteen symbols, the icon sprite, three custom icons.
- Components: stylesheet and live page.
- Twelve guideline pages. Foundation, voice, print and the accessibility checklist are carried from the v2 manual.
- Social template with five formats and four tones, with rendered examples.
- Examples: landing hero, wallet home.
- DESIGN.md, AGENTS.md and llms.txt for AI tools.

Replaces the v2 kit (Inter, DM Mono, the green Prism palette, the light/bold wordmark), which is retired.
