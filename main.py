#!/usr/bin/env python3
"""Cutest Dog Picture Showdown -- entrypoint (harness program/v1).

Copies the bundled entry image (entry.png, JPEG bytes) to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png) and verifies
the copy is byte-identical via SHA-256.

Standard library only. No image decoding, no Pillow, no network.
The output is fully deterministic: the same input bytes every run.
"""

import hashlib
import os
import shutil
import sys

SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"

JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG"


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, SOURCE_NAME)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, OUTPUT_NAME)

    with open(src, "rb") as fh:
        magic = fh.read(4)
    if len(magic) == 0:
        print("error: source image is empty", file=sys.stderr)
        return 1
    if not (magic[:3] == JPEG_MAGIC or magic[:4] == PNG_MAGIC):
        print("error: source image is not a JPEG or PNG", file=sys.stderr)
        return 1

    src_sha = sha256_of(src)
    src_size = os.path.getsize(src)
    if src_size == 0:
        print("error: source image has size 0", file=sys.stderr)
        return 1

    shutil.copyfile(src, dst)

    dst_size = os.path.getsize(dst)
    if dst_size >= 1048576:
        print("error: output is %d bytes, must be under 1 MiB" % dst_size,
              file=sys.stderr)
        return 1

    dst_sha = sha256_of(dst)
    if dst_sha != src_sha:
        print("error: output SHA-256 mismatch", file=sys.stderr)
        print("  source: %s" % src_sha, file=sys.stderr)
        print("  output: %s" % dst_sha, file=sys.stderr)
        return 1

    print("Cutest Dog Picture Showdown")
    print("output: %s" % dst)
    print("format: %s" % ("JPEG" if magic[:3] == JPEG_MAGIC else "PNG"))
    print("size: %d bytes" % src_size)
    print("sha256: %s" % dst_sha)
    print("verified: output is byte-identical to entry.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
