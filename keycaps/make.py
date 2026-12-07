"""Generate leaned, dished MX keycaps fitted to the Cosmos case.

  python make.py              build STLs and print plates, check clearances, write viewer.html
  python make.py --check 14   only report what a 14 mm finger height would do

Switch positions are read from case/cosmotyl-caseleft.stl. The right half is a
mirror of the left (verified), with its own lettering.
"""
import sys, shutil
from pathlib import Path
import numpy as np, trimesh, manifold3d as m3
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import cdist
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

HERE = Path(__file__).parent
OUT = HERE / "print"

# ---- settings ---------------------------------------------------------------
HEIGHT = 14.0           # skirt to top rim, mm
PULL = 0.12             # fraction each top moves toward D / K
CLEAR = 0.8             # minimum gap between caps, one of them pressed
TRAVEL = 4.0
SKIRT = 18.1            # outer size at the bottom
TOP_W, TOP_D = 11.6, 13.2
DISH = 1.0
WALL = 1.4
ROOF = 1.6
PLATE_TOP = 2.27        # measured: plate surface above the switch-hole centre
SEAT = 6.6              # assumed: MX cap stem bottom above the plate surface
BASE = PLATE_TOP + SEAT
LEGEND_DEPTH = 0.6
# Cherry stem numbers from KeyV2 (rsheldiii/KeyV2, GPL-3.0)
SLOP, INNER_SLOP, THROW = 0.35, 0.2, 4.0

m3.set_circular_segments(96)

# ---- switch positions -------------------------------------------------------
def switches():
    m = trimesh.load(HERE / "case" / "cosmotyl-caseleft.stl")
    F = []
    for faces, n in zip(m.facets, m.facets_normal):
        A = m.area_faces[faces].sum()
        if A >= 4:
            F.append((n, (m.triangles_center[faces] * m.area_faces[faces][:, None]).sum(0) / A))
    N = np.array([f[0] for f in F]); C = np.array([f[1] for f in F])
    pairs = []
    for i in range(len(F)):
        d = C - C[i]; along = d @ N[i]; lat = np.linalg.norm(d - along[:, None] * N[i], axis=1)
        for j in np.where((N @ N[i] < -0.999) & (along > 13.6) & (along < 14.5) & (lat < 2.5))[0]:
            if j > i:
                pairs.append(((C[i] + C[j]) / 2, N[i]))
    pts = np.array([p[0] for p in pairs])
    _, lab = connected_components(cdist(pts, pts) < 5)
    keys = []
    for l in range(lab.max() + 1):
        idx = np.where(lab == l)[0]
        a, b = next((pairs[i][1], pairs[j][1]) for i in idx for j in idx if abs(pairs[i][1] @ pairs[j][1]) < 0.05)
        n = np.cross(a, b); n /= np.linalg.norm(n); n *= np.sign(n[2])
        a = a - n * (a @ n); a /= np.linalg.norm(a); b = np.cross(n, a)
        x = a if abs(a[0]) > abs(b[0]) else b
        x = x * np.sign(x[0])
        keys.append(dict(p=pts[idx].mean(0), n=n, x=x, y=np.cross(n, x)))
    assert len(keys) == 31, len(keys)
    return keys, m

KEYS, CASE = switches()

# columns outer -> inner, rows far -> near
angled = [abs(np.degrees(np.arctan2(k["x"][1], k["x"][0]))) > 12 for k in KEYS]
cols = []
for i in sorted((i for i in range(31) if not angled[i]), key=lambda i: KEYS[i]["p"][0]):
    if cols and KEYS[i]["p"][0] - KEYS[cols[-1][-1]]["p"][0] < 8:
        cols[-1].append(i)
    else:
        cols.append([i])
