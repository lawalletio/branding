# Motion

> Status: control timing is **final** (it is what [`components/`](../components/README.md) runs on). Principles, app moments and video rules are **carried** from the v2 manual. Animation files are **open**: none ship yet; this page says where they go.

Lightning is fast, so the interface is too. Motion confirms what just happened and then gets out of the way.

## Principles

1. **Fast in, faster out.** Things arrive in 200 to 300 ms and leave in half that. Nobody waits on an exit.
2. **Light, then content.** The backdrop light moves first and slowly; content follows quickly on top of it.
3. **Money gets a moment.** Only payments earn a long animation, a haptic and a sound. Everything else is quiet.
4. **Springs for touch.** What the finger drives (toggles, sheets, the swipe knob) moves on a spring. What the system drives uses curves.

## Tokens

| Duration | Value | Token | Use |
| --- | --- | --- | --- |
| press | 80 ms | `--lw-duration-press` | Press feedback |
| in | 140 ms | `--lw-duration-in` | Hover, focus and colour changes on controls |
| fast | 200 ms | `--lw-duration-fast` | Enter fades, toggles, closing overlays |
| base | 300 ms | `--lw-duration-base` | Screen transitions, tone changes, sheets |
| slow | 600 ms | `--lw-duration-slow` | Home intro, staggered lists |
| reveal | 1000 ms | `--lw-duration-reveal` | Web scroll reveals and count-ups only |

| Curve | Value | Token | Use |
| --- | --- | --- | --- |
| ui | `cubic-bezier(.2, .7, .3, 1)` | `--lw-ease-ui` | Controls: hover, focus, colour |
| pop | `cubic-bezier(.3, 1.3, .5, 1)` | `--lw-ease-pop` | Overlays and toasts arriving, with a small overshoot |
| out | `cubic-bezier(.33, 1, .68, 1)` | `--lw-ease-out` | Entering. Fast start, soft landing |
| in | `cubic-bezier(.4, 0, 1, 1)` | `--lw-ease-in` | Leaving |
| in-out | `cubic-bezier(.65, 0, .35, 1)` | `--lw-ease-in-out` | Moving from A to B on screen, loops |

Springs (app): touch, damping 0.82 to 0.86, stiffness 360 to 380. Pop (dialogs, from scale 0.86), damping 0.72, stiffness 520.

## Rules

- Animate **opacity and transform only**. Never layout, blur radius or shadows.
- **Distances are short**: screens slide a tenth of the width, content rises 24 dp. Nothing flies across the screen.
- **Stagger** lists by 70 to 80 ms per item, five items at most; the rest appear together.
- Linear easing is for progress bars and shimmer only.

## Controls

**final.**

| State | Motion |
| --- | --- |
| Hover | +12% light and a soft shadow, 140 ms, `ui`. The control stays in place |
| Press | −18% light, scale 96%, inner shadow, 80 ms |
| Loading | A spinner replaces the icon; the control is disabled until it finishes |
| Toast | Slides down from the top on `pop`, leaves after 3 s |
| Dialog · drawer · sheet | The dialog pops, the drawer rises from the bottom, the sheet slides in from the right. Each plays the reverse on close |
| Copied | The address chip confirms for 1.5 s |

## Signature moments

| Moment | What happens | Timing |
| --- | --- | --- |
| Screen change | The old screen fades out; the new one fades in while sliding in from 10% of the width | out 90 ms · in 210 ms after 90 ms · slide 280 ms, `out` |
| Home intro | Balance, toggle and activity rise 24 dp and fade in, one after another | 560 ms each, 80 ms apart |
| Balance odometer | Digits roll to the new value. Tabular figures keep the width still | 1100 ms on first load |
| Page swipe | Onchain, Lightning and dollar pages cross-fade their dome and watermark with the finger | Follows the gesture, settles on a spring |
| New transaction | The row slides in and glows in its direction colour | 1800 ms glow, then rest |
| Swipe to pay | The label shimmers; the knob follows the thumb; at 90% it locks, a haptic fires and the label becomes "Paying..." | Shimmer loop 2200 ms |
| Payment received | A notice pill drops in, the chime plays, a haptic fires | Chime 340 ms, 880 → 1320 Hz |
| Wallet deck | Tap a card to make it primary: it lights in the page tone and the others step back to 70%. Swipe down fans the cards out | |

On the web: scroll reveals fade in while rising 24 px over 700 to 1000 ms, once per element. One looping effect per viewport.

## Haptics, sound, reduced motion

- **Haptics**: four events only (long press, swipe confirm, NFC card detected, address claimed). A haptic always pairs with something visible.
- **Sound**: one short chime when money arrives. It follows the system's silent mode and can be turned off. No stock whooshes.
- **Reduced motion**: when the system asks for less, slides, rises, floats, pulses and shimmer are removed and replaced by a 200 ms fade. The odometer shows the final number at once.

```css
@media (prefers-reduced-motion: reduce) {
  * { animation: none !important; transition-duration: 1ms !important; }
}
```

## Video and animated posts

- Open on the product or the message, not on the logo. The first second decides the scroll.
- End card: the centred logo on the page's tone backdrop, held for 1.5 s, with the URL in mono below. The logo fades in over 300 ms.
- Headlines enter per line: rise 4% of the canvas height and fade, 300 ms each, 80 ms apart.
- Screen recordings are real captures at 60 fps, sped up no more than 1.5 ×. Show the swipe and the confirmation in full.
- Captions burned in, Geist 600 at 4.4% of the short side, inside the platform safe zone. Videos must read with the sound off.
- Export: MP4 H.264, 30 fps (60 for screen recordings), under 60 s for feeds. MP4 over GIF. Loop cleanly.

## Adding animations

**open.** No animation files ship in this kit yet. When the first one does:

1. Create a `motion/` folder at the root, next to `logo/` and `symbols/`, with a `README.md` listing each animation.
2. One folder per animation: `motion/<name>/` holding the source (Lottie JSON, Rive, or the HTML/CSS that plays it), a rendered `preview.mp4` or `.webp`, and a still.
3. Name files `lawallet-motion-<name>.<ext>`.
4. Every animation states its duration and curve using the tokens above, plays once unless it is a loader, and has a reduced-motion version (usually its last frame).
5. Add new durations or curves to [`tokens/lawallet.tokens.json`](../tokens/lawallet.tokens.json), never as numbers in the file.
6. Add the animation to this page and to [`llms.txt`](../llms.txt).

Expected first: the logo reveal, the payment-received moment, the scan button, a loader.
