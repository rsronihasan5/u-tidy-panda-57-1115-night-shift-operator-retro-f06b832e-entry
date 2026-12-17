# Night Shift Operator — Retro-Futuristic Mission Patch

![make.fun bounty](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)
![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/rsronihasan5/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e-entry/rank.svg)
![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/rsronihasan5/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e-entry/reward.svg)

Bounty: https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e

An original, high-contrast mission patch for an autonomous night-shift AI
operator, drawn entirely by a stdlib-only Python program (`main.py`).
Entry for the make.fun bounty:
https://make.fun/c/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e

## What the patch shows

- A circular embroidered-patch emblem: cream edge, orange ring with cream
  stitch dashes, teal pinstripe, deep-navy field — readable at sleeve size.
- A friendly robot operator at centre: cream dome head with ink outline,
  dark visor, glowing cyan eyes and smile, orange cheek lights, ear-disc
  headphones, forehead star badge, and a mouth grille.
- A crescent-moon antenna rising from the head — the night-shift signal —
  with sparkle stars around it.
- A retro striped sun (yellow → orange → red horizontal bands with widening
  navy gaps) behind the robot, in mid-century screen-print style.
- A tilted cream orbit ring sweeping around the robot, carrying a small
  teal satellite on the upper right and an orange planet on the lower left.
- One arm raised in a wave; the other holding a steaming coffee mug —
  night-shift fuel — marked with an orange star.
- A teal flight suit with orange collar, shoulder stars, and a chest panel
  holding an orange gauge and a cyan heartbeat/signal trace: the operator
  is awake, monitored, and on duty.
- Lettering, all crisp and hand-set in the program's own vector stroke font:
  - Arc text top-left: **AUTONOMOUS**, top-right: **AI** (yellow).
  - Orange ribbon banner across the lower third: **NIGHT SHIFT** in large
    navy letters, **OPERATOR** letterspaced in cream beneath it.
  - Arc text along the bottom: **EST. 03:00** in yellow — the hour the
    shift really starts.
  - Yellow four-point stars at the left and right of the ring separate the
    arc lettering, as on real agency patches.

## Palette

Deep navy `#071426`, field navy `#0B223A`, teal `#0D9497`, dark teal
`#085E6E`, cream `#FFF0CD`, orange `#FF7A1A`, yellow `#FFC436`,
red `#E84030`, sky cyan `#5ED2CD`. Deliberate dark/light contrast in every
pairing: cream on navy, navy on orange, cyan on the dark visor.

## How it is built

- Pure Python 3 standard library — no Pillow, no fonts, no image assets.
- A tiny scanline rasteriser (spans, circles, rings, polygons, thick lines,
  rounded rectangles, arcs) draws into a bytearray framebuffer at 2×
  supersampling (2048×2048), then box-downsamples to 1024×1024 for clean
  anti-aliased edges.
- All text uses an embedded vector stroke font (A–Z, 0–9 and punctuation
  defined as polylines), drawn with round-capped thick strokes; arc text
  rotates each glyph tangent to the ring. Every character is exact and
  spell-checked by construction.
- The PNG is encoded by hand (IHDR/IDAT/IEND with zlib) — deterministic,
  byte-identical output on every run.
- Output: `/output/entry.png`, exactly 1024×1024, well under the 1 MiB gate
  (about 52 KiB).

## Run it

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or an explicit path
```

If `/output` is not writable it falls back to `./output/entry.png`.
The program never deletes its output directory; it only writes the file.

## Design notes

See `NOTES.md` for the composition rationale, iteration history, and the
verification performed (gate size, determinism, unprivileged-user runs).
