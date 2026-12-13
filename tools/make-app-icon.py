#!/usr/bin/env python3
"""Generate a complete multi-surface Real-Fruit-Snacks Product Icon & Favicon kit from a 64x64 [dwg] rfs-06 SVG.

Usage:
    python tools/make-app-icon.py --svg path/to/icon.svg --out path/to/docs [options]

Outputs (in --out, or --icons-subdir for PWA/Apple PNGs):
    icon.svg                Canonical 64x64 rx=14 scalable master (header + SVG tab favicon)
    favicon.ico             Multi-resolution ICO (16, 32, 48px)
    favicon-{16,32,48}.png  Optional PNG favicons (with --favicon-pngs)
    apple-touch-icon.png    180x180 full-bleed square (rx=0, zero iOS corner artifacts)
    icon-192.png            192x192 rounded PWA icon
    icon-512.png            512x512 rounded PWA icon
    icon-maskable-512.png   512x512 full-bleed square (rx=0) with foreground inside 80% safe circle
    <desktop.ico>           Optional Windows desktop/tray ICO (16..256px, with --desktop-ico)

Exit codes (RFS CLI standard):
    0  all assets generated
    1  generation or brand-guard error
    2  invalid arguments
"""
import argparse
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

USE_COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR") and os.environ.get("TERM") != "dumb"
C_OK = "\033[38;2;61;220;151m" if USE_COLOR else ""
C_FAIL = "\033[38;2;255;92;108m" if USE_COLOR else ""
C_INFO = "\033[38;2;116;184;232m" if USE_COLOR else ""
C_RST = "\033[0m" if USE_COLOR else ""

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

# Fingerprint of the parent RFS stencil monogram (reserved for org hubs only).
RFS_MONOGRAM_SIGNATURES = (
    "M8 27h12l3.5 3.5v8",  # Sunrise
    "M1 5h4v4H4l1 3H3.5",  # Sunrise at favicon sizes
    "M18.54 40 16.22 31.46",  # Earlier releases
)
RX_ORG_ARIA = re.compile(r'aria-label\s*=\s*["\'](?:RFS|Real-Fruit-Snacks)["\']', re.I)


def local_tag(el: ET.Element) -> str:
    return el.tag.split("}", 1)[-1] if "}" in el.tag else el.tag


def is_full_bg_rect(el: ET.Element) -> bool:
    if local_tag(el) != "rect":
        return False
    w = el.attrib.get("width", "")
    h = el.attrib.get("height", "")
    fill = el.attrib.get("fill", "")
    return w in ("64", "64.0", "100%") and h in ("64", "64.0", "100%") and fill != "none"


def is_outer_hairline(el: ET.Element) -> bool:
    if local_tag(el) != "rect":
        return False
    if el.attrib.get("fill") != "none":
        return False
    try:
        w = float(el.attrib.get("width", "0"))
        h = float(el.attrib.get("height", "0"))
    except ValueError:
        return False
    return w >= 60.0 and h >= 60.0


def build_square_svg(svg_str: str, inner_scale: float) -> str:
    """Convert a rounded 64x64 rx=14 tile into a full-bleed square (rx=0, no outer hairline)
    with all foreground geometry optically centered and scaled by inner_scale around (32, 32)."""
    root = ET.fromstring(svg_str)
    new_root = ET.Element(root.tag, dict(root.attrib))
    fg_group = ET.Element(
        f"{{{SVG_NS}}}g",
        {"transform": f"translate(32 32) scale({inner_scale:.4f}) translate(-32 -32)"},
    )
    for child in list(root):
        tag = local_tag(child)
        if tag in ("defs", "title", "desc"):
            new_root.append(child)
        elif is_full_bg_rect(child):
            clone = ET.fromstring(ET.tostring(child, encoding="unicode"))
            clone.attrib["rx"] = "0"
            if "ry" in clone.attrib:
                clone.attrib["ry"] = "0"
            new_root.append(clone)
        elif is_outer_hairline(child):
            # Drop outer perimeter stroke so iOS squircle / Android adaptive masks never show corner seams.
            continue
        else:
            fg_group.append(child)
    new_root.append(fg_group)
    return ET.tostring(new_root, encoding="unicode")


def render_png(svg_str: str, px: int):
    import resvg_py
    from PIL import Image

    scale = 4 if px <= 128 else 2
    raw = bytes(
        resvg_py.svg_to_bytes(
            svg_string=svg_str,
            width=px * scale,
            height=px * scale,
            skip_system_fonts=True,
        )
    )
    im = Image.open(io.BytesIO(raw)).convert("RGBA")
    if scale > 1:
        im = im.resize((px, px), Image.Resampling.LANCZOS)
    return im


