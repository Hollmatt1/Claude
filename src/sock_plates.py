#!/usr/bin/env python3
"""One full A1 mini plate of sock drawer parts.

Parts are added in PRIORITY order and kept only if everything still fits on
a single plate: two complete long walls first, then rails, then cross walls
and a tray.

Written as a 3MF (open in Bambu Studio: each part is its own object, already
placed) plus a PNG map of the plate.

    python3 src/sock_plates.py --out plates/sock_drawer
    python3 src/sock_plates.py --front-min 92        # your measured drawer

Requires: numpy, manifold3d, trimesh, matplotlib
"""

from __future__ import annotations

import argparse
import os

import numpy as np
import trimesh

import sock_dividers as sd

PLATE = 180.0
EDGE = 3.0         # keep clear of the plate edge
GAP = 4.0          # between parts

# What to try, most important first. "rail_short"/"rail_long" stand for this
# drawer's shortest and longest rail pieces.
PRIORITY = (
    ["wall_segment_end"] * 4 + ["wall_segment_mid"] * 2 + ["joint_clip"] * 4   # 2 walls
    + ["rail_long", "rail_short"] * 5                                          # rails
    + ["cross_bridge_2p", "cross_side_1p", "cross_bridge_3p", "cross_side_2p",
       "tray_2x3", "sachet_clip", "cross_bridge_2p", "cross_side_1p",
       "joint_clip", "joint_clip"]
)


# --------------------------------------------------------------------------
# MaxRects packer (best short side fit, 90-degree rotation allowed)
# --------------------------------------------------------------------------

class Bin:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.free = [(0.0, 0.0, w, h)]
        self.used = []

    def find(self, w, h):
        best = None
        for fx, fy, fw, fh in self.free:
            for rw, rh, rot in ((w, h, False), (h, w, True)):
                if rw <= fw + 1e-9 and rh <= fh + 1e-9:
                    short = min(fw - rw, fh - rh)
                    long_ = max(fw - rw, fh - rh)
                    score = (short, long_, fy, fx)
                    if best is None or score < best[0]:
                        best = (score, fx, fy, rw, rh, rot)
        return best

    def place(self, x, y, w, h):
        new = []
        for f in self.free:
            fx, fy, fw, fh = f
            if x >= fx + fw or x + w <= fx or y >= fy + fh or y + h <= fy:
                new.append(f)
                continue
            if x > fx:
                new.append((fx, fy, x - fx, fh))
            if x + w < fx + fw:
                new.append((x + w, fy, fx + fw - x - w, fh))
            if y > fy:
                new.append((fx, fy, fw, y - fy))
            if y + h < fy + fh:
                new.append((fx, y + h, fw, fy + fh - y - h))
        # drop rectangles contained in others
        self.free = [a for i, a in enumerate(new)
                     if not any(i != j and a[0] >= b[0] and a[1] >= b[1]
                                and a[0] + a[2] <= b[0] + b[2]
                                and a[1] + a[3] <= b[1] + b[3]
                                and (a != b or i > j)
                                for j, b in enumerate(new))]


def pack(items, order):
    """items: [(name, w, d)]. Returns plates: [[(name, x, y, rotated)]]."""
    size = PLATE - 2 * EDGE + GAP     # each item padded by GAP on one side
    bins = []
    for name, w, d in sorted(items, key=order):
        pw, pd = w + GAP, d + GAP
        best = None
        for b in bins:
            f = b.find(pw, pd)
            if f and (best is None or f[0] < best[1][0]):
                best = (b, f)
        if best is None:
            b = Bin(size, size)
            f = b.find(pw, pd)
            if f is None:
                raise SystemExit(f"{name} ({w:.0f} x {d:.0f}) does not fit the plate")
            bins.append(b)
            best = (b, f)
        b, (_, x, y, rw, rh, rot) = best
        b.place(x, y, rw, rh)
        b.used.append((name, x + EDGE, y + EDGE, rot))
    return [b.used for b in bins]


