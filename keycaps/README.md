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

## Decisions so far
- The problem is reach, not looks: function comes first, and clearances are checked in code rather than by eye
- The case stays; only the caps change. No printer at home, so someone else prints
- 14 mm: picked between 13 and 15. 19 mm was too tall and collided at a 12% lean
- Outer column leans less so nothing collides; thumbs do not lean
- Sides stay closed: holes would save little weight and weaken the cap
- Not modelled: tilting the top surface toward the finger, true Dygma Defy thumb sculpting

## After the test print
| Finding | Change in `make.py` |
|---|---|
| 1-dot or 3-dot stem fits best | `INNER_SLOP` to 0.1 or 0.3 (now 0.2) |
| Far keys (3, 5) stick | lower `PULL` (now 0.12) |
| Wobble, or hands too high | lower `HEIGHT` (now 14) |
| Thumbs catch two keys or stick | raise `CLEAR` or lower `THUMB_MAX` |
| Caps sit higher or lower than expected | `SEAT` (assumed 6.6) |

Then rerun `make.py` and check that it reports no problems.

## Printing
1. `print/plate-test.stl` first: stem fit test (1, 2, 3 dots = tight, normal, loose; the caps use 2),
   the 3, 5, D, F caps and the left thumbs.
2. `print/plate-all.stl`: all 62 caps. Both plates fit an Ender 3 or a Bambu A1.

Single caps are in `print/left` and `print/right`.

Small first prints are in `test-prints/` (kept when `make.py` runs):
- `stem_fit_1_2_3.stl`: only the three stem testers, reshaped to print without overhangs; use a brim.
  Rebuild with `.venv/Scripts/python test-prints/stem_fit.py`.
- `keycap_D_test.3mf`: one D cap, set up in Bambu Studio for an A1 mini and PLA. Printed without errors.

| Setting | Value |
|---|---|
| Nozzle | 0.4 mm |
| Layer height | 0.12 mm |
| Material | PLA or PETG |
| Walls / infill | 4 walls, 100% infill |
| Supports | Off |
| Orientation and scale | As laid out: no auto-orient, no rescaling |
| Elephant-foot compensation | On (stem slots start on the bed) |
| Vase / spiral mode | Off (it would drop the stems and inner walls) |
| Ironing | Off (tops are dished) |

The slicer may flag overhangs on the stem fit pieces; leave supports off. Add a small brim if they do
not stick to the bed.

## Regenerating
```bash
python -m venv .venv
.venv/Scripts/pip install manifold3d trimesh numpy scipy matplotlib plotly networkx
.venv/Scripts/python make.py                # rebuild print/ and viewer.html (rotatable 3D view)
.venv/Scripts/python make.py --height 15    # a second set in print-15mm/
```
Settings are at the top of `make.py`. Switch positions are read from `case/` (Cosmos export).
Cherry stem dimensions come from [KeyV2](https://github.com/rsheldiii/KeyV2) (GPL-3.0).
