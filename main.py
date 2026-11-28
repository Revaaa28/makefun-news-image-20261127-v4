#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""make.fun entry — news-image-20261127.

Copies the committed poster (entry.png, rendered locally by draw.py)
to /output/entry.png, byte for byte. Standard library only.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("ENTRY_OUTPUT_DIR", "/output")
DST = os.path.join(OUT_DIR, "entry.png")


def main():
    with open(SRC, "rb") as f:
        data = f.read()
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(DST, "wb") as f:
        f.write(data)
    print(f"wrote {DST} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
