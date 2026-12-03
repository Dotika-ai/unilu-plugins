---
name: 3d-scene
description: Builds an interactive three.js scene (campus map, building, product, data in 3D) that looks art-directed, not like a tutorial. Use when someone asks for a 3D map, a living campus, a 3D model viewer, a digital twin or "something in 3D".
---

# 3d-scene

3D impresses only when it looks lit and composed. Default three.js scenes look cheap because of flat lighting, no tone mapping, no atmosphere and a camera too close. This skill fixes those five things first, then adds life.

## Stack

- three.js (pin a version, e.g. 0.170), OrbitControls, EffectComposer + UnrealBloomPass + OutputPass.
- Bundle into one HTML file (esbuild IIFE inlined) so it opens offline in a meeting room.

## The five settings that make it look expensive

1. `renderer.toneMapping = ACESFilmicToneMapping`, exposure 0.8 to 1.2.
2. One `DirectionalLight` with soft shadows (`PCFSoftShadowMap`, 2048 map, tight shadow camera) + one `HemisphereLight`. The sun lights the faces the camera sees (put it on the camera side).
3. Fog matched to the background colour. Far plane of the fog well beyond the hero objects.
4. Camera: narrow FOV (35 to 40), placed far enough that the whole subject fits with air around it, slight top-down angle. Damping on, auto-rotate slowly when idle, polar angle clamped so you never see under the ground.
5. Bloom with a high threshold (~0.88), strength driven by the scene (low by day, higher at night). If faces turn white, the threshold is too low or the emissive is too strong.

## Making it alive

- **Time of day**: one `hour` value drives sun angle, sun colour, sky and fog colour, exposure, window emissive and bloom. Expose it as a scrubber with a timelapse button.
- **Windows**: canvas textures. A `map` with dark glass on the facade colour (visible by day) and an `emissiveMap` with random lit windows (visible by night). Size the window grid to the building size.
- **Flows**: `CatmullRomCurve3` paths between places; a few thousand `Points` (additive, soft round sprite) travelling along them; how many are active follows a density curve over the day.
- **Landmarks get the light**: the iconic object (here the blast furnaces) gets its own uplight and a little emissive at night.
- **Labels**: HTML pills projected each frame from 3D positions (crisp text, real CSS), with a thin leader line.
- **Interaction**: raycast hover (cursor + highlight + label colour), click flies the camera with an ease-out over ~1.6s and opens a side panel with live numbers.
- **The story button**: one call to action that does something spectacular and useful (route me to my next class: an animated dashed tube with a shader, a bouncing pin and a pulsing ring).

## Honesty

Stylised geometry is fine; say it on screen ("stylised, not to scale"). Any number that is not real data is labelled demo data.

## Checks

- Screenshot at morning, noon, dusk and night: each one must look intentional.
- No z-fighting on the ground (offset plazas by 0.02).
- Under 2 seconds to first frame; pixel ratio capped at 2.
- Keyboard and reduced-motion users can still read the panel.

## Reference

`05-campus-3d.html` (Campus Belval, live).
