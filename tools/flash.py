r"""Flash the half that has USB, without touching the keyboard.

Usage: .venv\Scripts\python tools\flash.py left|right
Setup: python -m venv .venv && .venv\Scripts\pip install hidapi
"""
import os
import shutil
import string
import sys
import time
from pathlib import Path

import hid

ID_BOOTLOADER_JUMP = 0x0B
ID_GET_HAND = 0x40


def bootloader_drive():
    for letter in string.ascii_uppercase:
        if os.path.exists(f"{letter}:/INFO_UF2.TXT"):
            return f"{letter}:/"


def command(cmd):
    """Send one command to the keyboard. Returns the reply, or None if no keyboard."""
    for info in hid.enumerate(0xFEED, 0x0000):
        if info["usage_page"] == 0xFF60 and info["usage"] == 0x61:
            dev = hid.device()
            dev.open_path(info["path"])
            try:
                dev.write(bytes([0, cmd]) + bytes(31))
                return dev.read(32, 1000) or None
            finally:
                dev.close()


def hand():
    """'left', 'right', or None if there is no keyboard or its firmware is too old."""
    reply = command(ID_GET_HAND)
    if reply and reply[0] == ID_GET_HAND:
        return "left" if reply[1] else "right"


def wait_for(check, what, seconds=20):
    end = time.time() + seconds
    while time.time() < end:
        try:
            result = check()
        except OSError:
            result = None
        if result:
            return result
        time.sleep(0.5)
    sys.exit(f"timed out waiting for {what}")


def main():
    if sys.argv[1:] not in (["left"], ["right"]):
        sys.exit(__doc__)
    side = sys.argv[1]
    uf2 = Path(__file__).resolve().parent.parent / f"dactyl_manuform_custom_vial_{side}.uf2"

    drive = bootloader_drive()
    if not drive:
        found = hand()
        if found is None:
            sys.exit("No keyboard that takes this command. Hold the top outer key while plugging in, then rerun.")
        if found != side:
            sys.exit(f"The connected half says it is the {found} one, not {side}. Nothing flashed.")
        command(ID_BOOTLOADER_JUMP)
        drive = wait_for(bootloader_drive, "the RPI-RP2 drive")

    print(f"copying {uf2.name} to {drive}")
    shutil.copy(uf2, drive)
    found = wait_for(hand, "the keyboard to come back")
    if found != side:
        sys.exit(f"Flashed, but the half reports {found}, expected {side}.")
    print(f"done: {side} half is running and reports {found}")


if __name__ == "__main__":
    main()
