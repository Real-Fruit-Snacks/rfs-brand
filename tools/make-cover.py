#!/usr/bin/env python3
"""Generate an RFS Cyclorama Dawn repo cover and GitHub social preview from cover.toml.

usage:
    python3 make-cover.py <path/to/cover.toml> [--out DIR] [--preview FILE] [--layout v1|v2]

Writes (next to cover.toml unless --out is given):
    cover-dark.svg   cover-light.svg     1200x560  README header (<picture>), animated once
    cover-dark.png   cover-light.png     1200x560  docs site og:image (finished frame)
    social-dark.png  social-light.png    1280x640  GitHub Settings > Social preview

Flow, Terminal, Orbit and Contour use make-afterglow.py beside this script.
Photo embeds one of three local WebP backgrounds from docs/assets/landscapes.
Typography: Big Shoulders Stencil (display), Albert Sans (UI/prose), Azeret Mono (code/meta).
All glyphs are outlined from self-hosted variable .woff2 files, so SVGs
render identically on GitHub, browsers, and image viewers with zero font dependencies.

Requires Python 3.11+, fonttools, brotli, resvg-py (or cairosvg), and pillow (for --preview).
"""
import argparse, importlib.util, base64, io, json, math, os, re, struct, sys, tempfile, tomllib
from xml.sax.saxutils import escape

try:
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.boundsPen import BoundsPen
except ImportError as e:  # pragma: no cover
    sys.exit(f"missing dependency ({e.name}): pip install fonttools brotli resvg-py")


def render_png(svg, path, width=None):
    """SVG -> PNG via resvg-py (preferred) or cairosvg."""
    try:
        import resvg_py
        kw = {"width": width} if width else {}
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(bytes(resvg_py.svg_to_bytes(svg_string=svg, skip_system_fonts=True, **kw)))
        return
    except ImportError:
        pass
    try:
        import cairosvg
    except ImportError:
        sys.exit("no PNG renderer: pip install resvg-py  (or cairosvg)")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=path, output_width=width)


HERE = os.path.dirname(os.path.abspath(__file__))
FONT_SPECS = {
    "display": ("big-shoulders-stencil-latin.woff2", 800),
    "display-bold": ("big-shoulders-stencil-latin.woff2", 700),
    "sans": ("albert-sans-latin.woff2", 450),
    "sans-semibold": ("albert-sans-latin.woff2", 650),
    "mono": ("azeret-mono-latin.woff2", 400),
    "mono-semibold": ("azeret-mono-latin.woff2", 600),
}
_raw_fonts = {}
_glyph_sets = {}


def font_face(name):
    """Return (TTFont, GlyphSet) instantiated at the spec's variable wght."""
    if name not in FONT_SPECS:
        sys.exit(f"unknown font '{name}' (use {', '.join(FONT_SPECS)})")
    fname, wght = FONT_SPECS[name]
    if fname not in _raw_fonts:
        p = os.path.join(HERE, "fonts", fname)
        if not os.path.exists(p):
            sys.exit(f"missing font file: {p}")
        _raw_fonts[fname] = TTFont(p)
    if name not in _glyph_sets:
        f = _raw_fonts[fname]
        _glyph_sets[name] = f.getGlyphSet(location={"wght": wght}) if "fvar" in f else f.getGlyphSet()
    return _raw_fonts[fname], _glyph_sets[name]


# Brand tokens loaded from brand/tokens/rfs.tokens.json.
THEMES = {
    "dark": {
        "tile": "#18496B",
        "tile-end": "#F06E2B",
        "tile-fg": "#FFFFFF",
        "on-ember": "#050507",
        "desk": "#0C0C10",
        "window": "#1C1E26",
        "stage": "#07070B",
        "scrim": "rgba(5,5,7,0.68)",
        "wash-steel": "#1F547A",
        "wash-beacon": "#F06E2B",
        "wash-op": "0.56",
        "frame-stroke": "rgba(255,255,255,0.14)",
        "grid-stroke": "rgba(116,184,232,0.06)",
        "panel-grid": "rgba(116,184,232,0.065)",
        "reg-stroke": "rgba(116,184,232,0.36)",
        "steel-border": "rgba(116,184,232,0.42)",
        "steel-tint": "rgba(31,84,122,0.22)",
        "beacon-border": "rgba(255,146,84,0.58)",
        "beacon-tint": "rgba(240,110,43,0.14)",
        "mint-border": "rgba(61,220,151,0.44)",
        "mint-tint": "rgba(61,220,151,0.12)",
        "panel-shadow": "rgba(0,0,0,0.62)",
        "lx-code": "LX 263",
        "lx-title": "LX 263 · BEACON HORIZON",
        "tile-bg": "#050507",
        "tile-wash-op": "0.78",
        "tile-stroke": "rgba(255,255,255,0.22)",
        "tile-ink": "#F4F5F8",
        "tile-rule-id": "rfs-tile-rule",
        "lx263-ink": "#FF9254",
        "lx512-ink": "#B3B5C0",
    },
    "light": {
        "tile": "#FFFFFF",
        "tile-end": "#F5F7F9",
        "tile-fg": "#0D1016",
        "on-ember": "#FFFFFF",
        "desk": "#FFFFFF",
        "window": "#FFFFFF",
        "stage": "#F6F8FB",
        "scrim": "rgba(13,16,22,0.42)",
        "wash-steel": "#1F547A",
        "wash-beacon": "#F06E2B",
        "wash-op": "0.32",
        "frame-stroke": "rgba(13,16,22,0.16)",
        "grid-stroke": "rgba(22,70,105,0.055)",
        "panel-grid": "rgba(22,70,105,0.055)",
        "reg-stroke": "rgba(22,70,105,0.30)",
        "steel-border": "rgba(22,70,105,0.38)",
        "steel-tint": "rgba(22,70,105,0.08)",
        "beacon-border": "rgba(173,61,10,0.48)",
        "beacon-tint": "rgba(240,110,43,0.09)",
        "mint-border": "rgba(18,114,71,0.40)",
        "mint-tint": "rgba(18,114,71,0.08)",
        "panel-shadow": "rgba(13,16,22,0.14)",
        "lx-code": "LX 512",
        "lx-title": "LX 512 · ALABASTER DAY",
        "tile-bg": "#FFFFFF",
        "tile-wash-op": "0.36",
        "tile-stroke": "#CFD5DC",
        "tile-ink": "#0D1016",
        "tile-rule-id": "rfs-rule",
        "lx263-ink": "#474D59",
        "lx512-ink": "#AD3D0A",
    },
}

TOKENS = os.path.join(HERE, "..", "brand", "tokens", "rfs.tokens.json")
ALIASES = {"primary": "ember", "accent": "amber", "signal": "mint"}
try:
    with open(TOKENS, encoding="utf-8") as fh:
        _alltok = json.load(fh)
    _tok = _alltok["color"]
except (OSError, KeyError, ValueError) as e:
    sys.exit(f"can't read brand tokens from {TOKENS}: {e}")

for _theme in ("dark", "light"):
    src = _tok.get(_theme) or _tok["nightshift" if _theme == "dark" else "dayshift"]
    for k, v in src.items():
        THEMES[_theme][k] = v
        if k in ALIASES:
            THEMES[_theme][ALIASES[k]] = v

# Annotation inks (shared across both themes for UI/screenshot overlays)
INKS = {
    "ink-red": "#FF6E7A",
    "ink-blue": "#74B8E8",
    "ink-green": "#3DDC97",
    "ink-yellow": "#FFC247",
    "ink-mauve": "#B78CFF",
    "ink-on": "#050507",
}
for _t in THEMES.values():
    _t.update(INKS)

