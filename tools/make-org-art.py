#!/usr/bin/env python3
"""Generate org-level Cyclorama Dawn studio art: profile banner, org social card, social header.

usage:
    python3 make-org-art.py

Reads brand/org.toml and writes:
    assets/rfs-horizon-{dark,light}.svg               1000x600  unlettered landscape
    assets/rfs-banner-{dark,light}.svg                1200x400  static standard (zero keyframes)
    assets/rfs-banner-{dark,light}-animated.svg       1200x400  animated one-shot (1.22s sunrise)
    brand/lockup/rfs-banner-{dark,light}-1600.png     1600x533  static raster export
    brand/social/rfs-social-org-{dark,light}.svg      1280x640  static social card
    brand/social/rfs-social-org-{dark,light}-1280x640.png
    brand/social/rfs-header-{dark,light}-1500x500.png 1500x500  static profile header

Also writes the matching unlettered landscape and the rfs-brand cover panel.
All lettering is outlined. Animated banners end on the static frame after 1.22s.
"""
import importlib.util
import os
import shutil
import tomllib
from xml.sax.saxutils import escape


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
_spec = importlib.util.spec_from_file_location("make_cover", os.path.join(HERE, "make-cover.py"))
mc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mc)
T = mc.text_el
_art = importlib.util.spec_from_file_location("afterglow", os.path.join(HERE, "make-afterglow.py"))
afterglow = importlib.util.module_from_spec(_art)
_art.loader.exec_module(afterglow)


def text_block(c, tagline, x, width, cy, animated):
    """Spell out the name on first-contact artwork. Fit the actual outlined ink."""
    title = "REAL-FRUIT-SNACKS"
    ox, top, right, bottom = mc.ink_box("display", title, 100, 5.5)
    scale = width / (right - ox)
    height = (bottom - top) * scale
    rule_y = height + 20
    size = min(34, width * .065)
    base = rule_y + 29 + size
    y = cy - (base - 38) / 2
    rule = ' class="rfs-hrule"' if animated else ""
    return (
        f'<g transform="translate({x} {y:.2f})">'
        f'<path d="M0-29l7-14h6l-7 14Zm10 0 7-14h6l-7 14Zm10 0 7-14h6l-7 14Z" fill="{c["beacon"]}"/>'
        + T("mono-semibold", "RFS.TOOLS", 48, -30, 16, c["steel-ink"], 1.6)
        + f'<g transform="scale({scale:.6f})">'
        + T("display", title, -ox, -top, 100, c["text"], 5.5) + '</g>'
        + f'<rect{rule} y="{rule_y:.2f}" width="{width}" height="5" rx="2.5" fill="url(#rfs-rule)"/>'
        + T("sans-semibold", tagline, 0, base, size, c["text"])
        + '</g>'
    )


def wrap_svg(w, h, label, defs, body, style=""):
    st = f"<style>{style}</style>\n" if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{escape(label, {chr(34): "&quot;"})}">\n'
        f'{st}<defs>{defs}</defs>\n<g clip-path="url(#c)">{body}</g></svg>\n'
    )


