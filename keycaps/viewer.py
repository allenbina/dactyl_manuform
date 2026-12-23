"""Mouse-rotatable page showing the generated caps on the real case."""
import numpy as np, trimesh
import plotly.graph_objects as go

def write(mk, solids, path):
    _page(mk, {f"{mk.HEIGHT:g} mm": solids}, path)

def compare(mk, folders, path):
    """folders: {button label: STL output folder}. One page, one button each."""
    import manifold3d as m3
    order, variants = mk.FINGERS + mk.THUMBS, {}
    for label, folder in folders.items():
        solids = variants[label] = {}
        for side in ("left", "right"):
            for f in sorted((folder / side).glob("*.stl")):
                t = trimesh.load(f)
                solids[side, order[int(f.name[:2]) - 1]] = m3.Manifold(
                    m3.Mesh(np.array(t.vertices, np.float32), np.array(t.faces, np.uint32)))
    _page(mk, variants, path)

def _page(mk, variants, path):
    right_case = trimesh.load(mk.PRINTS / "case" / "cosmotyl-caseright.stl")
    mx = right_case.bounds[0][0] + mk.CASE.bounds[1][0]
    shift = mk.CASE.bounds[1][0] - right_case.bounds[0][0] + 40

    def trace(parts, color, name):
        V, F, o = [], [], 0
        for v, f in parts:
            V.append(v); F.append(f + o); o += len(v)
        V, F = np.vstack(V).round(2), np.vstack(F)
        return go.Mesh3d(x=V[:, 0], y=V[:, 1], z=V[:, 2], i=F[:, 0], j=F[:, 1], k=F[:, 2], color=color,
                         flatshading=True, name=name, hoverinfo="name",
                         lighting=dict(ambient=.5, diffuse=.75, specular=.1, facenormalsepsilon=1e-15, vertexnormalsepsilon=1e-15), lightposition=dict(x=-200, y=-300, z=600))

    def world(solid, i, side):
        k = mk.KEYS[i]
        m = mk.to_mesh(solid)
        if side == "left":
            x, base = k["x"], k["p"] + k["n"] * mk.BASE
            y, n = k["y"], k["n"]
        else:  # mirrored switch position; cap keeps its own handedness
            flip = np.array([-1, 1, 1])
            x, y, n = -k["x"] * flip, k["y"] * flip, k["n"] * flip
            base = (k["p"] + k["n"] * mk.BASE) * flip + [mx + shift, 0, 0]
        return m.vertices @ np.column_stack([x, y, n]).T + base, m.faces

    traces = [trace([(mk.CASE.vertices, mk.CASE.faces)], "#222222", "case"),
              trace([(right_case.vertices + [shift, 0, 0], right_case.faces)], "#222222", "case")]
    fixed, per = len(traces), 3
    for n, solids in enumerate(variants.values()):
        thumbs, fingers, homes = [], [], []
        for (side, i), s in solids.items():
            part = world(s, i, side)
            (homes if i in (mk.F_KEY, mk.THUMB_HOME) else thumbs if i in mk.THUMBS else fingers).append(part)
        for t in (trace(fingers, "#b9c0d6", "finger cap"), trace(homes, "#f4c542", "key with a bump"),
                  trace(thumbs, "#8f95ad", "thumb cap")):
            t.visible = n == 0
            traces.append(t)
    labels = list(variants)
    heights = [dict(label=l, method="update",
                    args=[{"visible": [t < fixed or (t - fixed) // per == n for t in range(len(traces))]},
                          {"title.text": f"{l} | drag to rotate, scroll to zoom, right-drag to pan"}])
               for n, l in enumerate(labels)]
    cam = lambda e: {"scene.camera": dict(eye=dict(x=e[0], y=e[1], z=e[2]), up=dict(x=0, y=0, z=1))}
    views = (("Your view", (0, -1.0, 1.1)), ("Top", (0, -0.01, 1.7)), ("Front", (0, -1.7, 0.15)),
             ("Side", (-1.7, 0, 0.15)), ("Closer", (0, -0.5, 0.55)))
    fig = go.Figure(traces)
    fig.update_layout(
        title=dict(text=f"{labels[0]} | drag to rotate, scroll to zoom, right-drag to pan"),
        updatemenus=[dict(type="buttons", direction="right", x=0, y=0, xanchor="left", yanchor="bottom",
                          buttons=[dict(label=l, method="relayout", args=[cam(e)]) for l, e in views])]
        + ([dict(type="buttons", direction="right", x=0, y=1, xanchor="left", yanchor="top", buttons=heights, font=dict(size=22), borderwidth=3, bordercolor="#d9534f")]
           if len(labels) > 1 else []),
        scene=dict(aspectmode="data", xaxis_visible=False, yaxis_visible=False, zaxis_visible=False,
                   camera=dict(eye=dict(x=0, y=-1.0, z=1.1))),
        margin=dict(l=0, r=0, t=90, b=0), showlegend=False)
    fig.write_html(path, include_plotlyjs=True, config=dict(responsive=True), default_height="100vh",
                   div_id="viewer")   # fixed id, so an unchanged design gives an unchanged file
    print("viewer:", path)
