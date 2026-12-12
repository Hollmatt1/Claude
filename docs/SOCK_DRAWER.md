# Modular sock drawer dividers (A1 mini)

Every piece lifts out and goes back in a new arrangement. Nothing is glued
or screwed to the drawer.

**Layout A**: three sections, the odds-and-ends section split with a cross wall and tray.

![layout A](sock_modular_a_hero.png)
![layout A, top](sock_modular_a_top.png)

**Layout B**: the same kit rearranged into five lanes with cross walls and two trays.

![layout B](sock_modular_b_hero.png)
![layout B, top](sock_modular_b_top.png)

## How it fits together

- **Rails** (white combs) lie against the back and front of the drawer, with a
  notch every 40 mm.
- **Long walls** run back to front and drop into a notch at each end. Each wall
  is three segments joined by orange **joint clips** that slide down over the
  seams.
- **Cross walls** (blue) have a fork on the end that slides down over a long
  wall **anywhere along it**, so they move forward and back freely.
  - `cross_bridge_Np`: fork on both ends; spans a lane N notches wide.
  - `cross_side_Np`: fork on one end, plain on the other; spans from the
    drawer's side to the wall N notches in.
- **Trays** are open bins that drop into a lane (`tray_LxD`: L notches wide,
  D × 40 mm deep).
- **Sachet clip** hooks over the top of any wall.

Lanes are always a whole number of notches wide, so the cross walls and trays
fit wherever the long walls go.

## Parts (suggested starter kit)

| Part | Qty | Notes |
|---|---|---|
| `rail_a_140mm` | 4 | end pieces, back and front |
| `rail_b_160mm` | 6 | middle pieces |
| `wall_segment_end` | 6–8 | 2 per long wall (turn one round) |
| `wall_segment_mid` | 3–4 | 1 per long wall |
| `joint_clip` | 6–8 | 2 per long wall |
| `cross_bridge_2p / 3p / 4p` | 2 each | |
| `cross_side_1p … 4p` | 1 each | |
| `tray_2x3 / 3x3 / 4x3` | 1 each | |
| `sachet_clip` | 2 | optional |

Quantities are for three long walls; layout B uses four. Print everything
upright as exported, without supports.

## Your drawer

The defaults (760 x 400 x 130 mm, scalloped front 95 mm at its lowest) are
estimates from a photo. Measure the inside and regenerate:

```
python3 src/sock_dividers.py --width W --depth D --height H --front-min F
```

The rail pieces, wall segment length and side cross walls follow the drawer
size. Every part is kept at least 5 mm below the lowest point of the wavy
front: if `--front-min` is low, the walls and cross walls shrink to fit, and
the script checks each part before writing it.

Renders: `cd tools/sock_render && npm install && python3 -m http.server 8765 &`
then, from the repo root, `python3 tools/sock_render/export.py a tools/sock_render/scene_a.json`
(and `b`), and `node tools/sock_render/shot.js docs`.