_mot = _alltok.get("motion", {})
EASE = _mot.get("ease", "cubic-bezier(0.16, 1, 0.3, 1)").replace(" ", "")
DUR_SLOW = float(_mot.get("dur-slow", "520ms").rstrip("ms")) / 1000
TYPE_RATE = float(_mot.get("type-rate", "45ms").rstrip("ms")) / 1000
LINE_GAP = 0.15
BLINK = 0.25
COVER_MOTION_MAX = 3.5

W, H = 1200, 560
SW, SH = 1280, 640
LEFT, COL_W = 88, 500
PX, PY, PW, PH = 640, 96, 480, 368


# ---------------------------------------------------------------- text & glyph metrics
def glyphs(fname, text):
    f, _ = font_face(fname)
    cmap = f.getBestCmap()
    missing = [ch for ch in text if ord(ch) not in cmap]
    if missing:
        sys.exit(f"font {fname} has no glyph for {''.join(missing)!r} in {text!r}")
    return [cmap[ord(ch)] for ch in text]


def advance(fname, text, size, ls=0.0):
    f, gs = font_face(fname)
    k = size / f["head"].unitsPerEm
    names = glyphs(fname, text)
    return sum(gs[n].width * k for n in names) + ls * max(len(names) - 1, 0)


def text_path(fname, text, x, y, size, ls=0.0, anchor="start"):
    """SVG path data for `text` with baseline at `y`."""
    f, gs = font_face(fname)
    k = size / f["head"].unitsPerEm
    names = glyphs(fname, text)
    total = advance(fname, text, size, ls)
    px = {"start": x, "middle": x - total / 2, "end": x - total}[anchor]
    out = []
    for n in names:
        pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, px, y)))
        cmd = pen.getCommands()
        if cmd:
            out.append(cmd)
        px += gs[n].width * k + ls
    return " ".join(out)


def text_el(fname, text, x, y, size, fill, ls=0.0, anchor="start"):
    d = text_path(fname, text, x, y, size, ls, anchor)
    return f'<path d="{d}" fill="{fill}"/>' if d else ""


def ink_box(fname, text, size, ls=0.0):
    """(left, top, right, bottom) of inked glyphs relative to origin on baseline."""
    f, gs = font_face(fname)
    k = size / f["head"].unitsPerEm
    px, box = 0.0, None
    for n in glyphs(fname, text):
        bp = BoundsPen(gs)
        gs[n].draw(bp)
        if bp.bounds:
            x0, y0, x1, y1 = bp.bounds
            b = (px + x0 * k, -y1 * k, px + x1 * k, -y0 * k)
            box = b if box is None else (
                min(box[0], b[0]),
                min(box[1], b[1]),
                max(box[2], b[2]),
                max(box[3], b[3]),
            )
        px += gs[n].width * k + ls
    return box or (0.0, 0.0, 0.0, 0.0)


def ink_extent(text, size, ls, fname="display"):
    b = ink_box(fname, text, size, ls)
    return b[0], b[2]


def descender(size, fname="mono-semibold"):
    f, gs = font_face(fname)
    bp = BoundsPen(gs)
    gs[f.getBestCmap()[ord("p")]].draw(bp)
    return -bp.bounds[1] * size / f["head"].unitsPerEm


def wrap(fname, text, size, width, max_lines, what):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if advance(fname, trial, size) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines or any(advance(fname, l, size) > width for l in lines):
        sys.exit(f"{what} doesn't fit in {max_lines} line(s) of {width}px: {text!r}")
    return lines


def wrap_balanced(fname, text, size, width, what):
    if advance(fname, text, size) <= width:
        return [text]
    words, best = text.split(), None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        wa, wb = advance(fname, a, size), advance(fname, b, size)
        if max(wa, wb) <= width and (best is None or max(wa, wb) < best[0]):
            best = (max(wa, wb), [a, b])
    if best is None:
        sys.exit(f"{what} doesn't fit in 2 lines of {width}px: {text!r}")
    return best[1]


# ---------------------------------------------------------------- Cyclorama Dawn shared visual helpers
def cyclorama_defs(c, w, h, rx, theme="dark", panel_box=None):
    """Linear Glacial Steel -> Maritime Beacon Orange cyclorama horizon defs + CAD blueprint patterns."""
    rule_start = c["steel-ink"] if theme == "dark" else c["steel-fill"]
    rule_end = c["beacon"] if theme == "dark" else c["beacon-ink"]
    mint_end = c["mint"]
    clip_panel = ""
    if panel_box:
        pw, ph, prx = panel_box
        clip_panel = f'<clipPath id="m"><rect width="{pw}" height="{ph:g}" rx="{prx}"/></clipPath>'
    return (
        f'<pattern id="cyc-grid" width="36" height="36" patternUnits="userSpaceOnUse">'
        f'<path d="M36 0V36H0" fill="none" stroke="{c["grid-stroke"]}" stroke-width="1"/>'
        f'</pattern>'
        f'<pattern id="panel-grid" width="20" height="20" patternUnits="userSpaceOnUse">'
        f'<path d="M20 0V20H0" fill="none" stroke="{c["panel-grid"]}" stroke-width="1"/>'
        f'</pattern>'
        f'<linearGradient id="cyc-grid-fade" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.85"/>'
        f'<stop offset="55%" stop-color="#FFFFFF" stop-opacity="0.35"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.9"/>'
        f'</linearGradient>'
        f'<mask id="cyc-grid-mask"><rect width="{w}" height="{h}" fill="url(#cyc-grid-fade)"/></mask>'
        f'<linearGradient id="cyc-h" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#133954"/>'
        f'<stop offset="44%" stop-color="{c["wash-steel"]}"/>'
        f'<stop offset="76%" stop-color="#CC5016"/>'
        f'<stop offset="100%" stop-color="{c["wash-beacon"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="cyc-fade" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'<stop offset="36%" stop-color="#FFFFFF" stop-opacity="0.07"/>'
        f'<stop offset="72%" stop-color="#FFFFFF" stop-opacity="0.48"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="1"/>'
        f'</linearGradient>'
        f'<mask id="cyc-mask"><rect width="{w}" height="{h}" fill="url(#cyc-fade)"/></mask>'
        f'<linearGradient id="rfs-rule" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{rule_start}"/>'
        f'<stop offset="52%" stop-color="{c["steel"] if theme == "light" else "#509AD0"}"/>'
        f'<stop offset="100%" stop-color="{rule_end}"/>'
        f'</linearGradient>'
        f'<linearGradient id="rfs-rule-v1" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{rule_start}"/>'
        f'<stop offset="100%" stop-color="{rule_end}"/>'
        f'</linearGradient>'
        f'<linearGradient id="rfs-rule-v2" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{rule_end}"/>'
        f'<stop offset="100%" stop-color="{mint_end}"/>'
        f'</linearGradient>'
        f'<linearGradient id="rfs-rule-v" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{rule_start}"/>'
        f'<stop offset="100%" stop-color="{rule_end}"/>'
        f'</linearGradient>'
        f'<radialGradient id="flow-glow-in" cx="50%" cy="18%" r="58%">'
        f'<stop offset="0%" stop-color="{c["steel"]}" stop-opacity="{"0.26" if theme == "dark" else "0.09"}"/>'
        f'<stop offset="100%" stop-color="{c["steel"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="flow-glow-out" cx="50%" cy="82%" r="58%">'
        f'<stop offset="0%" stop-color="{c["mint"]}" stop-opacity="{"0.16" if theme == "dark" else "0.08"}"/>'
        f'<stop offset="100%" stop-color="{c["mint"]}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="rfs-tile-f" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'<stop offset="42%" stop-color="#FFFFFF" stop-opacity="0.08"/>'
        f'<stop offset="74%" stop-color="#FFFFFF" stop-opacity="0.58"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="1"/>'
        f'</linearGradient>'
        f'<mask id="rfs-tile-m" maskContentUnits="objectBoundingBox">'
        f'<rect width="1" height="1" fill="url(#rfs-tile-f)"/>'
        f'</mask>'
        f'<linearGradient id="rfs-tile-rule" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#74B8E8"/>'
        f'<stop offset="52%" stop-color="#3B85B8"/>'
        f'<stop offset="100%" stop-color="#F06E2B"/>'
        f'</linearGradient>'
        f'<linearGradient id="spec-spectrum" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#0A141E"/>'
        f'<stop offset="28%" stop-color="#1F547A"/>'
        f'<stop offset="52%" stop-color="#74B8E8"/>'
        f'<stop offset="76%" stop-color="#F06E2B"/>'
        f'<stop offset="100%" stop-color="#F5F7F9"/>'
        f'</linearGradient>'
        f'<clipPath id="c"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>'
        + clip_panel
    )


