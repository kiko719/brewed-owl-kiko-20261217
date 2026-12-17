#!/usr/bin/env python3
"""Sleep-autopilot owl barista entry: copy the bundled PNG to the output dir.

Stdlib only. Validates the PNG signature, IHDR dimensions (1024x1024),
and the 1 MiB size cap before copying, so a corrupt asset fails loudly
instead of producing a silent bad submission.
"""
import os
import shutil
import struct
import sys

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1048576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def validate_png(path):
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, over the {MAX_BYTES} cap")
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise ValueError("entry.png does not start with a PNG signature")
    if header[12:16] != b"IHDR":
        raise ValueError("entry.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    return size, width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    size, width, height = validate_png(source)
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")
    if os.path.abspath(destination) != os.path.abspath(source):
        shutil.copyfile(source, destination)
    copied = os.path.getsize(destination)
    if copied != size:
        raise ValueError(f"copied {copied} bytes, expected {size}")
    print(f"entry.png {width}x{height} {size} bytes -> {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
