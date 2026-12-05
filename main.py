#!/usr/bin/env python3
"""make.fun entrypoint for news-image-20261205 (program/v1).

Copies entry.png from this repository into the output directory and
validates it. Python standard library ONLY -- no Pillow, no third-party
imports.

Output directory: MAKEFUN_OUTPUT_DIR env var, else this script's own
directory, else /output.
"""
import hashlib
import os
import struct
import sys

MAX_BYTES = 1 * 1024 * 1024        # 1 MiB
MAX_DIM = 1024                     # 1024x1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def output_dir():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    if os.path.isdir(here) and os.access(here, os.W_OK):
        return here
    return "/output"


def validate_png(path):
    """Validate PNG magic, size, and IHDR dimensions. Returns (w, h)."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != PNG_MAGIC:
        fail(f"{path}: not a PNG file (bad magic bytes)")
    if head[12:16] != b"IHDR":
        fail(f"{path}: first chunk is not IHDR")
    w, h = struct.unpack(">II", head[16:24])
    if w > MAX_DIM or h > MAX_DIM:
        fail(f"{path}: dimensions {w}x{h} exceed {MAX_DIM}x{MAX_DIM}")
    return w, h


def main():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    if not os.path.isfile(src):
        fail(f"entry.png not found next to this script: {src}")

    outdir = output_dir()
    try:
        os.makedirs(outdir, exist_ok=True)
    except OSError as exc:
        fail(f"cannot create output dir {outdir}: {exc}")
    dst = os.path.join(outdir, "entry.png")

    if os.path.abspath(src) != os.path.abspath(dst):
        try:
            with open(src, "rb") as fin, open(dst, "wb") as fout:
                fout.write(fin.read())
        except OSError as exc:
            fail(f"copy failed: {exc}")

    size = os.path.getsize(dst)
    if size > MAX_BYTES:
        fail(f"{dst}: {size} bytes exceeds 1 MiB limit")
    w, h = validate_png(dst)

    with open(dst, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    print(f"output: {dst}")
    print(f"bytes: {size}")
    print(f"dimensions: {w}x{h}")
    print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