def cyclorama_field(c, w, h, rx, theme="dark"):
    """Matte cyclorama ground + subtle CAD drafting grid + linear Steel->Beacon horizon floor wash + registration marks."""
    grid = f'<rect width="{w}" height="{h}" fill="url(#cyc-grid)" mask="url(#cyc-grid-mask)"/>'
    wash = (
        f'<rect width="{w}" height="{h}" fill="url(#cyc-h)" opacity="{c["wash-op"]}" mask="url(#cyc-mask)"/>'
    )
    beam_h = 4
    beam = f'<rect x="0" y="{h - beam_h}" width="{w}" height="{beam_h}" fill="url(#rfs-rule)"/>'
    m, t = 22, 10
    reg = (
        f'<g fill="none" stroke="{c["reg-stroke"]}" stroke-width="1.25">'
        f'<path d="M{m} {m + t} V{m} H{m + t}"/>'
        f'<path d="M{w - m - t} {m} H{w - m} V{m + t}"/>'
        f'<path d="M{m} {h - m - t} V{h - m} H{m + t}"/>'
        f'<path d="M{w - m - t} {h - m} H{w - m} V{h - m - t}"/>'
        f'</g>'
    )
    frame = (
        f'<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" '
        f'rx="{max(0, rx - 0.75):g}" fill="none" stroke="{c["frame-stroke"]}" stroke-width="1.5"/>'
        if rx > 0 else ""
    )
    return f'<rect width="{w}" height="{h}" fill="{c["bg"]}"/>{grid}{wash}{reg}{beam}{frame}'


def corner_mark(c, theme, tx, ty, ts=40):
    """Understated word-only REAL-FRUIT-SNACKS brand signature with Horizon accent pip."""
    y = ty + ts - 12
    pip = f'<rect x="{tx}" y="{y - 6.5:.1f}" width="18" height="3.5" rx="1.75" fill="url(#rfs-rule)"/>'
    return pip + text_el("mono-semibold", "REAL-FRUIT-SNACKS", tx + 26, y, 12.5, c["mute"], 1.8)


# ---------------------------------------------------------------- panels (v1 & art)
def panel_terminal(cfg, c):
    title = cfg.get("title", "") or "shell"
    lines = cfg.get("lines") or []
    if len(lines) > 12:
        sys.exit("terminal panel: at most 12 lines")
    tok_txt = f"[{title}]"
    tok_w = advance("mono-semibold", tok_txt, 11.5) + 16
    o = [
        f'<rect width="{PW}" height="{PH}" fill="{c["code-bg"]}"/>',
        f'<rect width="{PW}" height="38" fill="{c["surface"]}"/>',
        f'<rect width="{PW}" height="3" fill="url(#rfs-rule)"/>',
        f'<rect y="38" width="{PW}" height="1" fill="{c["line"]}"/>',
        f'<rect x="18" y="9" width="{tok_w:.1f}" height="22" rx="4" fill="{c["code-bg"]}" stroke="{c["line"]}"/>',
        text_el("mono-semibold", tok_txt, 26, 23.5, 11.5, c["steel-ink"]),
        text_el("mono", "LOCAL SHELL", PW - 18, 23.5, 10, c["mute"], 0.9, "end"),
    ]
    size, lh, x, y = 13.5, 26, 24, 74
    maxw = PW - 2 * x
    for ln in lines:
        if ln.startswith("$ "):
            o.append(text_el("mono-semibold", "$", x, y, size, c["beacon-ink"]))
            body, fill, fname, bx = ln[2:], c["text"], "mono", x + advance("mono", "$ ", size)
        elif ln.startswith("ok "):
            o.append(text_el("mono-semibold", "[ok]", x, y, size, c["mint"]))
            body, fill, fname, bx = ln[3:], c["text"], "mono", x + advance("mono-semibold", "[ok] ", size)
        elif ln.startswith("! "):
            o.append(text_el("mono-semibold", "[!]", x, y, size, c["amber"]))
            body, fill, fname, bx = ln[2:], c["text"], "mono", x + advance("mono-semibold", "[!] ", size)
        elif ln.startswith("x "):
            o.append(text_el("mono-semibold", "[x]", x, y, size, c["fault"]))
            body, fill, fname, bx = ln[2:], c["text"], "mono", x + advance("mono-semibold", "[x] ", size)
        else:
            body, fill, fname, bx = ln, c["mute"], "mono", x
        if advance(fname, body, size) > maxw - (bx - x):
            sys.exit(f"terminal line too long for the panel: {ln!r}")
        if body:
            o.append(text_el(fname, body, bx, y, size, fill))
        y += lh
    o.append(f'<rect x="{x}" y="{y - 13}" width="8" height="16" fill="{c["beacon"]}"/>')
    return "\n".join(o), ""


RFS_TEXT = re.compile(r"<rfs-text\b([^>]*)>(.*?)</rfs-text>", re.S)
ATTR = re.compile(r'([\w-]+)="([^"]*)"')


def panel_art(cfg, c, base):
    # A single source still works for existing tokenized artwork.
    file = cfg.get("file", "cover-art.svg")
    if c is THEMES["light"]:
        file = cfg.get("file_light", file)
    p = os.path.join(base, file)
    try:
        with open(p, encoding="utf-8") as fh:
            src = fh.read()
    except OSError as e:
        sys.exit(f"art file: {e}")
    src = re.sub(r"<!--.*?-->", "", src, flags=re.S)

    def rt(m):
        a = dict(ATTR.findall(m.group(1)))
        fill = a.get("fill", "{text}")
        return text_el(
            a.get("font", "mono"),
            m.group(2).strip("\r\n"),
            float(a.get("x", 0)),
            float(a.get("y", 0)),
            float(a.get("size", 12)),
            fill,
            float(a.get("ls", 0)),
            a.get("anchor", "start"),
        )

    def tok(m):
        k = m.group(1)
        if k not in c:
            sys.exit(f"art file: unknown colour token {{{k}}} (have: {', '.join(sorted(c))})")
        return c[k]

    src = re.sub(r"\{([a-z][a-z0-9-]*)\}", tok, src)
    src = RFS_TEXT.sub(rt, src)
    clipped, _, top = src.partition("<rfs-unclip/>")
    return clipped.strip(), top.strip()


def panel_screenshot(cfg, theme, base):
    name = cfg.get("file", "cover-shot-{theme}.png").replace("{theme}", theme)
    p = os.path.join(base, name)
    try:
        data = open(p, "rb").read()
    except OSError as e:
        sys.exit(f"screenshot: {e}")
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        mime = "image/png"
    elif data[:3] == b"\xff\xd8\xff":
        mime = "image/jpeg"
    else:
        sys.exit(f"screenshot: {name} is not a PNG or JPEG")
    uri = f"data:{mime};base64,{base64.b64encode(data).decode()}"
    return (
        f'<image href="{uri}" x="0" y="0" width="{PW}" height="{PH}" '
        f'preserveAspectRatio="xMidYMin slice"/>'
    ), ""


