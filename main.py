#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry.

Ships one picture of my cat: cat.png, a fluffy orange tabby kitten
in a sunbeam, generated for this entry. On every run the program
validates the picture against the contest gate (a whole PNG, at most
1024x1024 pixels and 1 MiB) and writes it byte for byte to
$MAKEFUN_OUTPUT_DIR/entry.png, the one file the judge reads.

Stdlib only, no network, no randomness, no clock: the same bytes
come out on every run.
"""

import os
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def read_picture(path):
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        return None, f"cat.png is {len(data)} bytes, over the 1 MiB gate"
    if data[:8] != PNG_MAGIC:
        return None, "cat.png is not a PNG file"
    if len(data) < 33 or data[12:16] != b"IHDR":
        return None, "cat.png has no IHDR chunk"
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        return None, f"cat.png is {width}x{height}, over the 1024x1024 gate"
    return (data, width, height), None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    picture, error = read_picture(os.path.join(here, "cat.png"))
    if error is not None:
        return fail(error)
    data, width, height = picture
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as handle:
        handle.write(data)
    os.chmod(out_path, 0o644)
    print(f"entry.png: {width}x{height} PNG, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
