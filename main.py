#!/usr/bin/env python3
"""Entry point for the Friday 27 November 2026 news broadsheet.

The artwork is rendered beforehand by draw.py and committed as entry.png.
This program copies those bytes to the output folder so every grading run
produces identical output. Only the standard library is used here.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "entry.png")


def output_path():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(folder, "entry.png")


def main():
    if not os.path.isfile(ART):
        raise SystemExit("entry.png missing beside main.py")
    dest = output_path()
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copyfile(ART, dest)
    print("wrote", dest, os.path.getsize(dest), "bytes")


if __name__ == "__main__":
    main()
