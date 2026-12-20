#!/usr/bin/env python3
"""Deliver the snack heist picture to the folder the judge reads.

The finished wordless image is committed next to this file as entry.png.
Round 3 scene: the guard dog is fast asleep on the kitchen floor while
a raccoon stands on the counter next to the tipped cookie jar. Cookies
are falling out of the jar, and one has landed on the dog's face. He
does not wake up. The picture is a composite of real Pexels
photographs, cut out and graded into one night kitchen. Sources and
licence are listed in README.md.

This script only moves bytes. It checks the size caps first, then
copies the file to each output folder that accepts it. Standard
library only, so it runs in the grader sandbox exactly as it runs here.
"""

import os
import struct
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
BYTE_CAP = 1_048_576
SIDE_CAP = 1024


def check_caps(data):
    """Stop before writing if the picture would fail the gate."""
    if not data:
        raise SystemExit("entry.png is empty")
    if len(data) > BYTE_CAP:
        raise SystemExit(f"entry.png is {len(data)} bytes, cap is {BYTE_CAP}")
    if not data.startswith(PNG_MAGIC):
        raise SystemExit("entry.png does not start with the PNG magic bytes")
    width, height = struct.unpack(">II", data[16:24])
    if width > SIDE_CAP or height > SIDE_CAP:
        raise SystemExit(f"entry.png is {width}x{height}, cap is 1024x1024")
    return width, height


def output_targets():
    """Every place the judge might read from, without repeats."""
    folders = []
    for raw in (os.environ.get("MAKEFUN_OUTPUT_DIR"), "/output", "./output"):
        if raw and raw not in folders:
            folders.append(raw)
    return [Path(folder) / "entry.png" for folder in folders]


def main():
    here = Path(__file__).resolve().parent
    data = (here / "entry.png").read_bytes()
    width, height = check_caps(data)

    written = []
    for target in output_targets():
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            if target.read_bytes() == data:
                written.append(str(target))
        except OSError:
            continue

    if not written:
        raise SystemExit("no output folder was writable")
    # One line is enough for the grader log: what landed, and where.
    print(f"entry.png {width}x{height}, {len(data)} bytes -> {', '.join(written)}")


if __name__ == "__main__":
    main()
