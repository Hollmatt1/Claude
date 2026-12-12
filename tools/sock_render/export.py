"""Assemble a layout of the modular parts in drawer coordinates for three.js.
python: x across, y from front (0) to back (D), z up.  three: (x, z, D - y)."""
import json, sys, numpy as np, trimesh
sys.path.insert(0, 'src')
import sock_dividers as sd
W, D = sd.DRAWER_W, sd.DRAWER_D
P, m = sd.PITCH, sd.grid_margin(W)
R = lambda deg: trimesh.transformations.rotation_matrix(np.radians(deg), [0, 0, 1])
cache = {}
def mesh(key, fn):
    if key not in cache: cache[key] = sd.to_trimesh(fn())
    return cache[key].copy()
out = {}
def put(group, tm, color, rot=0, flip=False, t=(0, 0, 0)):
    if flip: tm.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [0, 1, 0]))
    if rot: tm.apply_transform(R(rot))
    tm.apply_translation(t)
    v = tm.vertices
    out.setdefault(group, {"color": color, "meshes": []})["meshes"].append(
        {"v": np.round(np.c_[v[:, 0], v[:, 2], D - v[:, 1]], 2).ravel().tolist(), "f": tm.faces.ravel().tolist()})

def rails():
    for x0, L, local in sd.rail_pieces(W):
        put("rail", mesh(("rf", L, local), lambda: sd.rail(L, list(local))), "#d9d3c7", t=(x0, 0, 0))
        mir = tuple(round(L - x, 2) for x in local)
        put("rail", mesh(("rb", L, mir), lambda: sd.rail(L, list(mir))), "#d9d3c7", rot=180, t=(x0 + L, D, 0))

def long_wall(k):
    x = m + k * P
    segs = sd.segment_lengths(sd.wall_length(D)); n = len(segs)
    y = sd.RAIL_SPINE + sd.FIT
    for i, L in enumerate(segs):
        if i == 0:
            put("wall", mesh("end", lambda: sd.wall_segment(L, False, True)), "#f1ede4", t=(x, y, 0))
        elif i == n - 1:
            put("wall", mesh("end", lambda: sd.wall_segment(L, False, True)), "#f1ede4", rot=180, t=(x, y + L, 0))
        else:
            put("wall", mesh("mid", lambda: sd.wall_segment(L, True, True)), "#f1ede4", t=(x, y, 0))
        if i:
            put("clip", mesh("clip", sd.joint_clip), "#e8732a", flip=True, t=(x, y - sd.CLIP_L / 2, sd.WALL_H))
        y += L
    return x

def bridge(k, n, yc):
    put("cross", mesh(("b", n), lambda: sd.cross_wall(n * P, True, True)), "#7fb3c9", t=(m + k * P, yc, 0))

def side(n, yc, right=False):
    span = m + n * P
    tm = mesh(("s", n), lambda: sd.cross_wall(span, False, True))
    if right: put("cross", tm, "#7fb3c9", rot=180, t=(W, yc, 0))
    else: put("cross", tm, "#7fb3c9", t=(0, yc, 0))

def tray(lanes, deep, x_wall_left, y0):
    x = x_wall_left + sd.FOOT_W / 2 + sd.FIT
    put("tray", mesh(("t", lanes, deep), lambda: sd.tray(lanes, deep)), "#9cc7a6", t=(x, y0, 0))
    return [x, y0, lanes * P - sd.FOOT_W - 2 * sd.FIT, deep * P - 2 * sd.FIT]

def sachet(xw, y):
    gap = sd.WALL_T + sd.FIT
    put("sachet", mesh("sachet", sd.sachet_clip), "#b79ad6", rot=-90,
        t=(xw - (sd.SACHET_D + gap / 2), y, sd.WALL_H - (sd.SACHET_H + sd.SACHET_HOOK - sd.SACHET_SKIN)))

layout = sys.argv[1]; regions = []; extras = []; trays = []
front, back = sd.RAIL_DEPTH + 3, D - sd.RAIL_DEPTH - 3
gapw = sd.FOOT_W / 2 + 3
rails()
if layout == "a":
    a, b = long_wall(8), long_wall(15)
    side(4, 165, right=True)
    trays.append(tray(4, 3, b, front))
    sachet(a, 330); sachet(b, 300)
    regions += [dict(x0=6, x1=a - gapw, y0=front + 50, y1=back, cols=3, kind="ankle"),
                dict(x0=a + gapw, x1=b - gapw, y0=front + 25, y1=back, cols=2, kind="crew")]
    extras += ["can", "bag"]
else:
    xs = [long_wall(k) for k in (4, 8, 12, 15)]
    side(4, 230)
    bridge(4, 4, 150)
    bridge(12, 3, 140)
    side(4, 170, right=True)
    trays.append(tray(3, 3, xs[2], front))
    trays.append(tray(4, 3, xs[3], front))
    sachet(xs[1], 340)
    regions += [dict(x0=6, x1=xs[0] - gapw, y0=front + 20, y1=225, cols=2, kind="ankle"),
                dict(x0=6, x1=xs[0] - gapw, y0=235, y1=back, cols=2, kind="liner"),
                dict(x0=xs[0] + gapw, x1=xs[1] - gapw, y0=front + 20, y1=145, cols=1, kind="wool"),
                dict(x0=xs[0] + gapw, x1=xs[1] - gapw, y0=155, y1=back, cols=2, kind="crew"),
                dict(x0=xs[1] + gapw, x1=xs[2] - gapw, y0=front + 30, y1=back, cols=2, kind="ankle"),
                dict(x0=xs[2] + gapw, x1=xs[3] - gapw, y0=145, y1=back, cols=1, kind="wool")]
    extras += ["can_right", "bag_right"]
json.dump({"W": W, "D": D, "H": sd.DRAWER_H, "front": sd.FRONT_MIN_H, "regions": regions,
           "extras": extras, "trays": trays, "parts": out}, open(sys.argv[2], "w"))
