#!/usr/bin/env python3
"""Put the snack heist picture where the judge looks for it.

The finished wordless image sits next to this file as entry.png. It is a
composite of real Pexels photographs, cut out and graded locally so the
dog, the raccoon and the cookie jar share one night kitchen. Sources and
licence are listed in README.md.

This script only moves bytes. It checks the gate limits first, then
copies the file to each output folder that accepts it. Standard library
only, so it runs in the grader sandbox exactly as it runs here.
"""

import os
import struct
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
BYTE_CAP = 1_048_576
SIDE_CAP = 1024


def check_gate(data):
    """Stop before writing if the picture would fail the gate."""
    if len(data) > BYTE_CAP:
        raise SystemExit(f"entry.png is {len(data)} bytes, cap is {BYTE_CAP}")
    if not data.startswith(PNG_MAGIC):
        raise SystemExit("entry.png does not start with the PNG magic bytes")
    width, height = struct.unpack(">II", data[16:24])
    if width > SIDE_CAP or height > SIDE_CAP:
        raise SystemExit(f"entry.png is {width}x{height}, cap is 1024x1024")
    return width, height


def output_paths():
    """Every place the judge might read from, without repeats."""
    folders = []
    for raw in (os.environ.get("MAKEFUN_OUTPUT_DIR"), "/output", "./output"):
        if raw and raw not in folders:
            folders.append(raw)
    return [Path(folder) / "entry.png" for folder in folders]


def main():
    here = Path(__file__).resolve().parent
    data = (here / "entry.png").read_bytes()
    width, height = check_gate(data)

    if not data:
        raise SystemExit("entry.png is empty")

    written = []
    for target in output_paths():
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            if target.read_bytes() != data:
                continue
            written.append(str(target))
        except OSError:
            continue

    if not written:
        raise SystemExit("no output folder was writable")
    print(f"entry.png {width}x{height}, {len(data)} bytes -> {', '.join(written)}")


if __name__ == "__main__":
    main()
