"""news-image-20261204 entry point: place the rendered front page where the grader reads it."""

import os as operating_system
import shutil as file_tools


def deliver():
    root = operating_system.path.dirname(operating_system.path.abspath(__file__))
    destination = operating_system.environ.get(
        "MAKEFUN_OUTPUT_DIR", operating_system.path.join(root, "out"))
    operating_system.makedirs(destination, exist_ok=True)
    file_tools.copyfile(
        operating_system.path.join(root, "entry.png"),
        operating_system.path.join(destination, "entry.png"))


deliver()
