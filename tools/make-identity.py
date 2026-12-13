#!/usr/bin/env python3
"""Draw the Sunrise identity and generate the Chapter 01 logo kit."""
import importlib.util
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = ROOT / "docs" / "assets"
DEST = ASSETS / "identity"
spec = importlib.util.spec_from_file_location("cover", HERE / "make-cover.py")
cover = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cover)


def tile(theme, layout):
    """The two optical drawings share a 64-unit grid and a 14-unit corner."""
    dark = theme == "dark"
    ink = "#F5F7F9" if dark else "#0D1016"
    base = "#050507" if dark else "#FFFFFF"
    rim = "#343B44" if dark else "#CFD5DC"
    steel, sky, beacon = "#1F547A", "#74B8E8" if dark else "#3B85B8", "#F06E2B"
    frame = (
        f'<rect x=".5" y=".5" width="63" height="63" rx="13.5" fill="{base}" stroke="{rim}"/>'
    )
    if layout == "square":
        frame = f'<rect width="64" height="64" fill="{base}"/>'
    elif layout == "mono":
        ink = steel = sky = beacon = "#FFFFFF" if dark else "#0D1016"
        frame = f'<rect x="1" y="1" width="62" height="62" rx="13" fill="none" stroke="{ink}" stroke-width="2"/>'
    elif layout == "small":
        # The 16 px optical size devotes the full tile to the valley and reflection.
        return (
            f'<rect width="64" height="64" rx="14" fill="{base}"/>'
            '<g transform="scale(4)">'
            f'<path fill="{beacon}" d="M4 6a4 4 0 0 1 8 0ZM4.5 7h7L10 8.5H6Z"/>'
            f'<path fill="{steel}" d="M1 10V8l2-2 4 4Zm8 0 4-4 2 2v2Z"/>'
            f'<path fill="{sky}" d="M1 10V8l2-2 1 1-1 3Zm8 0 4-4 1 1-1.5 3ZM2 11h4l-2 2H2Zm8 0h4v2h-2Z"/>'
            f'<path fill="{beacon}" d="M7 10h2v1H7Zm-1 2h4l1 2H5Z"/></g>'
        )
    # The full mark uses the same valley, with an extra band of light on the water.
    gold = ink if layout == "mono" else ("#FFBF65" if dark else "#F99730")
    return (
        frame
        + f'<path fill="{gold}" d="M21.5 15.5a10.5 10.5 0 0 1 21 0Z"/>'
        f'<path fill="{beacon}" d="M21.5 15.5a10.5 10.5 0 0 1 .76-3.9h19.48a10.5 10.5 0 0 1 .76 3.9Z'
        'M22 17h20l-2.75 2.5h-14.5ZM26.5 21h11L35 23h-6Z"/>'
        f'<path fill="{steel}" d="M8 20l8-9 11 12.5H8ZM37 23.5 48 11l8 9v3.5Z"/>'
        f'<path fill="{sky}" d="M8 20l8-9-2 8 4 4.5H8ZM37 23.5 48 11l-4 12.5Z"/>'
        f'<path fill="{steel}" d="M8 25h18l-5 3H8Zm30 0h18v3H43Z"/>'
        f'<path fill="{gold}" d="M29 25h6l3 3H26Z"/>'
        '<g transform="translate(0 4)">'
        f'<path fill="{ink}" fill-rule="evenodd" d="M8 27h12l3.5 3.5v8l-3.25 3.25L24 49h-6l-3.5-7H13v7H8Z'
        'M13 32v5h5.25v-5ZM26 27h14l-2.5 5h-6.25v4h6.25L35 41h-3.75v8H26Z'
        'M44 27h12v5H46v3.5h6.5l3.5 3.5v6.5L52.5 49H40v-5h10.75v-3.5H44L40.5 37v-6.5Z"/></g>'
        f'<path fill="{steel}" d="M8 55h16l-2 3H8Zm32 0h16v3H42Z"/>'
        f'<path fill="{beacon}" d="M27 55h10l2 3H25Z"/>'
    )


def sunrise(theme, layout):
    body = tile(theme, layout)
    w = h = 64
    label = "RFS"
    if layout in ("horizontal", "stacked"):
        label = "Real-Fruit-Snacks"
        horizontal = layout == "horizontal"
        w, h = (400, 64) if horizontal else (300, 180)
        left, cy = (80, 32) if horizontal else (0, 160)
        if not horizontal:
            body = f'<g transform="translate(90 0) scale(1.875)">{body}</g>'
        size, spacing = 36, 36 * .055
        word = label.upper()
        ink = "#F5F7F9" if theme == "dark" else "#0D1016"
        x0, y0, x1, y1 = cover.ink_box("display", word, size, spacing)
        scale = (w - left) / (x1 - x0)
        outline = cover.text_el("display", word, -x0, -(y0 + y1) / 2, size, ink, spacing)
        body += f'<g transform="translate({left} {cy}) scale({scale:.6f})">{outline}</g>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{label}">{body}</svg>\n'
    )


LAYOUTS = {
    "tile": 1024, "horizontal": 800, "stacked": 512,
    "square": 1024, "mono": 1024, "small": 48,
}


def build():
    DEST.mkdir(parents=True, exist_ok=True)
    files = []
    for theme in ("dark", "light"):
        for layout, width in LAYOUTS.items():
            name = f"rfs-sunrise-{layout}-{theme}"
            svg, png = DEST / f"{name}.svg", DEST / f"{name}-{width}.png"
            drawing = sunrise(theme, layout)
            svg.write_bytes(drawing.encode("utf-8"))
            cover.render_png(drawing, png, width=width)
            files.extend([svg, png])

    archive = DEST / "rfs-sunrise.zip"
    with ZipFile(archive, "w") as out:
        for file in files:
            info = ZipInfo(file.name)
            info.create_system = 3
            info.external_attr = 0o644 << 16
            out.writestr(info, file.read_bytes(), compress_type=ZIP_DEFLATED)
    print(f"[ok] {len(files)} logo files in {archive.relative_to(ROOT)}")


if __name__ == "__main__":
    build()
