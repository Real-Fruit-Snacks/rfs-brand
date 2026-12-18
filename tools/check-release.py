"""Check the maintainer's downloads against a clean git archive of the tag."""
import argparse
import re
import shutil
import sys
from pathlib import Path
from zipfile import BadZipFile, ZipFile


FILES = (
    "docs/assets/rfs-developer.zip", "docs/assets/rfs-artwork.zip", "docs/assets/rfs-icons.zip",
    "brand/tokens/rfs.css", "brand/tokens/rfs-components.css", "brand/tokens/rfs-motion.js",
    "brand/tokens/rfs.tokens.json", "brand/tokens/rfs.dtcg.json", "brand/tokens/rfs-tailwind.css",
    "brand/tokens/rfs-tokens.ts", "brand/icons/rfs-icons.svg", "brand/BRAND-RULES.md",
)


def archive_root(tag):
    roots = {name.split("/")[0] for name in tag.namelist()}
    if len(roots) != 1 or not re.fullmatch(r"rfs-brand-v\d+\.\d+\.\d+", next(iter(roots))):
        raise ValueError("Use a git archive with one rfs-brand-vX.Y.Z/ folder")
    return roots.pop()


def prepare(expected, downloads):
    """Stage only the named downloads in a new folder, without touching older kits."""
    with ZipFile(expected) as tag:
        prefix = archive_root(tag)
        sources = [(path, tag.getinfo(f"{prefix}/{path}")) for path in FILES]
        downloads.mkdir(parents=True, exist_ok=False)
        shutil.copyfile(expected, downloads / "rfs-brand.zip")
        for path, entry in sources:
            (downloads / Path(path).name).write_bytes(tag.read(entry))


def check_release(expected, downloads):
    names = {"rfs-brand.zip", *(Path(path).name for path in FILES)}
    actual = {file.name for file in downloads.iterdir()}
    if actual != names:
        raise ValueError("Missing or extra downloads: " + ", ".join(sorted(actual ^ names)))
    # Compare entries, since git versions can change archive timestamps and compression.
    with ZipFile(expected) as tag, ZipFile(downloads / "rfs-brand.zip") as published:
        if sorted(tag.namelist()) != sorted(published.namelist()):
            raise ValueError("rfs-brand.zip has a different file list from the tag")
        for name in tag.namelist():
            if tag.read(name) != published.read(name):
                raise ValueError(f"rfs-brand.zip differs from the tag at {name}")
        prefix = archive_root(tag)
        for path in FILES:
            file = downloads / Path(path).name
            if tag.read(f"{prefix}/{path}") != file.read_bytes():
                raise ValueError(f"{file.name} differs from {path} in the tag")
            if file.suffix == ".zip":
                with ZipFile(file) as kit:
                    bad = kit.testzip()
                    if bad:
                        raise ValueError(f"{file.name} contains a damaged file at {bad}")
        print(f"[ok] {len(FILES) + 1} release downloads match {prefix}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true", help="Stage files in a new folder before comparing")
    parser.add_argument("tag_archive", type=Path)
    parser.add_argument("downloads", type=Path)
    args = parser.parse_args()
    try:
        if args.prepare:
            prepare(args.tag_archive, args.downloads)
        check_release(args.tag_archive, args.downloads)
    except (OSError, BadZipFile, ValueError, KeyError) as error:
        sys.exit(f"[x] {error}")
