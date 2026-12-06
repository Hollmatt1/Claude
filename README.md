# Manga Cargo Cube — A1 mini

A **true 264 mm cube** — same on every axis — printed in 16 parts that lock
together with no glue, no screws and no supports.

The cube is **solid but for one book pocket**: a single wide slot milled into
the block, opening on the front face. Ten volumes slide in pressed together,
snug on all four sides, standing 3 mm proud so you can grip a spine. No
dividers, so nothing draws a line across the front. No open bay, no lid to
lift.

The exterior copies **crate C** from the reference art, in two tones you get
from ordinary single-colour prints:

- The **whole cap tier is the light lid**, so the tier split and the colour
  split are the same line — print the four `cap_*` parts in cream.
- The **corner posts are separate slide-on covers**, so they are cream too and
  run the full height of the body, as on the reference. Each drops over its
  rebated corner and is then trapped by the cap landing on it.
- The **body** is yellow: four `base_*` octants carrying the recessed field
  panels, each with a latch plate, a wide louver recess and small label
  placards.

The posts go **46 mm deep on the side faces** and 31 mm on the front. Only the
front is capped by the pocket, and only the front needed to be.

![preview](docs/cube_preview.png)

```
python3 -m pip install -r requirements.txt
python3 src/manga_cube.py --out stl          # writes all 16 STLs (12 structural parts + 4 post covers)
make check                                    # install deps, build STLs, run every check
PYTHONPATH=src python3 src/render_cube.py --out docs
```

## Why 12 parts

A 216 mm cube has no piece that fits the A1 mini's 180 mm plate whole. Any
2-way split of a cube over 180 mm leaves at least one piece carrying a
full-width cross-section, and the largest square that fits inside a 180 mm cube
is only ~191 mm — so **all three axes have to be split**. 2 × 2 × 2 is the
coarsest split that works: eight 108 mm octants, plus four spline keys.

264 mm is set by capacity, not by the book: ten spines pressed together are
202 mm across, and the pocket needs a solid margin either side wide enough to
carry the cap's dovetail channels. At 224 mm that margin falls to 11 mm and the
lock has nowhere to live.

## What the pocket still costs

The front face is mostly pocket — ten volumes are 202 mm of a 264 mm face — so
the crate styling is carried by the other three faces plus the cap and foot
bands, and the front post arms are held to 31 mm. Everything else the reference
has, this has.

## How it locks

The hard part is that **four pieces in a closed ring cannot all use the same
sliding joint** — the last one would have to slide two directions at once. So
the two tiers lock differently:

**Lower ring** — the four base octants butt together, then four dovetail
spline keys drop down the vertical seams. Each key is a *bowtie* in section,
widest at both roots and pinched at the seam, so neither octant can pull away
sideways. Once the cap is on, the keys are trapped and cannot back out.

**Cap** — each upper octant locks to the body **on its own**: set it down 8 mm
forward, lower it so two dovetail tenons drop into their pockets, then slide it
back. The channels are blind, so it stops exactly flush. Because no cap piece
depends on its neighbours, the ring-of-four problem never arises.

`verify_cube.py` proves the mechanism rather than assuming it: for every cap
octant it sweeps the descent and the slide for collisions, confirms the blind
channel stops it (43 mm³ of interference if pushed 1 mm past flush), and
confirms it cannot be lifted — 0.60 mm of play before the dovetail bites. It
also pulls a base octant sideways and checks it fouls its key.

## Assembly

1. Butt the four `base_*` octants together on a flat surface.
2. Drop `key_1`–`key_4` down the vertical seams. The lower ring is now locked
   laterally.
3. Drop each `post_*` cover down over its rebated corner.
4. For each `cap_*` octant: set it on its quarter 8 mm forward, lower it, slide
   it back until it stops. It is now locked down, and the keys and post covers
   beneath it are captive.

## Specification

| | |
| --- | --- |
| Assembled | 264 × 264 × 264 mm, true cube |
| Parts | 8 octants (176 mm base, 88 mm cap, 94 mm with tenons) + 4 post covers + 4 keys |
| Capacity | 10 volumes, pressed together in one pocket |
| Pocket | 202 × 124 × 194 mm — 2 mm slack over 10 spines, books 3 mm proud |
| Floor / ceiling | 34 / 36 mm |
| Lid line / tier split | 176 mm, two-thirds height |
| Cap lock | 8 dovetail tenons, 8 mm travel, blind channels, 0.20 mm fit |
| Material | 10183 cm³ solid across all parts |

