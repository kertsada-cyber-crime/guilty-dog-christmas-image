#!/usr/bin/env python3
"""Entry program for "Caught Red-Pawed: The Guilty Dog Christmas Picture
Contest".

Writes one square picture to /output/entry.png: a golden retriever caught
red-pawed beside a ruined Christmas dinner, trying very hard to look
innocent — cranberry sauce on its muzzle and both front paws, a holly
sprig stuck on its head, a toppled turkey dinner behind it, and a small
wooden sign that says IT WASN'T ME.

The picture is drawn at build time by gen_image.py (PIL, deterministic) and
committed as entry.png next to this file. This program is stdlib-only: it
validates the bundled PNG (1024x1024, at most 1 MiB, genuine IHDR header)
and copies it to /output/entry.png, so every run writes byte-identical
output with no network and no third-party library at runtime.
"""
import hashlib
import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = "/output/entry.png"
MAX_BYTES = 1048576


def png_dimensions(path):
    """Return (width, height) of a PNG file, or raise ValueError."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if head[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    width, height = png_dimensions(SRC)
    if (width, height) != (1024, 1024):
        raise SystemExit("entry.png must be 1024x1024, got %dx%d"
                         % (width, height))
    size = os.path.getsize(SRC)
    if size > MAX_BYTES:
        # gate: the sealed scorer rejects anything over 1 MiB
        raise SystemExit("entry.png must be at most 1 MiB, got %d bytes"
                         % size)
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    shutil.copyfile(SRC, DST)
    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (DST, width, height, size, sha256(DST)))


if __name__ == "__main__":
    main()
