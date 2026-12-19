#!/usr/bin/env python3
"""Generate W3C DTCG JSON, Tailwind CSS v4 @theme, and TypeScript token exports from rfs.tokens.json.

Usage:
    python tools/make-tokens.py
"""
import json
import os
from pathlib import Path
import re
import shutil
from editor_colors import build_previews
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOKENS_DIR = os.path.join(ROOT, "brand", "tokens")
DOCS_ASSETS = os.path.join(ROOT, "docs", "assets")
SRC_PATH = os.path.join(TOKENS_DIR, "rfs.tokens.json")

COLOR_DESCRIPTIONS = {
    "selection": "Solid selection background for web text.",
    "on-selection": "Foreground for selected web text.",
    "bg": "Primary page canvas (matte cyclorama black in dark; alabaster paper in light).",
    "rail": "Navigation rail, table headers, and secondary structural chrome.",
    "surface": "Primary cards, panels, proof desk, and terminal frames.",
    "raised": "Nested inputs, chips, active rows, and elevated controls.",
    "line": "1px structural hairlines and table dividers.",
    "line-strong": "Interactive control borders (>= 3.11:1 against every surface).",
    "text": "Primary display and body ink (>= 15.4:1 contrast).",
    "mute": "Secondary copy, metadata, captions, and standard CLI output.",
    "steel": "Glacial Steel physical cyclorama wash pole.",
    "steel-fill": "Solid Glacial Steel fill for buttons and active chips (white text >= 9.5:1).",
    "steel-ink": "Text-safe Glacial Steel for labels, kickers, cue numbers, and [i] tags.",
    "beacon": "Maritime Beacon Orange physical cyclorama wash pole.",
    "beacon-wash": "Deep Maritime Beacon Orange wash stop for hero gradients.",
    "beacon-ink": "Text-safe Beacon Orange for links, active indicators, and focus rings.",
    "primary": "Single-color primary brand accent.",
    "primary-hover": "Primary accent hover state (increased contrast against foreground).",
    "primary-press": "Primary accent pressed state (highest contrast against foreground).",
    "on-primary": "Foreground text on solid primary fills.",
    "on-steel": "Foreground text on solid steel-fill surfaces.",
    "accent": "Amber warning ink ([!]) and syntax string literals.",
    "signal": "Mint success ink ([ok]) and diff additions.",
    "fault": "Signal Crimson failure ink ([x]), error borders, and diff deletions.",
    "fault-fill": "Solid Signal Crimson destructive button fill with white foreground.",
    "fault-fill-hover": "Hover state for Signal Crimson destructive fills.",
    "on-fault": "Foreground text on solid fault-fill surfaces.",
    "code-bg": "Recessed terminal, command row, badge, and code-block surface.",
    "focus": "Keyboard :focus-visible outline ring (2px solid, 3px offset).",
}


def parse_bezier(value: str):
    if value == "linear":
        return [0, 0, 1, 1]
    inner = value[value.index("(") + 1 : value.index(")")]
    return [float(x.strip()) for x in inner.split(",")]


def parse_font_stack(value: str):
    return [part.strip().strip('"').strip("'") for part in value.split(",")]


def build_easing_token(k: str, v: str) -> dict:
    if v.startswith("linear("):
        return {
            "$type": "string",
            "$value": v,
            "$description": f"Physics-based mechanical detent curve --rfs-{k} (pair with --rfs-ease-detent-fallback).",
        }
    return {
        "$type": "cubicBezier",
        "$value": parse_bezier(v),
        "$description": f"Motion curve --rfs-{k}.",
    }


def gradient(cue):
    stops = ", ".join(f"{color} {at}%" for color, at in zip(cue["stops"], cue["positions"], strict=True))
    return f"linear-gradient({cue['angle']}deg in {cue['space']}, {stops})"


