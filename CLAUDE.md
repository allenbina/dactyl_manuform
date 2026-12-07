# Dactyl Manuform Keyboard

## Hardware
- **Controller**: Raspberry Pi Pico (RP2040) — VCC-GND YD RP2040 variant, one per half
- **Split**: half-duplex serial on **GP16** (confirmed working; GP17 does not link the halves)
- **Matrix**: 6 rows × 6 cols per half = 36 positions, 31 physical keys per side (62 total)
- **Diode direction**: ROW2COL
- **Left half (DACTL)** row pins: GP2–GP7, col pins: GP8, GP9, GP10, GP12, GP13, GP14
- **Right half (DACTR)** row pins: GP2–GP7, col pins: GP8, GP9, GP10, GP11, GP12, GP13

## Current firmware
- **Vial QMK** — compiled and ready to flash
- Flash files (repo root):
  - `dactyl_manuform_custom_vial_left.uf2` — for left half (handedness baked in)
  - `dactyl_manuform_custom_vial_right.uf2` — for right half (handedness baked in)
- Keyboard source: `vial_qmk_firmware/keyboards/dactyl_manuform_custom/`
- Old KMK firmware (no longer active): `pog_firmware/DACTL/` and `pog_firmware/DACTR/`

## Vial QMK build notes
- Serial driver must be set to `vendor` (RP2040 PIO) in `keyboard.json` — bitbang does not work
- `EE_HANDS` is defined in `keymaps/vial/config.h` — do NOT use `split.handedness.method` in `keyboard.json` (not valid in this QMK schema)
- `VIAL_INSECURE = yes` (always unlocked, user's choice) compiles out VIA's bootloader jump, so `keymap.c` handles it in `raw_hid_receive_kb`

## Build and flash (on the Windows laptop)
```bash
tools/build.sh                              # Docker Desktop must be running; writes both UF2s
.venv/Scripts/python tools/flash.py left    # or right: whichever half has USB
```
- `flash.py` switches the half to the bootloader over USB, copies the UF2 and checks which side came back
- No-software fallbacks: hold the top outer key while plugging in (resets Vial settings), or BOOTSEL
- A new build resets the keymap saved by Vial — export it from Vial first

## Keymap
- Mirrors the Corne: `corne-j-keyboard-zmk/config/eyelash_corne.keymap` (home row mods, combos, layers Sym/Mouse/Nav/Num)
- Thumb numbering (user's): top row 1-3 and bottom 4-5, counted from the OUTER edge on both halves. Thumbs rest on 2, the middle (Enter left, Space right); Corne thumbs 1,2,3 (inner to outer) map to 2,1,3, so Backspace and arrows sit on key 1
- `QMK_SETTINGS = no`: tapping behaviour is in `config.h` and `keymap.c`. Combos and the Shift+Esc override are Vial entries seeded on first boot
- Keymap-only changes need just the USB-connected (left) half flashed; split/matrix changes need both

## Keycaps (`keycaps/`, details in its README)
- Generated 14 mm leaned caps; `keycaps/.venv/Scripts/python make.py` run from `keycaps/` rebuilds `print/` and `viewer.html`
- Engraved legends follow the base layer in `keymap.c`, but are typed into `make.py` (`LEFT`, `RIGHT`), so a keymap change does not update them
- Function over looks: do not trade clearance, reach or feel for appearance

## Open items
- Keycaps are not printed yet. Print `keycaps/print/plate-test.stl` and get feedback before the full plate
- Offered, not yet approved: a script to pull Vial changes off the keyboard into git and restore them after a flash. Until then a flash wipes Vial edits: snapshot and compare first
- Thumb keys 4 and 5 are unassigned

## Repo layout
```
dactyl_manuform_custom_vial_left.uf2    # Flash to left half
dactyl_manuform_custom_vial_right.uf2   # Flash to right half
dactyl_manuform_custom_vial.uf2         # Generic (no handedness — do not use directly)
vial_qmk_firmware/
  keyboards/dactyl_manuform_custom/
    keyboard.json                 # Board config (serial driver: vendor, RP2040)
    keymaps/vial/
      config.h                   # EE_HANDS, Vial UID, unlock combo
      keymap.c                   # Default keymap (reprogrammable via Vial)
      rules.mk
      vial.json
pog_firmware/
  DACTL/                         # Old KMK left half firmware
  DACTR/                         # Old KMK right half firmware
stls/                            # 3D print files
keycaps/                         # Custom keycap generator + print files (see keycaps/README.md)
pictures/                        # Build photos
videos/                          # Build videos
```
