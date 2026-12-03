---
name: art-direction
description: Sets a real art direction before any screen, page or design system is generated. Use first whenever someone asks for a design, a mockup, a landing page, a design system or to "make it beautiful / more modern", and before impeccable, prototype or Claude Design builds anything.
---

# art-direction

"Make it more beautiful" is not a brief. A model asked for beauty with no direction averages everything it has seen and returns the generic answer: Inter, a purple gradient, rounded cards everywhere. This skill replaces that request with a direction the room can choose and defend.

Run it before generating anything. It takes 5 minutes and it decides whether the result is forgettable or memorable.

## Step 1 · Who is it for (2 questions max)

Ask, one at a time, only what is missing from the PRD:
1. Who opens this, where, in which state of mind? (Example: a student on the tram, 08:05, late, one hand.)
2. What must they feel in the first 3 seconds? One word. (Calm, proud, in control, curious...)

Write the answer as a persona line: `Léa, 2nd year Bachelor, checks her phone between two trains, wants to feel in control.`

## Step 2 · Three directions that genuinely disagree

Propose exactly three directions. They must differ on at least four of these six axes, otherwise they are one direction in three colours:

| Axis | What to decide |
|---|---|
| Type pairing | A display face with character + a workhorse text face. Name real fonts. |
| Palette | 1 ground, 1 ink, 1 signature accent, 1 alert. Hex values. |
| Density & grid | Editorial airy / dashboard dense / poster bold |
| Shape language | Sharp, soft, pill, cut corners |
| Motion signature | Springy and playful / calm crossfades / snappy and precise |
| Reference world | Two or three real products or publications to look at (not to copy) |

Give each direction a name and a one-line promise. Example set used for the Student App:

- **Night Editorial** · Instrument Serif + Geist, ink #07080C, paper #F3F1EA, signal blue #3D6BFF, coral alert #FF5A36. Big serif headlines, mono data, grain, glow. Promise: *a university that feels like a magazine, not a portal.*
- **Swiss Signal** · Geist only, strict 12-col grid, white ground, one red, numbers huge. Promise: *the timetable as clear as a train departure board.*
- **Campus Pop** · Bricolage Grotesque 800, lime #D7FF3A, coral, violet, stickers and blobs. Promise: *the app students screenshot and share.*

Render the three as a side-by-side board (same screen, three directions) with the prototype skill or a single HTML page. Let the room vote. The chosen one is written into DESIGN.md before any other skill runs.

## Step 3 · The anti-generic list (always applies)

Refuse these unless the brand requires them, and say why when you refuse:
- Inter, Roboto, Arial or the system font as the only typeface
- Purple-to-blue gradients, glassmorphism everywhere, gradient text on body copy
- Every block inside a rounded card with a 1px grey border
- Emoji as icons, stock illustrations of people at laptops
- Centred hero + three feature cards + testimonial carousel
- Grey text below 4.5:1 contrast to look "subtle"
- Bootstrap blue (#0D6EFD) as the accent: borderline contrast on white (flagged by the audit on 25.11) and it screams default

## Step 4 · Craft rules that make it look expensive

- **Type scale with contrast**: display at least 4x body size. Tight tracking on large serif (-0.03em), loose tracking on small mono labels (+0.12em, uppercase).
- **One signature move per screen**: a giant number, a serif italic word in the accent, a live element. Not five.
- **Real content**: real course names, real room codes, real numbers. Lorem ipsum hides layout problems. Mark demo data as demo data on the page.
- **Data in mono**: times, rooms, balances and IDs in a monospace face, tabular figures.
- **Depth from light, not borders**: one soft shadow or a glow, no outlines on everything.
- **Motion has a job**: every animation tells what changed, where to look or what to do next. If it has no job, remove it.
- **Dark and light both designed**, never inverted automatically.

## Step 5 · Hand-off

Write into DESIGN.md: persona line, chosen direction (all six axes), anti-generic list, signature move. Then call the next skill (impeccable, dotika-design:landing-page, dotika-design:mobile-prototype, dotika-design:3d-scene). Every next skill reads DESIGN.md first.

## Output format

1. Persona line
2. Three directions in a table (six axes + promise)
3. A rendered comparison board
4. After the vote: the DESIGN.md block
