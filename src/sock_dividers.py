#!/usr/bin/env python3
"""Sock drawer dividers for the A1 mini.

Two long walls run front to back and split the drawer into three zones:

    | everyday ankle socks | crew + wool socks | odds and ends |
    |        ~40 %         |       ~35 %       |     ~25 %     |

Each wall is longer than the 180 mm plate, so it prints as segments that
butt end to end. A slide-down H clip straddles every joint and holds the two
segments in line. Each segment stands on a wide T foot so the wall stays
upright under a pile of socks. Nothing is glued or screwed to the drawer.

Extras:
  tray    an open tray for the front of the odds zone (laces, sleep mask,
          small bags), with one cross wall.
  sachet  a clip that hooks over the top of a wall and holds a lavender
          sachet in a slotted cage.

The drawer front is scalloped and dips lowest near the middle, so the walls
stay below FRONT_MIN_H. The script refuses to build if they would not.

    python3 src/sock_dividers.py --out stl/sock_drawer
    python3 src/sock_dividers.py --width 760 --depth 400 --height 130 --front-min 95

The default drawer measurements are estimates from a photo. Measure yours.

Requires: numpy, manifold3d, trimesh
"""

from __future__ import annotations

import argparse
import math
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

# --------------------------------------------------------------------------
# PARAMETERS (mm)
# --------------------------------------------------------------------------

BUILD = 180.0          # A1 mini plate, every axis
PLATE_MARGIN = 5.0     # keep parts this far inside the plate

# Drawer interior (estimated from a photo; override on the command line).
DRAWER_W = 760.0       # left to right
DRAWER_D = 400.0       # back to front
DRAWER_H = 130.0       # floor to the top of the side walls
FRONT_MIN_H = 95.0     # floor to the lowest point of the scalloped front

# Where the two walls sit, as a fraction of drawer width from the left.
SPLITS = (0.40, 0.75)

# Wall
WALL_T = 3.0           # wall thickness
WALL_H = 80.0          # overall height, foot included
END_GAP = 1.0          # gap left at back and front so the wall drops in
FOOT_W = 34.0          # width of the T foot
FOOT_T = 2.4           # thickness of the foot
GUSSET = 6.0           # fillet-like ribs where the wall meets the foot

# Joint clip
CLIP_L = 36.0          # along the wall
CLIP_SKIN = 1.8        # each cheek
CLIP_FIT = 0.35        # total clearance across the wall
CLIP_TOP = 2.4         # closed top
CLIP_DROP = 6.0        # clip stops this far above the foot

# Tray (front of the odds zone)
TRAY_W = 150.0
TRAY_D = 120.0
TRAY_H = 40.0
TRAY_WALL = 2.0
TRAY_FLOOR = 1.6

