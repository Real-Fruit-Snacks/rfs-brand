#!/usr/bin/env python3
"""Generate Sunrise under the stable brand, website and download filenames."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PUBLIC = ROOT / "assets"
DOCS = ROOT / "docs" / "assets"
MARK = ROOT / "brand" / "mark"
LOCKUP = ROOT / "brand" / "lockup"
SIZES = (16, 32, 48, 64, 96, 128, 180, 192, 256, 400, 512, 1024)


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    identity = load("make-identity")
    identity.build()
    for folder in (PUBLIC, MARK, LOCKUP):
        folder.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        color = "white" if theme == "dark" else "ink"
        names = {
            "tile": f"rfs-mark-{theme}",
            "small": f"rfs-mark-small-{theme}",
            "mono": f"rfs-mark-mono-{color}",
            "square": f"rfs-mark-{theme}-square",
            "horizontal": f"rfs-lockup-horizontal-{theme}",
            "stacked": f"rfs-lockup-stacked-{theme}",
        }
        for layout, name in names.items():
            folder = LOCKUP if layout in ("horizontal", "stacked") else MARK
            prefix = f"rfs-sunrise-{layout}-{theme}"
            svg = (identity.DEST / f"{prefix}.svg").read_bytes()
            width = identity.LAYOUTS[layout]
            png = (identity.DEST / f"{prefix}-{width}.png").read_bytes()
            (folder / f"{name}.svg").write_bytes(svg)
            (folder / f"{name}-{width}.png").write_bytes(png)
            if layout != "small":
                (DOCS / f"{name}.svg").write_bytes(svg)
            if layout in ("tile", "horizontal"):
                alias = f"rfs-lockup-{theme}" if layout == "horizontal" else name
                for destination in (PUBLIC, DOCS):
                    (destination / f"{alias}.svg").write_bytes(svg)

        for size in SIZES:
            if size == identity.LAYOUTS["tile"]:
                continue
            # Use the pixel-aligned drawing even for existing 16–48 px URLs.
            layout = "small" if size <= 48 else "tile"
            target = MARK / f"rfs-mark-{theme}-{size}.png"
            if layout == "small":
                target.write_bytes(identity.small_png(identity.sunrise(theme, layout), size))
                small = MARK / f"rfs-mark-small-{theme}-{size}.png"
                small.write_bytes(target.read_bytes())
                if size == 16:
                    (DOCS / small.name).write_bytes(target.read_bytes())
                    (DOCS / target.name).write_bytes(target.read_bytes())
            else:
                identity.cover.render_png(identity.sunrise(theme, layout), target, width=size)
            if size == 512 and theme == "dark":
                for folder in (DOCS, PUBLIC):
                    (folder / target.name).write_bytes(target.read_bytes())

    load("make-favicons").generate()
    print("[ok] Sunrise marks, lockups and website copies")


if __name__ == "__main__":
    main()
