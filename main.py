#!/usr/bin/env python3
"""news-image-20261129 entrypoint (@fahimasl, DOT-MAP ATLAS).

Standard library only. The grader runs this in a bare Python 3.13 image
with no third-party packages, so this file imports nothing beyond the
standard library. It copies the pre-rendered entry.png (committed beside
this file, drawn by gen_image.py) into $MAKEFUN_OUTPUT_DIR after checking
the PNG magic bytes, the IHDR dimensions (at most 1024x1024) and the file
size (at most 1 MiB). It writes the exact same bytes on every run.
"""

import os
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
MAX_DIM = 1024


def fail(message):
    sys.stderr.write("main.py: %s\n" % message)
    return 1


def read_png_dimensions(data):
    """Return (width, height) from the IHDR chunk of a PNG byte string."""
    if len(data) < 33:
        raise ValueError("file too short to be a PNG")
    if data[:8] != PNG_MAGIC:
        raise ValueError("not a PNG (bad magic bytes)")
    length = struct.unpack(">I", data[8:12])[0]
    chunk_type = data[12:16]
    if chunk_type != b"IHDR" or length != 13:
        raise ValueError("first chunk is not a 13-byte IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if data[-12:] != struct.pack(">I", 0) + b"IEND" + b"\xaeB`\x82":
        raise ValueError("PNG has no valid IEND trailer (truncated file?)")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not out_dir:
        return fail("MAKEFUN_OUTPUT_DIR is not set")
    try:
        with open(source, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        return fail("cannot read entry.png: %s" % exc)
    try:
        width, height = read_png_dimensions(data)
    except ValueError as exc:
        return fail("entry.png failed validation: %s" % exc)
    if width > MAX_DIM or height > MAX_DIM:
        return fail("entry.png is %dx%d, over the 1024x1024 limit"
                    % (width, height))
    if len(data) > MAX_BYTES:
        return fail("entry.png is %d bytes, over the 1 MiB limit"
                    % len(data))
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as handle:
        handle.write(data)
    sys.stdout.write("wrote %s (%d bytes, %dx%d)\n"
                     % (dest, len(data), width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main())
