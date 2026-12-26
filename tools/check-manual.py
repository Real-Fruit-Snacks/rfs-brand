"""Check the local manual, chapter navigation, web icons and download bundles."""

import base64
from collections import Counter
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import runpy
import struct
import sys
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

from editor_colors import build_previews

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ASSETS = DOCS / "assets"
SITE = "https://real-fruit-snacks.github.io/rfs-brand/"


def check_examples():
    """Reconstruct what the manual renders from the exported token data."""
    tokens = json.loads((ASSETS / "rfs.tokens.json").read_bytes())
    typed = (ASSETS / "rfs-tokens.ts").read_text(encoding="utf-8")
    css = (ASSETS / "rfs.css").read_text(encoding="utf-8")
    dtcg = json.loads((ASSETS / "rfs.dtcg.json").read_bytes())
    manual = (DOCS / "index.html").read_text(encoding="utf-8")
    for key in ("cyclorama", "dataviz", "motion"):
        source = re.search(rf"export const RFS_{key.upper()} = (.*?) as const;", typed, re.S)
        if not source or json.loads(source[1]) != tokens[key]:
            raise ValueError(f"Outdated TypeScript export for {key}")
    for cue in tokens["cyclorama"]:
        lx, pos, colors = cue["lx"], cue["positions"], cue["stops"]
        if len(pos) != 3 or pos[0] != 0 or pos[-1] != 100 or not 0 < pos[1] < 100 or cue["space"] != "oklab":
            raise ValueError(f"Unexpected gradient stops for LX {lx}")
        stops = ", ".join(f"{color} {p}%" for color, p in zip(colors, pos, strict=True))
        value = f"linear-gradient({cue['angle']}deg in oklab, {stops})"
        label = f'data-stops="{" ".join(colors)}" data-positions="{" ".join(map(str, pos))}" data-angle="{cue["angle"]}"'
        if label not in manual or f"--rfs-lx-{lx}: {value};" not in css or dtcg["lighting"]["lx-"+lx]["$value"] != value:
            raise ValueError(f"Manual or theme export differs from LX {lx}")
    for mode in ("dark", "light"):
        if f"--rfs-line-{mode}: {tokens['dataviz']['gridline-' + mode]};" not in css or "--rfs-viz-grid: var(--rfs-line);" not in css:
            raise ValueError(f"Chart grid differs from {mode} export")
    detent = tokens["motion"]["ease-detent"]
    if "1.035 44%" not in detent or f"--rfs-ease-detent: {detent};" not in css:
        raise ValueError("Check the Detent peak against the live curve")
    for file in (DOCS / "DESIGN.md", ROOT / "skills/rfs-brand/references/motion-and-icons.md"):
        if detent not in file.read_text(encoding="utf-8"):
            raise ValueError(f"Outdated Detent example in {file}")
    print("[ok] All six gradients, both chart grids and Detent agree with the exports")


def check_contrast():
    """Check the same foreground and background pairs the controls render."""
    colors = json.loads((ASSETS / "rfs.tokens.json").read_bytes())["color"]

    def luminance(value):
        channels = [int(value[i:i+2], 16) / 255 for i in (1, 3, 5)]
        linear = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in channels]
        return sum(c * w for c, w in zip(linear, (.2126, .7152, .0722), strict=True))

    def check(ink, fill, minimum, label):
        low, high = sorted((luminance(ink), luminance(fill)))
        ratio = (high + .05) / (low + .05)
        if ratio < minimum:
            raise ValueError(f"{label} contrast {ratio:.3f} below {minimum} for {ink} on {fill}")

    for theme in ("dark", "light"):
        c = colors[theme]
        for bg in ("bg", "surface", "raised", "code-bg"):
            for fg in ("text", "mute", "steel-ink", "beacon-ink", "accent", "signal", "fault"):
                check(c[fg], c[bg], 4.5, f"{theme} {fg} on {bg}")
            check(c["line-strong"], c[bg], 3, f"{theme} control edge on {bg}")
        for fg, states in [
            ("on-selection", ("selection",)),
            ("on-primary", ("primary", "primary-hover", "primary-press")),
            ("on-fault", ("fault-fill", "fault-fill-hover")),
            ("on-steel", ("steel-fill",)),
        ]:
            for bg in states:
                check(c[fg], c[bg], 4.5, f"{theme} {fg} on {bg}")
    print("[ok] Both themes pass text, control edge and solid button contrast checks")
    check_contrast_themes()
    if (ASSETS / "editor-colors.js").read_text(encoding="utf-8") != build_previews():
        raise ValueError("Regenerate the editor colors with tools/make-tokens.py")
    if (ASSETS / "rfs-editor.json").read_bytes() != (ROOT / "brand/tokens/rfs-editor.json").read_bytes():
        raise ValueError("Stale editor overrides in the manual")
    print("[ok] 31 foregrounds on 18 editor states in each of three Cyclorama palettes")


