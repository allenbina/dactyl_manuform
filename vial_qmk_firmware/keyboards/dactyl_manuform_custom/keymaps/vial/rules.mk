# Enable VIA base (required by Vial)
VIA_ENABLE = yes

# Enable Vial on top of VIA
VIAL_ENABLE = yes

# Always unlocked: lets the host send "jump to bootloader" without a key combo.
# Any program on the connected computer can also remap or reflash the keyboard.
VIAL_INSECURE = yes

# Vial's "QMK Settings" tab would override the per-key home row settings in keymap.c.
QMK_SETTINGS = no
