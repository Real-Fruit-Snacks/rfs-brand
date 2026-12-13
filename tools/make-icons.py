#!/usr/bin/env python3
"""Generate the canonical Real-Fruit-Snacks (RFS) Cyclorama Dawn Icon Library (60 icons).

Design grammar ("Cyclorama Precision Silkscreen"):
  - Strict 24x24 viewBox, 2px optical inset (2..22 live frame), optically aligned geometry.
  - Consistent 1.75px stroke weight, fill="none", stroke="currentColor".
  - Crisp industrial linecap="square" and linejoin="miter" matching Big Shoulders Stencil
    and DMX console hardware engraving.
  - Every icon carries semantic `.rfs-p-*` sub-parts and an official opt-in motion verb
    in `icons.json` (calm by default; activate via `.rfs-icon-live` + `data-rfs-motion`).

Outputs (relative to repo root):
  brand/icons/<name>.svg         60 standalone SVGs
  brand/icons/rfs-icons.svg      All-in-one SVG <symbol> sprite (#rfs-i-<name>)
  brand/icons/icons.json         Manifest (name, category, tags, motion, inner)
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "brand", "icons")

SVG_ATTRS = (
    'viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.75" stroke-linecap="square" stroke-linejoin="miter"'
)

# The two clipped corners echo the RFS lettering. Leave real gaps between
# strokes so the cuts stay open when the artwork is drawn at 16 CSS pixels.
def part(name, accent=False):
    if not name:
        return ""
    extra = " rfs-p-accent" if accent else ""
    return f' class="rfs-p rfs-p-{name}{extra}"'


def path(d, name="", accent=False):
    return f'<path{part(name, accent)} d="{d}"/>'


def group(name, *children, accent=False):
    return f'<g{part(name, accent)}>{"".join(children)}</g>'


def circle(cx, cy, r, name="", accent=False):
    return f'<circle{part(name, accent)} cx="{cx}" cy="{cy}" r="{r}"/>'


def contact(name, x, y, width=2.5, height=2.5, accent=False):
    return (f'<rect{part(name, accent)} x="{x}" y="{y}" width="{width}" height="{height}" '
            'fill="currentColor" stroke="none"/>')


CHECK = "M4 12.25 9.25 17.5 20 6.75"
FOLD = "M13.5 3.5V9H19"
SHEET = "M5 3.5H13.5L19 9V20.5H7.5L5 18Z"
TRAY = "M3.5 16V18L5.5 20H18.5L20.5 18V16"
SHIELD = "M12 3 20 6V11.5L18 16 12 20.75 6 16 4 11.5V6Z"
LOCK_BODY = group("body", path("M4.5 10.5H17L19.5 13V20.5H7L4.5 18Z"), path("M12 14.5V16.5", "slot"))
# A single cut at one o'clock keeps the direction of the stencil consistent.
RING = "M18.65 6.7A8.5 8.5 0 1 1 14.2 3.79"


ART = {
    # Navigation · The detached tail gives the arrow a short run-up.
    "arrow-right": (
        path("M3.5 12H4.25", "tail", True) + path("M8.25 12H19", "shaft")
        + path("M13.5 5.5 20 12 13.5 18.5", "head")
    ),
    "arrow-left": (
        path("M20.5 12H19.75", "tail", True) + path("M15.75 12H5", "shaft")
        + path("M10.5 5.5 4 12 10.5 18.5", "head")
    ),
    "arrow-up-right": (
        path("M5 19 5.6 18.4", "tail", True)
        + group("launch", path("M8.4 15.6 18.5 5.5"), path("M8.5 5H19V15.5"))
    ),
    "chevron-down": path("M5 9 11.25 15.25H12.75L19 9", "chev", True),
    "chevron-right": path("M9 5 15.25 11.25V12.75L9 19", "chev", True),
    "menu": (
        path("M3.5 6H20.5", "m1") + path("M3.5 12H14.5", "m2")
        + contact("switch", 18.5, 10.75, accent=True) + path("M3.5 18H20.5", "m3")
    ),
    "close": path("M5 5 19 19", "x1") + path("M19 5 5 19", "x2", True),
    "search": (
        group("glass", circle(10, 10, 6.75, "lens"), path("M15 15 20 20"))
        + path("M7.25 10A2.75 2.75 0 0 1 10 7.25", "glint", True)
    ),
    "filter": (
        path("M3.5 4.5H20.5V7L14 13.5V18L10 20V13.5L3.5 7Z", "funnel")
        + path("M10 8.5H14", "gate", True)
    ),
    "sliders": (
        path("M5 3.5V20.5M12 3.5V20.5M19 3.5V20.5")
        + contact("f1", 2.5, 6, 5, 3.5) + contact("f2", 9.5, 13.5, 5, 3.5, True)
        + contact("f3", 16.5, 9, 5, 3.5)
    ),

    # Actions · The tray stays planted, the arrow moves independently.
    "plus": group("cross", path("M4 12H20", "bar"), path("M12 4V20", "stem", True)),
    "minus": path("M4 12H20", "bar", True),
    "edit": (
        group("pen", path("M3.5 20.5 4.5 15.5 16.5 3.5 20.5 7.5 8.5 19.5Z"), path("M13.5 6.5 17.5 10.5"))
        + path("M13 20.5H20.5", "line", True)
    ),
    "trash": (
        group("lid", path("M3.5 6.5H20.5M9 6.5V3.5H15V6.5"), accent=True)
        + group("bin", path("M5.5 7V18L8 20.5H16L18.5 18V7"), path("M10 11V16M14 11V16"))
    ),
    "copy": (
        path("M8.5 8.5H18L20.5 11V20.5H8.5Z", "front", True)
        + path("M15.5 4.5V3.5H3.5V15.5H4.5", "back")
    ),
    "check": path(CHECK, "stroke", True),
    "refresh": group("spin",
        path("M20 10A8.25 8.25 0 0 0 6 6.25L4 8.5M4 4V9H9", "upper", True),
        path("M4 14A8.25 8.25 0 0 0 18 17.75L20 15.5M20 20V15H15", "lower")),
    "download": group("arrow", path("M12 3.5V14M7 10 12 15 17 10"), accent=True) + path(TRAY, "tray"),
    "upload": group("arrow", path("M12 15V4.5M7 9 12 4 17 9"), accent=True) + path(TRAY, "tray"),
    "share": (
        path("M8.2 10.9 15.8 7.1", "ray-top") + path("M8.2 13.1 15.8 16.9", "ray-bottom")
        + circle(5.75, 12, 2.5, "n1", True) + circle(18.25, 5.75, 2.5, "n2")
        + circle(18.25, 18.25, 2.5, "n3")
    ),

    # Files and code · Folds, hinged lids, and a console with a cut corner.
    "file": (
        path(SHEET, "sheet") + path(FOLD, "fold", True) + path("M9 14H15", "line")
    ),
    "file-code": (
        path("M4 3.5H14.5L20 9V20.5H6.5L4 18Z") + path("M14.5 3.5V9H20", "fold")
        + path("M10 11.5 7.75 13.75 10 16", "bl", True)
        + path("M14 11.5 16.25 13.75 14 16", "br", True)
    ),
    "folder": (
        path("M3 17.5V5H10L12.5 7.5H20.5V11", "tab")
        + path("M3 11H21V17L18.5 19.5H5.5L3 17Z", "folder", True)
    ),
    "archive": (
        path("M3.25 4H20.75V8.5H3.25Z", "cap", True)
        + group("box", path("M5 9V17.5L7.5 20H19V9"), path("M10 13H14", "pull"))
    ),
    "terminal": (
        path("M3 4.5H18.5L21 7V19.5H5.5L3 17Z", "frame")
        + path("M7 9 10.25 12 7 15", "prompt") + path("M13.5 15H17", "cur", True)
    ),
    "code": (
        path("M7.25 7.5 3.5 11.25V12.75L7.25 16.5", "bl")
        + path("M16.75 7.5 20.5 11.25V12.75L16.75 16.5", "br")
        + path("M14 4.5 10 19.5", "slash", True)
    ),
    "git-branch": (
        path("M6 8V16", "rail") + path("M8.5 18H12L18 12V8.5", "bpath", True)
        + circle(6, 5.75, 2.5, "root") + circle(6, 18.25, 2.5, "tip") + circle(18, 6, 2.5, "bnode")
    ),
    "diff": (
        path("M3.5 3.5H18L20.5 6V20.5H6L3.5 18Z")
        + path("M12 7V11.5M9.75 9.25H14.25", "add", True) + path("M9.75 16H14.25", "del")
    ),
    "package": group("crate",
        path("M12 3.25 20.5 7.75V16.25L12 20.75 3.5 16.25V7.75Z"),
        path("M4.25 8.1 12 12.25 19.75 8.1M12 12.5V20"),
        path("M8.25 5.75 16.25 10V13", "tape", True)),
    "book": (
        path("M12 20 9 18H3V4.5H9L12 6.5Z", "pg-l")
        + path("M12 20 15 18H21V4.5H15L12 6.5Z", "pg-r")
        + path("M17 5V10", "bookmark", True)
    ),
    # Security and system · Lock and unlock share a left-hand pivot at (8, 10.5).
    "shield": path(SHIELD, "armor") + path("M12 7.5V15.75", "rib", True),
    "shield-check": path(SHIELD, "shield") + path("M8.5 11.75 11 14.25 15.75 9.5", "mark", True),
    "lock": path("M8 10.5V6L10.5 3.5H13.5L16 6V10.5", "shackle", True) + LOCK_BODY,
    "unlock": path("M8 10.5V6L10.5 3.5H13.5L16 6V6.5", "shackle", True) + LOCK_BODY,
    "key": group("key",
        path("M10.5 10.5 17.5 3.5H20.5V7H18V10H15L13.5 11.5V14.5", "teeth", True),
        path("M10.5 10.5H6.5L3.5 13.5V17.5L6.5 20.5H10.5L13.5 17.5V14.5", "bow"),
        contact("hole", 6.5, 15, 2, 2)),
    "certificate": (
        path("M9 17H3.5V4H18L20.5 6.5V9M7.5 8.5H13.5", "paper")
        + group("seal", circle(16, 14, 3.5), path("M13 16.5V20.5L16 19 19 20.5V16.5"), accent=True)
    ),
    "eye": (
        path("M3.25 12 7 7.5 10 6.25H14L17 7.5 20.75 12 17 16.5 14 17.75H10L7 16.5Z", "eye")
        + circle(12, 12, 2.75, "pupil", True)
    ),
    "eye-off": (
        path("M10.75 6.25H14L17 7.5 20.75 12 18.75 14.5M13.25 17.75H10L7 16.5 3.25 12 5.25 9.5", "eye")
        + path("M4 4 20 20", "redact", True)
    ),
    "cpu": (
        path("M6 6H15.5L18 8.5V18H6Z", "chip") + contact("die", 10, 10, 4, 4, True)
        + path("M9 3V5.75M14 3V5.75M10 18V21M15 18V21", "pins-v")
        + path("M3 9H6M3 14H6M18 10H21M18 15H21", "pins-h")
    ),
    # Six teeth, one 60 degree index per click.
    "settings": (
        path("M10 3H14L14.5 5.5 16.4 6.6 18.8 5.75 20.8 9.2 18.75 10.85V13.15"
             "L20.8 14.8 18.8 18.25 16.4 17.4 14.5 18.5 14 21H10L9.5 18.5 7.6 17.4 "
             "5.2 18.25 3.2 14.8 5.25 13.15V10.85L3.2 9.2 5.2 5.75 7.6 6.6 9.5 5.5Z", "gear")
        + circle(12, 12, 3, "hub", True)
    ),

    # Network and media · Square contacts and the two peaks from Sunrise.
    "globe": (
        circle(12, 12, 8.75, "rim") + path("M3.5 12H20.5", "equator")
        + path("M12 3.25C6 8 6 16 12 20.75 18 16 18 8 12 3.25Z", "meridian", True)
    ),
    "wifi": (
        path("M3.5 8.75Q12 1.5 20.5 8.75", "w3") + path("M6.5 12.25Q12 7.5 17.5 12.25", "w2")
        + path("M9.5 15.75Q12 13.5 14.5 15.75", "w1") + contact("source", 10.75, 18, accent=True)
    ),
    "server": (
        path("M3.25 3.75H18.75L20.75 5.75V10H3.25ZM3.25 14H20.75V20.25H5.25L3.25 18.25Z")
        + contact("led1", 6, 5.75, 2.25, 2.25, True) + contact("led2", 6, 16, 2.25, 2.25, True)
        + path("M12 7H17", "bus1") + path("M12 17H17", "bus2")
    ),
    "link": (
        path("M9 15 15 9", "join", True)
        + path("M10 8 14.5 3.5H18L20.5 6V9.5L16 14", "l1")
        + path("M14 16 9.5 20.5H6L3.5 18V14.5L8 10", "l2")
    ),
    "capture": (
        path("M3.5 8.5V3.5H8.5M15.5 20.5H20.5V15.5", "frame-a")
        + path("M15.5 3.5H20.5V8.5M8.5 20.5H3.5V15.5", "frame-b")
        + circle(12, 12, 3.75, "dot", True)
    ),
    "image": (
        path("M3 4.5H18.5L21 7V19.5H5.5L3 17Z")
        + path("M4 16.5 8.25 12.25 11 15 15.5 10.5 20.5 15.5", "hills")
        + contact("sun", 7.5, 7.5, 2.5, 2.5, True)
    ),
    "video": (
        path("M3.25 5.5H13L15.5 8V18.5H5.75L3.25 16Z", "cam")
        + path("M16 10.5 20.75 7.75V16.25L16 13.5", "cone", True)
        + contact("rec", 6.5, 8.75)
    ),
    "play": path("M6 4.5H7.5L19.5 12 7.5 19.5H6Z", "tri", True),
    "pause": path("M5 4.5H9.5V17.5L7.5 19.5H5Z", "pl") + path("M14.5 6.5 16.5 4.5H19V19.5H14.5Z", "pr", True),
    "volume": (
        path("M3 9H7L12 4.5V19.5L7 15H3Z", "speaker")
        + path("M15.75 9Q18 12 15.75 15", "v1", True) + path("M19 5.75Q23 12 19 18.25", "v2")
    ),

    # Status · The same ring and check angles carry across states.
    "check-circle": path(RING, "ring") + path("M8.25 12 10.75 14.5 15.75 9.5", "stroke", True),
    "alert-triangle": (
        path("M11.25 4H12.75L20.75 18V19.5H3.25V18Z", "tri-w")
        + group("bang", path("M12 9V12.25"), contact("point", 10.875, 14.75, 2.25, 2.25), accent=True)
    ),
    "x-circle": path(RING, "ring") + path("M9.25 9.25 14.75 14.75", "xs1", True) + path("M14.75 9.25 9.25 14.75", "xs2"),
    "info": (
        path(RING, "ring") + path("M10.75 11.25H12V16H13.5", "stem")
        + contact("idot", 10.75, 6.5, accent=True)
    ),
    "sun": (
        circle(12, 12, 4, "core", True)
        + path("M12 3V5M12 19V21M3 12H5M19 12H21M5.75 5.75 7 7M17 17 18.25 18.25M18.25 5.75 17 7M7 17 5.75 18.25", "rays")
    ),
    "moon": path("M20.25 14A8 8 0 0 1 10 3.75 8.5 8.5 0 1 0 20.25 14Z", "moon", True),
    "clock": (
        path(RING, "ring") + path("M12 12V7", "minute", True) + path("M12 12 15.25 14.25", "hour")
    ),
    "calendar": (
        path("M3.5 5.5H20.5V18L18 20.5H3.5ZM4 10H20", "cal-body")
        + path("M8 3V7M16 3V7", "rings") + contact("day", 12.75, 13, 4, 4, True)
    ),
    "bell": (
        path("M4.5 17V15.5L6 14V10A6 6 0 0 1 18 10V14L19.5 15.5V17Z", "bell")
        + path("M10.5 20.5H13.5", "clapper", True)
    ),
    "pin": (
        group("pin", path("M6 3.5H18M8 4V10L5.5 12.5V14H18.5V12.5L16 10V4"))
        + path("M12 14.5V21", "needle", True)
    ),
}


# Stable public names and motion verbs for existing consumers.
CATALOG = [
    ("arrow-right", "ui", ["next", "forward", "go", "direction"], "part-arrow-r"),
    ("arrow-left", "ui", ["back", "previous", "return", "direction"], "part-arrow-l"),
    ("arrow-up-right", "ui", ["external", "open", "link", "launch"], "part-launch"),
    ("chevron-down", "ui", ["expand", "dropdown", "accordion", "more"], "part-chev-d"),
    ("chevron-right", "ui", ["next", "breadcrumb", "disclosure", "step"], "part-chev-r"),
    ("menu", "ui", ["hamburger", "nav", "drawer", "lines"], "part-menu"),
    ("close", "ui", ["x", "dismiss", "cancel", "clear"], "part-close"),
    ("search", "ui", ["find", "filter", "lookup", "magnifier"], "part-scan"),
    ("filter", "ui", ["funnel", "sort", "query", "refine"], "part-funnel"),
    ("sliders", "ui", ["dmx", "faders", "controls", "console", "tune"], "part-faders"),
    ("plus", "actions", ["add", "new", "create", "insert"], "part-plus"),
    ("minus", "actions", ["remove", "subtract", "collapse"], "part-compress"),
    ("edit", "actions", ["pencil", "write", "rename", "modify"], "part-write"),
    ("trash", "actions", ["delete", "remove", "destroy", "confirm"], "part-lid"),
    ("copy", "actions", ["clipboard", "duplicate", "clone"], "part-copy"),
    ("check", "actions", ["ok", "done", "confirm", "valid"], "part-draw-ok"),
    ("refresh", "actions", ["sync", "reload", "retry", "port-sync"], "part-spin"),
    ("download", "actions", ["save", "export", "install", "fetch"], "part-plunge"),
    ("upload", "actions", ["import", "push", "publish", "send"], "part-upload"),
    ("share", "actions", ["export", "forward", "distribute"], "part-share"),
    ("file", "code", ["document", "note", "markdown", "page"], "part-page"),
    ("file-code", "code", ["source", "script", "toml", "json", "config"], "part-brackets"),
    ("folder", "code", ["directory", "workspace", "path", "project"], "part-folder"),
    ("archive", "code", ["zip", "tar", "retired", "box", "bundle"], "part-box-lid"),
    ("terminal", "code", ["cli", "shell", "console", "pwsh", "zsh"], "part-prompt"),
    ("code", "code", ["brackets", "syntax", "html", "dev"], "part-code"),
    ("git-branch", "code", ["repo", "branch", "version", "vcs"], "part-branch"),
    ("diff", "code", ["compare", "patch", "changes", "plus-minus"], "part-diff"),
    ("package", "code", ["release", "crate", "pwn-shop", "artifact"], "part-crate"),
    ("book", "code", ["docs", "manual", "playbook", "guide"], "part-book"),
    ("shield", "security", ["privacy", "local", "protect", "firewall"], "part-armor"),
    ("shield-check", "security", ["verified", "sha256", "signed", "trusted"], "part-verify"),
    ("lock", "security", ["private", "encrypted", "mtls", "secure"], "part-shackle"),
    ("unlock", "security", ["open", "public", "access"], "part-unlatch"),
    ("key", "security", ["token", "auth", "credentials", "passphrase"], "part-key-turn"),
    ("certificate", "security", ["certapi", "x509", "store", "badge"], "part-seal"),
    ("eye", "security", ["view", "preview", "visible", "inspect"], "part-blink"),
    ("eye-off", "security", ["hide", "mask", "redact", "secret"], "part-slash"),
    ("cpu", "security", ["hardware", "local", "rust", "native", "chip"], "part-cpu"),
    ("settings", "security", ["gear", "config", "preferences", "options"], "part-ratchet"),
    ("globe", "tools", ["web", "browser", "offline", "dns"], "part-globe"),
    ("wifi", "tools", ["network", "signal", "vpn", "port"], "part-arcs"),
    ("server", "tools", ["daemon", "localhost", "host", "node"], "part-rack"),
    ("link", "tools", ["url", "chain", "connect", "anchor"], "part-link"),
    ("capture", "tools", ["screenshot", "screen-mark", "crop", "crosshair"], "part-shutter"),
    ("image", "tools", ["png", "svg", "photo", "cover", "artwork"], "part-photo"),
    ("video", "tools", ["carify", "ffmpeg", "usb", "media", "encode"], "part-rec"),
    ("play", "tools", ["start", "run", "replay", "motion"], "part-play"),
    ("pause", "tools", ["stop", "freeze", "wcag", "board"], "part-pause"),
    ("volume", "tools", ["audio", "aac", "sound", "speaker"], "part-waves"),
    ("check-circle", "status", ["ok", "success", "synced", "pass"], "part-draw-ok"),
    ("alert-triangle", "status", ["warn", "warning", "caution", "destructive"], "part-warn"),
    ("x-circle", "status", ["error", "fail", "fault", "blocked"], "part-draw-x"),
    ("info", "status", ["note", "help", "details", "stdout"], "part-info"),
    ("sun", "status", ["light", "day", "lx512", "alabaster"], "part-sun"),
    ("moon", "status", ["dark", "night", "lx263", "blackout"], "part-moon"),
    ("clock", "status", ["time", "timer", "dwell", "schedule", "interval"], "part-clock"),
    ("calendar", "status", ["date", "changelog", "release", "orders"], "part-cal"),
    ("bell", "status", ["notify", "alert", "webhook", "status"], "part-chime"),
    ("pin", "status", ["featured", "fixed", "bookmark", "lock"], "part-pin"),
]
ICONS = [(*row, ART[row[0]]) for row in CATALOG]


def make_standalone_svg(inner):
    return f'<svg xmlns="http://www.w3.org/2000/svg" {SVG_ATTRS}>{inner}</svg>\n'


def build_sprite():
    grad = (
        '  <defs>\n'
        '    <linearGradient id="rfs-icon-grad-horizon" gradientUnits="userSpaceOnUse" x1="2" y1="22" x2="22" y2="2">\n'
        '      <stop offset="0%" stop-color="#74B8E8"/>\n'
        '      <stop offset="52%" stop-color="#1F547A"/>\n'
        '      <stop offset="100%" stop-color="#F06E2B"/>\n'
        '    </linearGradient>\n'
        '  </defs>\n'
    )
    symbols = []
    for name, _, _, _, inner in ICONS:
        symbols.append(f'  <symbol id="rfs-i-{name}" {SVG_ATTRS}>{inner}</symbol>')
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" style="display:none">\n'
        + grad
        + "\n".join(symbols)
        + "\n</svg>\n"
    )


def render_preview(preview_dir):
    try:
        import io
        import resvg_py
        from PIL import Image, ImageDraw
    except ImportError as e:
        sys.exit(f"preview requires resvg-py and pillow: {e}")

    os.makedirs(preview_dir, exist_ok=True)
    cols = 10
    rows = (len(ICONS) + cols - 1) // cols
    cell_w, cell_h = 136, 120
    pad = 24
    w = cols * cell_w + pad * 2
    h = rows * cell_h + pad * 2 + 40

    for mode, bg, card, border, ink, sub in (
        ("dark", (5, 5, 7), (12, 12, 16), (42, 43, 50), "#F4F5F8", (179, 181, 192)),
        ("light", (245, 247, 249), (255, 255, 255), (207, 213, 220), "#0D1016", (71, 77, 89)),
    ):
        sheet = Image.new("RGB", (w, h), bg)
        draw = ImageDraw.Draw(sheet)
        draw.text(
            (pad, 14),
            f"RFS Cyclorama Precision Silkscreen Icons ({len(ICONS)} icons · 24px grid · 1.75px stroke · {mode})",
            fill=sub,
        )
        for idx, (name, cat, _, _, inner) in enumerate(ICONS):
            r, c = divmod(idx, cols)
            x0 = pad + c * cell_w + 4
            y0 = pad + 32 + r * cell_h + 4
            x1 = x0 + cell_w - 8
            y1 = y0 + cell_h - 8
            draw.rounded_rectangle((x0, y0, x1, y1), radius=6, fill=card, outline=border, width=1)

            svg_str = (
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
                f'fill="none" stroke="{ink}" stroke-width="1.75" '
                f'stroke-linecap="square" stroke-linejoin="miter">{inner.replace("currentColor", ink)}</svg>'
            )
            big_bytes = bytes(resvg_py.svg_to_bytes(svg_string=svg_str, width=40, skip_system_fonts=True))
            sm_bytes = bytes(resvg_py.svg_to_bytes(svg_string=svg_str, width=20, skip_system_fonts=True))
            big_im = Image.open(io.BytesIO(big_bytes)).convert("RGBA")
            sm_im = Image.open(io.BytesIO(sm_bytes)).convert("RGBA")
            sheet.paste(big_im, (x0 + 22, y0 + 20), big_im)
            sheet.paste(sm_im, (x0 + 80, y0 + 30), sm_im)
            draw.text((x0 + 10, y1 - 24), name, fill=sub)

        out_path = os.path.join(preview_dir, f"rfs-icons-contact-{mode}.png")
        sheet.save(out_path)
        print(f"wrote preview {out_path}")


def write_motion_sheet(assets, manifest):
    sheet = Path(assets, "icon-motion.html")
    if not sheet.is_file():
        return
    html = sheet.read_text(encoding="utf-8")
    start = html.index("\n", html.index("<!-- begin icon rows -->")) + 1
    end = html.index("      <!-- end icon rows -->", start)
    categories = dict(ui="Navigation", actions="Actions", code="Code",
                      security="Security", tools="Tools", status="Status")
    rows = []
    for number, (category, title) in enumerate(categories.items(), 1):
        rows.append(f'      <section>\n        <h2><span>{number:02d}</span>{title}</h2>\n        <div class="row">\n')
        for item in manifest:
            if item["category"] != category:
                continue
            artwork = item.get("innerLive", item["inner"])
            rows.append(
                f'          <button type="button" class="rfs-icon-live" data-rfs-motion="{item["motion"]}" '
                f'data-rfs-icon-click><svg class="rfs-icon rfs-icon-xl rfs-icon-text" viewBox="0 0 24 24" '
                f'aria-hidden="true">{artwork}</svg>{item["name"]}</button>\n'
            )
        rows.append("        </div>\n      </section>\n")
    updated = html[:start] + "".join(rows) + html[end:]
    if updated != html:
        sheet.write_text(updated, encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser(description="Generate the 60-icon RFS Cyclorama Dawn SVG library.")
    ap.add_argument("--preview", metavar="DIR", help="Render dark & light QA contact sheets into DIR")
    args = ap.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)

    if len(CATALOG) != 60 or set(ART) != {row[0] for row in CATALOG}:
        sys.exit("[x] Drawing names and icon catalog differ")

    manifest = []
    for name, cat, tags, motion, inner in ICONS:
        p = os.path.join(OUT_DIR, f"{name}.svg")
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(make_standalone_svg(inner))
        entry = {
            "name": name,
            "category": cat,
            "tags": tags,
            "motion": motion,
            "inner": inner,
        }
        if name == "copy":
            entry["innerLive"] = inner + path(CHECK, "chk")
        manifest.append(entry)

    sprite_path = os.path.join(OUT_DIR, "rfs-icons.svg")
    with open(sprite_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(build_sprite())

    json_path = os.path.join(OUT_DIR, "icons.json")
    with open(json_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(
            {
                "meta": {
                    "count": len(ICONS),
                    "grid": 24,
                    "strokeWidth": 1.75,
                    "linecap": "square",
                    "linejoin": "miter",
                    "motionOptIn": ".rfs-icon-live",
                },
                "icons": manifest,
            },
            fh,
            indent=2,
        )
        fh.write("\n")

    docs_assets = os.path.join(ROOT, "docs", "assets")
    if os.path.isdir(docs_assets):
        shutil.copy2(sprite_path, os.path.join(docs_assets, "rfs-icons.svg"))
        shutil.copy2(json_path, os.path.join(docs_assets, "icons.json"))
        write_motion_sheet(docs_assets, manifest)

        # Keep the two interactive views usable from a local copy of the manual.
        manual = Path(ROOT, "docs", "index.html")
        if manual.is_file():
            html = manual.read_text(encoding="utf-8")
            start = html.index('\n', html.index('id="icon-specimen-grid"')) + 1
            end = html.index('              </div>', start)
            rows = []
            for item in manifest:
                name = item["name"]
                artwork = item.get("innerLive", item["inner"])
                rows.append(
                    f'                <button type="button" class="icon-tile" data-icon-name="{name}" '
                    f'data-icon-cat="{item["category"]}" data-icon-tags="{" ".join(item["tags"])}" '
                    f'data-rfs-motion="{item["motion"]}"><svg class="rfs-icon" viewBox="0 0 24 24" '
                    f'aria-hidden="true">{artwork}</svg><span class="icon-lbl">{name}</span></button>\n'
                )
            updated = html[:start] + "".join(rows) + html[end:]
            if updated != html:
                manual.write_text(updated, encoding="utf-8", newline="\n")

    print(f"[ok] Wrote {len(ICONS)} icons + rfs-icons.svg + icons.json (synced to docs/assets) -> {OUT_DIR}")
    if args.preview:
        render_preview(args.preview)


if __name__ == "__main__":
    main()
