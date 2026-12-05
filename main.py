#!/usr/bin/env python3
"""Copy the pre-rendered front page into the make.fun output directory.

Stdlib only: the grading sandbox has no Pillow, so nothing is drawn
here. The image is rendered ahead of time by render.py and shipped
in this repo as entry.png; this script only verifies it and copies it.

Output: $MAKEFUN_OUTPUT_DIR/entry.png (or ./out/entry.png when unset).
Checks before copying: PNG signature, 1024x1024 dimensions from the
IHDR chunk, file size under 1 MiB. Prints the sha256 of the copied file.
"""

import hashlib
import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024


def repo_dir():
    return os.path.dirname(os.path.abspath(__file__))


def read_png_dimensions(path):
    """Return (width, height) parsed from the PNG IHDR chunk."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != PNG_SIGNATURE:
        raise ValueError("%s is not a PNG file (bad signature)" % path)
    chunk_len, chunk_type = struct.unpack(">I4s", head[8:16])
    if chunk_type != b"IHDR" or chunk_len != 13:
        raise ValueError("%s has no valid IHDR chunk" % path)
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    src = os.path.join(repo_dir(), "entry.png")
    if not os.path.isfile(src):
        print("error: %s not found (run render.py first)" % src, file=sys.stderr)
        return 1

    width, height = read_png_dimensions(src)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print(
            "error: entry.png is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT),
            file=sys.stderr,
        )
        return 1

    size = os.path.getsize(src)
    if size >= MAX_BYTES:
        print("error: entry.png is %d bytes, over the 1 MiB limit" % size,
              file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
        os.getcwd(), "out"
    )
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)

    # the copy must be byte-identical to the verified source image
    src_hash = sha256_of(src)
    dst_hash = sha256_of(dst)
    if src_hash != dst_hash:
        print("error: copied file differs from source", file=sys.stderr)
        return 1

    print("copied %s -> %s" % (src, dst))
    print("dimensions: %dx%d" % (width, height))
    print("size: %d bytes" % size)
    print("sha256: %s" % dst_hash)
    return 0


if __name__ == "__main__":
    sys.exit(main())
