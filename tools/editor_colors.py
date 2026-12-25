"""Build a compact, offline preview of the Cyclorama VS Code overrides.

The fixture records all 31 named TextMate styles from each Cyclorama 3.1.0
theme. Keep names, including entries sharing colors, to expose regressions.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rgb(color):
    return tuple(int(color[i:i+2], 16) for i in (1, 3, 5))


def over(ink, background):
    # Electron composites the 8-bit sRGB layers in draw order.
    alpha = int(ink[7:9], 16) if len(ink) == 9 else 255
    return "#" + "".join(f"{(a * alpha + b * (255 - alpha) + 127) // 255:02X}"
                         for a, b in zip(rgb(ink), rgb(background), strict=True))


def contrast(ink, background):
    def luminance(color):
        channels = [v / 255 for v in rgb(color)]
        values = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
        return .05 + sum(v * w for v, w in zip(values, (.2126, .7152, .0722), strict=True))
    a, b = sorted((luminance(ink), luminance(background)))
    return b / a


def build_previews():
    settings = json.loads((ROOT / "brand/tokens/rfs-editor.json").read_bytes())["workbench.colorCustomizations"]
    profiles = json.loads((ROOT / "tools/editor-syntax.json").read_bytes())
    if len(settings) != 3 or len(profiles) != 3:
        raise ValueError("Expected Dawn, Steel and Day")
    previews = {}
    for label, data in profiles.items():
        colors = settings[f"[{label}]"]
        bg, line, styles = data["background"], data["line"], data["styles"]
        if len(styles) != 31:
            raise ValueError(f"Missing syntax styles in {label}")
        checks = {}

        def check(key, fill, edge):
            worst = min(styles, key=lambda name: contrast(styles[name], fill))
            ratio = contrast(styles[worst], fill)
            if ratio < 4.5 or contrast(edge, fill) < 3:
                raise ValueError(f"{label} {key} check {worst}, {fill} and {edge}")
            checks[key] = dict(fill=fill, edge=edge, ratio=round(ratio, 2), style=worst)

        # Search matches and repeated selections share the same fill and edge.
        # Require both to keep the checked compositing behavior.
        for prop in ("Background", "Border"):
            if colors["editor.selectionHighlight" + prop] != colors["editor.findMatchHighlight" + prop]:
                raise ValueError(f"{label} repeated selections differ from the checked search colors")

        check("selection", colors["editor.selectionBackground"], colors["editorCursor.foreground"])
        check("find", colors["editor.findMatchBackground"], colors["editor.findMatchBorder"])
        backdrops = {"": bg, "Line": line}
        for key in ("removed", "inserted"):
            prefix = "diffEditor." + key
            strip = over(colors[prefix + "LineBackground"], bg)
            edge = colors[prefix + "TextBorder"]
            check(key + "Line", strip, edge)
            text = over(colors[prefix + "TextBackground"], strip)
            check(key, text, edge)
            backdrops[key.title() + "Line"] = strip
            backdrops[key.title()] = text
        for suffix, backdrop in backdrops.items():
            check("inactive" + suffix, over(colors["editor.inactiveSelectionBackground"], backdrop),
                  colors["tab.unfocusedActiveBorderTop"])
            check("match" + suffix, over(colors["editor.findMatchHighlightBackground"], backdrop),
                  colors["editor.findMatchHighlightBorder"])
        for key in ["activeBorderTop", "unfocusedActiveBorderTop", "activeModifiedBorder"]:
            if contrast(colors["tab." + key], bg) < 3:
                raise ValueError(f"Tab edge too faint for {label} {key}")
        previews[label.split()[-1].lower()] = dict(
            name=label, bg=bg, line=line, checks=checks, settings=colors,
            comment=styles["Comments"], keyword=styles["Keywords & Storage"],
            tag=styles["HTML & XML Tags"], text=styles["Variables"],
            string=styles["Strings"], number=styles["Numbers & Booleans"])
    return "window.RFSEditors = " + json.dumps(previews, indent=2) + ";\n"