def sync_examples(data):
    """Render only the token-controlled parts of the stylesheet, manual and references."""
    def update(file, pattern, replacement, count=1):
        path = Path(ROOT, file)
        before = path.read_text(encoding="utf-8")
        after, n = re.subn(pattern, replacement, before, flags=re.MULTILINE)
        if n != count:
            raise ValueError(f"Expected {count} matching token entries in {file}, found {n}")
        if before != after:
            path.write_text(after, encoding="utf-8", newline="\n")

    css = "brand/tokens/rfs.css"
    detent = data["motion"]["ease-detent"]
    update(css, r"(?<=--rfs-ease-detent: )linear\([^;]+\)", detent)
    update("docs/DESIGN.md", r'(?<=  ease-detent: ")[^"]+', detent)
    update("skills/rfs-brand/references/motion-and-icons.md", r"(?<=`--rfs-ease-detent` \| `)[^`]+", detent)
    for mode in ("dark", "light"):
        update(css, rf"(?<=--rfs-line-{mode}: )rgba\([^)]+\)", data["dataviz"]["gridline-" + mode])
    cues = data["cyclorama"]
    lines = "".join(f"  --rfs-lx-{cue['lx']}: {gradient(cue)};\n" for cue in cues)
    update(css, r"(?<=/\* Lighting cues generated from rfs.tokens.json \*/\n)(?:  --rfs-lx-.*\n)*", lines)
    labels = []
    for cue in cues:
        lx = cue["lx"]
        checked = " checked" if lx == "263" else ""
        positions = " ".join(map(str, cue["positions"]))
        labels.append(
            f'              <label data-stops="{" ".join(cue["stops"])}" data-positions="{positions}" '
            f'data-angle="{cue["angle"]}" data-mode="{cue["mode"]}">\n'
            f'                <input type="radio" name="cyc-cue" value="{lx}"{checked}>\n'
            f'                <span>LX {lx}</span><strong>{cue["name"]}</strong>\n'
            '              </label>')
    update("docs/index.html", r'(?<=Lighting cue</legend>\n)[\s\S]*?(?=\n            </fieldset>)', "\n".join(labels))


def build_dtcg(data: dict) -> dict:
    meta = data["meta"]
    dtcg = {
        "$schema": "https://tr.designtokens.org/format/",
        "$description": f"{meta['name']} ({meta['palette']}, v{meta['version']}) — W3C Design Tokens Community Group (DTCG) export.",
        "color": {
            "$type": "color",
            "dark": {
                "$description": "Beacon Horizon (LX 263) — explicit dark default.",
                **{
                    k: {
                        "$value": v,
                        "$description": COLOR_DESCRIPTIONS.get(k, f"Dark mode {k} color."),
                    }
                    for k, v in data["color"]["dark"].items()
                },
            },
            "light": {
                "$description": "Alabaster Day (LX 512) — opt-in light mode.",
                **{
                    k: {
                        "$value": v,
                        "$description": COLOR_DESCRIPTIONS.get(k, f"Light mode {k} color."),
                    }
                    for k, v in data["color"]["light"].items()
                },
            },
            "dataviz": {
                "$description": "Each of the six chart colors has at least 5.8:1 contrast against --rfs-surface in both themes.",
                "dark": {
                    f"series-{item['series']}": {
                        "$value": item["dark"],
                        "$description": f"Series {item['series']} — {item['name']} (maps to --rfs-{item['token']}).",
                    }
                    for item in data["dataviz"]["categorical"]
                },
                "light": {
                    f"series-{item['series']}": {
                        "$value": item["light"],
                        "$description": f"Series {item['series']} — {item['name']} (maps to --rfs-{item['token']}).",
                    }
                    for item in data["dataviz"]["categorical"]
                },
            },
        },
        "lighting": {
            "$type": "string",
            **{f"lx-{cue['lx']}": {"$value": gradient(cue), "$description": cue["name"]}
               for cue in data["cyclorama"]},
        },
        "fontFamily": {
            "$type": "fontFamily",
            **{
                k: {
                    "$value": parse_font_stack(v),
                    "$description": f"Self-hosted variable {k} stack.",
                }
                for k, v in data["font"].items()
            },
        },
        "space": {
            "$type": "dimension",
            **{
                k: {"$value": f"{v}px", "$description": f"4px base grid step {k}."}
                for k, v in data["space"].items()
            },
        },
        "radius": {
            "$type": "dimension",
            "token": {"$value": data["radius"]["chip"], "$description": "D · Terminal Token badges, chips, and keycaps."},
            "sm": {"$value": data["radius"]["sm"], "$description": "Buttons, inputs, and compact controls."},
            "md": {"$value": data["radius"]["card"], "$description": "Cards, panels, and structural frames."},
        },
        "motion": {
            "easing": {
                **{
                    k: build_easing_token(k, v)
                    for k, v in data["motion"].items()
                    if k.startswith("ease")
                },
            },
            "duration": {
                "$type": "duration",
                **{
                    k: {"$value": v, "$description": f"Motion duration --rfs-{k}."}
                    for k, v in data["motion"].items()
                    if not k.startswith("ease")
                },
            },
        },
        "zIndex": {
            "$type": "number",
            **{
                k: {"$value": v, "$description": f"Layer elevation --rfs-z-{k}."}
                for k, v in data["z-index"].items()
            },
        },
        "breakpoint": {
            "$type": "dimension",
            **{
                k: {"$value": v, "$description": f"Responsive breakpoint --rfs-bp-{k}."}
                for k, v in data["breakpoints"].items()
            },
        },
    }
    return dtcg


