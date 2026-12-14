# Accessibility

> Status: the checklist is **carried** from the v2 manual. Contrast figures are **measured** from the current tokens.

"For everyone" is in the tagline. This is the list to run before anything ships, whether it is a screen, a post or a PDF.

## See

| | Requirement |
| --- | --- |
| Text contrast | 4.5 : 1 or more. 3 : 1 for text of 24 px and up (19 px bold). Use the table in [colour](colour.md), do not eyeball it |
| UI contrast | Icons, borders of inputs and focus rings: 3 : 1 against what is behind them |
| Text on Night | White 60% or more for sentences, 50% for captions, never lower |
| Colour alone | Never the only signal. Pair it with an icon, a sign (+ / −) or a word |
| Text size | Web 14 px, app 11 sp, social 2.4% of the short side. Layouts survive 200% text scaling |
| Text in images | Repeated in the caption or the alt text |
| Glass and photos | Text over glass, a backdrop or imagery is checked at its brightest spot, not its average |

## Use

| | Requirement |
| --- | --- |
| Touch targets | 48 × 48 dp in the app, 44 × 44 px on web, never under 24 × 24 with spacing |
| Focus | Visible on every control: 2 px outline in the light step of the tone, 3 px offset. Fields: a 1.5 px line in the light tone plus a 4 px halo |
| Labels | Every icon button has an accessible name. Amounts are read with their unit ("2,100 sats received") |
| Motion | The reduced-motion setting is respected ([motion](motion.md)). Nothing flashes more than three times a second |
| Sound and haptics | Never the only confirmation. Always a visible state as well |
| Video | Captions burned in or supplied. Understandable with the sound off |
| Alt text | On every image: what it shows and why it matters, under 140 characters |
| Language | Plain words, no idioms that fail in translation. `lang` set on pages |

## Right and wrong

- Right: `↘ +2,100 sats` in green. Colour, arrow and sign all say "received".
- Wrong: `2,100` in green. Colour is the only clue, and the unit is missing.

## The tones

- All three tones and their light steps pass 4.5 : 1 as text on Night. Teal is the closest (5.3 : 1): use the light step `#4CB3B3` for small teal text.
- On a backdrop the canvas is lighter than Night under the dome. White text keeps passing; text at 50% should stay out of the brightest part.

## Open item: labels on tone fills

**open.** The primary button sets a white label on the tone. Measured:

| Fill | White label | Night label |
| --- | --- | --- |
| Lightning `#4C8DFF` | 3.2 : 1 | 6.2 : 1 |
| Tether `#009393` | 3.8 : 1 | 5.3 : 1 |
| Destructive `#EF4444` | 3.8 : 1 | 5.3 : 1 |
| Bitcoin `#F7931A` | 2.3 : 1 | 8.6 : 1 |

White passes only at large-text sizes on blue, teal and red, and does not pass on orange at any size. A Night label passes on all four. The maintainers have not chosen between a Night label on tone fills and darker fills; until they do, the components keep the white label as designed, and new work should prefer the 56 px button (larger, bolder label) on Lightning and avoid long white labels on orange.
