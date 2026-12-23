# Keycaps

Custom MX keycaps for this keyboard, made to shorten the reach between keys. The switches are about
22.4 mm apart, so each cap is 14 mm tall and its top leans toward the middle of its half.

**Printed so far** (PLA, A1 mini): one D cap with hole2, and the three stem testers. Seat height, wobble
and the large thumb tops are still untested.

![From the typing position](images/front-view.png)
![From above](images/top.png)
![From the front edge](images/side.png)
![Thumb cluster](images/thumbs.png)

Pictures are renders; yellow marks the keys with a bump. For a 3D view you can rotate, download
[viewer.html](viewer.html) and open it in a browser (GitHub only shows its code).

## What they are
- Dished top with rounded edges; hollow, walls about 1.4 mm
- Letters sunk 0.6 mm (fill with nail polish), number row with shift symbols; outer columns, lower pair and thumbs blank
- Bumps on F, J and the middle top thumb key
- Thumb tops fill toward each other
- Reach from D: E 18.6 → 15.0 mm, 3 36.8 → 30.3 mm, 5 54.3 → 45.5 mm (calculated)

## Decisions so far
- The problem is reach, not looks: function comes first, and clearances are checked in code rather than by eye
- The case stays; only the caps change. First printed at home on a Bambu A1 mini
- 14 mm: picked between 13 and 15. 19 mm was too tall and collided at a 12% lean
- Outer column leans less so nothing collides; thumbs do not lean
- Sides stay closed: holes would save little weight and weaken the cap
- Stem hole: hole1. It comes off like a normal key; hole2 came off fairly easily, hole3 too easily. It may
  stretch a little, so check the test plate for loosening or cracks
- Not modelled: tilting the top surface toward the finger, true Dygma Defy thumb sculpting

## After the test print
| Finding | Change in `make.py` |
|---|---|
| Caps too tight, or stems crack | raise `INNER_SLOP` (now 0.1 = hole1; 0.15 = hole1.5, 0.2 = hole2) |
| Far keys (3, 5) stick | lower `PULL` (now 0.12) |
| Wobble, or hands too high | lower `HEIGHT` (now 14) |
| Thumbs catch two keys or stick | raise `CLEAR` or lower `THUMB_MAX` |
| Caps sit higher or lower than expected | `SEAT` (assumed 6.6) |

Then rerun `make.py` and check that it reports no problems.

## Printing
Everything printable is in [`prints/`](../prints/). The file names
give the stem hole size: hole1 tight, hole2 normal, hole3 loose. Print in this order:

1. `tests/stem_fit_hole1_hole2_hole3.stl`: stem fit test (1, 2, 3 dots = hole1, hole2, hole3). Done.
   Use a brim, the stems are small on the bed.
2. `tests/plate-test_hole1.stl`: the 3, 5, D, F caps and the left thumbs, 97 x 70 mm.
   `tests/thumbs-top-left_hole1.stl` is only the left half's top thumb row (caps thumb5, thumb1, thumb3).
3. `keycaps/plate-all_hole1.stl`: all 62 caps, 215 x 155 mm. Fits an Ender 3 or a Bambu A1, **not an A1 mini**
   (180 mm bed); there, print the single caps from `keycaps/left` and `keycaps/right` in batches.

`tests/keycap_D_hole2.3mf` is one D cap set up in Bambu Studio for an A1 mini and PLA.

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

Add a small brim if parts do not stick to the bed.

## Regenerating
Setup and commands are in [BUILD.md](../BUILD.md).
Settings are at the top of `make.py`. Switch positions are read from `../prints/case/` (Cosmos export).
Cherry stem dimensions come from [KeyV2](https://github.com/rsheldiii/KeyV2) (GPL-3.0).
