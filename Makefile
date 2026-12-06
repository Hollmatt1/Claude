# One command to check the cube:  make check
PY ?= python3
OUT ?= build/stl

.PHONY: check deps stl verify render clean

check: deps stl verify

deps:
	@$(PY) -c "import numpy, manifold3d, trimesh, matplotlib" 2>/dev/null || $(PY) -m pip install -q -r requirements.txt

stl: deps
	$(PY) src/manga_cube.py --out $(OUT)

verify: deps
	PYTHONPATH=src $(PY) src/verify_cube.py

render: deps
	PYTHONPATH=src $(PY) src/render_cube.py --out docs

clean:
	rm -rf build
