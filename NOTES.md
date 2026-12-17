# Notes — Night Shift Operator mission patch

## Brief, as judged

Original high-contrast retro-futuristic mission patch for an autonomous
night-shift AI operator; weighed on (1) on-subject originality,
(2) visual clarity at sleeve size, (3) composition/focal point,
(4) legibility of lettering, (5) memorable retro-futuristic style.
Gate: `/output/entry.png`, PNG/JPEG, ≤ 1 MiB, exactly 1024×1024.
Free to enter (no fee). Deadline 2026-12-20T00:01Z per the task brief.

## Concept choices

- **Format first:** a real circular embroidered patch — stitched orange
  ring, arc lettering, ribbon banner — not a poster with a slogan. The
  format itself signals "mission patch" before any detail is read.
- **One focal emblem:** the robot's cream dome + dark visor + cyan eyes is
  the highest-contrast shape in the frame and reads at thumbnail size.
- **Memorable specifics (the story beats):** crescent-moon antenna,
  striped retro sun, tilted orbit ring with satellite and planet, raised
  waving hand, steaming coffee mug, chest gauge + heartbeat trace,
  "EST. 03:00" — seven checkable details that make it this operator's
  patch and no one else's.
- **Legibility:** the two title words are the largest lettering, straight
  (not curved) on a flat orange banner: NIGHT SHIFT in navy, OPERATOR
  letterspaced cream. Arc text is secondary and never competes.
- **Palette discipline:** navy/teal/orange/cream only, plus yellow and
  cyan as accents. No gradients — flat screen-print bands suit the
  retro-futuristic brief and keep edges crisp at small size.

## Iteration history (render → view → fix, 4 rounds)

1. v1: banner text overflowed the ribbon ("NIGHT SHIFT" wider than the
   banner), OPERATOR collided with the EST arc, the crescent hid behind
   the arc lettering, and a dotted scanline overlay muddied everything.
   Removed the overlay; widened the banner; shrank title type to fit.
2. v2: sun still rendered brown — bug found: band rows were drawn only on
   even supersampled rows, so downsampling averaged colour with navy.
   Fixed to paint both rows; the sun became vivid yellow→red.
3. v3: crescent was a thin sliver (wrong arc construction). Rebuilt it as
   a true circle-minus-offset-circle crescent with solved intersection
   endpoints; split the top arc text (AUTONOMOUS / AI) to leave a gap at
   top-centre for the moon. Replaced a wrench (read as a key) with the
   coffee mug. Moved the chest panel up so the banner no longer clips
   the heartbeat trace; removed the banner frame line that struck
   through OPERATOR.
4. v4 (final): shoulder stars added, title spacing opened so OPERATOR
   clears NIGHT SHIFT's descenders. Verified by eye at full size:
   all lettering spelled correctly — AUTONOMOUS, AI, NIGHT SHIFT,
   OPERATOR, EST. 03:00.

## Technical notes

- Stdlib only: `math`, `os`, `struct`, `sys`, `zlib`, `random` (seeded,
  for the faint stars outside the patch). No external assets or fonts.
- 2× supersampling + box downsample gives smooth circles and letter
  strokes without any imaging library.
- Vector stroke font: each glyph is a list of polylines in a unit box;
  strokes are drawn as thick round-capped lines. Arc text transforms each
  glyph by rotation about its centre, tangent to the ring.
- Hand-rolled PNG encoder (filter 0 rows, zlib level 9): deterministic —
  same bytes every run, on any machine.
- The program creates the output directory if needed and never removes
  it; only `entry.png` is written.

## Verification

- Rendered and visually inspected four iterations (see above).
- Output checked: 1024×1024 PNG, ~52 KiB — inside the 1 MiB gate.
- Run as uid 65534 (nobody) on a fresh output directory and on a
  populated one: both exit 0 and produce byte-identical `entry.png`
  (sha256 recorded in the handoff).
- Text read back from the final render, letter by letter.