# --------------------------------------------------------------------------

def print_meshes(parts):
    """Part name -> mesh in print orientation, sitting on z = 0, min corner at origin."""
    out = {}
    for name, m, _ in parts:
        t = sd.to_trimesh(m)
        if name == "joint_clip":
            pass  # already modelled closed end down
        t.apply_translation(-t.bounds[0])
        out[name] = t
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="plates/sock_drawer")
    ap.add_argument("--width", type=float, default=sd.DRAWER_W)
    ap.add_argument("--depth", type=float, default=sd.DRAWER_D)
    ap.add_argument("--height", type=float, default=sd.DRAWER_H)
    ap.add_argument("--front-min", type=float, default=sd.FRONT_MIN_H)
    a = ap.parse_args()

    parts, info = sd.build(a.width, a.depth, a.height, a.front_min)
    meshes = print_meshes(parts)
    rails = sorted((n for n in meshes if n.startswith("rail")),
                   key=lambda n: meshes[n].extents[0])
    alias = {"rail_short": rails[0], "rail_long": rails[-1]}

    orders = [lambda i: -max(i[1], i[2]), lambda i: -i[1] * i[2],
              lambda i: -(i[1] + i[2]), lambda i: -min(i[1], i[2])]

    def one_plate(items):
        for o in orders:
            try:
                p = pack(items, o)
            except SystemExit:
                return None
            if len(p) == 1:
                return p
        return None

    items, plates, skipped = [], None, []
    for want in PRIORITY:
        name = alias.get(want, want)
        e = meshes[name].extents
        trial = one_plate(items + [(name, e[0], e[1])])
        if trial:
            items.append((name, e[0], e[1]))
            plates = trial
        else:
            skipped.append(name)
    if skipped:
        print("did not fit:", ", ".join(skipped))

    os.makedirs(a.out, exist_ok=True)
    for f in os.listdir(a.out):
        os.remove(os.path.join(a.out, f))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    colors = {"rail": "#d9d3c7", "wall": "#e9e5dc", "joint": "#e8732a",
              "cross": "#7fb3c9", "tray": "#9cc7a6", "sachet": "#b79ad6"}
    total_g = 0.0
    fig, axes = plt.subplots(1, len(plates), figsize=(6, 6.4))
    axes = np.atleast_1d(axes)
    for i, (plate, ax) in enumerate(zip(plates, axes), 1):
        scene = trimesh.Scene()
        grams = 0.0
        for j, (name, x, y, rot) in enumerate(plate):
            t = meshes[name].copy()
            if rot:
                t.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 0, 1]))
                t.apply_translation(-t.bounds[0])
            t.apply_translation([x, y, 0])
            scene.add_geometry(t, node_name=f"{name}_{j + 1}")
            grams += t.volume / 1000 * 1.24   # PLA, solid (upper bound)
            e = t.extents
            ax.add_patch(Rectangle((x, y), e[0], e[1],
                                   fc=colors[name.split("_")[0]], ec="#444", lw=.6))
        total_g += grams
        path = os.path.join(a.out, "plate_1.3mf")
        scene.export(path)
        ax.add_patch(Rectangle((0, 0), PLATE, PLATE, fill=False, ec="#222", lw=1.5))
        ax.set_xlim(-3, PLATE + 3); ax.set_ylim(-3, PLATE + 3)
        ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        counts = {}
        for name, *_ in plate:
            counts[name] = counts.get(name, 0) + 1
        ax.set_title(f"plate {i}: {len(plate)} parts", fontsize=10)
        print(f"{path}: {len(plate)} parts, ~{grams:.0f} g  "
              + ", ".join(f"{n} x{c}" for n, c in counts.items()))
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "plate_1.png"), dpi=130)
    n_parts = sum(len(p) for p in plates)
    print(f"\n{n_parts} parts on {len(plates)} plates, ~{total_g:.0f} g PLA at most")


if __name__ == "__main__":
    main()
