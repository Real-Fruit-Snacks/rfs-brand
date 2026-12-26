#!/usr/bin/env python3
"""Rebuild all artwork, icons and token files in this checkout.

    python tools/make-all.py

It runs each generator in order and stops at the first one that fails. Run make-downloads.py
afterwards to rebuild the ZIPs. Without a change to a drawing, no SVG changes.
"""
from pathlib import Path
import subprocess
import sys
import time

TOOLS = Path(__file__).resolve().parent
# The product kits and sample covers reuse the marks and the Afterglow landscape, so those come first.
# make-marks.py runs make-identity.py and make-favicons.py too.
STEPS = (
    ["make-marks.py"], ["make-icons.py"], ["make-avatar.py"], ["make-afterglow.py"], ["make-org-art.py"],
    ["make-cover.py", "docs/assets/cover.toml"], ["make-product-examples.py"], ["make-art-kit.py"], ["make-tokens.py"],
)


def main():
    for name, *args in STEPS:
        start = time.monotonic()
        code = subprocess.run([sys.executable, str(TOOLS / name), *args], cwd=TOOLS.parent, check=False).returncode
        if code:
            sys.exit(f"[x] {name} failed with exit code {code}")
        print(f"[ok] {name} in {time.monotonic() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