# ---------------------------------------------------------------- v1 layout
def compose_v1(cfg, theme, base, social=False):
    c = THEMES[theme]
    name = cfg["name"]
    desc = cfg["description"]
    bullets = cfg.get("bullets", [])
    if len(bullets) > 4:
        sys.exit("at most 4 bullets")
    o = []

    disp_name = name.upper()
    size = 86
    while advance("display", disp_name, size, 0.045 * size) > COL_W and size > 48:
        size -= 2
    if advance("display", disp_name, size, 0.045 * size) > COL_W:
        sys.exit(f"name too long for the cover: {name!r}")
    col = []
    bx0, by0, bx1, _ = ink_box("display", disp_name, size, 0.045 * size)
    col.append(text_el("display", disp_name, LEFT - bx0, 0, size, c["text"], 0.045 * size))
    rule_y = 14.0
    col.append(f'<rect x="{LEFT}" y="{rule_y:g}" width="{bx1 - bx0:.1f}" height="5" rx="2.5" fill="url(#rfs-rule)"/>')
    y = 58.0
    for ln in wrap("sans-semibold", desc, 24, 430, 2, "description"):
        col.append(text_el("sans-semibold", ln, LEFT, y, 24, c["text"]))
        y += 32
    bottom = y - 32 + 6
    y += 18
    for b in bullets:
        if advance("sans", b, 15) > COL_W - 16:
            sys.exit(f"bullet too long: {b!r}")
        col.append(f'<rect x="{LEFT}" y="{y - 9}" width="6" height="6" rx="1" fill="{c["beacon"]}"/>')
        col.append(text_el("sans", b, LEFT + 16, y, 15, c["mute"]))
        bottom = y + 4
        y += 26
    shift = PY + PH / 2 - (by0 + bottom) / 2
    o.append(f'<g transform="translate(0 {shift:.1f})">' + "\n".join(col) + "</g>")

    pcfg = cfg.get("panel", {})
    kind = pcfg.get("kind", "terminal")
    if kind == "terminal":
        inner, top = panel_terminal(pcfg, c)
    elif kind == "art":
        inner, top = panel_art(pcfg, c, base)
    elif kind == "screenshot":
        inner, top = panel_screenshot(pcfg, theme, base)
    else:
        sys.exit(f"panel kind must be 'terminal', 'art' or 'screenshot', not {kind!r}")
    o.append(f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="10" fill="{c["desk"]}"/>')
    o.append(f'<g transform="translate({PX} {PY})"><g clip-path="url(#m)">{inner}</g>{top}</g>')
    o.append(f'<rect x="{PX + 0.5}" y="{PY + 0.5}" width="{PW - 1}" height="{PH - 1}" rx="9.5" fill="none" stroke="{c["line"]}"/>')

    fw, fh = (SW, SH) if social else (W, H)
    dx, dy = ((SW - W) / 2, (SH - H) / 2) if social else (0, 0)
    rx = 0 if social else 12
    label = escape(f"{name}: {desc.rstrip('.')}", {'"': "&quot;"})
    defs = f"<defs>{cyclorama_defs(c, fw, fh, rx, theme, (PW, PH, 10))}</defs>"
    field = cyclorama_field(c, fw, fh, rx, theme)
    m = 40 if social else 32
    mark = corner_mark(c, theme, dx + V2_LEFT, fh - m - 28, 40)
    body = "\n".join(x for x in o if x)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fw} {fh}" width="{fw}" height="{fh}" '
        f'role="img" aria-label="{label}">\n{defs}\n<g clip-path="url(#c)">{field}\n'
        f'<g transform="translate({dx} {dy})">\n{body}\n</g>\n</g></svg>\n'
    )


# ---------------------------------------------------------------- v2 layout
V2_LEFT, V2_COL = 72, 480
V2_PX, V2_PY, V2_PW, V2_PH = 600, 56, 528, 448
NAME_MAX = 136
NAME_BREAK = 90
NAME_MIN = 60
TRACK_DISPLAY = 0.045
DESC_SIZE, DESC_LH = 28, 36
TONES = ("text", "mute", "steel-ink", "beacon-ink", "amber", "mint", "fault")


class Motion:
    def __init__(self):
        self.rules = []
        self.end = 0.0

    def _cls(self):
        return f"m{len(self.rules)}"

    def draw(self, axis, start, dur=None):
        dur = DUR_SLOW if dur is None else dur
        cls = self._cls()
        origin = "0 50%" if axis == "x" else "50% 0"
        self.rules.append(
            f".{cls}{{transform-box:fill-box;transform-origin:{origin};"
            f"animation:rfs-draw-{axis} {dur:g}s {EASE} {start:g}s both}}"
        )
        self.end = max(self.end, start + dur)
        return cls

    def fade(self, at, duration=.34):
        cls = self._cls()
        self.rules.append(f".{cls}{{animation:rfs-appear {duration:g}s {EASE} {at:g}s both}}")
        self.end = max(self.end, at + duration)
        return cls

    def appear(self, at):
        cls = self._cls()
        self.rules.append(f".{cls}{{animation:rfs-hidden {at:.3f}s step-end}}")
        self.end = max(self.end, at)
        return cls

    def typing_cursor(self, shown, hidden, move_at, steps, dist):
        cls = self._cls()
        kf = f"rfs-mv{len(self.rules)}"
        self.rules.append(
            f"@keyframes {kf}{{to{{transform:translateX({dist:.2f}px)}}}}"
            f".{cls}{{animation:rfs-shown {hidden - shown:.3f}s step-end {shown:.3f}s,"
            f"{kf} {steps * TYPE_RATE:.3f}s steps({steps},end) {move_at:.3f}s both}}"
        )
        self.end = max(self.end, hidden)
        return cls

    def cursor_blinks(self, at):
        cls = self._cls()
        self.rules.append(
            f".{cls}{{animation:rfs-hidden {at:.3f}s step-end,"
            f"rfs-blink {2 * BLINK:g}s step-end {at:.3f}s 2}}"
        )
        self.end = max(self.end, at + 4 * BLINK)
        return cls

    def css(self):
        if not self.rules:
            return ""
        return (
            "<style>@media (prefers-reduced-motion:no-preference){"
            "@keyframes rfs-draw-x{from{transform:scaleX(0)}}"
            "@keyframes rfs-draw-y{from{transform:scaleY(0)}}"
            "@keyframes rfs-appear{from{opacity:0}}"
            "@keyframes rfs-hidden{from,to{opacity:0}}"
            "@keyframes rfs-shown{from,to{opacity:1}}"
            "@keyframes rfs-blink{0%{opacity:1}50%{opacity:0}}"
            + "".join(self.rules)
            + "}</style>"
        )


def name_lines(name, width=V2_COL):
    up = name.upper()

    def unit(lines):
        return max(advance("display", l, 1, TRACK_DISPLAY) for l in lines)

    best = ([up], min(NAME_MAX, width / unit([up])))
    if best[1] < NAME_BREAK and "-" in up.strip("-"):
        for i, ch in enumerate(up):
            if ch == "-" and 0 < i < len(up) - 1:
                ls = [up[: i + 1], up[i + 1 :]]
                s = min(NAME_MAX, width / unit(ls))
                if s > best[1] * 1.1:
                    best = (ls, s) if len(best[0]) == 1 or s > best[1] else best
    lines, size = best
    size = math.floor(size)
    if size < NAME_MIN:
        sys.exit(f"name too long for the cover even on two lines: {name!r}")
    return lines, size


def status_token(ln, c):
    """Parse status prefix into (bracket_tag, tag_color, body_text, body_color)."""
    for pre, tag, key in (("ok ", "[ok]", "mint"), ("! ", "[!]", "amber"), ("x ", "[x]", "fault")):
        if ln.startswith((pre, tag + " ")):
            return tag, c[key], ln.split(" ", 1)[1], c["text"]
    return "", c["mute"], ln, c["mute"]


