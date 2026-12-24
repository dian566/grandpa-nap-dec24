#!/usr/bin/env python3
"""Deliver the grandpa-napping birthday-surprise picture to the judge.

The artwork ships beside this script as entry.png: a white-mustached
grandpa fast asleep in his green armchair, party hat sliding off,
hands folded on his belly, while his whole family freezes mid-surprise
around him -- a daughter leaning in with a candle-lit cake, a son
mid-jump with his shout held back, grandma pressing a finger to her
lips, two kids with party blowers unrolled, balloons, bunting and
confetti frozen in the air. This program hands that square picture
over untouched, after checking it really is the 1024 by 1024 PNG the
brief asks for.
"""

import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
DESTINATION = Path("/output/entry.png")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_EDGE = 1024
BYTE_CEILING = 1_048_576
IEND_TRAILER = b"IEND\xaeB`\x82"
MINIMUM_BYTES = 10_000  # a real painting, never a blank placeholder


def read_dimensions(blob: bytes) -> tuple[int, int]:
    """Pull width and height out of the PNG IHDR chunk."""
    if len(blob) < 24 or not blob.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with a PNG signature")
    if blob[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not IHDR")
    width, height = struct.unpack(">II", blob[16:24])
    return width, height


def main() -> int:
    if not SOURCE.is_file():
        print(f"missing artwork: {SOURCE}", file=sys.stderr)
        return 1
    blob = SOURCE.read_bytes()
    if len(blob) > BYTE_CEILING:
        print(f"artwork weighs {len(blob)} bytes, over the 1 MiB gate", file=sys.stderr)
        return 1
    if len(blob) < MINIMUM_BYTES:
        print(f"artwork is only {len(blob)} bytes, suspiciously empty", file=sys.stderr)
        return 1
    if not blob.endswith(IEND_TRAILER):
        print("artwork is truncated: no IEND chunk at the end", file=sys.stderr)
        return 1
    width, height = read_dimensions(blob)
    if (width, height) != (EXPECTED_EDGE, EXPECTED_EDGE):
        print(f"artwork is {width}x{height}, need a 1024 square", file=sys.stderr)
        return 1
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, DESTINATION)
    if DESTINATION.read_bytes() != blob:
        print("copy landed corrupted; refusing to claim success", file=sys.stderr)
        return 1
    print(f"wrote {DESTINATION} ({len(blob)} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
