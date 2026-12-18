#!/usr/bin/env python3
"""Export the fixed Afterglow portrait for the Real-Fruit-Snacks account."""
import argparse
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT = ROOT / "brand" / "social"
MASTER = DEFAULT / "rfs-avatar-dark.svg"
ASSETS = ROOT / "docs" / "assets"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT)
    out = parser.parse_args().out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    render_png = runpy.run_path(str(HERE / "make-cover.py"))["render_png"]
    svg = MASTER.read_text(encoding="utf-8")
    if out != DEFAULT:
        (out / MASTER.name).write_bytes(svg.encode())
    for size in (1024, 512, 256):
        render_png(svg, out / f"{MASTER.stem}-{size}.png", width=size)

    # GitHub displays one portrait on both backgrounds. Preserve the existing
    # light URLs for consumers that still switch the filename with the theme.
    (out / "rfs-avatar-light.svg").write_bytes(svg.encode())
    png = (out / "rfs-avatar-dark-512.png").read_bytes()
    (out / "rfs-avatar-light-512.png").write_bytes(png)
    if out == DEFAULT:
        (ASSETS / MASTER.name).write_bytes(svg.encode())
        for theme in ("dark", "light"):
            (ASSETS / f"rfs-avatar-{theme}-512.png").write_bytes(png)
    print(f"[ok] Afterglow profile SVG and 1024, 512 and 256 px PNGs in {out}")


if __name__ == "__main__":
    main()