def fit_panel(face, text, width, size):
    while size >= 12:
        if advance(face, text, size) <= width:
            return size
        size -= 1
    sys.exit(f"cover panel: shorten {text!r} to fit the frame")


def landscape_field(c, theme, w, h, kind, supplied=""):
    """Fill the cover with the same uncropped source as the profile banner."""
    scale = h / V2_PH
    if supplied:
        # Custom bleed artwork uses the 528 x 448 artwork coordinate system.
        canvas = supplied
    else:
        spec = importlib.util.spec_from_file_location("afterglow", os.path.join(HERE, "make-afterglow.py"))
        art = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(art)
        canvas = art.crop(art.fragment(theme, kind), V2_PW, V2_PH)
    axis = w * (.861 if kind == "flow" else .741)
    sky = ""
    if kind == "terminal":
        # Leave a clear sky above the transcript.
        scale *= .66
        sky = (f'<defs><linearGradient id="shore" x2="0%" y2="100%">'
               f'<stop offset=".42" stop-color="{c["bg"]}" stop-opacity="0"/>'
               f'<stop offset=".65" stop-color="{c["bg"]}"/></linearGradient></defs>'
               f'<rect width="{w}" height="{h}" fill="url(#shore)"/>')
    bg = c["bg"]
    stops = [(0, 1), (.29, 1), (.43, .87), (.54, .36), (.625, 0)]
    if kind == "terminal":
        stops = [(0, 1), (.43, 1), (.51, .68), (.62, 0)]
    if kind == "flow":
        stops = [(0, 1), (.37, 1), (.51, .98), (.68, .9), (.745, .74), (.80, .1), (.85, 0)]
    if kind == "link" or (w == SW and kind in ("orbit", "contour")):
        stops = [(0, 1), (.34, 1), (.47, .87), (.55, .56), (.62, 0)]
    gradient = "".join(f'<stop offset="{pos}" stop-color="{bg}" stop-opacity="{alpha}"/>' for pos,alpha in stops)
    return (f'<defs><linearGradient id="reading-field">{gradient}</linearGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="{bg}"/>'
            f'<g transform="translate({axis-scale*V2_PW/2:.3f} 0) scale({scale:.9f})">{canvas}</g>{sky}'
            f'<rect width="{w}" height="{h}" fill="url(#reading-field)"/>'
            f'<defs><linearGradient id="wash-edge"><stop offset=".28" stop-color="white"/>'
            f'<stop offset=".65" stop-color="black"/></linearGradient>'
            f'<mask id="shore-light"><rect width="{w}" height="{h}" fill="url(#wash-edge)"/></mask></defs>'
            f'<g mask="url(#shore-light)"><rect width="{w}" height="{h}" fill="url(#cyc-h)" opacity="{c["wash-op"]}" mask="url(#cyc-mask)"/></g>')


# Source widths are optical measurements at the sun or its reflection.
# Limit options to these three checked-in assets. A TOML file cannot select
# an arbitrary file on disk or make the renderer request a remote URL.
PHOTO_LIGHTS = {
    "dawn": ("afterglow", .559),
    "steel": ("stillwater", .602),
    "day": ("alpine-day", .630),
}


def photo_field(panel, c, width, height):
    """Keep the light on a fixed vertical axis and protect the live text bounds."""
    lighting = panel.get("light", "dawn")
    if not isinstance(lighting, str) or lighting not in PHOTO_LIGHTS:
        sys.exit("Photo light must be dawn, steel or day")
    filename, anchor = PHOTO_LIGHTS[lighting]
    path = os.path.join(HERE, "..", "docs", "assets", "landscapes", filename + ".webp")
    try:
        with open(path, "rb") as source:
            pixels = source.read()
    except OSError:
        sys.exit(f"Photo needs docs/assets/landscapes/{filename}.webp from the rfs-brand source")
    if pixels[:4] != b"RIFF" or pixels[8:12] != b"WEBP":
        sys.exit(f"Expected a WebP image for {filename}")
    picture = base64.b64encode(pixels).decode("ascii")
    span = height * 16 / 9
    x = width * .765 - span * anchor
    if lighting == "dawn":
        # The tip of the last wing is at x=1677 on the 1920px source.
        # Keep the entire flock inside the social and README safety margins.
        x = min(x, width - 56 - .875 * span)
    edge = (64 + 630) / width if width == SW else (V2_LEFT + V2_COL) / width
    bg = c["bg"]
    stops = [(0, 1), (edge - .15, 1), (edge - .06, .975), (edge, .90),
             (edge + .055, .68), (.65 if width == SW else .60, .36),
             (.695 if width == SW else .68, .08), (.73, 0)]
    if lighting == "dawn":
        stops = [(0, 1), (edge - .18, 1), (edge - .095, .96), (edge - .045, .86),
                 (edge, .70), ((edge + .63) / 2, .30), (.61, .075), (.63, 0)]
    ramp = "".join(f'<stop offset="{p:.6f}" stop-color="{bg}" stop-opacity="{a}"/>' for p, a in stops)
    return (f'<defs><linearGradient id="reading-field">{ramp}</linearGradient></defs>'
            f'<rect width="{width}" height="{height}" fill="{bg}"/>'
            f'<image id="photo-{lighting}" x="{x:.4f}" y="0" width="{span:.4f}" height="{height}" '
            f'preserveAspectRatio="none" href="data:image/webp;base64,{picture}"/>'
            f'<rect width="{width}" height="{height}" fill="url(#reading-field)"/>')


def panel_flow(cfg, c, mo, t0):
    """One continuous route. Station labels and symbols share a baseline."""
    for name in ("input", "tool", "output"):
        if not cfg.get(name, {}).get("label"):
            sys.exit(f"flow panel: {name} needs a label")
    status = cfg.get("status") or []
    if isinstance(status, str):
        status = [status]
    if len(status) > 2:
        sys.exit("flow panel: at most 2 status lines")
    blue, orange = c["steel-ink"], c["beacon-ink"]
    marks = ["M-14-19H4L15-8V19H-14Z M4-18V-8H14 M-7 0H8 M-7 8H5",
             "M-16-11L-5 0-16 11 M1 11H17",
             "M-19-9 0-18 19-9 0 0Z M-19 0 0 9 19 0 M-19 9 0 18 19 9"]
    o = []
    shift = 16 if not status else (0 if len(status) == 1 else -14)
    for i, key in enumerate(("input", "tool", "output")):
        node = cfg[key]
        label, value, chips = node["label"], node.get("value"), node.get("chips")
        if key == "tool":
            label, value = node.get("note", ""), label
        elif bool(value) == bool(chips) or (chips and len(chips) > 3):
            sys.exit(f"flow panel: {key} needs a value or one to three chips")
        elif node.get("note"):
            label += " · " + node["note"]
        tone = node.get("tone", "text")
        if tone not in TONES:
            sys.exit(f"flow panel: invalid tone {tone!r}")
        ink = orange if i == 1 else blue
        y = 70 + 133*i + shift
        if i:
            o.append(f'<g class="{mo.draw("y",t0+i*.34-.26,.32)}">'
                     f'<path d="M51 {y-93}v52" stroke="{ink}" stroke-width="2.5"/>'
                     f'<path d="M44 {y-58}l7 8 7-8" stroke="{ink}" stroke-width="3" fill="none"/></g>')
        o.append(f'<g transform="translate(51 {y})"><g class="{mo.fade(t0+i*.34)}">'
                 f'<circle r="40" stroke="{ink}" stroke-width="1.5" fill="{c["bg"]}"/>'
                 f'<circle r="34" fill="{ink}" opacity=".13"/>'
                 f'<path d="{marks[i]}" fill="none" stroke="{ink}" stroke-width="3.5"/></g></g>')
        o.append(f'<g class="{mo.fade(t0+i*.34+.06)}">')
        if label:
            o.append(text_el("sans-semibold", label, 105, y-13, fit_panel("sans-semibold", label, 223, 20), ink))
        text = value or " · ".join(chips)
        size = fit_panel("mono-semibold", text, 227, 29)
        o.append(text_el("mono-semibold", text, 104, y+(28 if label else 12), size, c[tone]))
        o.append("</g>")
    for i, line in enumerate(status):
        tag, ink, body, fg = status_token(line, c)
        size = fit_panel("mono", line, 346, 17)
        y = V2_PH - 16 - 23*(len(status)-1-i)
        o.append(f'<g class="{mo.fade(t0+1+i*.15)}">' +
                 text_el("mono-semibold",tag,12,y,size,ink) +
                 text_el("mono",body,12+advance("mono-semibold", tag+" " if tag else "",size),y,size,fg) + '</g>')
    return "".join(o), ""


