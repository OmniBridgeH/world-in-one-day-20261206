#!/usr/bin/env python3
"""make.fun news-image-20261206 entry: copies the entry image held in
this repository to /output/entry.png, byte for byte. Standard library
only, no network, deterministic.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(out_dir):
        out_dir = "."
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    print(f"copied {SRC} -> {dst} ({os.path.getsize(dst)} bytes)")


if __name__ == "__main__":
    main()
