# Keycaps

Custom MX keycaps for this keyboard, made to shorten the reach between keys. The switches are about
22.4 mm apart, so each cap is 14 mm tall and its top leans toward the middle of its half.

**Printed so far** (A1 mini): in Bambu PLA Basic, one D cap (hole2), the three stem testers and thumb caps; in
SUNLU PLA+ 2.0, finger caps with hole1, which turned out much too tight.

> **The design is changing.** The files here are still the first version. Next: key tops 18 x 17 mm apart
> (Choc spacing), bigger faces, maybe lower caps, and a bigger stem hole. See [Next version](#next-version-choc-spacing).

![First test print on the left half](images/first-test-print.jpg)

*First test print (hole1): 3, E, D, C, 4, R, F, V and the top thumb row. The faces are small for the space they have.*

![From the typing position](images/front-view.png)
![From above](images/top.png)
![From the front edge](images/side.png)
![Thumb cluster](images/thumbs.png)

The other pictures are renders; yellow marks the keys with a bump. For a 3D view you can rotate, download
[viewer.html](viewer.html) and open it in a browser (GitHub only shows its code).

## What they are
- Dished top with rounded edges; hollow, walls about 1.4 mm
- Letters sunk 0.6 mm (fill with nail polish), number row with shift symbols; outer columns, lower pair and thumbs blank
- Bumps on F, J and the middle top thumb key
- Thumb tops fill toward each other
- Reach from D: E 18.6 → 15.0 mm, 3 36.8 → 30.3 mm, 5 54.3 → 45.5 mm (calculated)

## Next version: Choc spacing
**Planned, not in `make.py` yet.** Target for the finger keys: tops **18 mm apart side to side, 17 mm up and down**.

**Why:** the owner tried the first caps and found them a bit too aggressive, and is comfortable on Choc keyboards.
Measured on the model, the first version is tighter than Choc up and down:

| Centre to centre of the tops, main finger keys | Up/down | Side to side |
|---|---|---|
| Switches in the case | 23 mm | 21-23 mm |
| First version (14 mm, leaning toward D both ways) | 15.2-15.8 mm | 17.1-18.7 mm |
| **Target (Choc)** | **17 mm** | **18 mm** |
| Normal MX, flat | 19 mm | 19 mm |

**Where the spacing comes from**
- Up/down it is the curve: each row is tilted 15° from the next, so the taller the cap, the closer the tops. Normal
  8 mm caps would end up about 18.6 mm apart, so the case seems made for ordinary MX caps (its Cosmos settings are not in
  this repo, so that is a guess). At 14 mm the curve alone gives about 17 mm; the lean on top of it was too much.
- Side to side the columns tilt only about 5° toward each other, so the curve helps little and the lean is needed.

**Bigger faces:** in the first version every finger key has the same 11.6 x 13.2 mm face, which looks and feels small
for the space around it. The owner asked for faces closer to Choc size. The next version grows each face on its own, on
each side, until it is 0.8 mm from its neighbour with either key pressed. That gives about 16 x 15.5 mm, at any
of these heights (a whole Choc cap is about 17.5 x 16.5 mm). One shared size for all keys would stop at 13-15 mm wide.
The cap body gets slimmer to make room: 17 mm instead of 18.1, with 1.2 mm walls instead of 1.4.

**Height:** still open, 12 to 14 mm. Calculated for all finger keys, outer column included:

| Height | Face width x depth | Side to side spacing |
|---|---|---|
| 14 mm | 15.0-17.0 x 15.2-15.8 mm | 17.3-19.1 mm |
| 13 mm | 14.4-17.0 x 15.2-15.8 mm | 17.5-19.2 mm |
| 12 mm | 14.4-17.2 x 15.2-15.8 mm | 17.7-19.5 mm |

The wide end is the outer column (Esc, Tab, Ctrl). Up and down it stays at 17 mm.

Cost: D to 3 grows from about 31 to 34 mm. The thumb keys are not part of this. Their part of the case curves the other
way, so tall caps spread apart, and the far ones are still hard to reach; they need their own design.

## Decisions so far
- The problem is reach, not looks: function comes first, and clearances are checked in code rather than by eye
- The case stays; only the caps change. First printed at home on a Bambu A1 mini
- 14 mm: picked between 13 and 15. 19 mm was too tall and collided at a 12% lean. May drop to 12 or 13, see above
- Outer column leans less so nothing collides; thumbs do not lean
- Sides stay closed: holes would save little weight and weaken the cap
- Stem hole: depends on the filament. In Bambu PLA Basic the hole1 tester came off like a normal key, so the files here
  use hole1. In SUNLU PLA+ 2.0, hole1 caps are much too tight and hole2 fits better, so the next version uses hole2
- Not modelled: tilting the top surface toward the finger, true Dygma Defy thumb sculpting

## After the test print
| Finding | Change in `make.py` |
|---|---|
| Caps too tight, or stems crack | raise `INNER_SLOP` (now 0.1 = hole1; 0.15 = hole1.5, 0.2 = hole2). Do not force tight caps onto the switches |
| Far keys (3, 5) stick | lower `PULL` (now 0.12) |
| Wobble, or hands too high | lower `HEIGHT` (now 14) |
| Thumbs catch two keys or stick | raise `CLEAR` or lower `THUMB_MAX` |
| Caps sit higher or lower than expected | `SEAT` (assumed 6.6) |

Then rerun `make.py` and check that it reports no problems.

## Printing
**Wait before printing the hole1 caps in SUNLU PLA+ 2.0: they are too tight.**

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
