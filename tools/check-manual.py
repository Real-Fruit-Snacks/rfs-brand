"""Check the local manual, chapter navigation, web icons and download bundles."""

from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import struct
import sys
from urllib.parse import urlsplit
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ASSETS = DOCS / "assets"


class Manual(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = Counter()
        self.refs = set()
        self.outline = []
        self.targets = []
        self.numbers = []
        self.chapter = 0
        self.section = 0
        self.in_outline = False
        self.downloads = set()

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        classes = attr.get("class", "").split()
        if "id" in attr:
            self.ids[attr["id"]] += 1
        if "toc-rail-nav" in classes:
            self.in_outline = True
        if "doc-section" in classes:
            self.chapter += 1
            self.section = 0
            self.targets.append(attr["id"])
        if "sub-block" in classes:
            self.section += 1
            self.targets.append(attr["id"])
            # The interactive logo preview opens Chapter 01 without a second heading.
            if attr["id"] != "mark":
                self.numbers.append(f"{self.chapter:02}.{self.section}")
        if tag == "a":
            if self.in_outline:
                self.outline.append(attr["href"].removeprefix("#"))
            if "download" in attr:
                self.downloads.add(attr["href"])
        for key in ("href", "src", "data-static-src", "data-anim-src", "data-live-src"):
            if attr.get(key):
                self.refs.add(attr[key])
        for key in ("commandfor", "for", "aria-labelledby", "aria-describedby", "aria-controls"):
            self.refs.update("#" + ref for ref in attr.get(key, "").split())

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_outline = False


def check_page():
    source = (DOCS / "index.html").read_text(encoding="utf-8")
    page = Manual()
    page.feed(source)
    page.close()
    duplicates = [key for key, count in page.ids.items() if count > 1]
    if duplicates:
        raise ValueError(f"Duplicate IDs {duplicates}")
    if page.outline != page.targets or page.chapter != 8:
        raise ValueError("Check chapter count, section order and outline links")
    numbers = re.findall(r'class="sub-tag">(\d+\.\d+) /', source)
    if page.numbers != numbers:
        raise ValueError(f"Expected section numbers {page.numbers}, found {numbers}")
    for ref in sorted(page.refs):
        url = urlsplit(ref)
        if url.scheme or url.netloc:
            continue
        target = DOCS / url.path
        if url.path and not target.is_file():
            raise ValueError(f"Missing local asset {ref}")
        if url.fragment:
            if url.path:
                found = f'id="{url.fragment}"' in target.read_text(encoding="utf-8")
            else:
                found = url.fragment in page.ids
            if not found:
                raise ValueError(f"Missing fragment {ref}")
    css = (ASSETS / "rfs.css").read_text(encoding="utf-8")
    for token, value in re.findall(r"<dt>(--rfs-[\w-]+)</dt><dd>([^<]+)</dd>", source):
        if f"{token}: {value};" not in css:
            raise ValueError(f"Check reference value for {token}")
    print(f"[ok] {page.chapter} chapters, {len(page.targets)-page.chapter} sections, "
          f"{len(page.ids)} unique IDs, {len(page.downloads)} download destinations")


def check_identity():
    """The preview, kit, published URLs and artwork must agree."""
    folder = ASSETS / "identity"
    if set(folder.glob("*.zip")) != {folder / "rfs-sunrise.zip"}:
        raise ValueError("Only the Sunrise logo set belongs in the identity download folder")
    with ZipFile(folder / "rfs-sunrise.zip") as logos:
        files = [p for p in folder.glob("rfs-sunrise-*") if p.suffix in (".svg", ".png")]
        if len(files) != 24 or set(logos.namelist()) != {p.name for p in files}:
            raise ValueError("Expected six Sunrise variants, two themes and two formats")
        for file in files:
            if logos.read(file.name) != file.read_bytes():
                raise ValueError(f"Preview differs from download {file.name}")
    for theme in ("dark", "light"):
        for layout, filename in (
            ("tile", f"rfs-mark-{theme}"),
            ("horizontal", f"rfs-lockup-horizontal-{theme}"),
            ("stacked", f"rfs-lockup-stacked-{theme}"),
        ):
            preview = folder / f"rfs-sunrise-{layout}-{theme}.svg"
            if (ASSETS / f"{filename}.svg").read_bytes() != preview.read_bytes():
                raise ValueError(f"Outdated logo URL {filename}")
        avatar = f"rfs-avatar-{theme}-512.png"
        if (ASSETS / avatar).read_bytes() != (ROOT / "brand" / "social" / avatar).read_bytes():
            raise ValueError(f"Outdated profile image {avatar}")
    print("[ok] Sunrise preview, 24 logo files, public URLs and profile images")


def check_studio():
    """Check the dynamic links that don't appear in the initial HTML."""
    html = (DOCS / "index.html").read_text("utf-8")
    products = ASSETS / "identity" / "products"
    slugs = set(re.findall(r'name="product" value="([^"]+)"', html))
    if not slugs or slugs != set(re.findall(r'id="app-sym-([^"]+)"', html)):
        raise ValueError("Product options differ from the generator drawings")
    for player in ("curve-scrub", "dur-scrub", "scene-range"):
        control = re.search(fr'<input [^>]*id="{player}"[^>]*>', html)
        if not control or 'data-rfs-fader="manual"' not in control.group():
            raise ValueError(f"The generic percentage label would override {player}")
    styles = re.findall(r'name="cover-kind" value="([^"]+)"', html)
    for theme in ("dark", "light"):
        for slug in slugs:
            base = slug + "-" + theme
            with ZipFile(products / (base + ".zip")) as kit:
                for asset in ("icon.svg", "favicon.ico", "favicon-16.png", "favicon-32.png", "favicon-48.png"):
                    if kit.read(asset) != (products / (base + "-" + asset)).read_bytes():
                        raise ValueError(f"{base} / {asset} differs from the preview")
                manifest = json.loads(kit.read("manifest.webmanifest"))
                if manifest["name"] != slug or manifest["theme_color"].encode() not in kit.read("head.html"):
                    raise ValueError(f"{base} has incorrect manifest or head links")
                if b"var(--tile" in kit.read("icon.svg") or b"app-sym-" + slug.encode() not in kit.read("icon.svg"):
                    raise ValueError(f"{base} has an incorrect SVG")
                for item in manifest["icons"]:
                    width, height = struct.unpack(">II", kit.read(item["src"])[16:24])
                    if item["sizes"] != f"{width}x{height}":
                        raise ValueError(f"{base} has incorrect icon size {item['src']}")
                for name, expected in (("favicon.ico", {16, 32, 48}), ("app.ico", {16, 32, 48, 256})):
                    raw = kit.read(name)
                    sizes = {raw[6+i*16] or 256 for i in range(int.from_bytes(raw[4:6], "little"))}
                    if not expected.issubset(sizes):
                        raise ValueError(f"{base} / {name} is missing sizes")
        with ZipFile(ASSETS / "rfs-artwork.zip") as kit:
            plate = "cover-art-light.svg" if theme == "light" else "cover-art.svg"
            for graphic in [plate, f"rfs-banner-{theme}.svg", f"rfs-banner-{theme}-animated.svg",
                            f"rfs-horizon-{theme}.svg", f"cover-{theme}.svg"]:
                source = kit.read(graphic)
                if b'id="wake"' not in source or b'id="stripes"' not in source:
                    raise ValueError(f"Missing Afterglow geometry in {graphic}")
            if b"@keyframes" in kit.read(f"rfs-banner-{theme}.svg"):
                raise ValueError(f"Unexpected motion in still {theme} banner")
            for name in styles:
                social = "social" if name == "cover" else name + "-social"
                kit.getinfo(name + ".toml")
                svg = f"{name}-{theme}.svg"
                vector = kit.read(svg)
                for marker in (b'id="stripes"', b'id="reading-field"', b'id="wake"',
                               b'prefers-reduced-motion:no-preference'):
                    if marker not in vector:
                        raise ValueError(f"Missing {marker.decode()} in {svg}")
                for key, dims in ((name, (1200, 560)), (social, (1280, 640))):
                    item = f"{key}-{theme}.png"
                    if struct.unpack(">II", kit.read(item)[16:24]) != dims:
                        raise ValueError(f"Wrong cover dimensions for {item}")
            if b"prefers-reduced-motion" not in kit.read(f"afterglow-{theme}.svg"):
                raise ValueError("Afterglow must support reduced motion")
            if struct.unpack(">II", kit.read(f"afterglow-{theme}-static.png")[16:24]) != (1600, 800):
                raise ValueError("Wrong Afterglow dimensions")
    print(f"[ok] {2*len(slugs)} product kits, {len(styles)} cover designs and both Afterglow themes")


def check_bundles():
    bundles = list(ASSETS.rglob("*.zip"))
    for path in bundles:
        with ZipFile(path) as kit:
            bad = kit.testzip()
            if bad:
                raise ValueError(f"Unreadable entry {path.name} / {bad}")
            if path.parent != ASSETS:
                continue
            if path.name == "rfs-developer.zip":
                starter = ROOT / "skills/rfs-brand/assets/starter-page.html"
                if kit.read("index.html") != starter.read_bytes():
                    raise ValueError("The starter download differs from the starter template")
                if kit.read("skills/rfs-brand/scripts/verify-brand.py") != (ROOT / "tools/verify-brand.py").read_bytes():
                    raise ValueError("The developer kit contains an outdated brand checker")
                for theme in ("dark", "light"):
                    kit.getinfo(f"assets/afterglow-{theme}-static.png")
                with ZipFile(ASSETS / "identity/products/theme-check-dark.zip") as example:
                    for name in example.namelist():
                        if name.endswith((".svg", ".ico", ".png")) and name in kit.namelist():
                            if kit.read(name) != example.read(name):
                                raise ValueError(f"Starter icon differs from Theme check / {name}")
            if path.name in ("rfs-developer.zip", "rfs-favicons.zip"):
                web = json.loads(kit.read("manifest.webmanifest"))
                icons = ["icon.svg", "favicon.ico", "apple-touch-icon.png",
                         *(item["src"] for item in web["icons"])]
                for icon in icons:
                    if not kit.read(icon):
                        raise ValueError(f"Missing icon {path.name} / {icon}")
            for name in kit.namelist():
                if path.name == "rfs-developer.zip":
                    if not name.startswith("assets/"):
                        continue
                    src = DOCS / name
                elif path.name == "rfs-favicons.zip":
                    src = ROOT / "brand" / "web" / name
                elif name.startswith("icons/"):
                    src = ROOT / "brand" / name
                else:
                    src = ASSETS / name
                if kit.read(name) != src.read_bytes():
                    raise ValueError(f"Stale entry {path.name} / {name}")
    manifest = json.loads((ASSETS / "manifest.webmanifest").read_bytes())
    for name in ["favicon.ico", "icon.svg", "apple-touch-icon.png",
                 *(item["src"] for item in manifest["icons"])]:
        if (ASSETS / name).read_bytes() != (ROOT / "brand" / "web" / name).read_bytes():
            raise ValueError(f"Manual icon differs from the web kit {name}")
    print(f"[ok] {len(bundles)} ZIP archives and current web icons")


if __name__ == "__main__":
    try:
        check_page()
        check_identity()
        check_bundles()
        check_studio()
    except (BadZipFile, OSError, ValueError, KeyError) as error:
        print(f"[x] {error}", file=sys.stderr)
        sys.exit(1)
