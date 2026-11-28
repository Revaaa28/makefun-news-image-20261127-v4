# SPDX-License-Identifier: MIT
"""Delivery shim for the news-image-20261127 v4 entry.

The grading sandbox runs this module with a bare Python 3.13
interpreter: standard library only, no network, no Pillow. All of
the actual drawing happened earlier, offline, when draw.py rendered
entry.png next to this file. What remains at run time is a single,
boring, reliable job: hand those finished bytes to the output
directory exactly as they are, byte for byte.

Where the bytes land:
  * the directory named by the ENTRY_OUTPUT_DIR environment
    variable when it is set and non-empty;
  * /output otherwise.

The output directory is created when it does not exist yet, and a
one-line confirmation is printed so the run leaves a trace in the
logs.
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

# The poster lives beside this module; resolve through __file__ so
# the caller's working directory never matters.
POSTER = Path(__file__).resolve().parent / "entry.png"

FALLBACK_DIR = Path("/output")
ENV_KEY = "ENTRY_OUTPUT_DIR"


def pick_output_dir() -> Path:
    """Return the directory the poster should be delivered to."""
    override = os.environ.get(ENV_KEY, "").strip()
    return Path(override) if override else FALLBACK_DIR


def deliver() -> Path:
    """Copy the poster into the output directory; return its path."""
    if not POSTER.is_file():
        raise FileNotFoundError(f"poster not found: {POSTER}")
    target_dir = pick_output_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / POSTER.name
    shutil.copyfile(POSTER, target)
    return target


def main() -> int:
    try:
        target = deliver()
    except OSError as exc:
        print(f"delivery failed: {exc}", file=sys.stderr)
        return 1
    print(f"entry.png delivered: {POSTER} -> {target} "
          f"({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