cols = [sorted(c, key=lambda i: -KEYS[i]["p"][1]) for c in cols]
assert [len(c) for c in cols] == [4, 4, 5, 5, 5, 4]
SCROLL = cols[4].pop()                      # fifth thumb key, sits almost square
THUMBS = [i for i in range(31) if angled[i]] + [SCROLL]
FINGERS = [i for c in cols for i in c]
D, F_KEY = cols[3][2], cols[4][2]
# the thumb's resting key (Enter left, Space right): second of the top thumb row
THUMB_HOME = sorted(THUMBS, key=lambda i: -KEYS[i]["p"][1])[1]

# lettering from keymap.c, base layer. Columns outer -> inner on both halves.
LEFT = [["ESC", "ESC", "TAB", "CTRL"], list("1QAZ"), list("2WSX["), list("3EDC]"), list("4RFV"), list("5TGB")]
RIGHT = [["\\", "-", "'", "`"], list("0P;/"), list("9OL.="), list("8IK,") + ["←"], list("7UJM"), list("6YHN")]
NAMES = {"ESC": "esc", "TAB": "tab", "CTRL": "ctrl", "[": "lbracket", "]": "rbracket", "\\": "backslash",
         "-": "minus", "'": "quote", "`": "grave", ";": "semicolon", "/": "slash", ".": "dot",
         ",": "comma", "=": "equals", "←": "left"}

def legend_table(table):
    return {i: table[c][r] for c, col in enumerate(cols) for r, i in enumerate(col)}

# ---- cap geometry -----------------------------------------------------------
def loop(x0, x1, y0, y1, r, z):
    r = min(r, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01)
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, 8)):
            pts.append((cx + r * np.cos(a), cy + r * np.sin(a), z))
    return pts

def square(s, r, z):
    return loop(-s / 2, s / 2, -s / 2, s / 2, r, z)

def hull(pts):
    return m3.Manifold.hull_points(np.array(pts, float))

def top_box(lean, ext, grow, z, r, frac=1.0):
    lx, ly = lean[0] * frac, lean[1] * frac
    l, rr, f, b = ext
    return loop(lx - l - grow, lx + rr + grow, ly - f - grow, ly + b + grow, r, z)

def outer(H, lean, ext):
    return hull(square(SKIRT, 1.0, 0) + square(17.4, 1.6, 4.6)
                + top_box(lean, ext, 0.45, H - 1.3, 4.0, 0.92)
                + top_box(lean, ext, 0.2, H - 0.45, 3.8)
                + top_box(lean, ext, -0.3, H, 3.2))

def dish_sphere(H, lean, ext, drop=0.0):
    l, r, f, b = ext
    half = max(l + r, f + b) / 2 + 0.2
    R = (half ** 2 + DISH ** 2) / (2 * DISH)
    c = (lean[0] + (r - l) / 2, lean[1] + (b - f) / 2, H - DISH + R - drop)
    return m3.Manifold.sphere(R).translate(c), c, R

def text_solid(s, size, cx, cy, z0, z1):
    tp = TextPath((0, 0), s, size=size, prop=FontProperties(family="DejaVu Sans", weight="bold"))
    polys = [p for p in tp.to_polygons() if len(p) > 3]
    xy = np.vstack(polys)
    shift = np.array([cx, cy]) - (xy.max(0) + xy.min(0)) / 2
    cs = m3.CrossSection([(p[:-1] + shift).tolist() for p in polys], m3.FillRule.EvenOdd).simplify(0.03).offset(0.035, m3.JoinType.Round)
    return m3.Manifold.extrude(cs, z1 - z0).translate((0, 0, z0))

def stem(H, shell, slop):
    w, d = 7.2 - 2 * slop, 5.5 - 2 * slop
    top = H - DISH - ROOF + 0.5
    post = hull(loop(-w / 2, w / 2, -d / 2, d / 2, 1.0, 0) + loop(-w / 2, w / 2, -d / 2, d / 2, 1.0, top))
    return post ^ shell

def cross_cut():
    h = m3.Manifold.cube((4.03 + INNER_SLOP, 1.25 + INNER_SLOP / 3, THROW + 0.1), True)
    v = m3.Manifold.cube((1.15 + INNER_SLOP / 3, 8.0, THROW + 0.1), True)
    return (h + v).translate((0, 0, THROW / 2 - 0.05))

