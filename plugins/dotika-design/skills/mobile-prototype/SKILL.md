---
name: mobile-prototype
description: Builds a native-feeling mobile prototype in HTML (iPhone frame, Dynamic Island, Live Activities, Wallet cards, stories, shared-element transitions, real spring physics). Use when someone wants to see how a mobile feature will feel, not only look, or asks for an app prototype, a motion study or a phone mockup.
---

# mobile-prototype

A static phone screenshot sells nothing. What makes people say "I want this" is how it moves: the island that grows, the card that becomes the screen, the foil that catches the light. This skill builds that, in one HTML file, with the motion written down so developers can reproduce it.

Read DESIGN.md first. Pair with Emil Kowalski's skills (animate, choreograph, review-animations) for the motion decisions.

## The device

- CSS iPhone: 390x844 screen inside a 10px bezel, outer radius 68px, screen radius 58px, scaled to fit the viewport height.
- Status bar with the live clock, Dynamic Island 126x37 at top 11px, home indicator.
- Wallpaper: 3 blurred animated blobs, never a flat colour.
- System font stack first (`-apple-system, SF Pro`) so it looks native on Mac and iPhone.

## Springs, not easings

Use Apple-style parameters (bounce, duration) and convert to a CSS `linear()` easing so the Web Animations API plays real springs:

```js
function spring(bounce, dur){
  const w=2*Math.PI/dur, z=1-bounce, wd=w*Math.sqrt(Math.max(1e-6,1-z*z)), N=60, T=dur*1.6, pts=[];
  for(let i=0;i<=N;i++){const t=i/N*T;pts.push(+(1-Math.exp(-z*w*t)*(Math.cos(wd*t)+(z*w/wd)*Math.sin(wd*t))).toFixed(4))}
  pts[N]=1; return {easing:`linear(${pts.join(',')})`, duration:T*1000};
}
```

Defaults: enter `bounce .2 to .3, 0.5s`; exit `bounce 0, 0.4s` (exits never bounce); content follows its container by ~90ms, from `blur(8px)` to sharp.

## Patterns ready to use

- **Dynamic Island**: idle → expanded (370x186, radius 46) → compact (214x37) keeping the one fact that matters.
- **Live Activity**: rises from the bottom edge, glass (`backdrop-filter: blur(30px) saturate(160%)`), progress track with a moving dot.
- **Shared element**: tap a card → the app screen opens with `clip-path: inset(top r bottom l round 26px)` animated to `inset(0 round 58px)`; app content staggers in. Never a cut.
- **Wallet card**: pointer or gyroscope tilt with a spring, holographic foil (`repeating-linear-gradient` rainbow, `mix-blend-mode: color-dodge`, masked by a generated guilloche SVG), glare and sparkles driven by `--px/--py`, flip on click, slide into a wallet stack.
- **Stories (Wrapped)**: 9:16 frame, progress bars, tap left/right, hold to pause, one bold palette per story, a count-up, one data visual per story, a share poster at the end.

## Always include

- A **slow-motion** toggle (0.25x via `playbackRate`) and a **replay** button: the room needs to see the motion, not guess it.
- A **reduced-motion** mode: moves become 200ms crossfades.
- A side panel that writes down each motion decision (what, why, parameters). This is the handoff to developers.
- Demo data labelled as demo data.

## References

`02-student-card.html`, `03-room-alert.html`, `04-semester-wrapped.html`.
