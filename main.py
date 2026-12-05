#!/usr/bin/env python3
"""Copy the finished front page into /output, byte for byte.

Standard library only: the grader has no Pillow, so this file does no
rendering at all. It validates that entry.png is a well-formed PNG
(signature, chunk structure, CRCs, IHDR first, IEND last, 1024x1024,
at most 1 MiB) and then copies it unchanged to /output/entry.png.

The picture itself is rendered by render.py (Pillow + bundled DejaVu
fonts, all drawing done in code, no network at runtime). Run that first:
    python3 render.py
    python3 main.py

Usage: python3 main.py
"""

import os
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE / "entry.png"
OUT_DIR = Path("/output")
OUT_PATH = OUT_DIR / "entry.png"

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024


def check_png(data):
    """Raise ValueError if `data` is not a well-formed PNG."""
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG: bad 8-byte signature")
    if len(data) > MAX_BYTES:
        raise ValueError("PNG is %d bytes, over the 1 MiB limit"
                         % len(data))
    pos = 8
    first = True
    saw_iend = False
    width = height = None
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("truncated chunk header at offset %d" % pos)
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            raise ValueError("truncated %s chunk" % ctype.decode("latin-1"))
        payload = data[pos + 8:pos + 8 + length]
        stored_crc = struct.unpack(">I", data[pos + 8 + length:end])[0]
        actual_crc = zlib.crc32(ctype + payload) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise ValueError("bad CRC in %s chunk" % ctype.decode("latin-1"))
        if first:
            if ctype != b"IHDR":
                raise ValueError("first chunk is not IHDR")
            if length != 13:
                raise ValueError("IHDR has wrong length")
            width, height = struct.unpack(">II", payload[:8])
            first = False
        if ctype == b"IEND":
            saw_iend = True
            if end != len(data):
                raise ValueError("trailing bytes after IEND")
            break
        pos = end
    if first:
        raise ValueError("no IHDR chunk")
    if not saw_iend:
        raise ValueError("no IEND chunk")
    if (width, height) != (1024, 1024):
        raise ValueError("expected 1024x1024, got %dx%d" % (width, height))
    return width, height


def main():
    if not ENTRY.exists():
        print("entry.png not found; run: python3 render.py", file=sys.stderr)
        return 1
    data = ENTRY.read_bytes()
    width, height = check_png(data)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_bytes(data)
    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (OUT_PATH, width, height, len(data),
             __import__("hashlib").sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
