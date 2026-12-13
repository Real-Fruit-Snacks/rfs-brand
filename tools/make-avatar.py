#!/usr/bin/env python3
"""Export the Sunrise profile picture with room for a circular crop."""
import argparse
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT = ROOT / "brand" / "social"
spec = importlib.util.spec_from_file_location("marks", HERE / "make-marks.py")
marks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(marks)
identity = marks.load("make-identity")
raster = marks.load("make-app-icon")


def avatar(theme="dark"):
    # The lower corners of the baseline need clearance inside a circular crop.
    svg = raster.build_square_svg(identity.sunrise(theme, "square"), .875)
    return svg.replace('width="64" height="64"', 'width="1024" height="1024"', 1) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT)
    out = parser.parse_args().out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    for theme, sizes in (("dark", (1024, 512, 256)), ("light", (512,))):
        svg = avatar(theme)
        (out / f"rfs-avatar-{theme}.svg").write_bytes(svg.encode())
        for size in sizes:
            path = out / f"rfs-avatar-{theme}-{size}.png"
            identity.cover.render_png(svg, path, width=size)
            if out == DEFAULT and size == 512:
                (identity.ASSETS / path.name).write_bytes(path.read_bytes())
    print(f"[ok] Sunrise profile images in {out}")


if __name__ == "__main__":
    main()
