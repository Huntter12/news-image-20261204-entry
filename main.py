"""Deliver the finished front page for the grading sandbox.

The picture is rendered by build.py (Pillow, run locally before submit).
This module runs with only the standard library, so it does not render
anything itself: it reads the finished PNG next to this file, checks the
PNG signature, and writes the same bytes back out, reporting the size
and checksum so a runner can confirm the delivery landed intact.
"""

import hashlib
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def deliver():
    here = Path(__file__).resolve().parent
    target = here / "entry.png"
    payload = target.read_bytes()
    if not payload.startswith(PNG_MAGIC):
        raise ValueError("entry.png is not a PNG file")
    fingerprint = hashlib.md5(payload).hexdigest()
    target.write_bytes(payload)
    print("delivered entry.png: %d bytes, md5 %s" % (len(payload),
                                                      fingerprint))
    return fingerprint


deliver()
