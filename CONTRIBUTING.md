# Contributing

The kit is plain files: Markdown, SVG, CSS, JSON, and a few Python scripts. Nothing to install to use or check it; only redrawing the guideline pictures needs Chrome and Pillow. Each kind of thing has one folder and one rule for adding to it, so it can grow without being reorganised.

## Before you open a pull request

```bash
python3 scripts/build_tokens.py --check
```

```bash
python3 scripts/check_links.py
```

```bash
python3 scripts/site/build_site.py
```

CI runs all three. The last one builds the site into `_site/` and fails if a page links to a file that is not there; serve it with `python3 -m http.server -d _site 4311` to see your change as a visitor will. Then:

- Add a line to [`llms.txt`](llms.txt) for every new file an AI should know about.
- Add a line to [`CHANGELOG.md`](CHANGELOG.md).
- If you changed a value, change the guideline that states it in the same pull request.

## Names

`lawallet-<asset>-<variant>.<ext>`: lowercase, hyphens, no spaces, no version numbers (versions live in git). Campaign output is named `lw_<channel>_<format>_<topic>_<yyyymmdd>_v<n>.<ext>` and does not belong in this repository.

## How to add

| To add | Do this |
| --- | --- |
| A value (colour, size, duration) | Add it to `tokens/lawallet.tokens.json`, run `python3 scripts/build_tokens.py`, document it in the guideline it belongs to |
| A token output format (Android XML, Swift, SCSS, Figma variables) | Add one function to `scripts/build_tokens.py` and one entry in its `OUTPUTS` |
| A guideline | A new page in `guidelines/`, following [`guidelines/README.md`](guidelines/README.md) |
| A guideline picture, or a change to one | Edit or add its function in `scripts/artwork/build_artwork.py`, run `python3 scripts/artwork/build_artwork.py <name>`, commit the WebP it writes |
| A logo version | SVG with outlined shapes in `logo/svg/`, then PNG and PDF from it, a row in [`logo/README.md`](logo/README.md) and in [`guidelines/logo.md`](guidelines/logo.md). New versions need the maintainers' agreement |
| A symbol | `symbols/svg/lawallet-symbol-<name>.svg`, 100 × 100 grid, one solid shape, `fill="currentColor"`. Copy it into the sprite inside `social/template.html`. Add it to [`guidelines/symbols-and-icons.md`](guidelines/symbols-and-icons.md) |
| An icon | From Lucide first. Otherwise `icons/svg/lawallet-icon-<name>.svg` on the 24 grid with a 2 px stroke, plus a `<symbol>` in `icons/sprite.svg` |
| A component | Its styles in `components/components.css` using tokens only, a live example with every state in `components/index.html`, a row in [`components/README.md`](components/README.md) |
| A social format | An entry in `FORMATS` in `social/template.html` and a line in the `case` of `social/render.sh`, a rendered example, a row in [`guidelines/social-media.md`](guidelines/social-media.md) |
| A new kind of social post | A new template file in `social/` next to `template.html`, taking the same parameters where they apply |
| An example | One self-contained HTML file in `examples/` that loads only `tokens/tokens.css`, `components/components.css` and files from the kit |
| Animations | A `motion/` folder at the root, as described under *Adding animations* in [`guidelines/motion.md`](guidelines/motion.md) |
| A new kind of asset (sound, 3D, video end cards, a Figma library) | A new top-level folder named for the asset, with a `README.md` that lists its files, a guideline page for its rules, and a row in the main [`README.md`](README.md). Its README becomes a page of the site on its own; give it a place in `navigation()` in `scripts/site/build_site.py` |
| A page of the site | Nothing: the site is built from the files above. Change the file, not the site. Its frame and its look are `scripts/site/build_site.py`, `site.css` and `site.js` |
| A translation of the guidelines | `guidelines/<language code>/` mirroring the English file names. English stays the source |

## Writing guidelines

- Rules, in the present tense: "The logo sits top left", not "we decided to put the logo top left".
- One status under each title: **final**, **carried**, **measured** or **open**. Never write a rule the maintainers have not decided; write **open** and say what is missing.
- Give the number. "Tight tracking" is not a rule; "−4%" is.
- Pictures are WebP on Night, drawn by `scripts/artwork/build_artwork.py`, with alt text that says what the picture shows.

## Versions

Semantic versioning in `package.json` and the changelog. Removing or renaming a token, a file or a rule is a major version: other projects import these paths.

## Decisions

Changes to the logo, the palette, the typefaces and [`TRADEMARKS.md`](TRADEMARKS.md) are decided by the LaWallet maintainers. Open an issue first.
