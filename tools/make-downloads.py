#!/usr/bin/env python3
"""Build every ZIP the manual links to from the files in this checkout.

    python tools/make-downloads.py                 rebuild all download ZIPs
    python tools/make-downloads.py --missing       do nothing if every ZIP is already there
    python tools/make-downloads.py --kit KIT.zip   then export HEAD as the release source kit

A ZIP that already holds the same files keeps its bytes. The sample covers and logos come from the
checkout, so run their generators first after changing a drawing.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from zipfile import BadZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = ROOT / "docs" / "assets"
KITS = ("rfs-artwork.zip", "rfs-captions.zip", "rfs-controls.zip", "rfs-developer.zip", "rfs-favicons.zip",
        "rfs-fonts.zip", "rfs-icons.zip", "rfs-text-styles.zip", "rfs-tokens.zip", "identity/rfs-sunrise.zip")


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def missing():
    products = ASSETS / "identity" / "products"
    icons = products.glob("*-icon.svg")
    expected = [ASSETS / name for name in KITS]
    expected += [products / (icon.name.removesuffix("-icon.svg") + ".zip") for icon in icons]
    return [path.relative_to(ASSETS).as_posix() for path in expected if not path.is_file()]


def build():
    load("make-identity").pack()
    load("make-favicons").pack()
    # The developer kit reuses the Theme check icons, so the product kits come first.
    load("make-product-examples").pack()
    load("make-art-kit").pack()
    load("make-tokens").write_manual_downloads()
    if gaps := missing():
        raise ValueError("Missing downloads: " + ", ".join(gaps))


def export_kit(out, version, root=ROOT):
    """Archive HEAD with the built ZIPs and film previews that Git does not track."""
    def git(*args):
        return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True,
                              text=True, encoding="utf-8").stdout.split("\0")[:-1]

    if changed := git("diff", "--name-only", "-z", "HEAD"):
        raise ValueError("Commit these files before exporting the kit: " + ", ".join(changed))
    tracked = set(git("ls-files", "-z", "--", "docs/assets"))
    prefix = f"rfs-brand-{version}/"
    extra = []
    for path in sorted(p for kind in ("*.zip", "*.mp4") for p in (root / "docs/assets").rglob(kind)):
        name = path.relative_to(root)
        if name.as_posix() not in tracked:
            extra += [f"--prefix={prefix}{name.parent.as_posix()}/", f"--add-file={name.as_posix()}"]
    # The last prefix applies to the tracked files.
    subprocess.run(["git", "-C", str(root), "archive", "--format=zip", "-o", str(Path(out).resolve()),
                    *extra, f"--prefix={prefix}", "HEAD"], check=True)
    print(f"[ok] Source kit with {len(extra) // 2} built files in {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--missing", action="store_true", help="Skip the build when every ZIP is present")
    parser.add_argument("--kit", type=Path, metavar="KIT.zip", help="Export HEAD and the built files for a release")
    args = parser.parse_args()
    try:
        if args.missing and not missing():
            print("[ok] All download ZIPs are present")
        else:
            build()
        if args.kit:
            tokens = json.loads((ROOT / "brand/tokens/rfs.tokens.json").read_text("utf-8"))
            export_kit(args.kit, "v" + tokens["meta"]["version"])
    except (BadZipFile, OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"[x] {error}")


if __name__ == "__main__":
    main()
