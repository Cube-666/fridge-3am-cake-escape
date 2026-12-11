#!/usr/bin/env python3
"""The Fridge at 3 A.M. -- one image, written to /output/entry.png.

The scene: a slice of chocolate cake tiptoes off its plate carrying a
tiny suitcase, leaving frosting footprints across the shelf, while the
milk carton on night-watch duty sleeps through the whole escape and
three pickles plus two eggs watch in horror from behind the jam jar.
One frame, one joke, readable at thumbnail size.

The artwork was generated for this entry and is shipped in the repo as
entry.png (1024x1024, under the 1 MiB gate). This program is stdlib
only so it runs in the make.fun sandbox with no Pillow and no network:
it validates the shipped PNG (signature, IHDR dimensions, size cap)
and copies its exact bytes to the output directory, so every run
writes a byte-identical image.

Output directory: $MAKEFUN_OUTPUT_DIR if set, otherwise /output.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # the gate: at most 1 MiB
MAX_SIDE = 1024  # the gate: at most 1024 by 1024 pixels


def output_dir() -> Path:
    """Where the sandbox expects the single output image."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Path(configured) if configured else Path("/output")


def source_image() -> Path:
    """The artwork shipped beside this file in the repository."""
    return Path(__file__).resolve().parent / "entry.png"


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width and height from the IHDR chunk of a PNG byte string."""
    if len(data) < 24 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG (bad signature)")
    if data[12:16] != b"IHDR":
        raise ValueError("not a PNG (first chunk is not IHDR)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate(path: Path) -> tuple[int, int, int]:
    """Check the shipped image against the gate; return (w, h, bytes)."""
    if not path.is_file():
        raise FileNotFoundError(f"missing artwork: {path}")
    size = path.stat().st_size
    if size > MAX_BYTES:
        raise ValueError(f"artwork is {size} bytes, over the 1 MiB gate")
    with path.open("rb") as handle:
        header = handle.read(24)
    width, height = png_dimensions(header)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"artwork is {width}x{height}, over the 1024 gate")
    if width == 0 or height == 0:
        raise ValueError("artwork has a zero dimension")
    return width, height, size


def main() -> int:
    src = source_image()
    try:
        width, height, size = validate(src)
    except (FileNotFoundError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1
    dest_dir = output_dir()
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.png"
    # Copy bytes verbatim: no re-encoding, so two runs are identical
    # and the judged image is exactly the artwork inspected here.
    if dest.resolve() != src.resolve():
        shutil.copyfile(src, dest)
    print(f"wrote {dest} ({width}x{height}, {size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
