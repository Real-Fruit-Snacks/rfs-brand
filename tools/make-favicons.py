#!/usr/bin/env python3
"""Generate the organization's web icons from the two Sunrise optical sizes."""
import importlib.util
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WEB = ROOT / "brand" / "web"
DOCS = ROOT / "docs" / "assets"


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def icons():
    identity = load("make-identity")
    raster = load("make-app-icon")
    small = identity.sunrise("dark", "small")
    tile = identity.sunrise("dark", "tile")
    square = identity.sunrise("dark", "square")
    files = {"icon.svg": small.encode()}
    frames = []
    for size in (16, 32, 48):
        image = raster.render_png(small, size)
        frames.append(image)
        buf = BytesIO()
        image.save(buf, format="PNG", optimize=True)
        files[f"favicon-{size}.png"] = buf.getvalue()
    buf = BytesIO()
    frames[-1].save(buf, format="ICO", sizes=[i.size for i in frames], append_images=frames[:-1])
    files["favicon.ico"] = buf.getvalue()
    for filename, size, source in (
        ("apple-touch-icon.png", 180, raster.build_square_svg(square, 0.92)),
        ("icon-192.png", 192, tile), ("icon-512.png", 512, tile),
        ("icon-maskable-512.png", 512, raster.build_square_svg(square, 0.75)),
    ):
        buf = BytesIO()
        raster.render_png(source, size).save(buf, format="PNG", optimize=True)
        files[filename] = buf.getvalue()
    return files


def generate():
    bundle = icons()
    head = """<link rel="icon" href="favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" href="icon.svg" type="image/svg+xml" sizes="any">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#050507">
"""
    bundle["head.html"] = head.encode()
    manifest = {
        "name": "Real-Fruit-Snacks", "short_name": "RFS",
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
        "theme_color": "#050507", "background_color": "#050507",
    }
    for path in (WEB, DOCS):
        path.mkdir(parents=True, exist_ok=True)
        data = dict(manifest)
        if path == DOCS:
            data.update(name="rfs-brand — Real-Fruit-Snacks", short_name="rfs-brand")
        for name, content in bundle.items():
            (path / name).write_bytes(content)
        (path / "manifest.webmanifest").write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())
    with ZipFile(DOCS / "rfs-favicons.zip", "w") as archive:
        for name in sorted([*bundle, "manifest.webmanifest"]):
            archive.writestr(ZipInfo(name), (WEB / name).read_bytes(), compress_type=ZIP_DEFLATED)
    print("[ok] Sunrise web icons, ICO, home screen files and rfs-favicons.zip")


if __name__ == "__main__":
    generate()