def check_contrast_themes():
    """Catch a foreground covered by the browser's forced-color backing plate."""
    css = (ASSETS / "rfs-components.css").read_text(encoding="utf8")
    system = css.partition("@media (forced-colors: active)")[2]
    pairs = {"highlighttext": "highlight", "marktext": "mark"}
    found = set()
    for declarations in re.findall(r"\{([^{}]+)\}", system.lower()):
        styles = dict(re.findall(r"(?:^|;)\s*([\w-]+)\s*:\s*([^;]+)", declarations))
        ink = styles.get("color", "").strip()
        if ink in pairs:
            fill = styles.get("background", styles.get("background-color", "")).strip()
            if fill != pairs[ink] or styles.get("forced-color-adjust", "").strip() != "none":
                raise ValueError(f"Check the system backing and fill for {ink}")
            found.add(ink)
    if found != set(pairs):
        raise ValueError("Check the contrast theme styles for buttons and marks")
    print("[ok] System foregrounds and backings are paired on buttons and marks")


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
        self.chapters = []
        self.files = []

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        classes = attr.get("class", "").split()
        if "id" in attr:
            self.ids[attr["id"]] += 1
        if "toc-rail-nav" in classes:
            self.in_outline = True
        if "doc-section" in classes:
            self.chapter += 1
            self.chapters.append(attr["id"])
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
        if "data-chapter" in attr:
            # Split like chapters.js does, so a second space is a mistake here as well.
            self.files.append(((attr.get("src") or attr["href"]).split("?")[0], attr["data-chapter"].split(" "),
                               attr["data-needs"].split(" ") if attr.get("data-needs") else []))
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
    scripts = {path.name: path.read_text(encoding="utf-8") for path in ASSETS.glob("*.js")}
    check_versions({"index.html": source, **scripts}, json.loads((ASSETS / "rfs.tokens.json").read_bytes())["meta"]["version"])
    check_chapter_files(page, scripts)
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


def check_versions(sources, version):
    """An old ?v= would keep showing visitors the file that their browser has from the last release."""
    for name, source in sources.items():
        for found in re.findall(r"\?v=(\d[\w.-]*)", source):
            if found != version:
                raise ValueError(f"{name} asks for a file of version {found}, not {version}")


def check_chapter_files(page, scripts):
    """A wrong name in this list would leave part of a chapter without its controls."""
    listed = [name for name, _, _ in page.files]
    if len(set(listed)) != len(listed):
        raise ValueError("A chapter file is listed twice")
    if {chapter for _, names, _ in page.files for chapter in names} != set(page.chapters):
        raise ValueError("Every data-chapter needs the ID of a chapter, and every chapter a file")
    # One chapter script hands something to another as window.RFS…. data-needs has to say so.
    source = {shared: "assets/" + script for script, code in scripts.items() if "assets/" + script in listed
              for shared in re.findall(r"window\.(RFS\w+) = ", code)}
    texts = [name for name in listed if not name.endswith(".js")]
    readers = {"assets/" + script for script, code in scripts.items() if '"rfs:checklist"' in code} & set(listed)
    if len(texts) != 1 or len(readers) != 1:
        raise ValueError(f"The list needs one checklist and one script that shows it, found {texts} and {sorted(readers)}")
    for index, (name, _, needs) in enumerate(page.files):
        used = re.findall(r"window\.(RFS\w+)", scripts.get(name.removeprefix("assets/"), ""))
        expected = readers if name in texts else {source[shared] for shared in used if shared in source} - {name}
        if set(needs) != expected or not expected <= set(listed[:index]):
            raise ValueError(f"{name} has to come after {sorted(expected)} and name them in data-needs")
    print(f"[ok] {len(listed)} chapter files, in an order that suits what they need")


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
    check_avatar()
    check_favicons(folder)
    print("[ok] Sunrise preview, 24 logo files, public URLs and profile images")