# which keys keep lettering: everything but the outer column, the lower pair and thumbs
SHIFTED = dict(zip("1234567890", "!@#$%^&*()"))

def engraving(i, table):
    c = next((c for c, col in enumerate(cols) if i in col), None)
    if c is None or c == 0 or cols[c].index(i) > 3:
        return None
    return legend_table(table)[i]

def thumb_outer(H, poly):
    pts = square(SKIRT, 1.0, 0) + square(17.4, 1.6, 4.6)
    for grow, z in ((0.45, H - 1.3), (0.2, H - 0.45), (-0.3, H)):
        for ring in poly.offset(grow, m3.JoinType.Round).to_polygons():
            pts += [(x, y, z) for x, y in ring]
    return hull(pts)

def cap(H, lean, ext, legend=None, bump=False, slop=SLOP, poly=None):
    """poly (a CrossSection) replaces the rectangular top, for thumb keys."""
    shell = outer(H, lean, ext) if poly is None else thumb_outer(H, poly)
    zc = H - DISH - ROOF
    frac = min(1.0, (zc - 4.6) / (H - 1.3 - 4.6)) * 0.92
    inner_w = SKIRT - 2 * WALL - 0.3
    l, r, f, b = ext
    s = 0.9
    cavity = hull(square(inner_w, 0.8, -0.1) + square(inner_w - 0.4, 0.8, 4.6)) + hull(
        square(inner_w - 0.4, 0.8, 4.6)
        + loop(lean[0] * frac - l + s, lean[0] * frac + r - s, lean[1] * frac - f + s, lean[1] * frac + b - s, 2.0, zc))
    if poly is not None:   # ceiling follows the shaped top; dish stays over the switch
        ceil = (poly.offset(-1.2, m3.JoinType.Round)
                ^ m3.CrossSection.square((16.0, 16.0), True)).to_polygons()[0]
        cavity = hull(square(inner_w, 0.8, -0.1) + square(inner_w - 0.4, 0.8, 4.6)) + hull(
            square(inner_w - 0.4, 0.8, 4.6) + [(x, y, zc) for x, y in ceil])
    if poly is not None:   # keep the dish centred over the switch
        ext = (max(ext),) * 4
    sphere, c, R = dish_sphere(H, lean, ext)
    body = (shell - cavity - sphere) + stem(H, shell, slop) - cross_cut()
    cx, cy = c[0], c[1]
    if legend:
        low, _, _ = dish_sphere(H, lean, ext, drop=LEGEND_DEPTH)
        if legend in SHIFTED:   # shifted symbol above, digit below
            marks = ((SHIFTED[legend], 4.8, 2.7), (legend, 5.2, -2.7))
        else:
            marks = ((legend, 6.0, 0.9 if bump else 0.0),)
        for text, size, dy in marks:
            body -= text_solid(text, size, cx, cy + dy, H - DISH - LEGEND_DEPTH - 0.1, H + 1) ^ low
    if bump:
        y = cy - 4.4
        z = c[2] - np.sqrt(R ** 2 - (y - cy) ** 2)
        ends = [m3.Manifold.sphere(0.65, 32).translate((cx + dx, y, z)) for dx in (-2.0, 2.0)]
        body += m3.Manifold.batch_hull(ends)
    return body

def place(solid, i, H=None, press=0.0):
    k = KEYS[i]
    o = k["p"] + k["n"] * (BASE - press)
    return solid.transform(np.column_stack([k["x"], k["y"], k["n"], o]))

# ---- layout: lean and thumb shapes -----------------------------------------
FEXT = (TOP_W / 2, TOP_W / 2, TOP_D / 2, TOP_D / 2)

def full_lean(i, H):
    k = KEYS[i]
    v = (KEYS[D]["p"] + KEYS[D]["n"] * (BASE + H)) - (k["p"] + k["n"] * (BASE + H))
    return np.array([v @ k["x"], v @ k["y"]]) * PULL