# Sachet clip
SACHET_W = 50.0
SACHET_D = 32.0
SACHET_H = 55.0
SACHET_SKIN = 1.8
SLOT_W = 3.0


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def box(x0, y0, z0, x1, y1, z1) -> Manifold:
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def to_trimesh(m: Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    verts = np.asarray(mesh.vert_properties)[:, :3]
    faces = np.asarray(mesh.tri_verts)
    return trimesh.Trimesh(verts, faces, process=True)


def wall_layout(width: float, splits=SPLITS) -> list[float]:
    """Centre line x of each wall."""
    return [width * s for s in splits]


def segment_lengths(total: float) -> list[float]:
    """Split one wall into equal segments that each fit the plate."""
    usable = BUILD - 2 * PLATE_MARGIN
    n = math.ceil(total / usable)
    return [total / n] * n


# --------------------------------------------------------------------------
# parts
# --------------------------------------------------------------------------

def wall_segment(length: float) -> Manifold:
    """One wall segment, printed upright on its foot.

    Local frame: wall runs along +Y from 0 to length, centred on x = 0,
    foot on z = 0.
    """
    half = WALL_T / 2
    wall = box(-half, 0, 0, half, length, WALL_H)
    foot = box(-FOOT_W / 2, 0, 0, FOOT_W / 2, length, FOOT_T)

    # Triangular gussets every ~40 mm, both sides, stiffen the wall root.
    gussets = []
    # Keep the gussets clear of the joint clips at both ends.
    lo = CLIP_L / 2 + 4
    hi = length - CLIP_L / 2 - 4
    n = max(2, round((hi - lo) / 40) + 1)
    for i in range(n):
        y = lo + i * (hi - lo) / (n - 1)
        for side in (-1, 1):
            # triangle in XZ, extruded 2 mm along Y
            pts = [
                (side * half, FOOT_T),
                (side * (half + GUSSET), FOOT_T),
                (side * half, FOOT_T + GUSSET * 1.6),
            ]
            if side < 0:          # keep the outline counter-clockwise
                pts.reverse()
            tri = CrossSection([pts])
            g = tri.extrude(2.0)  # along +Z, in the triangle's XY
            # map (x, y, z) -> (x, z, y): rotate the extrusion so it lies in XZ
            g = g.rotate([90, 0, 0]).translate([0, y + 1.0, 0])
            gussets.append(g)

    part = wall + foot
    for g in gussets:
        part = part + g
    return part


def joint_clip() -> Manifold:
    """H clip that slides down over a butt joint. Printed closed side down."""
    gap = WALL_T + CLIP_FIT
    outer = gap + 2 * CLIP_SKIN
    height = WALL_H - FOOT_T - CLIP_DROP
    body = box(-outer / 2, 0, 0, outer / 2, CLIP_L, height)
    slot = box(-gap / 2, -1, CLIP_TOP, gap / 2, CLIP_L + 1, height + 1)
    return body - slot


def tray() -> Manifold:
    outer = box(0, 0, 0, TRAY_W, TRAY_D, TRAY_H)
    inner = box(TRAY_WALL, TRAY_WALL, TRAY_FLOOR,
                TRAY_W - TRAY_WALL, TRAY_D - TRAY_WALL, TRAY_H + 1)
    t = outer - inner
    # one cross wall: small front pocket, bigger back pocket
    y = TRAY_D * 0.4
    t = t + box(TRAY_WALL, y - TRAY_WALL / 2, 0,
                TRAY_W - TRAY_WALL, y + TRAY_WALL / 2, TRAY_H * 0.75)
    # finger scoop in the front wall
    scoop = Manifold.cylinder(TRAY_WALL * 4, 22, 22, 48).rotate([-90, 0, 0])
    scoop = scoop.translate([TRAY_W / 2, -TRAY_WALL, TRAY_H])
    return t - scoop


def sachet_clip() -> Manifold:
    """Slotted cage with a hook that drops over a wall top.

    Printed upright, hook on top. The hook's slot is open downward, which
    prints as a bridge across WALL_T + fit (about 3.4 mm): fine unsupported.
    """
    s = SACHET_SKIN
    cage = box(0, 0, 0, SACHET_W, SACHET_D, SACHET_H)
    cage = cage - box(s, s, s, SACHET_W - s, SACHET_D - s, SACHET_H + 1)
    # vertical vent slots on the two long faces
    n = int((SACHET_W - 2 * 6) // (SLOT_W * 2))
    for i in range(n):
        x = 6 + i * SLOT_W * 2 + SLOT_W / 2
        cage = cage - box(x, -1, 8, x + SLOT_W, SACHET_D + 1, SACHET_H - 8)
    # hook: back plate rises above the cage, then a lip folds over the wall
    gap = WALL_T + CLIP_FIT
    hook_h = 22.0
    plate = box(0, SACHET_D - s, SACHET_H, SACHET_W, SACHET_D, SACHET_H + hook_h)
    top = box(0, SACHET_D - s, SACHET_H + hook_h - s,
              SACHET_W, SACHET_D + gap + s, SACHET_H + hook_h)
    lip = box(0, SACHET_D + gap, SACHET_H + hook_h - 14,
              SACHET_W, SACHET_D + gap + s, SACHET_H + hook_h)
    return cage + plate + top + lip


# --------------------------------------------------------------------------
# build
# --------------------------------------------------------------------------

def check_drawer(width, depth, height, front_min):
    if WALL_H > front_min - 5:
        raise SystemExit(
            f"walls ({WALL_H:.0f} mm) would catch the scalloped front "
            f"({front_min:.0f} mm low point): lower WALL_H")
    if WALL_H > height - 5:
        raise SystemExit("walls taller than the drawer")
    xs = wall_layout(width)
    zone3 = width - xs[-1] - WALL_T / 2
    if TRAY_W > zone3 - 4:
        raise SystemExit(f"tray ({TRAY_W:.0f}) wider than the odds zone ({zone3:.0f})")


def build(width=DRAWER_W, depth=DRAWER_D, height=DRAWER_H, front_min=FRONT_MIN_H):
    """Return ([(name, manifold, qty)], segment lengths)."""
    check_drawer(width, depth, height, front_min)
    segs = segment_lengths(depth - 2 * END_GAP)
    walls = len(SPLITS)
    parts = [
        ("wall_segment", wall_segment(segs[0]), len(segs) * walls),
        ("joint_clip", joint_clip(), (len(segs) - 1) * walls),
        ("odds_tray", tray(), 1),
        ("sachet_clip", sachet_clip(), 2),
    ]
    return parts, segs


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="stl/sock_drawer")
    ap.add_argument("--width", type=float, default=DRAWER_W)
    ap.add_argument("--depth", type=float, default=DRAWER_D)
    ap.add_argument("--height", type=float, default=DRAWER_H)
    ap.add_argument("--front-min", type=float, default=FRONT_MIN_H)
    a = ap.parse_args()

    parts, segs = build(a.width, a.depth, a.height, a.front_min)
    os.makedirs(a.out, exist_ok=True)
    for name, m, qty in parts:
        path = os.path.join(a.out, f"{name}.stl")
        to_trimesh(m).export(path)
        print(f"{path}  x{qty}")

    xs = wall_layout(a.width)
    print(f"\nwall centres from the left side: {', '.join(f'{x:.0f} mm' for x in xs)}")
    print(f"each wall: {len(segs)} segments of {segs[0]:.1f} mm joined by "
          f"{len(segs) - 1} clips")


if __name__ == "__main__":
    main()
