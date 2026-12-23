#!/usr/bin/env python3
"""Deliver the finished picture to the grader's output folder.

The picture itself — a golden retriever caught beside the Christmas
dinner it wrecked, cranberry sauce on its muzzle and paws, a holly
sprig on its head, a wooden sign insisting IT WASN'T ME — is painted
ahead of time by gen_image.py and stored here as entry.png. This
script does nothing creative: it checks that the stored picture is a
genuine square PNG (1024 by 1024 pixels, no bigger than one mebibyte)
and then copies its bytes unchanged to /output/entry.png.

Only the standard library is used, so the script runs anywhere the
grader runs it, with no network access and no extra packages.
"""
import hashlib
import os
import shutil
import struct

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BUNDLED = os.path.join(BASE_DIR, "entry.png")
TARGET = "/output/entry.png"
SIZE_LIMIT = 1048576
SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def _read_prefix(path, count):
    """Return the first `count` bytes of `path`."""
    with open(path, "rb") as stream:
        return stream.read(count)


def _png_dimensions(path):
    """Read the width and height out of a PNG header, or complain.

    The first 33 bytes hold the eight-byte signature followed by the
    IHDR chunk, whose first eight payload bytes are the width and
    height as big-endian integers.
    """
    prefix = _read_prefix(path, 33)
    if len(prefix) < 33 or prefix[:8] != PNG_MAGIC:
        raise ValueError("entry.png is not a PNG file")
    if prefix[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    return struct.unpack(">II", prefix[16:24])


def _require_square(path):
    """Insist the bundled picture is exactly 1024 by 1024 pixels."""
    width, height = _png_dimensions(path)
    if width != SIDE or height != SIDE:
        raise SystemExit("entry.png must be %dx%d, got %dx%d"
                         % (SIDE, SIDE, width, height))
    return width, height


def _require_small_enough(path):
    """Insist the bundled picture fits inside the one-mebibyte cap."""
    total = os.path.getsize(path)
    if total > SIZE_LIMIT:
        raise SystemExit("entry.png must be at most 1 MiB, got %d bytes"
                         % total)
    return total


def _fingerprint(path):
    """Return the SHA-256 hex digest of a file's contents."""
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _publish(source, destination):
    """Copy `source` to `destination`, creating the folder if needed."""
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    shutil.copyfile(source, destination)


def run():
    width, height = _require_square(BUNDLED)
    total = _require_small_enough(BUNDLED)
    _publish(BUNDLED, TARGET)
    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (TARGET, width, height, total, _fingerprint(TARGET)))


if __name__ == "__main__":
    run()