TM_SIZES = (23, 22, 21, 20, 19, 18, 17, 16, 15, 14.5)
TM_MAX_LINES = 6


def _cmd_char_fills(body, c):
    """Per-character syntax highlight color map for a shell command string."""
    fills = [c["text"]] * len(body)
    token_idx = 0
    for m in re.finditer(r"\S+", body):
        tok = m.group(0)
        if token_idx == 0:
            col = c["steel-ink"]
        elif tok.startswith("-"):
            col = c["amber"]
        elif "/" in tok or "\\" in tok or tok.startswith(("'", '"', "~")):
            col = c["amber"]
        else:
            col = c["text"]
        for i in range(m.start(), m.end()):
            fills[i] = col
        token_idx += 1
    return fills


def panel_terminal_v2(cfg, c, mo, t0):
    title = cfg.get("title", "") or "shell"
    lines = cfg.get("lines") or []
    if not lines:
        sys.exit("terminal panel: needs lines")
    if len(lines) > TM_MAX_LINES:
        sys.exit(f"terminal panel (v2): at most {TM_MAX_LINES} lines")
    w = V2_PW
    win_h = V2_PH
    pad_l = 30
    pad_r = 22
    room = w - pad_l - pad_r
    rows = []
    for ln in lines:
        if ln.startswith("$ "):
            rows.append(("cmd", "", "", ln[2:], c["text"]))
        else:
            tag, tag_col, body, body_col = status_token(ln, c)
            rows.append(("out", tag, tag_col, body, body_col))

    def row_str(k, tag, b):
        if k == "cmd":
            return "$ " + b
        return (tag + " " + b) if tag else b

    def widest(size):
        return max(advance("mono", row_str(k, tag, b), size) for k, tag, _, b, _ in rows)

    size = next((s for s in TM_SIZES if widest(s) <= room), None)
    if size is None:
        sys.exit(f"terminal line too long at {TM_SIZES[-1]}px")
    lh = 32
    win_h = 93 + len(rows) * lh
    cw = advance("mono", "M", size)
    o = [
        f'<rect width="{w}" height="{win_h}" rx="15" fill="{c["bg"]}" fill-opacity=".95" stroke="{c["line-strong"]}"/>',
        f'<path d="M30 22L41 33 30 44M45 44H61" stroke="{c["beacon-ink"]}" stroke-width="4" fill="none"/>',
        text_el("sans-semibold", title, 79, 41, fit_panel("sans-semibold", title, w-108, 24), c["text"]),
        f'<rect x="26" y="61" width="{w-52}" height="1.5" fill="url(#rfs-rule)"/>',
    ]
    cur_h, cur_w = size * 1.06, max(cw * .85, 1)

    def cursor(x, base, cls, hidden=False):
        extra = ' opacity="0"' if hidden else ""
        return (
            f'<rect class="{cls}" x="{x:.2f}" y="{base - 0.86 * size:.1f}" width="{cur_w}" height="{cur_h}" '
            f'fill="{c["beacon"]}"{extra}/>'
        )

    t, first = t0, True
    y = 91 + size*.15
    for kind, tag, tag_col, body, fill in rows:
        if kind == "cmd":
            shown = 0.0 if first else t
            typing = t0 if first else t + 0.2
            p = text_el("mono-semibold", "$", pad_l, y, size, c["beacon-ink"])
            o.append(p if first else f'<g class="{mo.appear(t)}">{p}</g>')
            bx = pad_l + advance("mono", "$ ", size)
            char_fills = _cmd_char_fills(body, c)
            for i, ch in enumerate(body):
                if ch == " ":
                    continue
                fn = "mono-semibold" if char_fills[i] == c["steel-ink"] else "mono"
                d = text_path(fn, ch, bx + advance("mono", body[:i], size), y, size)
                if d:
                    o.append(f'<path class="{mo.appear(typing + (i + 1) * TYPE_RATE)}" d="{d}" fill="{char_fills[i]}"/>')
            done = typing + len(body) * TYPE_RATE
            o.append(cursor(bx, y, mo.typing_cursor(shown, done + 0.2, typing, len(body), len(body) * cw), hidden=True))
            t, first = done + 0.25, False
        else:
            row_svg = ""
            bx = float(pad_l)
            if tag:
                row_svg += text_el("mono-semibold", tag, bx, y, size, tag_col)
                bx += advance("mono-semibold", tag + " ", size)
            if body:
                row_svg += text_el("mono", body, bx, y, size, fill)
            if row_svg:
                o.append(f'<g class="{mo.appear(t)}">{row_svg}</g>')
            t += LINE_GAP
        y += lh
    return "\n".join(o), "", win_h


def panel_art_v2(cfg, c, base):
    inner, top = panel_art(cfg, c, base)
    vb = cfg.get("viewbox")
    if vb:
        try:
            x, y, w, h = (float(v) for v in str(vb).replace(",", " ").split())
        except ValueError:
            sys.exit(f"art panel: viewbox must be four numbers, not {vb!r}")
        s = min(V2_PW / w, V2_PH / h)
        tf = f'translate({(V2_PW - w * s) / 2 - x * s:.2f} {(V2_PH - h * s) / 2 - y * s:.2f}) scale({s:.4f})'
        inner = f'<g transform="{tf}">{inner}</g>'
        top = f'<g transform="{tf}">{top}</g>' if top else ""
    return inner, top