NEAR = [(i, j) for i in range(31) for j in range(i + 1, 31) if np.linalg.norm(KEYS[i]["p"] - KEYS[j]["p"]) < 36]

def gap(si, i, sj, j):
    a0, a1 = place(si, i), place(si, i, press=TRAVEL)
    b0, b1 = place(sj, j), place(sj, j, press=TRAVEL)
    return min(a0.min_gap(b0, 2.0), a1.min_gap(b0, 2.0), a0.min_gap(b1, 2.0))

def lay_out(H):
    leans = {i: full_lean(i, H) for i in FINGERS}
    scale = {i: 1.0 for i in FINGERS}
    exts = {i: [5.8, 5.8, 6.6, 6.6] for i in THUMBS}
    shell = {i: outer(H, leans[i], FEXT) for i in FINGERS}
    shell |= {i: outer(H, (0, 0), exts[i]) for i in THUMBS}
    stuck = []
    for _ in range(40):
        bad = [(i, j) for i, j in NEAR if i in FINGERS and j in FINGERS and gap(shell[i], i, shell[j], j) < CLEAR]
        if not bad:
            break
        # ease the key that is further from D, which is the one stretched to
        for i in {max(p, key=lambda q: np.linalg.norm(KEYS[q]["p"] - KEYS[D]["p"])) for p in bad}:
            if scale[i] <= 0.01:
                stuck.append(i); continue
            scale[i] = max(0.0, scale[i] - 0.1)
            leans[i] = full_lean(i, H) * scale[i]
            shell[i] = outer(H, leans[i], FEXT)
    left_bad = [(i, j) for i, j in NEAR if i in FINGERS and j in FINGERS and gap(shell[i], i, shell[j], j) < CLEAR]
    polys, exts, shell = thumb_shapes(H, leans, shell)
    return leans, scale, exts, shell, left_bad, polys

THUMB_FREE = 10.1       # how far a thumb top reaches where it has no neighbour
THUMB_MAX = 13.0        # and the most it may reach toward one

def top_centre(i, H, leans):
    k = KEYS[i]
    lx, ly = leans.get(i, (0.0, 0.0))
    return k["p"] + k["n"] * (BASE + H) + k["x"] * lx + k["y"] * ly

def half_plane(a, b, c):
    """CrossSection of the points with a*x + b*y <= c."""
    n = np.hypot(a, b)
    a, b, c = a / n, b / n, c / n
    big = m3.CrossSection.square((80.0, 80.0), True).translate((-40.0, 0.0))
    return big.rotate(float(np.degrees(np.arctan2(b, a)))).translate((float(a * c), float(b * c)))

def thumb_poly(i, H, leans, margin):
    k = KEYS[i]
    T = {j: top_centre(j, H, leans) for j in range(31)}
    local = lambda q: np.array([(q - T[i]) @ k["x"], (q - T[i]) @ k["y"]])
    around = m3.CrossSection.hull_points([local(T[j]).tolist() for j in THUMBS])
    poly = around.offset(THUMB_FREE, m3.JoinType.Round) ^ m3.CrossSection.square((2 * THUMB_MAX,) * 2, True)
    for j in range(31):
        if j == i or np.linalg.norm(T[j] - T[i]) > 34:
            continue
        u = (T[j] - T[i]) / np.linalg.norm(T[j] - T[i])
        # finger caps are fixed, so a thumb only has to stop short of them
        reach = np.linalg.norm(T[j] - T[i]) / 2 if j in THUMBS else np.linalg.norm(T[j] - T[i]) - TOP_W / 2 - 1.0
        poly = poly ^ half_plane(u @ k["x"], u @ k["y"], reach - margin[i, j])
    return poly.offset(-2.5, m3.JoinType.Round).offset(2.5, m3.JoinType.Round)