## Printing

No supports anywhere. All relief is cut into the envelope, openings flare 45°,
and both wide recesses are narrow grooves instead, so nothing bridges more than
10 mm. `verify_cube.py` asserts this against each part in its own orientation.

- **Supports:** off · **Layer:** 0.2 mm · **Walls:** 3 · **Infill:** 10–15%
- **Orientation:** as exported. Base octants sit floor-down, cap octants are
  already flipped crown-down, keys stand on end.
- **Filament: roughly 2.0–2.4 kg**, and a long queue of 12 large prints. This
  is the real cost of ten volumes: capacity set the cube size, and volume goes
  as the cube of it. A solid cube is mostly infill rather than plastic, so this
  sits well under the 10135 cm³ solid figure — but it is an estimate, so slice
  it for real numbers. **`N_BOOKS` is the knob**: dropping to 6 returns the
  cube to 224 mm and about 1.4 kg.

If the dovetails or keys are tight on your printer, raise `FIT`; if they
rattle, lower it. 0.20 mm per side is the starting point.

## Changing it

Everything lives in the `PARAMETERS` block of `src/manga_cube.py`.

- `N_BOOKS` — capacity, and the thing that sets `SIDE`
- `SIDE` — the cube. Below ~213 mm the book no longer fits standing
- `POST_FRONT` / `POST_SIDE`, `BASE_H`, `PLATE`, `VENT`, `PLACARD` — the
  crate C exterior. Only `POST_FRONT` is capped by the pocket
- `COVER_T` / `COVER_FIT` — the slide-on corner post covers
- `N_BOOKS`, `SLOT_*`, `BOOK_*` — the pocket and the media it is cut for
- `EDGE_CH` / `CORNER_CH`, `PANEL_R`, `EMBLEM_*`, `SEAM_Z` — the loot-box look:
  bevel size, panel corner radius, the disc plate, and the lid line
- `VOID_*` — the hidden chambers behind the slot backs
- `RELIEF_FRAME` / `_BEVEL` / `_FIELD` / `_VENT` — the four relief planes.
  `RELIEF_VENT` must stay well clear of `WALL` or the louvers cut through
- `TRAVEL`, `DT_*`, `KEY_*`, `FIT` — the locks

Four rules the code depends on:

- All exterior relief is **cut from** the envelope, never added to a smaller
  body, so no detailing can push a part past the plate.
- The seam straps sit at the full envelope **on purpose**: every split line
  lands under one, so a joint reads as a strap rather than a crack. The
  horizontal one doubles as the loot-box lid line.
- The post covers' arm bands must reach **past the edge chamfer**. The chamfer
  truncates the corner, so a band only as deep as the cover leaves the two
  arms meeting nowhere and the cover comes out as two loose pieces.
- `skin_side()` exists because `profile()` insets in Z as well as X and Y, so a
  plain `skin()` carries full-width slabs at the crown and base. Cutting with
  those shaves the ends; clipping them off in Z instead lands a cut plane on
  the inset profile's end face and detaches them into separate bodies.
- `cleanup()` drops hairline boolean debris. Meshes are exported **raw**:
  welding them to satisfy `is_watertight` turned point-pinches into real holes.
  `mesh_report()` counts boundary edges instead, which is the property that
  actually matters — all 12 parts have zero.
- The hidden chambers are **gabled, and split into strips**. A flat-roofed
  buried void is thousands of mm² of ceiling that no support could ever be
  removed from; and a 45° gable only closes over twice its own rise, so a
  chamber deeper than that is divided into strips that can each roof
  themselves. The upper chamber is short and deep and needs this.

## Assembly note

Loading is through the pocket only — the cap octants do come off individually
(slide one forward 8 mm and lift), but you never need to.

Earlier designs — a one-piece 178 mm cube, a two-part 178 × 178 × 205 mm crate,
a 216 mm open-bay cube, a six-slot version with dividers, and a 224 mm
six-volume cube — are in git history on this branch.

## Two-tone

Cream: the four `cap_*` octants and the four `post_*` covers.
Yellow: the four `base_*` octants.
The keys are hidden once assembled, so any colour.

That is the reference crate's scheme exactly, from single-colour prints — the
posts are separate parts precisely so the colour can reach them.
