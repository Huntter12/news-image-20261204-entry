#!/usr/bin/env python3
"""Entry point for the news-image-20261204 program.

Copies the pre-rendered entry.png (produced by build.py) to the output
directory make.fun expects. Uses only the standard library, so it runs
in the grading sandbox where nothing is installed.
"""

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", HERE / "out"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "entry.png", out_dir / "entry.png")


if __name__ == "__main__":
    main()