def build_tailwind(data: dict) -> str:
    ver = data["meta"]["version"]
    color_keys = list(data["color"]["dark"].keys())
    lines = [
        f"/* RFS Cyclorama Dawn v{ver} — Tailwind CSS v4 @theme bridge.",
        "   Generated from brand/tokens/rfs.tokens.json by tools/make-tokens.py.",
        '   Import after `@import "tailwindcss";` and `rfs.css` so utilities stay theme-reactive across LX 263 Dark and LX 512 Light. */',
        "",
        "@theme inline {",
        "  /* Semantic & brand colors (resolve dynamically via rfs.css dark/light variables) */",
    ]
    for k in color_keys:
        lines.append(f"  --color-rfs-{k}: var(--rfs-{k});")
    lines.append("")
    lines.append("  /* Ordered 6-series data visualization palette */")
    for item in data["dataviz"]["categorical"]:
        lines.append(f"  --color-rfs-viz-{item['series']}: var(--rfs-viz-{item['series']});")
    lines.append("")
    lines.append("  /* Self-hosted variable typography */")
    lines.append("  --font-display: var(--rfs-font-display);")
    lines.append("  --font-sans: var(--rfs-font-sans);")
    lines.append("  --font-mono: var(--rfs-font-mono);")
    lines.append("")
    lines.append("  /* 4px spacing grid */")
    for k, v in data["space"].items():
        lines.append(f"  --spacing-rfs-{k}: {v}px;")
    lines.append("")
    lines.append("  /* Technical corner radii */")
    lines.append(f"  --radius-rfs-token: {data['radius']['chip']};")
    lines.append(f"  --radius-rfs-sm: {data['radius']['sm']};")
    lines.append(f"  --radius-rfs-md: {data['radius']['card']};")
    lines.append("")
    lines.append("  /* Motion curves */")
    for k, v in data["motion"].items():
        if k.startswith("ease"):
            lines.append(f"  --ease-rfs-{k}: {v};")
    lines.append("")
    lines.append("  /* Breakpoints */")
    for k, v in data["breakpoints"].items():
        lines.append(f"  --breakpoint-rfs-{k}: {v};")
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def build_ts(data: dict) -> str:
    ver = data["meta"]["version"]
    return "\n".join(
        [
            f"// RFS Cyclorama Dawn v{ver} — Typed TypeScript design tokens.",
            "// Generated from brand/tokens/rfs.tokens.json by tools/make-tokens.py. Do not hand-edit.",
            "",
            f"export const RFS_META = {json.dumps(data['meta'], indent=2)} as const;",
            "",
            f"export const RFS_COLORS = {json.dumps({'dark': data['color']['dark'], 'light': data['color']['light']}, indent=2)} as const;",
            "",
            f"export const RFS_DATAVIZ = {json.dumps(data['dataviz'], indent=2)} as const;",
            "",
            f"export const RFS_CYCLORAMA = {json.dumps(data['cyclorama'], indent=2)} as const;",
            "",
            f"export const RFS_FONTS = {json.dumps(data['font'], indent=2)} as const;",
            "",
            f"export const RFS_SPACE = {json.dumps(data['space'], indent=2)} as const;",
            "",
            f"export const RFS_MOTION = {json.dumps(data['motion'], indent=2)} as const;",
            "",
            f"export const RFS_Z_INDEX = {json.dumps(data['z-index'], indent=2)} as const;",
            "",
            f"export const RFS_BREAKPOINTS = {json.dumps(data['breakpoints'], indent=2)} as const;",
            "",
            f"export const RFS_CLI = {json.dumps(data['cli'], indent=2)} as const;",
            "",
            "export type RfsThemeMode = keyof typeof RFS_COLORS;",
            "export type RfsColorToken = keyof typeof RFS_COLORS.dark;",
            "",
        ]
    )