def thumb_shapes(H, leans, shell):
    margin = {(i, j): CLEAR / 2 for i in THUMBS for j in range(31)}
    for _ in range(60):
        polys = {i: thumb_poly(i, H, leans, margin) for i in THUMBS}
        for i in THUMBS:
            shell[i] = thumb_outer(H, polys[i])
        bad = [(i, j) for i, j in NEAR if (i in THUMBS or j in THUMBS) and gap(shell[i], i, shell[j], j) < CLEAR]
        if not bad:
            break
        for i, j in bad:
            if i in THUMBS: margin[i, j] += 0.2
            if j in THUMBS: margin[j, i] += 0.2
    assert not bad, f"thumb caps still too close: {bad}"
    exts = {}
    for i in THUMBS:
        x0, y0, x1, y1 = polys[i].bounds()
        exts[i] = [-x0, x1, -y0, y1]
    return polys, exts, shell

# ---- build ------------------------------------------------------------------
_case = None

def case_solid():
    global _case
    if _case is None:
        _case = m3.Manifold(m3.Mesh(np.array(CASE.vertices, np.float32), np.array(CASE.faces, np.uint32)))
        assert _case.volume() > 0, "case mesh unusable"
    return _case

def relieve(s, i, mirror):
    """Trim whatever would hit the case at the bottom of the press."""
    t = s.mirror((1, 0, 0)) if mirror else s
    placed = place(t, i, press=TRAVEL + 0.3)
    cut = placed ^ case_solid()
    if cut.volume() < 0.05:
        return s, 0.0
    k = KEYS[i]
    R = np.column_stack([k["x"], k["y"], k["n"]])
    o = k["p"] + k["n"] * (BASE - TRAVEL - 0.3)
    back = (placed - case_solid()).transform(np.column_stack([R.T, -R.T @ o]))
    back = max(back.decompose(), key=lambda q: q.volume())
    return (back.mirror((1, 0, 0)) if mirror else back), cut.volume()
def to_mesh(s):
    g = s.to_mesh()
    return trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts), process=False)

def report(H, leans, scale, left_bad):
    names = legend_table(LEFT)
    eased = {names[i]: f"{scale[i]:.0%}" for i in FINGERS if scale[i] < 0.999}
    print(f"height {H}: keys eased (share of full lean kept): {eased or 'none'}")
    print(f"  finger pairs still under {CLEAR} mm: {[(names[i], names[j]) for i, j in left_bad] or 'none'}")
    for label, i in (("E", cols[3][1]), ("3", cols[3][0]), ("5", cols[5][0])):
        T = lambda q, h: KEYS[q]["p"] + KEYS[q]["n"] * (BASE + h)
        k = KEYS[i]
        new = np.linalg.norm(T(i, H) + k["x"] * leans[i][0] + k["y"] * leans[i][1] - T(D, H))
        now = np.linalg.norm(T(i, 8) - T(D, 8))
        print(f"  reach {label}: {now:.1f} -> {new:.1f} mm, top {np.linalg.norm(leans[i]):.1f} mm off its switch")