def image_size(data, name):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            break
        marker, seg = data[i + 1], struct.unpack(">H", data[i + 2 : i + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            hh, ww = struct.unpack(">HH", data[i + 5 : i + 9])
            return ww, hh
        i += 2 + seg
    sys.exit(f"screenshot: can't read the size of {name}")


def panel_screenshot_v2(cfg, theme, base, c):
    name = cfg.get("file", "cover-shot-{theme}.png").replace("{theme}", theme)
    try:
        data = open(os.path.join(base, name), "rb").read()
    except OSError as e:
        sys.exit(f"screenshot: {e}")
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        mime = "image/png"
    elif data[:3] == b"\xff\xd8\xff":
        mime = "image/jpeg"
    else:
        sys.exit(f"screenshot: {name} is not a PNG or JPEG")
    iw, ih = image_size(data, name)
    crop = cfg.get("crop")
    if crop is None:
        cx, cy, cw, ch, par = 0, 0, iw, ih, "xMidYMin slice"
    else:
        if len(crop) != 4 or any(not isinstance(v, (int, float)) for v in crop):
            sys.exit("screenshot: crop is [x, y, width, height] in image pixels")
        cx, cy, cw, ch = crop
        if cx < 0 or cy < 0 or cw <= 0 or ch <= 0 or cx + cw > iw or cy + ch > ih:
            sys.exit(f"screenshot: crop {crop} is outside {name} ({iw}x{ih})")
        par = "xMidYMid slice"
    fit = cfg.get("fit", "cover")
    if fit not in ("cover", "contain"):
        sys.exit(f"screenshot: fit is 'cover' or 'contain', not {fit!r}")
    uri = f"data:{mime};base64,{base64.b64encode(data).decode()}"
    img = f'<image href="{uri}" width="{iw}" height="{ih}"/>'
    if fit == "contain":
        s = min(V2_PW / cw, V2_PH / ch)
        return (
            f'<rect width="{V2_PW}" height="{V2_PH}" fill="{c["bg"]}"/>'
            f'<svg x="{(V2_PW - cw * s) / 2:.2f}" y="{(V2_PH - ch * s) / 2:.2f}" '
            f'width="{cw * s:.2f}" height="{ch * s:.2f}" viewBox="{cx:g} {cy:g} {cw:g} {ch:g}">{img}</svg>'
        ), ""
    return (
        f'<svg width="{V2_PW}" height="{V2_PH}" viewBox="{cx:g} {cy:g} {cw:g} {ch:g}" preserveAspectRatio="{par}">'
        f"{img}</svg>"
    ), ""


def link_heading(cfg, c, available_height):
    """Center the name and description in the social card's available text area."""
    x, width = 64, 630
    lines, size = name_lines(cfg["name"], width)
    if len(lines) > 1:
        size = min(86, size)
    face = "sans-semibold"
    desc = cfg["description"]
    # The 28 px README copy already fits two lines in 480 px. Enlarge those
    # lines as far as the extra room permits, then balance them again.
    split = wrap_balanced(face, desc, DESC_SIZE, V2_COL, "description")
    longest = max((advance(face, line, 1) for line in split), default=1)
    body = min(50, math.floor(width / longest))
    copy = wrap_balanced(face, desc, body, width, "description")
    pitch = size * .95
    spacing = size * TRACK_DISPLAY
    cap = -ink_box("display", lines[0], size, spacing)[1]
    height = 26 + 33 + cap + pitch * (len(lines) - 1) + 30 + body * (.95 + (len(copy) - 1) * 1.18)
    y = (available_height - height) / 2 + 26
    kicker = (cfg.get("kicker") or "Real-Fruit-Snacks").upper()
    out = [
        f'<path transform="translate({x} {y:g}) scale(1.55)" d="M0 0l8-16h7L7 0Zm12 0 8-16h7L19 0Zm12 0 8-16h7L31 0Z" fill="{c["beacon"]}"/>',
        text_el("mono-semibold", kicker, x+78, y, fit_panel("mono-semibold", kicker, width-78, 32), c["steel-ink"]),
    ]
    y += 33 + cap
    for line in lines:
        left = ink_box("display", line, size, spacing)[0]
        out.append(text_el("display", line, x-left, y, size, c["text"], spacing))
        y += pitch
    y += 30 + .74 * body - pitch
    for line in copy:
        out.append(text_el(face, line, x - ink_box(face, line, body)[0], y, body, c["text"]))
        y += body * 1.18
    return "".join(out)


def link_flow(panel, c):
    """A single readable route, with optional short names for the social card."""
    nodes = [panel[key] for key in ("input", "tool", "output")]
    labels = [n.get("social") or n.get("value") or " + ".join(n.get("chips", [])) or n["label"] for n in nodes]
    face = "mono-semibold"
    # Prefer the station name to an unusually long list of outputs.
    for i, node in enumerate(nodes):
        if not node.get("social") and advance(face, labels[i], 39) > 340 and len(node["label"]) < len(labels[i]):
            labels[i] = node["label"]
    size = fit_panel(face, "".join(labels), 880, 48)
    widths = [advance(face, s, size) for s in labels]
    gap = (1072 - sum(widths)) / 2
    out = [
        f'<rect x="64" y="458" width="1152" height="134" fill="{c["bg"]}" fill-opacity=".92"/>',
        f'<path stroke="{c["beacon"]}" stroke-width="9" d="M68.5 458V592"/>',
    ]
    x = 104
    for i, (label, width) in enumerate(zip(labels, widths)):
        out.append(text_el(face, label, x, 525 + size * .36, size, c["beacon-ink" if i == 1 else "text"]))
        if i < 2:
            out.append(f'<path transform="translate({x+width+gap/2:g} 525)" d="M-31 0H29M10-19 29 0 10 19" '
                       f'stroke="{c["steel-ink"]}" stroke-width="6" fill="none"/>')
        x += width + gap
    return "".join(out)


def link_terminal(panel, c):
    """Use a real command and the first result from its README transcript."""
    lines = panel["lines"]
    first = next((i for i, line in enumerate(lines) if line.startswith("$ ")), 0)
    rows = lines[first:first+2]
    out = [f'<defs><linearGradient id="underlay" x2="0%" y2="100%">'
           f'<stop stop-color="{c["bg"]}" stop-opacity="0"/><stop offset=".43" stop-color="{c["bg"]}"/>'
           f'</linearGradient></defs><rect y="304" width="1280" height="336" fill="url(#underlay)"/>',
           f'<path d="M64 454H1216" stroke="{c["steel-ink"]}" stroke-width="4"/>']
    for i, line in enumerate(rows):
        if line.startswith("$ "):
            prefix, color, body = "$", c["beacon-ink"], line[2:]
        else:
            prefix, color, body, _ = status_token(line, c)
        prefix += " " if prefix else ""
        size = fit_panel("mono", prefix + body, 1152, 46)
        y = 516 + 60 * i
        if prefix:
            out.append(text_el("mono-semibold", prefix, 64, y, size, color))
        out.append(text_el("mono", body, 64 + advance("mono", prefix, size), y, size, c["text"]))
    return "".join(out)


def compose_v2(cfg, theme, base, social=False):
    c = THEMES[theme]
    name = cfg["name"]
    desc = cfg["description"]
    if cfg.get("bullets"):
        print(f"note: {name}: bullets are not drawn in layout v2 (they live in the README)", file=sys.stderr)
    mo = Motion()
    o = []

    lines, size = name_lines(name)
    ls = TRACK_DISPLAY * size
    pitch = round(size * 0.94)
    col = []
    widest = 0.0
    top = None
    for i, ln in enumerate(lines):
        bx0, by0, bx1, _ = ink_box("display", ln, size, ls)
        col.append(text_el("display", ln, V2_LEFT - bx0, i * pitch, size, c["text"], ls))
        widest = max(widest, bx1 - bx0)
        top = by0 if top is None else top

    # The signature sits with the title, clear of the horizon.
    kicker = (cfg.get("kicker") or "Real-Fruit-Snacks").upper()
    ky = top - 30
    col.insert(0,
        f'<path transform="translate({V2_LEFT} {ky:.1f})" d="M0 0l8-16h7L7 0Zm12 0 8-16h7L19 0Zm12 0 8-16h7L31 0Z" fill="{c["beacon"]}"/>'
        + text_el("mono-semibold", kicker, V2_LEFT + 54, ky, fit_panel("mono-semibold", kicker, 360, 17), c["steel-ink"], 1.7))
    top = ky - 16

    last = (len(lines) - 1) * pitch
    rule_h = max(6, round(size * 0.055))
    rule_y = round(last + 18, 1)
    rule_cls = mo.draw("x", 0.1)
    col.append(
        f'<rect class="{rule_cls}" x="{V2_LEFT}" y="{rule_y:g}" width="{widest:.1f}" height="{rule_h}" '
        f'rx="{rule_h / 2:g}" fill="url(#rfs-rule)"/>'
    )
    y = rule_y + rule_h + 30 + 0.70 * DESC_SIZE
    dlines = wrap_balanced("sans-semibold", desc, DESC_SIZE, V2_COL, "description")
    for ln in dlines:
        dx0 = ink_box("sans-semibold", ln, DESC_SIZE)[0]
        col.append(text_el("sans-semibold", ln, V2_LEFT - dx0, y, DESC_SIZE, c["text"]))
        y += DESC_LH
    bottom = y - DESC_LH + 0.22 * DESC_SIZE
    shift = V2_PY + V2_PH / 2 - (top + bottom) / 2 - 8
    o.append(f'<g transform="translate(0 {shift:.1f})">' + "\n".join(col) + "</g>")

    pcfg = cfg.get("panel", {})
    kind = pcfg.get("kind", "terminal")
    ph = V2_PH
    if kind == "flow":
        inner, ontop = panel_flow(pcfg, c, mo, 0.45)
    elif kind == "terminal":
        inner, ontop, ph = panel_terminal_v2(pcfg, c, mo, 0.3)
    elif kind in ("orbit", "contour", "photo"):
        inner, ontop = "", ""
    elif kind == "art":
        inner, ontop = panel_art_v2(pcfg, c, base)
    elif kind == "screenshot":
        inner, ontop = panel_screenshot_v2(pcfg, theme, base, c)
    else:
        sys.exit(f"panel kind must be 'flow', 'terminal', 'orbit', 'contour', 'photo', 'art' or 'screenshot', not {kind!r}")
    if mo.end > COVER_MOTION_MAX + 1e-9:
        sys.exit(
            f"{name}: entrance runs {mo.end:.2f} s; cover motion must end by {COVER_MOTION_MAX:g} s "
            f"(BRAND.md section 8)."
        )
    fw, fh = (SW, SH) if social else (W, H)
    dx, dy = ((SW - W) / 2, (SH - H) / 2) if social else (0, 0)
    rx = 0 if social else 12
    label = escape(f"{name}: {desc.rstrip('.')}", {'"': "&quot;"})
    defs = f"<defs>{cyclorama_defs(c, fw, fh, rx, theme, (V2_PW, ph, 12))}</defs>"
    bleed = kind == "art" and pcfg.get("bleed", False)
    if kind == "photo":
        field = photo_field(pcfg, c, fw, fh)
        if social:
            dx = dy = 0
            o = [link_heading(cfg, c, fh)]
    elif social and kind in ("terminal", "flow", "orbit", "contour"):
        caption = kind in ("terminal", "flow")
        field = landscape_field(c, theme, fw, fh, "link" if caption else kind)
        dx = dy = 0
        o = [link_heading(cfg, c, 454 if caption else fh)]
        if caption:
            o.insert(0, link_flow(pcfg, c) if kind == "flow" else link_terminal(pcfg, c))
    elif bleed or kind in ("terminal", "flow", "orbit", "contour"):
        field = landscape_field(c, theme, fw, fh, kind, inner if bleed else "")
        if kind in ("flow", "terminal"):
            y = H - ph - 40 if kind == "terminal" else V2_PY
            x = V2_PX - 40 if kind == "flow" else V2_PX
            o.append(f'<g transform="translate({x} {y})">{inner}</g>')
        if ontop:
            o.append(ontop)
    else:
        # Keep user-supplied screenshots and framed drawings inside the safe area.
        field = cyclorama_field(c, fw, fh, rx, theme)
        py = V2_PY + (V2_PH - ph) / 2
        o.append(f'<g transform="translate({V2_PX} {py:g})"><rect width="{V2_PW}" height="{ph}" rx="12" fill="{c["desk"]}"/>'
                 f'<g clip-path="url(#m)">{inner}</g>{ontop}</g>')
    body = "\n".join(x for x in o if x)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fw} {fh}" width="{fw}" height="{fh}" '
        f'role="img" aria-label="{label}">\n{mo.css()}\n{defs}\n<g clip-path="url(#c)">{field}\n'
        f'<g transform="translate({dx} {dy})">\n{body}\n</g>\n</g></svg>\n'
    )