def write_synced(filename: str, content: str):
    src = os.path.join(TOKENS_DIR, filename)
    dst = os.path.join(DOCS_ASSETS, filename)
    with open(src, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
    shutil.copy2(src, dst)
    print(f"wrote brand/tokens/{filename} + docs/assets/{filename}")


def write_manual_zip(name, files, *, icon_files=(), extras=()):
    """Bundle the exact sources used by the manual, with stable timestamps."""
    with ZipFile(os.path.join(DOCS_ASSETS, name), "w") as archive:
        sources = [(filename, os.path.join(DOCS_ASSETS, filename)) for filename in files]
        for filename in icon_files:
            sources.append((f"icons/{filename}", os.path.join(ROOT, "brand", "icons", filename)))
        sources.extend(extras)
        for filename, path in sources:
            entry = ZipInfo(filename)
            entry.create_system = 3
            entry.external_attr = 0o644 << 16
            if isinstance(path, bytes):
                data = path
            else:
                with open(path, "rb") as source:
                    data = source.read()
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
    print(f"[ok] Bundled {len(sources)} files in docs/assets/{name}")


def write_manual_downloads():
    write_manual_zip("rfs-tokens.zip", ["rfs.css", "rfs.tokens.json"])
    fonts = [
        f"fonts/{face}-{subset}.woff2"
        for face in ("big-shoulders-stencil", "albert-sans", "azeret-mono")
        for subset in ("latin", "latin-ext")
    ]
    font_kit = ["rfs-fonts.css", "fonts/OFL.txt", *fonts]
    write_manual_zip("rfs-fonts.zip", font_kit)
    captions = sorted(Path(DOCS_ASSETS, "landscapes").glob("*.en.vtt"))
    write_manual_zip("rfs-captions.zip", [], extras=[
        ("LANDSCAPES.md", Path(ROOT, "docs", "LANDSCAPES.md")),
        *((path.name, path) for path in captions),
    ])
    # Ship the same starter, templates and local brand files as the manual.
    starter = [
        ("index.html", os.path.join(ROOT, "skills", "rfs-brand", "assets", "starter-page.html")),
        ("LICENSE", os.path.join(ROOT, "LICENSE")),
        ("BRAND-RULES.md", os.path.join(DOCS_ASSETS, "BRAND-RULES.md")),
    ]
    # Mirror the favicon generator's filenames so a new export can replace
    # the entire example without editing the starter's head or header.
    example = os.path.join(DOCS_ASSETS, "identity", "products", "theme-check-dark.zip")
    with ZipFile(example) as kit:
        for name in ("icon.svg", "favicon.ico", "apple-touch-icon.png", "icon-192.png",
                     "icon-512.png", "icon-maskable-512.png", "manifest.webmanifest"):
            data = kit.read(name)
            if name == "manifest.webmanifest":
                manifest = json.loads(data)
                manifest["background_color"] = "#050507"
                data = (json.dumps(manifest, indent=2) + "\n").encode()
            starter.append((name, data))
    web = ["rfs.css", "rfs-components.css", "rfs-motion.js", "rfs-icons.svg", "rfs.tokens.json",
           "rfs.dtcg.json", "rfs-tailwind.css", "rfs-tokens.ts", "rfs-editor.json", *font_kit]
    # The copied download button uses the same artwork as the controls kit.
    web.extend(["afterglow-dark-static.png", "afterglow-light-static.png", "rfs-horizon-dark.svg"])
    web.extend(["landscapes/afterglow.webp", "landscapes/stillwater.webp", "landscapes/alpine-day.webp"])
    starter.extend(("assets/" + f, os.path.join(DOCS_ASSETS, f)) for f in web)
    # The hosted preview and the ZIP share one template. The hosted copy
    # uses the sample product assets without registering an app manifest.
    with open(starter[0][1], encoding="utf-8") as src:
        preview = "".join(line for line in src if 'rel="manifest"' not in line and 'rel="apple-touch-icon"' not in line)
    for icon in ("icon.svg", "favicon.ico"):
        preview = preview.replace('"' + icon + '"', '"assets/identity/products/theme-check-dark-' + icon + '"')
    with open(os.path.join(DOCS_ASSETS, "..", "starter.html"), "w", encoding="utf-8", newline="\n") as out:
        out.write(preview)
    for relative in ("skills/rfs-brand", "templates/repo"):
        for base, _, names in os.walk(os.path.join(ROOT, relative)):
            for name in names:
                if name.casefold() in {"agents.md", "agents.override.md"}:
                    continue
                source = os.path.join(base, name)
                if name.endswith((".md", ".toml", ".py", ".yml", ".html", ".yaml")):
                    starter.append((os.path.relpath(source, ROOT).replace(os.sep, "/"), source))
    write_manual_zip("rfs-developer.zip", [], extras=sorted(starter))
    write_manual_zip("rfs-text-styles.zip", ["rfs.css", "rfs-components.css", *font_kit])
    write_manual_zip("rfs-controls.zip", [
        "rfs.css", "rfs-components.css", "rfs-motion.js", "rfs-icons.svg",
        "rfs-horizon-dark.svg", "landscapes/afterglow.webp", "landscapes/stillwater.webp", *font_kit,
    ])
    with open(os.path.join(DOCS_ASSETS, "icons.json"), encoding="utf-8") as manifest:
        icons = json.load(manifest)["icons"]
    write_manual_zip(
        "rfs-icons.zip",
        ["rfs.css", "rfs-components.css", "rfs-motion.js", "rfs-icons.svg", "icons.json",
         "icon-motion.html", "icon.svg", *font_kit],
        icon_files=[icon["name"] + ".svg" for icon in icons],
    )


def main():
    with open(SRC_PATH, encoding="utf-8") as fh:
        data = json.load(fh)

    sync_examples(data)
    dtcg = json.dumps(build_dtcg(data), indent=2) + "\n"
    tailwind = build_tailwind(data)
    ts = build_ts(data)

    write_synced("rfs.dtcg.json", dtcg)
    write_synced("rfs-tailwind.css", tailwind)
    write_synced("rfs-tokens.ts", ts)

    # Also keep core stylesheets, motion helper, and tokens JSON byte-synced into docs/assets/
    Path(DOCS_ASSETS, "editor-colors.js").write_text(build_previews(), encoding="utf-8", newline="\n")
    for core in ("rfs.css", "rfs-components.css", "rfs-motion.js", "rfs.tokens.json", "rfs-editor.json"):
        shutil.copy2(os.path.join(TOKENS_DIR, core), os.path.join(DOCS_ASSETS, core))
        print(f"synced brand/tokens/{core} -> docs/assets/{core}")

    # Keep standalone skill verifier byte-synced with tools/verify-brand.py
    skill_scripts = os.path.join(ROOT, "skills", "rfs-brand", "scripts")
    os.makedirs(skill_scripts, exist_ok=True)
    shutil.copy2(
        os.path.join(ROOT, "tools", "verify-brand.py"),
        os.path.join(skill_scripts, "verify-brand.py"),
    )
    print("synced tools/verify-brand.py -> skills/rfs-brand/scripts/verify-brand.py")
    shutil.copy2(
        os.path.join(ROOT, "skills", "rfs-brand", "references", "repository-overhaul.md"),
        os.path.join(DOCS_ASSETS, "repository-overhaul.md"),
    )
    shutil.copy2(
        os.path.join(ROOT, "brand", "BRAND-RULES.md"),
        os.path.join(DOCS_ASSETS, "BRAND-RULES.md"),
    )
    write_manual_downloads()


if __name__ == "__main__":
    main()
