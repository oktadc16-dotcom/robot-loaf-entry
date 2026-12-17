#!/usr/bin/env python3
"""Write the entry picture: a tiny robot proudly holding its lopsided loaf.

The scene is built around one comic contrast that reads at a glance:
a flour-dusted kitchen robot, smaller than its own sourdough, hugging
the loaf up like a trophy while one side of the bread droops flat.
The picture ships in this repository as ``loaf.jpg`` (1024x1024 JPEG);
this program validates it against the bounty gate and copies it to
``/output/entry.png`` exactly as judged.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576  # 1 MiB gate
EXPECTED = (1024, 1024)


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) from a JPEG's start-of-frame marker."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("loaf.jpg is not a JPEG")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the dimensions
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    raise ValueError("no start-of-frame marker in loaf.jpg")


def write_entry() -> str:
    """Validate the shipped picture and write it to /output/entry.png."""
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "loaf.jpg")
    with open(source, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture breaks the gate: {len(data)} bytes")
    if jpeg_size(data) != EXPECTED:
        raise ValueError(f"picture breaks the gate: {jpeg_size(data)}")
    try:
        os.makedirs("/output", exist_ok=True)
        target = "/output/entry.png"
        shutil.copyfile(source, target)
    except OSError:
        # Local runs may not have a writable /output; fall back beside cwd.
        target = "./entry.png"
        shutil.copyfile(source, target)
    return target


if __name__ == "__main__":
    # Deterministic: same shipped picture, same bytes, every run.
    print(write_entry())
    sys.exit(0)
