#!/usr/bin/env python3
"""Copy the finished wordless comedy image to where the judge reads it.

The picture itself is committed next to this file as entry.png. It is a
composite of real Pexels photographs (sources and licence in README.md),
assembled locally with Pillow. This program only moves bytes, using the
standard library alone, so it runs the same in the grader sandbox as it
does here.
"""

import os
import struct
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def check_image(data):
    """Refuse anything the gate would refuse, before writing a byte."""
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.png is {len(data)} bytes, over the 1 MiB cap")
    if not data.startswith(PNG_MAGIC):
        raise SystemExit("entry.png is not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"entry.png is {width}x{height}, over 1024x1024")


def destinations():
    seen = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    for raw in (env_dir, "/output", "./output"):
        if raw and raw not in seen:
            seen.append(raw)
    return [Path(raw) / "entry.png" for raw in seen]


def main():
    source = Path(__file__).resolve().parent / "entry.png"
    data = source.read_bytes()
    check_image(data)
    written = 0
    for target in destinations():
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            written += 1
        except OSError:
            continue
    if written == 0:
        raise SystemExit("no writable output directory")
    print(f"entry.png written to {written} place(s), {len(data)} bytes")


if __name__ == "__main__":
    main()
