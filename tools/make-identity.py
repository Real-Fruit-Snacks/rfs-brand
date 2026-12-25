#!/usr/bin/env python3
"""Draw the Sunrise identity and generate the Chapter 01 logo kit."""
import importlib.util
from io import BytesIO
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = ROOT / "docs" / "assets"
DEST = ASSETS / "identity"


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cover = load("make-cover")
app_icon = load("make-app-icon")


def favicon(dark):
    """Sunrise at tab scale. The sun, valley and reflection meet on a 4-unit grid."""
    # Sample the Oklab ramps at quarter intervals for SVG and ICO renderers.
    def ramp(name, night, day):
        stops = "".join(
            f'<stop offset="{i / 4:g}" stop-color="#{color}"/>'
            for i, color in enumerate((night if dark else day).split())
        )
        return f'<linearGradient id="{name}" x2="0%" y2="100%">{stops}</linearGradient>'

    edge = "#050507" if dark else "#FFFFFF"
    ridge = "#1F547A" if dark else "#163F61"
    shade = "#0E304D" if dark else "#0A2948"
    bank = edge if dark else "#102D49"
    rim = "#354351" if dark else "#C3D2DE"
    sun, gold, beacon = ("#FFD681", "#FFBF65", "#F06E2B") if dark else ("#FFBA50", "#FF8A2F", "#E75513")
    frame = 'x=".5" y=".5" width="63" height="63" rx="13.5"'
    return (
        f'<defs><clipPath id="tile"><rect {frame}/></clipPath>'
        + ramp("dawn", "050507 0A111D 0E1F35 2D384E 4D5267", "FFFFFF F2F9FF E4F3FE ECEAE8 F4E0D2")
        + ramp("disc", "FFD681 FFBB69 FF9F51 F8873F F06E2B", "FFBA50 FF9F40 FE822E F36C21 E75513")
        + ramp("snow", "97D4F9 7EC3EF 64B2E4 4182AE 1F547A", "428AC0 3375A7 25618F 1D5078 163F61")
        + ramp("lake", "306F9E 1F517A 103457 0B203A 060E20", "4994C4 37749F 25567C 183E5F 0C2844")
        + '<radialGradient id="wake" cy="0%" gradientTransform="scale(1 1.65)">'
        '<stop stop-color="#FFBD68" stop-opacity=".6"/><stop offset=".6" stop-color="#FC7029" stop-opacity=".17"/>'
        '<stop offset="1" stop-color="#F06E2B" stop-opacity="0"/></radialGradient></defs>'
        '<g clip-path="url(#tile)">'
        '<path fill="url(#dawn)" d="M0 0H64V40H0Z"/>'
        '<path fill="url(#disc)" d="M13 24a19 19 0 0 1 38 0ZM14 26H50V30H14ZM16 32H48V36H16Z"/>'
        # Cut the skyline out of the disc, then light the inward faces.
        f'<path fill="{edge}" d="M0 29 10 19 27 36H37L54 19 64 29V40H0Z"/>'
        '<path fill="url(#snow)" d="M0 32 10 22 28 40H0ZM36 40 54 22 64 32V40Z"/>'
        f'<path fill="{ridge}" d="M0 32 10 22 7 31 12 30 23 40H0ZM54 22 64 32V40H40L51 31 47 33Z"/>'
        f'<path fill="{shade}" d="M0 30 25 40H0ZM64 30 39 40H64Z"/>'
        '<path fill="url(#lake)" d="M0 40H64V64H0Z"/>'
        '<path fill="url(#wake)" d="M12 40H52V64H12Z"/>'
        f'<path fill="{bank}" d="M0 35 25 40 9 44H14L0 48ZM64 35 39 40 55 44H50L64 48Z"/>'
        f'<path fill="{sun}" d="M24 40H40L36 43H21Z"/>'
        f'<path fill="{gold}" d="M29 45H46L42 48H25Z"/>'
        f'<path fill="{beacon}" d="M23 51H39L34 54.5H18ZM32 57H42L39 59H29Z"/></g>'
        f'<rect {frame} fill="none" stroke="{rim}"/>'
    )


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
        return favicon(dark)
    # The full mark reserves the lower half for the RFS letters and baseline.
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


def small_png(svg, size):
    """Use the same supersampling as the web kit and embedded ICO frames."""
    buf = BytesIO()
    app_icon.render_png(svg, size).save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def logo_files():
    for theme in ("dark", "light"):
        for layout, width in LAYOUTS.items():
            name = f"rfs-sunrise-{layout}-{theme}"
            yield DEST / f"{name}.svg"
            yield DEST / f"{name}-{width}.png"


def pack():
    """Bundle the logo files that are already in the download folder."""
    files = list(logo_files())
    archive = DEST / "rfs-sunrise.zip"
    load("zip_kit").write_zip(archive, [(file.name, file.read_bytes()) for file in files])
    print(f"[ok] {len(files)} logo files in {archive.relative_to(ROOT)}")


def build():
    DEST.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        for layout, width in LAYOUTS.items():
            name = f"rfs-sunrise-{layout}-{theme}"
            svg, png = DEST / f"{name}.svg", DEST / f"{name}-{width}.png"
            drawing = sunrise(theme, layout)
            svg.write_bytes(drawing.encode("utf-8"))
            if layout == "small":
                png.write_bytes(small_png(drawing, width))
            else:
                cover.render_png(drawing, png, width=width)
    pack()


if __name__ == "__main__":
    build()
