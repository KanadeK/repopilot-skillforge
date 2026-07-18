from __future__ import annotations

import json
import struct
import sys
import zlib
from pathlib import Path

WIDTH = 1200
HEIGHT = 675

FONT = {
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "/": ["00001", "00010", "00100", "01000", "10000", "00000", "00000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "11100"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
}


def chunk(kind: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    )


def put_rect(
    pixels: bytearray, x: int, y: int, width: int, height: int, color: tuple[int, int, int]
) -> None:
    for row in range(max(0, y), min(HEIGHT, y + height)):
        base = row * WIDTH * 3
        for col in range(max(0, x), min(WIDTH, x + width)):
            index = base + col * 3
            pixels[index : index + 3] = bytes(color)


def draw_text(
    pixels: bytearray, x: int, y: int, text: str, scale: int, color: tuple[int, int, int]
) -> None:
    cursor = x
    for char in text.upper():
        glyph = FONT.get(char, FONT[" "])
        for row, pattern in enumerate(glyph):
            for col, bit in enumerate(pattern):
                if bit == "1":
                    put_rect(pixels, cursor + col * scale, y + row * scale, scale, scale, color)
        cursor += 6 * scale


def write_png(path: Path, pixels: bytearray) -> None:
    raw = bytearray()
    for y in range(HEIGHT):
        raw.append(0)
        start = y * WIDTH * 3
        raw.extend(pixels[start : start + WIDTH * 3])
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def main() -> int:
    demo_root = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    analysis = json.loads((demo_root / "analysis.json").read_text(encoding="utf-8"))
    pixels = bytearray([11, 18, 32] * WIDTH * HEIGHT)
    put_rect(pixels, 56, 52, 1088, 570, (18, 28, 47))
    put_rect(pixels, 56, 52, 1088, 58, (36, 52, 76))
    for x, color in [(84, (245, 91, 91)), (116, (244, 191, 79)), (148, (77, 207, 115))]:
        put_rect(pixels, x, 76, 16, 16, color)
    draw_text(pixels, 88, 150, "REPOPILOT SKILLFORGE", 8, (234, 240, 255))
    draw_text(pixels, 92, 236, "SCAN TESTS/FIXTURES/PYTHON", 4, (143, 188, 255))
    draw_text(pixels, 92, 300, f"{analysis['primary_ecosystem']} PYTEST UV", 5, (139, 233, 192))
    draw_text(pixels, 92, 372, "GENERATED 5 FILES", 5, (255, 216, 135))
    draw_text(pixels, 92, 442, "AGENTS GENERATED MD", 3, (202, 211, 235))
    draw_text(pixels, 92, 486, "SKILLS REVIEW RELEASE", 3, (202, 211, 235))
    draw_text(pixels, 92, 530, "COMMANDS MD ANALYSIS JSON", 3, (202, 211, 235))
    draw_text(pixels, 92, 574, "DOCTOR HEALTHY CURRENT", 3, (139, 233, 192))
    write_png(output, pixels)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
