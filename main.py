#!/usr/bin/env python3
"""Copy the pre-rendered front page to the grader output directory.

Stdlib only: the grader runs with the standard library alone, so this
file imports nothing beyond os, shutil and sys. The image itself is
rendered at build time by gen.py (Pillow) and shipped as entry.png.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print("missing entry.png next to main.py", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote", dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
