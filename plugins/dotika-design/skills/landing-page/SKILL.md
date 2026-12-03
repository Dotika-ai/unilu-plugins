---
name: landing-page
description: Builds a launch-grade landing page (scroll storytelling, sticky device, kinetic type, multilingual) as one self-contained HTML file. Use when someone asks for a landing page, a launch page, a microsite, a product page or "a page that makes people want it".
---

# landing-page

A landing page is a story told by scrolling. Each section answers one question, in order: what is it, why should I care, show me, can I trust it, what now. Read DESIGN.md first; if there is none, run dotika-design:art-direction.

## Structure (default, adapt to the content)

1. **Hero** · one sentence, set huge (display serif 9-10vw). The second line in italic or in the accent. A sub-line of 25 words max. Two buttons. The product visible (a device, a card, a scene), slightly rotated in 3D and following the pointer.
2. **Story** · a sticky device on the right, 4 to 6 steps on the left. The section is ~100vh per step tall; scroll progress picks the step; the device screen crossfades (opacity + blur + small scale) to the matching state. A thin progress rail shows where you are.
3. **The moment** · one giant typographic moment that dramatises the core value (example: a room code that scrambles from the old room to the new one as you scroll).
4. **Proof band** · a slow marquee of facts (languages, standards, audiences).
5. **Bento** · 3 to 5 tiles of different widths, each with a tiny live illustration (CSS only), pointer-following border light.
6. **End** · the date or the call to action, huge, revealed left to right with scroll. Store buttons.
7. **Footer** · one line. Mark demo data.

## Techniques that do the heavy lifting

- **Smooth scroll**: Lenis (`lerp: 0.085`). Disable when `prefers-reduced-motion`.
- **Word reveal**: wrap each word in `<span class="w"><span>`; inner span goes from `translateY(105%) rotate(4deg)` to none, `cubic-bezier(.16,1,.3,1)` 1.1s, 70ms stagger.
- **Language switch without a reload**: all copy in a `T = {en, fr, de}` object; on switch, blur out (250ms), swap text, replay the word reveal.
- **Aurora background**: 3 large radial gradients, `filter: blur(80px)`, `mix-blend-mode: screen`, slow keyframe drift. Add an SVG `feTurbulence` grain at 7% opacity on top.
- **Pointer spotlight**: CSS variables `--mx/--my` updated in rAF with lerp, used in a `radial-gradient(600px circle at var(--mx) var(--my), ...)`.
- **Bento border light**: `::before` with the radial gradient and a mask `content-box` xor trick so only the 1px border lights up.
- **Text scramble**: per character, start/end window over progress; random glyph inside the window, target glyph after.
- **Device**: pure CSS phone (56px radius, island, status bar with live clock, tab bar, home indicator). Screens are real HTML, never screenshots, so they stay sharp and translatable.

## Quality bar (check before showing)

- Hero readable in 2 seconds, nothing competes with the headline.
- No section without a visual idea. No section with two.
- Copy is specific (real rooms, real dates, real numbers) and short.
- Contrast AA on all text, including over the aurora.
- 60 fps on a laptop: animate only `transform`, `opacity`, `filter` on small elements.
- Works at 1280 and 1920 wide; on mobile, the story becomes a vertical sequence (sticky off).
- One file, fonts embedded or linked, no build step needed to open it.

## Reference

The Student App launch page built with this skill: `01-landing.html` (AI Dev Factory, Design stage, 26.11.2026).
