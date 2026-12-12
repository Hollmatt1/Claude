#!/usr/bin/env python3
"""Top-down layout and a 3D view of the sock drawer dividers.

    PYTHONPATH=src python3 src/render_sock_drawer.py --out docs
"""
import argparse, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import sock_dividers as sd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs")
    a = ap.parse_args()
    W, D = sd.DRAWER_W, sd.DRAWER_D
    xs = sd.wall_layout(W)
    segs = sd.segment_lengths(D - 2 * sd.END_GAP)

    fig = plt.figure(figsize=(13, 5.6))
    ax = fig.add_subplot(1, 2, 1)
    ax.add_patch(Rectangle((0, 0), W, D, fc="#7a4a2a", ec="#3b2414", lw=2))
    zones = [(0, xs[0], "everyday\nankle socks", "#e9e4d8"),
             (xs[0], xs[1], "crew +\nwool socks", "#cfd6dd"),
             (xs[1], W, "odds +\nends", "#e6d3e6")]
    for x0, x1, label, c in zones:
        ax.add_patch(Rectangle((x0, 0), x1 - x0, D, fc=c, alpha=.35, lw=0))
        ax.text((x0 + x1) / 2, D * .62, label, ha="center", va="center", fontsize=11)
    for x in xs:
        y = sd.END_GAP
        for i, L in enumerate(segs):
            ax.add_patch(Rectangle((x - sd.FOOT_W / 2, y), sd.FOOT_W, L, fc="#bbb", ec="#888", lw=.5))
            ax.add_patch(Rectangle((x - sd.WALL_T / 2, y), sd.WALL_T, L, fc="#333", lw=0))
            if i:
                ax.add_patch(Rectangle((x - 4, y - sd.CLIP_L / 2), 8, sd.CLIP_L, fc="#e8732a", lw=0))
            y += L
        ax.annotate(f"{x:.0f} mm", (x, D), (x, D + 22), ha="center", fontsize=9)
    tx = xs[1] + (W - xs[1] - sd.TRAY_W) / 2
    ax.add_patch(Rectangle((tx, 6), sd.TRAY_W, sd.TRAY_D, fc="#9fc7a8", ec="#4c7a58", lw=1.5))
    ax.text(tx + sd.TRAY_W / 2, 6 + sd.TRAY_D / 2, "tray", ha="center", va="center")
    ax.text(W / 2, -30, "FRONT (scalloped)", ha="center", fontsize=9)
    ax.set_xlim(-20, W + 20); ax.set_ylim(-50, D + 50); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Drawer {W:.0f} x {D:.0f} mm, top view (orange = joint clips)")

    ax3 = fig.add_subplot(1, 2, 2, projection="3d")
    m = sd.to_trimesh(sd.wall_segment(segs[0]))
    ax3.add_collection3d(Poly3DCollection(m.vertices[m.faces], fc="#9aa3ad", ec="#555", lw=.05))
    c = sd.to_trimesh(sd.joint_clip()).apply_translation([0, segs[0] - sd.CLIP_L / 2, 0])
    c.vertices[:, 2] = (sd.WALL_H) - c.vertices[:, 2]  # flip: closed top up, as installed
    ax3.add_collection3d(Poly3DCollection(c.vertices[c.faces], fc="#e8732a", ec="#8a3d10", lw=.05))
    ax3.set_xlim(-60, 60); ax3.set_ylim(0, segs[0] + 20); ax3.set_zlim(0, 100)
    ax3.set_box_aspect((120, segs[0] + 20, 100)); ax3.view_init(22, -50); ax3.axis("off")
    ax3.set_title("one wall segment with its joint clip")
    os.makedirs(a.out, exist_ok=True)
    p = os.path.join(a.out, "sock_drawer_preview.png")
    fig.tight_layout(); fig.savefig(p, dpi=130)
    print(p)


if __name__ == "__main__":
    main()
