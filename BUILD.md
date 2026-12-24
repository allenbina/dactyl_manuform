# Build it yourself

How to rebuild everything in this repo from a fresh clone: keycaps, test prints and firmware.
Commands run from the repo root in Git Bash on Windows, where all of this was made and tested.
On Linux or macOS the env's Python is `.venv/bin/python`; that is untested, and `tools/flash.py` is Windows only.

## 1. Set up Python
Needs Python (tested with 3.14). One virtual env covers the keycap generator and the flash tool.
```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
```
`.venv/` is git-ignored. New dependency: install it in `.venv` and add its pinned version to `requirements.txt`.

## 2. Keycaps
```bash
.venv/Scripts/python keycaps/make.py               # about 15 seconds
.venv/Scripts/python keycaps/make.py --check 13    # only report clearances for a 13 mm cap
.venv/Scripts/python keycaps/make.py --height 15   # a second set, in prints/keycaps-15mm and tests-15mm
```
- **Input:** `prints/case/cosmotyl-caseleft.stl`. Switch positions are measured from it; `cosmotyl-caseright.stl` is
  only used for the 3D view. Both are exports from [Cosmos](https://ryanis.cool/cosmos/).
- **Settings:** at the top of `keycaps/make.py` (height, lean, clearance, stem hole). A new key spacing (18 x 17 mm) is
  planned but not in the code yet; the reasons are in [keycaps/README.md](keycaps/README.md#next-version-choc-spacing).
- **Output:** `prints/keycaps/` (deleted and rebuilt each run, so keep nothing of your own there), the generated
  STLs in `prints/tests/`, and `keycaps/viewer.html` (3D view, committed; `--height` views are git-ignored).
- **Good run:** it says `STLs written: 62; problems: none` and `none` for finger pairs and for caps touching the case.
  With the same settings and package versions, `git status` shows no changed STLs.

The generator only fits this case. For another keyboard, the case STL, key layout and lettering in `make.py` all need changing.

### 3D viewer
`keycaps/viewer.html` shows all 62 caps on the case. Download it and open it in a browser: drag to rotate, scroll
to zoom. It is one file (about 10 MB) and works offline. GitHub only shows its code.

- **Build it:** `make.py` writes it at the end of every normal run; there is no separate command.
- **Other heights:** `--height 15` writes `keycaps/viewer-15mm.html`, which is git-ignored.
- **Change it:** colors, camera views and buttons are in `keycaps/viewer.py` (made with Plotly). Edit, then rerun `make.py`.
- Commit the new `viewer.html` together with the STLs, so it always shows the current design.

### Stem hole size
File names end in the hole size, set by `INNER_SLOP` in `make.py`:

| Name | `INNER_SLOP` | Bambu PLA Basic (stem testers) | SUNLU PLA+ 2.0 (caps) |
|---|---|---|---|
| `hole1` | 0.1 | Comes off like a normal keycap. **Used for the current files** | Much too tight |
| `hole2` | 0.2 | Comes off fairly easily | Fits better than `hole1`. **Use this for SUNLU** |
| `hole3` | 0.3 | Comes off too easily | Not tested |

The right size changed with the filament on the same printer (A1 mini), so repeat the stem test for every new filament. After changing it, the old `prints/tests/plate-test_*.stl` stays
behind under its old name; delete it.

### Print and test, smallest first
1. Print `prints/tests/stem_fit_hole1_hole2_hole3.stl` with a 5 mm outer brim. The dots give the hole size.
   Pick the one that grips like a normal keycap, set `INNER_SLOP` and rerun `make.py`.
2. Print `prints/tests/plate-test_<hole>.stl`: the 3, 5, D, F and left thumb caps. Check reach, wobble, height,
   and that the stems do not loosen or crack.
3. Print the full set.

Slicer settings, and what to change after each finding, are in [keycaps/README.md](keycaps/README.md).

## 3. Firmware
Needs Docker Desktop, running. The first build downloads the Vial QMK source.
```bash
tools/build.sh                               # writes the left and right .uf2 files to the repo root
.venv/Scripts/python tools/flash.py left     # or right: whichever half has the USB cable
```
**A new build resets the keymap saved in Vial, so export it from Vial first.** Hardware and build notes are in
[CLAUDE.md](CLAUDE.md), manual flashing in [FLASH_INSTRUCTIONS.md](FLASH_INSTRUCTIONS.md).

## For agents
- Read [CLAUDE.md](CLAUDE.md) first. Use the repo's `.venv`; never install into the system Python.
- Change `make.py` and regenerate. Do not edit generated STLs by hand, and commit them together with the code change.
- Ask the owner right before anything that heats, moves, loads or prints on the 3D printer, and before flashing.
