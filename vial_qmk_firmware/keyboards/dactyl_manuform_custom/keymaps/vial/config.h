// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

// ── Vial ────────────────────────────────────────────────────────────────────
// Unique 8-byte UID — generated randomly for this keyboard.
// Re-generate with: python3 -c "import os; print(', '.join(hex(b) for b in os.urandom(8)))"
#define VIAL_KEYBOARD_UID {0x4A, 0xC3, 0x1F, 0xE7, 0x82, 0x5B, 0xD9, 0x06}

// Security: require two keys to be held simultaneously before Vial can make
// changes.  Keys are identified by (row, col) in the full 12-row matrix.
// Tab = L00 = matrix [0,0]; Esc = L10 = matrix [0,1].
#define VIAL_UNLOCK_COMBO_ROWS {0, 0}
#define VIAL_UNLOCK_COMBO_COLS {0, 1}

// Number of layers exposed to Vial
#define DYNAMIC_KEYMAP_LAYER_COUNT 5

// Handedness stored in EEPROM — set once per half with qmk flash -bl uf2-split-left/right
#define EE_HANDS

// Bootmagic: hold the top outer key while plugging in to reach the bootloader.
// Left uses the default matrix [0,0]; the right half needs its own position.
#define BOOTMAGIC_ROW_RIGHT 6
#define BOOTMAGIC_COLUMN_RIGHT 4

// ── Home row mods and combos (values from the Corne's ZMK config) ───────────
#define TAPPING_TERM 280
#define QUICK_TAP_TERM_PER_KEY
#define PERMISSIVE_HOLD_PER_KEY
#define CHORDAL_HOLD        // hold only with the other hand or a thumb
#define FLOW_TAP_TERM 150   // ZMK require-prior-idle
#define COMBO_TERM 50
#define COMBO_SHOULD_TRIGGER
#define VIAL_COMBO_ENTRIES 32
