"""Deliver the finished front page to the grading sandbox.

The picture is rendered by build.py (Pillow, run locally before submit).
This module uses only the standard library: it reads the finished PNG
that sits next to this file, checks the PNG signature, and copies the
identical bytes into the grader's output folder, reporting size and
checksum so a runner can confirm the delivery landed intact.

Sandbox rule: the repository directory is mounted read-only in the
grader, so this module must never write back into its own folder.
The delivered copy goes only to MAKEFUN_OUTPUT_DIR, mode 0644. When
that variable is unset (a local run), the copy goes to ./output/
instead, so the module still works off-sandbox without touching the
repository.
"""

import hashlib
import os
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def deliver():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    payload = source.read_bytes()
    if not payload.startswith(PNG_MAGIC):
        raise ValueError("entry.png is not a PNG file")
    fingerprint = hashlib.md5(payload).hexdigest()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if out_dir:
        destination = Path(out_dir)
    else:
        destination = here / "output"
        destination.mkdir(exist_ok=True)
    target = destination / "entry.png"
    target.write_bytes(payload)
    os.chmod(target, 0o644)
    print("delivered entry.png: %d bytes, md5 %s"
          % (len(payload), fingerprint))
    return fingerprint


deliver()