def check_avatar():
    """One static portrait uses the actual Sunrise outlines inside the circular crop."""
    social = ROOT / "brand" / "social"
    source = (social / "rfs-avatar-dark.svg").read_bytes()
    svg = ET.fromstring(source)
    if svg.get("viewBox") != "0 0 1024 1024" or any(
        node.tag.rsplit("}", 1)[-1] in {"image", "text", "animate", "animateTransform", "style", "script"}
        for node in svg.iter()
    ):
        raise ValueError("The profile needs a static 1024-unit vector drawing")
    # Use the same portrait on the site and in the self-contained cover artwork.
    make_avatar = runpy.run_path(str(ROOT / "tools/make-avatar.py"))
    inlay = make_avatar["portrait_inlay"](source.decode("utf-8"))
    for filename in ("handbook.svg", "cover-dark.svg", "cover-light.svg"):
        if inlay.split("<!--", 1)[0] not in (ASSETS / filename).read_text(encoding="utf-8"):
            raise ValueError(f"Refresh the Afterglow portrait in {filename}")
    index = (DOCS / "index.html").read_text(encoding="utf-8")
    header = index.split('class="brand-link"', 1)[-1].split("</a>", 1)[0]
    motion = (ASSETS / "motion.js").read_text(encoding="utf-8")
    for location, markup in (("header", header), ("theme preview", motion)):
        if 'src="assets/rfs-avatar-dark-512.png' not in markup or "rfs-sunrise-tile-" in markup:
            raise ValueError(f"Use the Afterglow portrait in the manual {location}")
    signature = svg.find("./*[@id='sunrise-letters']")
    if signature is None or signature.get("transform") != "translate(64 42) scale(14)":
        raise ValueError("Check letter placement and the bar inside the profile circle")
    tile = ET.parse(ROOT / "brand/mark/rfs-mark-dark-square.svg").getroot()

    def outlines(elements):
        return [(node.tag, node.attrib) for part in elements for node in part.iter()]

    # The final three parts of Sunrise are the letter group and the two bar fills.
    if outlines(signature) != outlines(tile[-3:]):
        raise ValueError("The profile lettering or bar differs from Sunrise")
    for path in (ASSETS / "rfs-avatar-dark.svg", social / "rfs-avatar-light.svg"):
        if path.read_bytes() != source:
            raise ValueError(f"Outdated profile SVG {path}")
    for size in (256, 512, 1024):
        name = f"rfs-avatar-dark-{size}.png"
        png = (social / name).read_bytes()
        if png[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", png[16:24]) != (size, size):
            raise ValueError(f"Wrong profile dimensions in {name}")
    upload = (social / "rfs-avatar-dark-512.png").read_bytes()
    for path in (ASSETS / "rfs-avatar-dark-512.png", ASSETS / "rfs-avatar-light-512.png",
                 social / "rfs-avatar-light-512.png"):
        if path.read_bytes() != upload:
            raise ValueError(f"Outdated profile image {path}")


def check_favicons(folder):
    """Keep the tab icon, small identity proofs and older public file names in sync."""
    marks = ROOT / "brand/mark"
    if (folder / "rfs-sunrise-small-dark.svg").read_bytes() != (ASSETS / "icon.svg").read_bytes():
        raise ValueError("The favicon preview differs from the manual's icon")
    ico = (ASSETS / "favicon.ico").read_bytes()
    if struct.unpack_from("<HHH", ico) != (0, 1, 3):
        raise ValueError("Expected a three-frame organization favicon")
    sizes = (16, 32, 48)
    if {struct.unpack_from("BB", ico, 6 + i * 16) for i in range(3)} != {(s, s) for s in sizes}:
        raise ValueError("Expected 16, 32 and 48 px in the organization ICO")
    for theme in ("dark", "light"):
        name = f"rfs-mark-small-{theme}"
        preview = f"rfs-sunrise-small-{theme}"
        if (marks / f"{name}.svg").read_bytes() != (folder / f"{preview}.svg").read_bytes():
            raise ValueError(f"Outdated {name}.svg")
        for size in sizes:
            png = (marks / f"{name}-{size}.png").read_bytes()
            copies = [marks / f"rfs-mark-{theme}-{size}.png"]
            if size == 16:
                copies.extend([ASSETS / f"{name}-16.png", ASSETS / f"rfs-mark-{theme}-16.png"])
            if size == 48:
                copies.append(folder / f"{preview}-48.png")
            if theme == "dark":
                copies.extend([base / f"favicon-{size}.png" for base in (ASSETS, ROOT / "brand/web")])
            if struct.unpack_from(">II", png, 16) != (size, size) or any(path.read_bytes() != png for path in copies):
                raise ValueError(f"Check small icon dimensions and copies for {theme} at {size} px")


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
    photos = {"dawn": "afterglow", "steel": "stillwater", "day": "alpine-day"}
    picker = re.search(r'<select [^>]*id="photo-light"[^>]*>(.*?)</select>', html, re.S)
    if not picker or re.findall(r'<option value="([^"]+)"', picker[1]) != list(photos):
        raise ValueError("Photo controls must include Dawn, Steel and Day")
    styles.remove("sample-photo")
    styles.extend("sample-photo-" + key for key in photos)
    drawings = runpy.run_path(str(ROOT / "tools/make-product-examples.py"))["drawings"]
    for theme in ("dark", "light"):
        expected_icons = dict(drawings(html, theme))
        for slug in slugs:
            base = slug + "-" + theme
            with ZipFile(products / (base + ".zip")) as kit:
                if kit.read("icon.svg") != expected_icons[slug].encode("utf-8"):
                    raise ValueError(f"{base} differs from the drawing in the favicon generator")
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
            for graphic in [plate, "handbook.svg", f"rfs-banner-{theme}.svg", f"rfs-banner-{theme}-animated.svg",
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
                if vector != (ASSETS / svg).read_bytes() or kit.read(name + ".toml") != (ASSETS / (name + ".toml")).read_bytes():
                    raise ValueError(f"Preview differs from the art kit for {svg}")
                markers = [b'id="reading-field"', b'prefers-reduced-motion:no-preference']
                if name.startswith("sample-photo-"):
                    light = name.removeprefix("sample-photo-")
                    photo = ASSETS / "landscapes" / (photos[light] + ".webp")
                    data = b'data:image/webp;base64,' + base64.b64encode(photo.read_bytes())
                    if vector.count(data) != 1:
                        raise ValueError(f"Expected the original embedded {photo.name} in {svg}")
                    markers.append(f'id="photo-{light}"'.encode())
                else:
                    markers.extend((b'id="stripes"', b'id="wake"'))
                for marker in markers:
                    if marker not in vector:
                        raise ValueError(f"Missing {marker.decode()} in {svg}")
                for key, dims in ((name, (1200, 560)), (social, (1280, 640))):
                    item = f"{key}-{theme}.png"
                    image = kit.read(item)
                    if image != (ASSETS / item).read_bytes():
                        raise ValueError(f"Art kit differs from the preview for {item}")
                    if struct.unpack(">II", image[16:24]) != dims:
                        raise ValueError(f"Wrong cover dimensions for {item}")
            if b"prefers-reduced-motion" not in kit.read(f"afterglow-{theme}.svg"):
                raise ValueError("Afterglow must support reduced motion")
            if struct.unpack(">II", kit.read(f"afterglow-{theme}-static.png")[16:24]) != (1600, 800):
                raise ValueError("Wrong Afterglow dimensions")
    print(f"[ok] {2*len(slugs)} product kits, {len(styles)} cover variants and both Afterglow themes")


def check_guides(root=ROOT):
    """ZIPs and films are built for the site, so a link into the repository would be a 404 on GitHub."""
    # Full addresses count wherever they stand, also in a command. A path only counts inside a link.
    # Brackets in a name come in pairs, spaces need quotes or <>, and an anchor or query is not a file.
    end = r"\.(?:zip|mp4)(?!\.?\w)"
    file = r"""(?:[^\s<>"'()|`\[\]#?]|\([^\s()]*\)|\[[^\s\[\]]*\])*?""" + end
    repository = re.compile(r"https?://(?:(?:www\.)?github\.com/Real-Fruit-Snacks/rfs-brand/(?:blob|raw|tree)"
                            r"|raw\.githubusercontent\.com/Real-Fruit-Snacks/rfs-brand)/" + file, re.I)
    link = r"(?:\]\(\s*|^\s*\[[^\]]+\]:\s*|(?:href|src)\s*=\s*)"
    outside = r"(?!\w+:|(?:\.\./)+(?:releases|archive)/)"
    path = re.compile(link + f"""(?:{outside}({file})|[<"']{outside}([^<>"'#?\n]*?{end}))""", re.I | re.M)
    code = re.compile(r"^ *(`{3,}|~{3,})[^`\n]*$.*?^ *\1[`~]* *$|`[^`\n]+`", re.M | re.S)
    published = re.compile(re.escape(SITE).replace("https", "https?") + f"({file})", re.I)
    skipped = {".git", ".venv", "node_modules", "dist", "target", "__pycache__"}
    guides = []
    for folder, folders, names in os.walk(root):
        folders[:] = sorted(set(folders) - skipped)
        guides += [Path(folder, name) for name in sorted(names)
                   if name.endswith(".md") and name.casefold() not in {"agents.md", "agents.override.md"}]
    guides += [text for text in [root / "docs/llms.txt"] if text.is_file()]
    count = 0
    for guide in guides:
        name, text = guide.relative_to(root).as_posix(), guide.read_text(encoding="utf-8")
        inside = repository.search(text) or path.search(code.sub("code", text))
        if inside:
            raise ValueError(f"Link to {SITE} instead of {inside[inside.lastindex or 0]} in {name}")
        for download in published.findall(text):
            if not (root / "docs" / unquote(download)).is_file():
                raise ValueError(f"Missing download {SITE}{download} in {name}")
            count += 1
    print(f"[ok] {count} download links in {len(guides)} guides point to the site")


def check_bundles():
    bundles = list(ASSETS.rglob("*.zip"))
    for path in bundles:
        with ZipFile(path) as kit:
            bad = kit.testzip()
            if bad:
                raise ValueError(f"Unreadable entry {path.name} / {bad}")
            for entry in kit.namelist():
                if entry.rsplit("/", 1)[-1].casefold() in {"agents.md", "agents.override.md"}:
                    raise ValueError(f"Local instructions in {path.name} / {entry}")
            if path.parent != ASSETS:
                continue
            if path.name == "rfs-captions.zip":
                captions = list((ASSETS / "landscapes").glob("*.en.vtt"))
                if len(captions) != 12 or set(kit.namelist()) != {"LANDSCAPES.md", *(f.name for f in captions)}:
                    raise ValueError("Incomplete captions download")
            if path.name == "rfs-artwork.zip":
                kit.getinfo("rfs-avatar-dark.svg")
                for size in (256, 512, 1024):
                    kit.getinfo(f"rfs-avatar-dark-{size}.png")
            if path.name == "rfs-developer.zip":
                example = "templates/repo/AGENTS.example.md"
                if kit.read(example) != (ROOT / example).read_bytes():
                    raise ValueError("Stale local instructions example")
                skill = ROOT / "skills/rfs-brand"
                for file in ("SKILL.md", "references/repository-overhaul.md", "references/motion-and-icons.md",
                             "references/afterglow.md", "scripts/overhaul.py"):
                    if kit.read("skills/rfs-brand/" + file) != (skill / file).read_bytes():
                        raise ValueError(f"Stale review kit file {file}")
                if (ASSETS / "repository-overhaul.md").read_bytes() != (skill / "references/repository-overhaul.md").read_bytes():
                    raise ValueError("The hosted checklist differs from the skill")
                starter = ROOT / "skills/rfs-brand/assets/starter-page.html"
                if kit.read("index.html") != starter.read_bytes():
                    raise ValueError("The starter download differs from the starter template")
                if kit.read("skills/rfs-brand/scripts/verify-brand.py") != (ROOT / "tools/verify-brand.py").read_bytes():
                    raise ValueError("The developer kit contains an outdated brand checker")
                for theme in ("dark", "light"):
                    kit.getinfo(f"assets/afterglow-{theme}-static.png")
                for asset in ("rfs-icons.svg", "rfs-horizon-dark.svg", "rfs-motion.js", "rfs-components.css", "rfs-editor.json"):
                    kit.getinfo("assets/" + asset)
                for landscape in ("afterglow", "stillwater", "alpine-day"):
                    kit.getinfo(f"assets/landscapes/{landscape}.webp")
                kit.getinfo("skills/rfs-brand/scripts/make-app-icon.py")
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
                elif path.name == "rfs-captions.zip":
                    src = DOCS / name if name == "LANDSCAPES.md" else ASSETS / "landscapes" / name
                elif path.name == "rfs-favicons.zip":
                    src = ROOT / "brand" / "web" / name
                elif path.name == "rfs-artwork.zip" and name.startswith("rfs-avatar-"):
                    src = ROOT / "brand" / "social" / name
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
        check_guides()
        check_examples()
        check_contrast()
        check_identity()
        check_bundles()
        check_studio()
    except (BadZipFile, OSError, ValueError, KeyError, ET.ParseError) as error:
        print(f"[x] {error}", file=sys.stderr)
        sys.exit(1)
