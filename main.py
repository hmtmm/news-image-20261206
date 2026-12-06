#!/usr/bin/env python3
"""Entry program for news-image-20261206.

Copies the bundled entry.png (the 6 December 2026 front page drawn by
draw_image_20261206.py) to $MAKEFUN_OUTPUT_DIR/entry.png (default
/output). Before writing it checks the PNG signature, the 1024x1024
IHDR dimensions, the 1 MiB size cap and the trailing IEND chunk, then
reads the output back and compares it byte for byte with the source,
so two runs always produce identical bytes. Standard library only;
no network, no randomness.
"""
import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

SIZE_LIMIT = 1_048_576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_DIMS = (1024, 1024)


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    raise SystemExit(1)


def validate(blob):
    """Check the bundled image; return (width, height).

    Walks every PNG chunk, verifying lengths, the CRC of each chunk,
    the 1024x1024 IHDR dimensions and the trailing IEND chunk, so a
    truncated or corrupted file is refused before it is copied.
    """
    if len(blob) > SIZE_LIMIT:
        fail(f"entry.png is {len(blob)} bytes, over the 1 MiB limit")
    if blob[:8] != PNG_MAGIC:
        fail("entry.png does not start with the PNG signature")
    if len(blob) < 33 or blob[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk where expected")
    width, height = struct.unpack(">II", blob[16:24])
    if (width, height) != EXPECTED_DIMS:
        fail(f"entry.png is {width}x{height}, expected 1024x1024")
    pos = 8
    seen_iend = False
    while pos + 12 <= len(blob):
        length = struct.unpack(">I", blob[pos:pos + 4])[0]
        ctype = blob[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(blob):
            fail(f"entry.png chunk {ctype!r} runs past the end of the file")
        stored_crc = struct.unpack(">I", blob[end - 4:end])[0]
        actual_crc = zlib.crc32(ctype + blob[pos + 8:end - 4]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            fail(f"entry.png chunk {ctype!r} has a bad CRC")
        pos = end
        if ctype == b"IEND":
            seen_iend = True
            break
    if not seen_iend or pos != len(blob):
        fail("entry.png has no IEND chunk at the end (truncated file)")
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target = out_dir / "entry.png"

    blob = source.read_bytes()
    width, height = validate(blob)

    out_dir.mkdir(parents=True, exist_ok=True)
    target.write_bytes(blob)

    written = target.read_bytes()
    if written != blob:
        fail("output differs from the bundled entry.png")

    digest = hashlib.sha256(blob).hexdigest()
    print(f"entry.png: {len(blob)} bytes, {width}x{height}, sha256 {digest}")
    print(f"wrote {target} ({len(written)} bytes, byte-identical)")


if __name__ == "__main__":
    main()
