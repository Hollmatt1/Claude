# Sock drawer dividers (A1 mini)

![render](sock_drawer_hero.png)

![top view](sock_drawer_top.png)

![layout](sock_drawer_preview.png)

Two walls run front to back and split the drawer into three zones:
everyday ankle socks (~40%), crew and wool socks (~35%), and odds and ends
(~25%) with a small tray at the front. Nothing is glued or screwed in.

| Part | Qty | Print |
|---|---|---|
| `wall_segment.stl` | 6 | upright on its foot, no supports |
| `joint_clip.stl` | 4 | closed end down, no supports |
| `odds_tray.stl` | 1 | as is |
| `sachet_clip.stl` | 2 | hook up, no supports (optional) |

Assembly: stand three segments end to end, slide a clip down over each joint,
and set the wall in the drawer at the marked distance from the left side.

**Measure your drawer first.** The defaults (760 x 400 x 130 mm, scalloped
front 95 mm at its lowest) were estimated from a photo. Re-run with yours:

```
python3 src/sock_dividers.py --width W --depth D --height H --front-min F
PYTHONPATH=src python3 src/render_sock_drawer.py --out docs
```

The script refuses to build if the walls would catch the scalloped front,
or if the tray will not fit the odds zone.
