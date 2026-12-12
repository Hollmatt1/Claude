#!/usr/bin/env python3
"""Modular sock drawer dividers for the A1 mini.

Everything lifts out and goes back in a different arrangement. Nothing is
glued or screwed to the drawer.

  rails        Lie along the back and the front of the drawer. Each has a
               notch every 40 mm (the PITCH), so a long wall can stand at
               any notch.
  long walls   Run back to front and drop into a notch at each end. Each
               prints as segments joined by slide-down joint clips.
  cross walls  Run left to right. A fork on the end slides down over a long
               wall at ANY point along it, so the cross wall can be moved
               forward or back freely. "Bridge" walls fork onto a long wall
               at both ends; "side" walls fork at one end and butt against
               the drawer's side at the other.
  trays        Open bins sized to the grid, for small things.
  sachet clip  Hooks over any wall and holds a lavender sachet.

Notches sit at x = MARGIN + k * PITCH from the left, where MARGIN centres the
grid in the drawer. So a lane between two long walls is always a whole number
of pitches wide, and a bridge wall of that size fits it.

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
MAX_PART = 170.0       # longest part we allow on the plate

# Drawer interior (estimated from a photo; override on the command line).
DRAWER_W = 760.0
DRAWER_D = 400.0
DRAWER_H = 130.0
FRONT_MIN_H = 95.0     # lowest point of the scalloped front
FRONT_CLEAR = 5.0      # nothing may rise above FRONT_MIN_H - FRONT_CLEAR

PITCH = 40.0           # grid spacing of the rail notches
FIT = 0.4              # clearance for anything that slides over a wall

# Walls
WALL_T = 3.0
WALL_H_MAX = 80.0      # preferred wall height
WALL_H = WALL_H_MAX    # actual; lowered by fit_height() to clear the front
FOOT_W = 16.0          # slim foot under long walls
FOOT_T = 2.0
GUSSET = 5.0
ROOT_H = FOOT_T + GUSSET * 1.6   # top of foot + gussets; forks stay above it

# Rails
RAIL_SPINE = 3.0       # solid strip against the drawer wall
RAIL_DEPTH = 12.0      # how far a rail reaches into the drawer
RAIL_H = 18.0
RAIL_PIECE = 4         # notches per full rail piece

# Joint clip (long wall segments)
CLIP_L = 30.0
CLIP_SKIN = 1.8
CLIP_TOP = 2.4
CLIP_DROP = 5.0

# Cross wall fork
FORK_L = 22.0          # along the long wall
FORK_SKIN = 1.8
FORK_TOP = 2.4
FOOT_CLEAR = 0.6       # gap around a long wall's foot and gussets

# Trays
TRAY_H = 40.0
TRAY_WALL = 1.8
TRAY_FLOOR = 1.6
TRAY_SIZES = [(2, 3), (3, 3), (4, 3)]   # (lanes wide, pitches deep)

# Sachet clip
SACHET_W = 50.0
SACHET_D = 32.0
SACHET_H = 55.0
SACHET_SKIN = 1.8
SACHET_HOOK = 22.0
SLOT_W = 3.0

# Cross walls offered
BRIDGE_SIZES = [2, 3, 4]        # lane width in pitches
SIDE_SIZES = [1, 2, 3, 4]       # notches in from a drawer side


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


def grid_margin(width: float) -> float:
    """Distance from the left side to notch 0, centring the grid."""
    return (width - math.floor(width / PITCH) * PITCH) / 2


def notch_x(width: float, k: int) -> float:
    return grid_margin(width) + k * PITCH


def notch_count(width: float) -> int:
    """Usable notches: 1 .. n-1 (0 and n would sit on the drawer sides)."""
    return int(math.floor(width / PITCH))


def wall_length(depth: float) -> float:
    return depth - 2 * RAIL_SPINE - 2 * FIT


def segment_lengths(total: float) -> list[float]:
    n = math.ceil(total / MAX_PART)
    return [total / n] * n


# --------------------------------------------------------------------------
# parts
# --------------------------------------------------------------------------

def _gusset(y: float, side: int) -> Manifold:
    half = WALL_T / 2
    pts = [(side * half, FOOT_T), (side * (half + GUSSET), FOOT_T),
           (side * half, FOOT_T + GUSSET * 1.6)]
    if side < 0:
        pts.reverse()
    return CrossSection([pts]).extrude(2.0).rotate([90, 0, 0]).translate([0, y + 1, 0])


def wall_segment(length: float, foot_back: bool, foot_front: bool) -> Manifold:
    """Long wall segment, printed upright. Runs along +Y from 0 to length.

    Ends that drop into a rail have no foot for the last RAIL_DEPTH, so the
    wall can sit down inside the rail's notch.
    """
    half = WALL_T / 2
    part = box(-half, 0, 0, half, length, WALL_H)
    y0 = 0 if foot_back else RAIL_DEPTH + 1
    y1 = length if foot_front else length - RAIL_DEPTH - 1
    part = part + box(-FOOT_W / 2, y0, 0, FOOT_W / 2, y1, FOOT_T)
    lo, hi = y0 + CLIP_L / 2 + 4, y1 - CLIP_L / 2 - 4
    n = max(2, round((hi - lo) / 45) + 1)
    for i in range(n):
        y = lo + i * (hi - lo) / (n - 1)
        part = part + _gusset(y, 1) + _gusset(y, -1)
    return part


def joint_clip() -> Manifold:
    """Slides down over a joint between two long wall segments.
    Printed closed end down."""
    gap = WALL_T + FIT
    outer = gap + 2 * CLIP_SKIN
    height = WALL_H - FOOT_T - CLIP_DROP
    body = box(-outer / 2, 0, 0, outer / 2, CLIP_L, height)
    return body - box(-gap / 2, -1, CLIP_TOP, gap / 2, CLIP_L + 1, height + 1)


def rail(length: float, notches: list[float]) -> Manifold:
    """A comb that lies against the drawer's back or front wall.

    X runs along the drawer, Y into the drawer (spine at y = 0). Notches are
    full height, so a wall stands on the drawer floor inside one.
    """
    r = box(0, 0, 0, length, RAIL_DEPTH, RAIL_H)
    gap = WALL_T + FIT
    for x in notches:
        r = r - box(x - gap / 2, RAIL_SPINE, -1, x + gap / 2, RAIL_DEPTH + 1, RAIL_H + 1)
        # lead-in chamfer so a wall finds the notch
        lead = Manifold.cube([gap + 3, RAIL_DEPTH, 3]).translate([-(gap + 3) / 2, RAIL_SPINE, 0])
        r = r - lead.translate([x, 0, RAIL_H - 1.5])
    return r


def _fork(height: float) -> tuple[Manifold, Manifold]:
    """Solid and cut for a fork centred at x = 0 that straddles a wall
    running along Y."""
    gap = WALL_T + FIT
    outer = gap + 2 * FORK_SKIN
    z0 = ROOT_H + FOOT_CLEAR
    solid = box(-outer / 2, -FORK_L / 2, z0, outer / 2, FORK_L / 2, height + FORK_TOP)
    cut = box(-gap / 2, -FORK_L / 2 - 1, -1, gap / 2, FORK_L / 2 + 1, height)
    return solid, cut


def cross_wall(span: float, fork_left: bool, fork_right: bool) -> Manifold:
    """Cross wall from x = 0 to x = span (wall centres or drawer side).

    Printed upright. The fork tops close at WALL_H + FORK_TOP and rest on the
    long wall's top edge, which sets the height.
    """
    half = WALL_T / 2
    gap = WALL_T + FIT
    x0 = 0.0 if fork_left else FIT
    x1 = span if fork_right else span - FIT
    part = box(x0, -half, 0, x1, half, WALL_H)
    cuts = []
    for on, x in ((fork_left, 0.0), (fork_right, span)):
        if not on:
            continue
        s, c = _fork(WALL_H)
        part = part + s.translate([x, 0, 0])
        cuts.append(c.translate([x, 0, 0]))
        # clear the long wall's foot and gussets
        cuts.append(box(x - FOOT_W / 2 - FOOT_CLEAR, -FORK_L, -1,
                        x + FOOT_W / 2 + FOOT_CLEAR, FORK_L, ROOT_H + FOOT_CLEAR))
    for c in cuts:
        part = part - c
    return part


def tray(lanes: int, deep: int) -> Manifold:
    """Open bin that fits a lane `lanes` pitches wide, between wall feet."""
    w = lanes * PITCH - FOOT_W - 2 * FIT
    d = deep * PITCH - 2 * FIT
    outer = box(0, 0, 0, w, d, TRAY_H)
    inner = box(TRAY_WALL, TRAY_WALL, TRAY_FLOOR, w - TRAY_WALL, d - TRAY_WALL, TRAY_H + 1)
    t = outer - inner
    scoop = Manifold.cylinder(TRAY_WALL * 4, 16, 16, 48).rotate([-90, 0, 0])
    return t - scoop.translate([w / 2, -TRAY_WALL, TRAY_H])


def sachet_clip() -> Manifold:
    s = SACHET_SKIN
    cage = box(0, 0, 0, SACHET_W, SACHET_D, SACHET_H)
    cage = cage - box(s, s, s, SACHET_W - s, SACHET_D - s, SACHET_H + 1)
    n = int((SACHET_W - 12) // (SLOT_W * 2))
    for i in range(n):
        x = 6 + i * SLOT_W * 2 + SLOT_W / 2
        cage = cage - box(x, -1, 8, x + SLOT_W, SACHET_D + 1, SACHET_H - 8)
    gap = WALL_T + FIT
    h = SACHET_HOOK
    plate = box(0, SACHET_D - s, SACHET_H, SACHET_W, SACHET_D, SACHET_H + h)
    top = box(0, SACHET_D - s, SACHET_H + h - s, SACHET_W, SACHET_D + gap + s, SACHET_H + h)
    lip = box(0, SACHET_D + gap, SACHET_H + h - 14, SACHET_W, SACHET_D + gap + s, SACHET_H + h)
    return cage + plate + top + lip


# --------------------------------------------------------------------------
# build
# --------------------------------------------------------------------------

def fit_height(height: float, front_min: float) -> float:
    """Set WALL_H so the tallest part (a cross wall's fork top) stays
    FRONT_CLEAR below the lowest point of the scalloped front."""
    global WALL_H
    limit = min(front_min - FRONT_CLEAR, height - 3)
    WALL_H = min(WALL_H_MAX, limit - FORK_TOP)
    if WALL_H < 40:
        raise SystemExit(f"the front dips to {front_min:.0f} mm; walls would be "
                         f"only {WALL_H:.0f} mm tall")
    return limit


def installed_top(name: str, m: Manifold) -> float:
    """Highest point of a part once it is in the drawer."""
    z = m.bounding_box()[5]
    if name == "joint_clip":       # printed upside down; hangs from the wall top
        return FOOT_T + CLIP_DROP + z
    if name == "sachet_clip":      # hook rests on the wall top
        return WALL_H + SACHET_SKIN
    return z


def rail_pieces(width: float) -> list[tuple[float, float, tuple]]:
    """(start x, length, local notch xs) for each back rail piece, left to right.

    Pieces break midway between notches, so every notch is whole. Full pieces
    hold RAIL_PIECE notches; the two end pieces take what's left.
    """
    m = grid_margin(width)
    n = notch_count(width)
    notches = [m + k * PITCH for k in range(1, n)]
    cuts = [0.0]
    x = m + (RAIL_PIECE - 0.5) * PITCH
    while x < width - PITCH:
        cuts.append(x)
        x += RAIL_PIECE * PITCH
    if width - cuts[-1] > MAX_PART:
        cuts.append(cuts[-1] + (width - cuts[-1]) / 2)
    cuts.append(width)
    pieces = []
    for x0, x1 in zip(cuts, cuts[1:]):
        local = tuple(round(nx - x0, 2) for nx in notches if x0 < nx < x1)
        pieces.append((x0, x1 - x0, local))
    return pieces


def build(width=DRAWER_W, depth=DRAWER_D, height=DRAWER_H, front_min=FRONT_MIN_H):
    """Return ([(name, manifold, suggested qty)], info)."""
    limit = fit_height(height, front_min)
    total = wall_length(depth)
    segs = segment_lengths(total)
    n_seg = len(segs)
    m = grid_margin(width)
    parts = []

    # rails: one file per notch pattern. A front piece is a back piece
    # turned round, so its pattern is the mirror image.
    patterns = {}
    for _, length, local in rail_pieces(width):
        L = round(length, 2)
        mirror = tuple(sorted(round(L - x, 2) for x in local))
        for pat in (local, mirror):
            key = (L, pat)
            alt = (L, tuple(sorted(round(L - x, 2) for x in pat)))
            k = key if key in patterns or alt not in patterns else alt
            patterns[k] = patterns.get(k, 0) + 1
    for i, ((L, pat), qty) in enumerate(patterns.items()):
        parts.append((f"rail_{chr(ord('a') + i)}_{L:.0f}mm", rail(L, list(pat)), qty))

    # long walls (enough for three walls)
    walls = 3
    if n_seg == 1:
        parts.append(("wall_segment", wall_segment(segs[0], False, False), walls))
    else:
        parts.append(("wall_segment_end", wall_segment(segs[0], False, True), 2 * walls))
        if n_seg > 2:
            parts.append(("wall_segment_mid", wall_segment(segs[0], True, True),
                          (n_seg - 2) * walls))
        parts.append(("joint_clip", joint_clip(), (n_seg - 1) * walls))

    for n in BRIDGE_SIZES:
        span = n * PITCH
        if span + WALL_T + 2 * FORK_SKIN <= MAX_PART:
            parts.append((f"cross_bridge_{n}p", cross_wall(span, True, True), 2))
    for n in SIDE_SIZES:
        span = m + n * PITCH
        if span + 5 <= MAX_PART:
            parts.append((f"cross_side_{n}p", cross_wall(span, False, True), 1))

    for lanes, deep in TRAY_SIZES:
        parts.append((f"tray_{lanes}x{deep}", tray(lanes, deep), 1))
    parts.append(("sachet_clip", sachet_clip(), 2))

    for name, part, _ in parts:
        top = installed_top(name, part)
        if top > limit + 1e-6:
            raise SystemExit(f"{name} stands {top:.1f} mm tall, above the "
                             f"{limit:.1f} mm limit under the wavy front")
    tallest = max(installed_top(n, p) for n, p, _ in parts)
    info = dict(limit=limit, tallest=tallest, segments=segs, margin=m, notches=notch_count(width))
    return parts, info


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="stl/sock_drawer")
    ap.add_argument("--width", type=float, default=DRAWER_W)
    ap.add_argument("--depth", type=float, default=DRAWER_D)
    ap.add_argument("--height", type=float, default=DRAWER_H)
    ap.add_argument("--front-min", type=float, default=FRONT_MIN_H)
    a = ap.parse_args()

    parts, info = build(a.width, a.depth, a.height, a.front_min)
    os.makedirs(a.out, exist_ok=True)
    for f in os.listdir(a.out):
        if f.endswith(".stl"):
            os.remove(os.path.join(a.out, f))
    for name, m, qty in parts:
        path = os.path.join(a.out, f"{name}.stl")
        to_trimesh(m).export(path)
        print(f"{path}  x{qty}")
    segs = info["segments"]
    print(f"\nwavy front low point {a.front_min:.0f} mm: tallest part {info['tallest']:.1f} mm, "
          f"{a.front_min - info['tallest']:.1f} mm below it (walls {WALL_H:.1f} mm)")
    print(f"\nnotches every {PITCH:.0f} mm, first at {info['margin'] + PITCH:.0f} mm "
          f"from the left; {info['notches'] - 1} usable")
    print(f"long wall: {len(segs)} segments of {segs[0]:.1f} mm")


if __name__ == "__main__":
    main()