def compose(cfg, theme, base, social=False):
    if cfg.get("layout", "v2") == "v1":
        if cfg.get("panel", {}).get("kind") == "photo":
            sys.exit("Photo covers require layout v2")
        return compose_v1(cfg, theme, base, social)
    return compose_v2(cfg, theme, base, social)


# ---------------------------------------------------------------- preview sheet
def preview(cfg, base, path):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        sys.exit("--preview needs pillow: pip install pillow")

    def render(svg, width):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "p.png")
            render_png(svg, p, width)
            return Image.open(io.BytesIO(open(p, "rb").read())).convert("RGB")

    pad, gap, head = 40, 28, 28
    rows = []
    for theme in ("dark", "light"):
        svg, soc = compose(cfg, theme, base), compose(cfg, theme, base, social=True)
        rows.append((theme, render(svg, 1200), render(svg, 830), render(svg, 400), render(soc, 400)))
    sw = pad * 2 + max(1200, 830 + gap + 400)
    block = head + 560 + gap + head + 387 + gap
    sheet = Image.new("RGB", (sw, pad + 2 * block + pad), "#14161D")
    d = ImageDraw.Draw(sheet)
    y = pad
    for theme, full, mid, small, soc in rows:
        tn = "LX 263 Dark" if theme == "dark" else "LX 512 Light"
        d.text((pad, y + 6), f"{cfg['name']}  |  {tn}  |  1200px cover PNG", fill="#D2D6E0")
        sheet.paste(full, (pad, y + head))
        y += head + 560 + gap
        d.text((pad, y + 6), "830px (README column)", fill="#D2D6E0")
        d.text((pad + 830 + gap, y + 6), "400px (cover, then social card)", fill="#D2D6E0")
        sheet.paste(mid, (pad, y + head))
        sheet.paste(small, (pad + 830 + gap, y + head))
        sheet.paste(soc, (pad + 830 + gap, y + head + small.height + 14))
        y += head + max(mid.height, small.height + 14 + soc.height) + gap
    sheet = sheet.crop((0, 0, sw, y + pad - gap))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    sheet.save(path, optimize=True)


def main():
    ap = argparse.ArgumentParser(description="RFS Cyclorama Dawn cover + social preview generator")
    ap.add_argument("config", help="path to cover.toml")
    ap.add_argument("--out", help="output directory (default: next to cover.toml)")
    ap.add_argument("--preview", metavar="FILE", help="also write a preview sheet PNG")
    ap.add_argument("--layout", choices=("v1", "v2"), help="override cover.toml's layout")
    a = ap.parse_args()
    try:
        with open(a.config, "rb") as fh:
            cfg = tomllib.load(fh)
    except (OSError, tomllib.TOMLDecodeError) as e:
        sys.exit(f"{a.config}: {e}")
    if a.layout:
        cfg["layout"] = a.layout
    if cfg.get("layout", "v2") not in ("v1", "v2"):
        sys.exit(f"layout must be 'v1' or 'v2', not {cfg['layout']!r}")
    base = os.path.dirname(os.path.abspath(a.config))
    for k in ("name", "description"):
        if not isinstance(cfg.get(k), str) or not cfg[k].strip():
            sys.exit(f"cover.toml needs {k} = \"...\"")
    out = a.out or base
    os.makedirs(out, exist_ok=True)
    for theme in ("dark", "light"):
        svg = compose(cfg, theme, base)
        p = os.path.join(out, f"cover-{theme}.svg")
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(svg)
        render_png(svg, os.path.join(out, f"cover-{theme}.png"))
        render_png(compose(cfg, theme, base, social=True), os.path.join(out, f"social-{theme}.png"))
    for f in (
        "cover-dark.svg",
        "cover-light.svg",
        "cover-dark.png",
        "cover-light.png",
        "social-dark.png",
        "social-light.png",
    ):
        print("wrote", os.path.join(out, f))
    if a.preview:
        preview(cfg, base, a.preview)
        print("wrote", a.preview)


if __name__ == "__main__":
    main()
