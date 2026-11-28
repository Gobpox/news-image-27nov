#!/usr/bin/env python3
"""Entry point for the news-image-20261127 entry.

Running this file builds the front page: it executes draw.py, which
renders entry.png (1024x1024) and prints its audit report. The data
of record for every figure on the page is figures.json; draw.py
checks its own strings against that registry before drawing.
"""
import hashlib
import pathlib
import runpy

HERE = pathlib.Path(__file__).resolve().parent


def main():
    namespace = runpy.run_path(str(HERE / "draw.py"), run_name="__main__")
    digest = hashlib.sha256((HERE / "entry.png").read_bytes()).hexdigest()
    print(f"ENTRY-PNG-SHA256 {digest}")
    return namespace


if __name__ == "__main__":
    main()
