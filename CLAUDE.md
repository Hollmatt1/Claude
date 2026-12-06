# Project notes

## Manga cargo cube (src/, stl/, attempts/)
- "Check the cube" = `make check` (installs deps, regenerates STLs into build/, runs
  `src/verify_cube.py`). It passes when the last line is `all checks passed`; any `FAIL`
  line is a real failure. Takes a few minutes.
- `stl/` holds the committed export (16 files: 8 octants, 4 posts, 4 keys). Regenerate it
  only on purpose: `python3 src/manga_cube.py --out stl`.
- The checks are geometric only; nothing has been sliced or printed. `FIT` (0.20 mm) is
  unproven on the real printer.
- Best known design is saved as `attempts/crate_c_v1.py`; see `attempts/README.md`.

## Not in this repo
- The user's Minecraft server/world (diorama, stone walls, sheep pasture) is not
  reachable from cloud sessions. For Minecraft work, ask for edition/version, corner
  coordinates and size, then produce a `.mcfunction` or `.schem` file to load by hand.
