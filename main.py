"""Entry program for make.fun news-image-20261204.

Copies the front-page image this repository holds (entry.png, drawn by
render.py) to the grader's output directory as entry.png.

Standard library only, no network, no randomness: the copy is byte for
byte identical on every run, so the two grader runs write the same bytes.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
import sys

IMAGE_NAME = "entry.png"
MAX_BYTES = 1048576  # the competition caps the image at 1 MiB


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, IMAGE_NAME)
    if not os.path.isfile(source):
        print("missing:", source, file=sys.stderr)
        return 1
    if os.path.getsize(source) > MAX_BYTES:
        print("image over 1 MiB:", source, file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, IMAGE_NAME)
    shutil.copyfile(source, target)
    if sha256_of(source) != sha256_of(target):
        print("copy mismatch", file=sys.stderr)
        return 1
    size = os.path.getsize(target)
    print("wrote %s (%d bytes, sha256 %s)"
          % (target, size, sha256_of(target)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
