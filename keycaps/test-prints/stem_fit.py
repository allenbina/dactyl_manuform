"""Just the three stem fit testers: 1, 2, 3 dots = INNER_SLOP 0.1, 0.2, 0.3.

The stem is the same as in ../make.py (straight, slot on the bed). A steep
flare carries the handle, so it prints without supports.
"""
import sys
from pathlib import Path
import manifold3d as m3

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import make

POST = 5.0              # straight part; it enters the switch housing when pressed
HANDLE = (12.6, 11.0)   # handle size, mm
FLARE = 4.2             # taller than the widest overhang, so steeper than 45 degrees
THICK = 1.6

def rect(w, d, r, z):
    return make.loop(-w / 2, w / 2, -d / 2, d / 2, r, z)

def tester(slop, dots):
    w, d = 7.2 - 2 * make.SLOP, 5.5 - 2 * make.SLOP
    top = POST + FLARE + THICK
    body = (make.hull(rect(w, d, 1.0, 0) + rect(w, d, 1.0, POST))
            + make.hull(rect(w, d, 1.0, POST - 0.01) + rect(*HANDLE, 1.5, POST + FLARE) + rect(*HANDLE, 1.5, top)))
    make.INNER_SLOP = slop
    body -= make.cross_cut()
    for q in range(dots):
        body -= m3.Manifold.sphere(1.0, 48).translate(((q - (dots - 1) / 2) * 3.2, 0, top))
    return body

parts = [tester(s, n + 1).translate((n * 18, 0, 0)) for n, s in enumerate((0.1, 0.2, 0.3))]
make.to_mesh(m3.Manifold.compose(parts)).export(HERE / "stem_fit_1_2_3.stl")