def save_ico(svg_str: str, path: str, sizes: list[int]) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    frames = [render_png(svg_str, s) for s in sizes]
    frames[-1].save(
        path,
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=frames[:-1],
    )


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Generate multi-surface RFS Product Icon & Favicon assets from a 64x64 [dwg] rfs-06 SVG."
    )
    ap.add_argument("--svg", required=True, help="Source 64x64 Product Icon SVG path")
    ap.add_argument("--out", required=True, help="Output directory for icon.svg and favicon.ico")
    ap.add_argument(
        "--icons-subdir",
        default="",
        help="Optional subdirectory inside --out for apple-touch-icon.png and icon-{192,512,maskable-512}.png",
    )
    ap.add_argument(
        "--favicon-pngs",
        action="store_true",
        help="Also emit favicon-16.png, favicon-32.png, and favicon-48.png in --out",
    )
    ap.add_argument(
        "--desktop-ico",
        action="append",
        default=[],
        help="Additional Windows desktop/tray ICO path (16,20,24,32,40,48,64,128,256px); repeatable",
    )
    ap.add_argument(
        "--extra-png",
        action="append",
        default=[],
        help="Additional square PNG export as PATH:SIZE (e.g. docs/icon_256.png:256); repeatable",
    )
    ap.add_argument(
        "--allow-org-mark",
        action="store_true",
        help="Permit parent RFS monogram SVG (only for organization hubs)",
    )
    args = ap.parse_args()

    if not os.path.isfile(args.svg):
        print(f"{C_FAIL}[x]{C_RST} source SVG not found: {args.svg}", file=sys.stderr)
        return 1

    with open(args.svg, encoding="utf-8") as fh:
        svg_src = fh.read().strip() + "\n"

    if not args.allow_org_mark and (any(sig in svg_src for sig in RFS_MONOGRAM_SIGNATURES) or RX_ORG_ARIA.search(svg_src)):
        print(
            f"{C_FAIL}[x]{C_RST} refused: {args.svg} clones the parent RFS monogram. "
            "Build a bespoke Product Icon ([dwg] rfs-06) or pass --allow-org-mark for org hubs.",
            file=sys.stderr,
        )
        return 1

    out_dir = os.path.abspath(args.out)
    png_dir = os.path.join(out_dir, args.icons_subdir) if args.icons_subdir else out_dir
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)

    written: list[str] = []

    # 1. Canonical icon.svg
    dst_svg = os.path.join(out_dir, "icon.svg")
    if os.path.abspath(args.svg) != dst_svg:
        with open(dst_svg, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(svg_src)
        written.append(dst_svg)

    # 2. Multi-resolution favicon.ico (16/32/48)
    fav_ico = os.path.join(out_dir, "favicon.ico")
    save_ico(svg_src, fav_ico, [16, 32, 48])
    written.append(fav_ico)

    # 3. Optional PNG favicons
    if args.favicon_pngs:
        for sz in (16, 32, 48):
            p = os.path.join(out_dir, f"favicon-{sz}.png")
            render_png(svg_src, sz).save(p, optimize=True)
            written.append(p)

    # 4. Full-bleed square apple-touch-icon.png (180x180, rx=0)
    apple_svg = build_square_svg(svg_src, inner_scale=0.92)
    apple_p = os.path.join(png_dir, "apple-touch-icon.png")
    render_png(apple_svg, 180).save(apple_p, optimize=True)
    written.append(apple_p)

    # 5. Rounded PWA icon-192.png & icon-512.png
    for sz in (192, 512):
        p = os.path.join(png_dir, f"icon-{sz}.png")
        render_png(svg_src, sz).save(p, optimize=True)
        written.append(p)

    # 6. Full-bleed maskable icon-maskable-512.png (rx=0, foreground inside 80% / Ø 51.2u safe circle)
    mask_svg = build_square_svg(svg_src, inner_scale=0.76)
    mask_p = os.path.join(png_dir, "icon-maskable-512.png")
    render_png(mask_svg, 512).save(mask_p, optimize=True)
    written.append(mask_p)

    # 7. Optional Windows desktop/tray ICO(s)
    for ico_path in args.desktop_ico:
        save_ico(svg_src, ico_path, [16, 20, 24, 32, 40, 48, 64, 128, 256])
        written.append(os.path.abspath(ico_path))

    # 8. Optional extra PNG sizes (e.g. browser extension or docs/icon_256.png)
    for spec in args.extra_png:
        if ":" not in spec:
            print(f"{C_FAIL}[x]{C_RST} invalid --extra-png spec (expected PATH:SIZE): {spec}", file=sys.stderr)
            return 2
        raw_p, raw_sz = spec.rsplit(":", 1)
        sz = int(raw_sz)
        os.makedirs(os.path.dirname(os.path.abspath(raw_p)), exist_ok=True)
        render_png(svg_src, sz).save(raw_p, optimize=True)
        written.append(os.path.abspath(raw_p))

    print(f"{C_OK}[ok]{C_RST} generated {len(written)} product icon asset(s) from {os.path.basename(args.svg)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
