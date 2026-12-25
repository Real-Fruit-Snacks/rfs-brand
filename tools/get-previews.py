#!/usr/bin/env python3
"""Download the film previews that are missing from this checkout and check every one.

    python tools/get-previews.py                      fetch the files listed in film-previews.json
    python tools/get-previews.py --refresh TAG        record the local MP4s for a new preview release

The previews are release files, so a render does not add tens of megabytes to the Git history.
"""
import argparse
import json
from pathlib import Path
import re
import shutil
import sys
import time
from urllib.request import urlopen

from media_catalog import file_digest

HERE = Path(__file__).resolve().parent
FILMS = HERE.parent / "docs" / "assets" / "landscapes"
CATALOG = HERE / "film-previews.json"
RELEASES = "https://github.com/Real-Fruit-Snacks/rfs-brand/releases/download"


def load_catalog(path=CATALOG):
    catalog = json.loads(path.read_text("utf-8"))
    if not re.fullmatch(r"film-previews-\d+", catalog["release"]):
        raise ValueError("Name the preview release film-previews-N")
    if bad := [name for name in catalog["files"] if not re.fullmatch(r"[a-z]+(-[a-z]+)?\.mp4", name)]:
        raise ValueError(f"Bad preview name: {bad[0]}")
    return catalog


def download(url, target, record, attempts=3):
    """Expose the file only after its size and hash match the reviewed record."""
    part = target.with_name(target.name + ".part")
    try:
        for attempt in range(attempts):
            try:
                with urlopen(url, timeout=60) as response, part.open("wb") as out:
                    shutil.copyfileobj(response, out)
                break
            except OSError:
                if attempt == attempts - 1:
                    raise
                time.sleep(2 ** attempt)
        if file_digest(part) != record:
            raise ValueError(f"{target.name} differs from film-previews.json")
        part.replace(target)
    finally:
        part.unlink(missing_ok=True)


def fetch(folder=FILMS, catalog=None, base=RELEASES):
    catalog = catalog or load_catalog()
    fetched = 0
    for name, record in catalog["files"].items():
        target = folder / name
        if target.is_file():
            if file_digest(target) != record:
                raise ValueError(f"{name} differs from film-previews.json. Use --refresh for a new render")
            continue
        download(f"{base}/{catalog['release']}/{name}", target, record)
        fetched += 1
    print(f"[ok] {len(catalog['files'])} film previews, {fetched} downloaded")


def refresh(release, folder=FILMS, path=CATALOG):
    files = {file.name: file_digest(file) for file in sorted(folder.glob("*.mp4"))}
    path.write_text(json.dumps({"release": release, "files": files}, indent=2) + "\n", encoding="utf-8", newline="\n")
    load_catalog(path)
    print(f"[ok] Recorded {len(files)} film previews for {release}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--refresh", metavar="TAG", help="Record the local MP4s under this release tag")
    args = parser.parse_args()
    try:
        if args.refresh:
            refresh(args.refresh)
        else:
            fetch()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"[x] {error}")
