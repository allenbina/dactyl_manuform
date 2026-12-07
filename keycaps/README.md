# Keycaps

Custom MX keycaps for this keyboard, made to shorten the reach between keys. The switches are about
22.4 mm apart, so each cap is 14 mm tall and its top leans toward the middle of its half.

**Not printed yet.** Stem fit, seat height, wobble and the large thumb tops are untested.

![From the typing position](images/front-view.png)
![From above](images/top.png)
![From the front edge](images/side.png)
![Thumb cluster](images/thumbs.png)

Pictures are renders; yellow marks the keys with a bump.

## What they are
- Dished top with rounded edges; hollow, walls about 1.4 mm
- Letters sunk 0.6 mm (fill with nail polish), number row with shift symbols; outer columns, lower pair and thumbs blank
- Bumps on F, J and the middle top thumb key
- Thumb tops fill toward each other
- Reach from D: E 18.6 → 15.0 mm, 3 36.8 → 30.3 mm, 5 54.3 → 45.5 mm (calculated)

## Printing
1. `print/plate-test.stl` first: stem fit test (1, 2, 3 dots = tight, normal, loose; the caps use 2),
   the 3, 5, D, F caps and the left thumbs.
2. `print/plate-all.stl`: all 62 caps. Both plates fit an Ender 3 or a Bambu A1.

0.4 mm nozzle, 0.12 mm layers, PLA or PETG, as laid out (do not rescale or auto-orient),
elephant-foot compensation on, no supports expected. Single caps are in `print/left` and `print/right`.

## Regenerating
```bash
python -m venv .venv
.venv/Scripts/pip install manifold3d trimesh numpy scipy matplotlib plotly networkx
.venv/Scripts/python make.py                # rebuild print/ and viewer.html (rotatable 3D view)
.venv/Scripts/python make.py --height 15    # a second set in print-15mm/
```
Settings are at the top of `make.py`. Switch positions are read from `case/` (Cosmos export).
Cherry stem dimensions come from [KeyV2](https://github.com/rsheldiii/KeyV2) (GPL-3.0).