def compose(c, cfg, theme, landscape, w, h, *, animated=False):
    """Keep the lake and its reflection centered on the right, with type on the left."""
    rx = 12 if w == 1200 else 0
    x = {1200: 72, 1280: 82, 1500: 244}[w]
    scale = h / afterglow.H
    origin = .74 * w - afterglow.SUN_X * scale
    # Start the fade on the artwork itself, so the edge stays invisible on 3:1 headers.
    start = max(.40, origin / w + .01)
    defs = mc.cyclorama_defs(c, w, h, rx, theme) + (
        '<linearGradient id="horizon-fade">'
        f'<stop offset="{start:.4f}" stop-color="white" stop-opacity="0"/>'
        '<stop offset=".59" stop-color="white"/></linearGradient>'
        f'<mask id="horizon-mask" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
        f'<rect width="{w}" height="{h}" fill="url(#horizon-fade)"/></mask>'
    )
    style = ""
    if animated:
        style = (
            '@media (prefers-reduced-motion:no-preference){'
            '@keyframes sunrise{from{transform:translateY(128px);opacity:0}to{transform:translateY(0);opacity:1}}'
            '@keyframes sweep{from{transform:scaleX(0)}to{transform:scaleX(1)}}'
            f'.sun{{animation:sunrise 1220ms {mc.EASE} both}}'
            f'.rfs-hrule{{transform-box:fill-box;transform-origin:left;animation:sweep 640ms {mc.EASE} 120ms both}}'
            '}'
        )
    body = (
        mc.cyclorama_field(c, w, h, rx, theme)
        + f'<g mask="url(#horizon-mask)"><g transform="translate({origin:g} 0) scale({scale:.6f})">'
        + landscape + '</g></g>'
        + text_block(c, cfg["tagline"], x, .485 * w - x, h / 2, animated)
        + f'<rect y="{h-4}" width="{w}" height="4" fill="url(#rfs-rule)"/>'
    )
    return wrap_svg(w, h, f"Real-Fruit-Snacks · {cfg['tagline']} · Afterglow", defs, body, style)


def main():
    with open(os.path.join(ROOT, "brand", "org.toml"), "rb") as fh:
        cfg = tomllib.load(fh)
    from PIL import Image
    out = []

    def write(rel, data):
        p = os.path.normpath(os.path.join(ROOT, rel))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(data)
        out.append(p)

    def png(rel, s, scale=None):
        p = os.path.normpath(os.path.join(ROOT, rel))
        if scale:
            mc.render_png(s, p, width=scale[0] * 2)
            Image.open(p).convert("RGB").resize(scale, Image.LANCZOS).save(p, optimize=True)
        else:
            mc.render_png(s, p)
        out.append(p)

    for theme in ("dark", "light"):
        c = mc.THEMES[theme]
        art = afterglow.fragment(theme)
        # Crop around the same optical axis in both the wide and square placements.
        plate = wrap_svg(1000, 600, "Afterglow — six steel ridges and a sunlit lake",
                         '<clipPath id="c"><rect width="1000" height="600"/></clipPath>',
                         afterglow.crop(art, 1000, 600))
        panel_name = "cover-art.svg" if theme == "dark" else "cover-art-light.svg"
        write("docs/assets/" + panel_name,
              '<!-- Generated by tools/make-org-art.py for the 528 × 448 cover panel. -->\n'
              + afterglow.crop(art, 528, 448) + '\n')
        write(f"assets/rfs-horizon-{theme}.svg", plate)
        write(f"docs/assets/rfs-horizon-{theme}.svg", plate)
        b = compose(c, cfg, theme, art, 1200, 400)
        b_anim = compose(c, cfg, theme, art, 1200, 400, animated=True)
        write(f"assets/rfs-banner-{theme}.svg", b)
        write(f"assets/rfs-banner-{theme}-animated.svg", b_anim)
        write(f"docs/assets/rfs-banner-{theme}.svg", b)
        write(f"docs/assets/rfs-banner-{theme}-animated.svg", b_anim)
        png(f"brand/lockup/rfs-banner-{theme}-1600.png", b, (1600, 533))
        s = compose(c, cfg, theme, art, 1280, 640)
        write(f"brand/social/rfs-social-org-{theme}.svg", s)
        png(f"brand/social/rfs-social-org-{theme}-1280x640.png", s)
        png(f"brand/social/rfs-header-{theme}-1500x500.png", compose(c, cfg, theme, art, 1500, 500))
        for fname in (f"rfs-social-org-{theme}-1280x640.png", f"rfs-header-{theme}-1500x500.png"):
            src = os.path.join(ROOT, "brand", "social", fname)
            dst = os.path.join(ROOT, "docs", "assets", fname)
            shutil.copy2(src, dst)
            out.append(dst)

    for p in out:
        print("[ok] wrote", os.path.relpath(p, ROOT))


if __name__ == "__main__":
    main()
