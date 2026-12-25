#!/usr/bin/env python3
"""Export Chapter 01's inline product symbols as standalone icons and example kits."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

from zip_kit import write_zip

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"
DEST = DOCS / "assets" / "identity" / "products"
PUBLIC = ("icon.svg", "favicon.ico", "favicon-16.png", "favicon-32.png", "favicon-48.png")


def drawings(page, theme):
    # Match the generator's palette for both downloads and previews.
    start = page.index('<svg id="product-symbols"')
    drawing = page[start:page.index("</svg>", start) + 6]
    colors = ET.fromstring(drawing).attrib["data-" + theme].split()
    for name, color in zip(("ground", "ink", "sky", "shade", "beacon", "rim"), colors, strict=True):
        drawing = drawing.replace(f"var(--tile-{name})", color)
    defs = ET.fromstring(drawing).find("defs")
    chassis = defs.find("g[@id='app-ico-chassis']")
    for symbol in defs.findall("g"):
        key = symbol.get("id")
        if not key.startswith("app-sym-"):
            continue
        slug = key.removeprefix("app-sym-")
        root = ET.Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg", "viewBox": "0 0 64 64",
            "width": "64", "height": "64", "role": "img", "aria-label": slug,
        })
        resources = ET.SubElement(root, "defs")
        resources.extend(node for node in defs if node.get("id").startswith("app-ico-cyc-"))
        # Keep the background rectangles top-level for make-app-icon's square exports.
        root.extend(chassis)
        root.append(symbol)
        ET.indent(root)
        yield slug, ET.tostring(root, encoding="unicode") + "\n"


def build_kit(slug, theme, svg, head, refresh):
    prefix = f"{slug}-{theme}"
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        source = folder / "icon.svg"
        source.write_bytes(svg.encode())
        subprocess.run([
            sys.executable, str(HERE / "make-app-icon.py"), "--svg", str(source),
            "--out", tmp, "--favicon-pngs", "--desktop-ico", str(folder / "app.ico"),
        ], check=True, stdout=subprocess.DEVNULL)
        manifest = {
            "name": slug, "short_name": slug,
            "theme_color": "#050507" if theme == "dark" else "#FFFFFF",
            "icons": [
                {"src": f"icon-{size}.png", "sizes": f"{size}x{size}", "type": "image/png"}
                for size in (192, 512)
            ] + [{"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
        }
        (folder / "manifest.webmanifest").write_bytes((json.dumps(manifest, indent=2) + "\n").encode())
        (folder / "head.html").write_bytes((head.strip().replace("#050507", manifest["theme_color"]) + "\n").encode())
        for name in PUBLIC:
            preview = DEST / f"{prefix}-{name}"
            if refresh:
                preview.write_bytes((folder / name).read_bytes())
            else:
                (folder / name).write_bytes(preview.read_bytes())
        write_zip(DEST / f"{prefix}.zip", [(path.name, path.read_bytes()) for path in sorted(folder.iterdir())])
    print(f"[ok] {prefix}.zip and individual SVG, ICO and PNG files")


def pack():
    """Build the ZIPs around the preview icons that are already in the download folder."""
    main(refresh=False)


def main(refresh=True):
    DEST.mkdir(parents=True, exist_ok=True)
    page = (DOCS / "index.html").read_text("utf-8")
    head = (DOCS / "assets" / "head.html").read_text("utf-8")
    kits = [(slug, theme, svg, head, refresh) for theme in ("dark", "light") for slug, svg in drawings(page, theme)]
    # Each kit renders in its own process, so a few can run side by side.
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        list(pool.map(lambda kit: build_kit(*kit), kits))


if __name__ == "__main__":
    main()