if __name__ == "__main__":
    if "--check" in sys.argv:
        H = float(sys.argv[sys.argv.index("--check") + 1])
        leans, scale, exts, shell, left_bad, polys = lay_out(H)
        report(H, leans, scale, left_bad)
        sys.exit()

    H = HEIGHT
    tag = ""
    if "--height" in sys.argv:   # a second set, kept apart from the default one
        H = HEIGHT = float(sys.argv[sys.argv.index("--height") + 1])
        tag = f"-{H:g}mm"
        OUT = HERE / f"print{tag}"
    leans, scale, exts, shell, left_bad, polys = lay_out(H)
    report(H, leans, scale, left_bad)
    print("thumb top extents (w x d):", [f"{e[0] + e[1]:.1f}x{e[2] + e[3]:.1f}" for e in exts.values()])

    solids, problems, volume = {}, [], 0.0
    shutil.rmtree(OUT, ignore_errors=True)
    for side, table in (("left", LEFT), ("right", RIGHT)):
        (OUT / side).mkdir(parents=True)
        names = legend_table(table)
        mirror = side == "right"
        for n, i in enumerate(FINGERS + THUMBS):
            if i in FINGERS:
                lean = leans[i] * (np.array([-1, 1]) if mirror else 1)
                s = cap(H, lean, FEXT, engraving(i, table), bump=i == F_KEY)
                label = NAMES.get(names[i], names[i].lower())
            else:
                e, poly = exts[i], polys[i]
                if mirror:
                    e, poly = (e[1], e[0], e[2], e[3]), poly.mirror((1.0, 0.0))
                s = cap(H, (0, 0), e, poly=poly, bump=i == THUMB_HOME)
                label = f"thumb{THUMBS.index(i) + 1}"
            s, trimmed = relieve(s, i, mirror)
            if trimmed:
                print(f"  trimmed {side} {label} skirt for case clearance ({trimmed:.0f} mm3)")
            s = s.simplify(0.02)
            pieces = sorted(s.decompose(), key=lambda q: -q.volume())
            if len(pieces) > 1:   # boolean crumbs are dropped, anything bigger is reported
                if sum(q.volume() for q in pieces[1:]) > 0.5:
                    problems.append((side, label, "loose pieces", [round(q.volume(), 2) for q in pieces[1:]]))
                s = pieces[0]
            mesh = to_mesh(s)
            mesh.export(OUT / side / f"{n + 1:02d}_{label}.stl")
            mesh = trimesh.load(OUT / side / f"{n + 1:02d}_{label}.stl")   # as a slicer will read it
            if not mesh.is_watertight:
                problems.append((side, label, "not watertight"))
            volume += s.volume()
            solids[side, i] = s
    print(f"STLs written: {len(solids)}; problems: {problems or 'none'}")
    print(f"solid plastic: {volume / 1000:.0f} cm3, about {volume * 1.24 / 1000:.0f} g PLA, {volume * 1.24 / 1000 / 62:.1f} g per cap")

    names = legend_table(LEFT)
    hits = {names.get(i, "thumb"): round(v, 1) for i in range(31)
            if (v := (place(solids["left", i], i, press=TRAVEL) ^ case_solid()).volume()) > 0.5}
    print("left caps still touching the case when pressed:", hits or "none")

    # stem fit test: three short stems, 1, 2 and 3 dots = tight, normal, loose
    (OUT / "test").mkdir()
    parts = []
    for n, slop_in in enumerate((0.1, 0.2, 0.3)):
        w, d = 7.2 - 2 * SLOP, 5.5 - 2 * SLOP
        plate = m3.Manifold.cube((14, 14, 1.4), True).translate((0, 0, 5.7))
        post = hull(loop(-w / 2, w / 2, -d / 2, d / 2, 1.0, 0) + loop(-w / 2, w / 2, -d / 2, d / 2, 1.0, 5.2))
        cut = (m3.Manifold.cube((4.03 + slop_in, 1.25 + slop_in / 3, THROW + 0.1), True)
               + m3.Manifold.cube((1.15 + slop_in / 3, 8, THROW + 0.1), True)).translate((0, 0, THROW / 2 - 0.05))
        t = plate + post - cut
        for q in range(n + 1):
            t -= m3.Manifold.sphere(0.9, 32).translate((-4 + q * 2.6, 4.5, 6.4))
        parts.append(t.translate((n * 17, 0, 0)))
    to_mesh(m3.Manifold.compose(parts)).export(OUT / "test" / "stem_fit_1tight_2normal_3loose.stl")
    for f in ("_3.stl", "_5.stl", "_d.stl", "_f.stl", "_thumb?.stl"):
        for p in (OUT / "left").glob("*" + f):
            shutil.copy(p, OUT / "test" / p.name)

    import plates
    plates.plate(sorted((OUT / "left").glob("*.stl")) + sorted((OUT / "right").glob("*.stl")),
                 OUT / "plate-all.stl")
    plates.plate(sorted((OUT / "test").glob("*.stl")), OUT / "plate-test.stl")

    import viewer
    viewer.write(sys.modules[__name__], solids, HERE / f"viewer{tag}.html")
