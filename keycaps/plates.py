"""Lay the caps out skirt-down on one build plate."""
import numpy as np, trimesh

BED = 215.0   # fits an Ender 3 (220) and a Bambu A1 (256)
GAP = 3.0

def plate(files, path, bed=BED):
    meshes = []
    for f in files:
        m = trimesh.load(f)
        m.apply_translation(-m.bounds[0])          # lowest point on z = 0
        meshes.append(m)
    meshes.sort(key=lambda m: -m.extents[1])       # shelf packing, deepest first
    x = y = row = width = 0.0
    for m in meshes:
        w, d = m.extents[:2]
        if x + w > bed:
            x, y, row = 0.0, y + row + GAP, 0.0
        m.apply_translation((x, y, 0))
        x += w + GAP
        row, width = max(row, d), max(width, x - GAP)
    assert y + row <= bed, f"does not fit: needs {y + row:.0f} mm"
    trimesh.util.concatenate(meshes).export(path)
    print(f"plate {path.name}: {len(meshes)} files, {width:.0f} x {y + row:.0f} mm")
