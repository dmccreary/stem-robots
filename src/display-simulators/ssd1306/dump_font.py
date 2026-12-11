#!/usr/bin/env python3
"""Read MicroPython's built-in 8x8 font off a real board.

framebuf.text() draws with a font that is compiled into MicroPython
(extmod/font_petme128_8x8.h). To draw text exactly the way a Pico does,
the simulator needs that font. This script asks a connected board to draw
each character from 32 to 127 into an 8x8 framebuffer and send the bytes
back, then writes them to ssd1306_sim/font.py.

Run it once, with a Pico running MicroPython plugged in and Thonny closed:

    python3 dump_font.py                  # finds the board by itself
    python3 dump_font.py --port /dev/cu.usbmodem1101

No board handy? The font is also inside every MicroPython firmware file,
so the script can find it in the .uf2 file you flash a Pico with:

    python3 dump_font.py --uf2 ~/Downloads/RPI_PICO-20260824-v1.29.0.uf2
"""

import argparse
import struct
import subprocess
import sys
from pathlib import Path

BOARD_CODE = """
import framebuf
fb = framebuf.FrameBuffer(bytearray(8), 8, 8, framebuf.MONO_VLSB)
out = []
for c in range(32, 128):
    fb.fill(0)
    fb.text(chr(c), 0, 0, 1)
    out.append(bytes(fb).hex())
import sys
print('FONT', ''.join(out), sys.version)
"""

HEADER = '''"""MicroPython's built-in 8x8 framebuf font (font_petme128_8x8).

Characters 32 to 127, 8 bytes each. Each byte is one column of the
character, top pixel in bit 0 (the MONO_VLSB layout). Made by
dump_font.py, from a board or a firmware file; do not edit by hand.

Source: {board}
"""

FONT = bytes.fromhex(
{lines}
)
'''


# The Thinking Spot Bot's real logo screen starts with "The" drawn at (0, 0),
# so its first 24 bytes are the font's T, h and e (checks/fixtures). We look
# for those three letters in a firmware file to find where the font starts.
GLYPHS = {"T": "0001017f7f010100", "h": "007f7f04047c7800", "e": "00387c54545c5800"}


def flash_image(uf2_path):
    """Put a .uf2 file's 256-byte pieces back together into one flash image."""
    data = Path(uf2_path).expanduser().read_bytes()
    pieces = {}
    for i in range(0, len(data) - 511, 512):
        magic0, magic1, flags, address, size = struct.unpack_from("<5I", data, i)
        if magic0 == 0x0A324655 and magic1 == 0x9E5D5157 and not flags & 1:
            pieces[address] = data[i + 32:i + 32 + size]
    if not pieces:
        sys.exit(f"{uf2_path} is not a UF2 firmware file")
    start = min(pieces)
    image = bytearray(max(a + len(p) for a, p in pieces.items()) - start)
    for address, piece in pieces.items():
        image[address - start:address - start + len(piece)] = piece
    return bytes(image)


def font_from_uf2(uf2_path):
    image = flash_image(uf2_path)
    glyph = {c: bytes.fromhex(h) for c, h in GLYPHS.items()}
    found = []
    pos = image.find(glyph["T"])
    while pos != -1:
        base = pos - (ord("T") - 32) * 8
        if base >= 0 and image[base:base + 8] == bytes(8) and all(
                image[base + (ord(c) - 32) * 8:][:8] == g for c, g in glyph.items()):
            found.append(base)
        pos = image.find(glyph["T"], pos + 1)
    if len(found) != 1:
        sys.exit(f"Expected one font table in {uf2_path}, found {len(found)}")
    return image[found[0]:found[0] + 96 * 8].hex(), f"firmware file {Path(uf2_path).name}"


def font_from_board(port):
    run = subprocess.run(["mpremote", "connect", port, "exec", BOARD_CODE],
                         capture_output=True, text=True)
    line = next((l for l in run.stdout.splitlines() if l.startswith("FONT ")), None)
    if line is None:
        sys.exit("Could not read the font. Is the board plugged in, and is Thonny "
                 "closed?\n" + run.stdout + run.stderr)
    _, hexdata, board = line.strip().split(" ", 2)
    return hexdata, board


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", default="auto", help="serial port (default: auto)")
    ap.add_argument("--uf2", help="read the font from this firmware file instead of a board")
    args = ap.parse_args()

    hexdata, board = font_from_uf2(args.uf2) if args.uf2 else font_from_board(args.port)
    if len(hexdata) != 96 * 8 * 2:
        sys.exit(f"Expected {96 * 8} bytes of font, got {len(hexdata) // 2}")

    lines = "\n".join(f'    "{hexdata[i:i + 64]}"  # {chr(32 + i // 16)!r}'
                      f'..{chr(32 + i // 16 + 3)!r}'
                      for i in range(0, len(hexdata), 64))
    out = Path(__file__).resolve().parent / "ssd1306_sim" / "font.py"
    out.write_text(HEADER.format(board=board, lines=lines))
    print(f"wrote {out} (96 characters from {board})")


if __name__ == "__main__":
    main()
