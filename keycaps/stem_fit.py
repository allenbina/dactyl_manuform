"""Three stem fit testers: 1, 2, 3 dots = INNER_SLOP 0.1, 0.2, 0.3.

The stem is the one the caps use (straight, slot on the bed). A steep flare
carries the handle, so it prints without supports. Called by make.py.
"""
import manifold3d as m3

POST = 5.0              # straight part; it enters the switch housing when pressed
HANDLE = (12.6, 11.0)   # handle size, mm
FLARE = 4.2             # taller than the widest overhang, so steeper than 45 degrees
THICK = 1.6

def rect(mk, w, d, r, z):
    return mk.loop(-w / 2, w / 2, -d / 2, d / 2, r, z)

def tester(mk, slop, dots):
    w, d = 7.2 - 2 * mk.SLOP, 5.5 - 2 * mk.SLOP
    top = POST + FLARE + THICK
    body = (mk.hull(rect(mk, w, d, 1.0, 0) + rect(mk, w, d, 1.0, POST))
            + mk.hull(rect(mk, w, d, 1.0, POST - 0.01) + rect(mk, *HANDLE, 1.5, POST + FLARE)
                      + rect(mk, *HANDLE, 1.5, top))) - mk.cross_cut(slop)
    for q in range(dots):
        body -= m3.Manifold.sphere(1.0, 48).translate(((q - (dots - 1) / 2) * 3.2, 0, top))
    return body

def write(mk, path):
    parts = [tester(mk, s, n + 1).translate((n * 18, 0, 0)) for n, s in enumerate((0.1, 0.2, 0.3))]
    mk.to_mesh(m3.Manifold.compose(parts)).export(path)
