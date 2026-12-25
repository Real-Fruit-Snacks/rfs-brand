"""Check the maintainer's downloads against a clean git archive of the tag."""
import argparse
import re
import shutil
import sys
import tempfile
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from media_catalog import MANIFEST_PATH, file_digest, load_manifest
from zip_kit import same_files


FILES = (
    "docs/assets/rfs-captions.zip", "brand/tokens/rfs-editor.json",
    "docs/assets/rfs-developer.zip", "docs/assets/rfs-artwork.zip", "docs/assets/rfs-icons.zip",
    "brand/tokens/rfs.css", "brand/tokens/rfs-components.css", "brand/tokens/rfs-motion.js",
    "brand/tokens/rfs.tokens.json", "brand/tokens/rfs.dtcg.json", "brand/tokens/rfs-tailwind.css",
    "brand/tokens/rfs-tokens.ts", "brand/icons/rfs-icons.svg", "brand/BRAND-RULES.md",
)


def archive_root(tag):
    roots = {name.split("/")[0] for name in tag.namelist()}
    if len(roots) != 1 or not re.fullmatch(r"rfs-brand-v\d+\.\d+\.\d+", next(iter(roots))):
        raise ValueError("Use a git archive with one rfs-brand-vX.Y.Z/ folder")
    names = tag.namelist()
    if len(set(names)) != len(names):
        raise ValueError("Duplicate files in the source archive")
    if any(".." in name.split("/") or "\\" in name or name.rsplit("/", 1)[-1].casefold()
           in {"agents.md", "agents.override.md"} for name in names):
        raise ValueError("Unexpected paths or local instructions in the source archive")
    return roots.pop()


def media_files(tag, prefix):
    manifest = load_manifest(tag.read(f"{prefix}/{MANIFEST_PATH}"))
    if "rfs-brand-" + manifest["release"] != prefix:
        raise ValueError("Media version differs from the archive tag")
    return manifest["files"]


def checksums(records):
    return "".join(f"{item['sha256']}  {name}\n" for name, item in sorted(records.items())).encode("utf8")


def prepare(expected, downloads, media=None, *, kit_only=False):
    """Only expose the destination once all downloads have passed verification."""
    if downloads.exists() or downloads.is_symlink():
        raise FileExistsError(f"Choose a new destination: {downloads}")
    downloads.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=downloads.parent) as scratch:
        staged = Path(scratch) / "downloads"
        stage(expected, staged, media, kit_only)
        check_release(expected, staged, kit_only=kit_only, report=False)
        staged.rename(downloads)
    success(expected, downloads, kit_only)


def stage(expected, downloads, media, kit_only):
    with ZipFile(expected) as tag:
        prefix = archive_root(tag)
        originals = media_files(tag, prefix)
        if kit_only:
            originals = {}
        elif media is None:
            raise ValueError("Use --media with the folder containing the 50 original files")
        for name, record in originals.items():
            src = media / name
            if src.is_symlink() or not src.is_file() or src.stat().st_size != record["size"]:
                raise ValueError(f"Missing or incorrect original: {name}")
        sources = [(path, tag.getinfo(f"{prefix}/{path}")) for path in FILES]
        downloads.mkdir(parents=True, exist_ok=False)
        shutil.copyfile(expected, downloads / "rfs-brand.zip")
        for path, entry in sources:
            (downloads / Path(path).name).write_bytes(tag.read(entry))
        records = {file.name: file_digest(file) for file in downloads.iterdir()}
        for name in originals:
            shutil.copyfile(media / name, downloads / name)
        # The original hashes are part of the reviewed source. Verify the
        # bytes in the prepared directory against those hashes before publishing.
        (downloads / "SHA256SUMS").write_bytes(checksums({**records, **originals}))


def check_release(expected, downloads, *, kit_only=False, report=True):
    with ZipFile(expected) as tag:
        originals = media_files(tag, archive_root(tag))
    if kit_only:
        originals = {}
    names = {"rfs-brand.zip", "SHA256SUMS", *(Path(path).name for path in FILES), *originals}
    actual = {file.name for file in downloads.iterdir()}
    if actual != names:
        raise ValueError("Missing or extra downloads: " + ", ".join(sorted(actual ^ names)))
    # Compare entries, since git versions can change archive timestamps and compression.
    # The same applies one level down: a rebuilt kit must hold the same files.
    with ZipFile(expected) as tag, ZipFile(downloads / "rfs-brand.zip") as published:
        if sorted(tag.namelist()) != sorted(published.namelist()):
            raise ValueError("rfs-brand.zip has a different file list from the tag")
        for name in tag.namelist():
            source, copy = tag.read(name), published.read(name)
            if source != copy and not (name.endswith(".zip") and same_files(source, copy)):
                raise ValueError(f"rfs-brand.zip differs from the tag at {name}")
        prefix = archive_root(tag)
        for path in FILES:
            file = downloads / Path(path).name
            if published.read(f"{prefix}/{path}") != file.read_bytes():
                raise ValueError(f"{file.name} differs from {path} in the tag")
            if file.suffix == ".zip":
                with ZipFile(file) as kit:
                    bad = kit.testzip()
                    if bad:
                        raise ValueError(f"{file.name} contains a damaged file at {bad}")
    records = {}
    for name in sorted(names - {"SHA256SUMS"}):
        file = downloads / name
        if file.is_symlink() or not file.is_file():
            raise ValueError(f"Expected a regular file for {name}")
        records[name] = file_digest(file)
        if name in originals and records[name] != originals[name]:
            raise ValueError(f"Media file differs from the manifest: {name}")
    if (downloads / "SHA256SUMS").read_bytes() != checksums(records):
        raise ValueError("SHA256SUMS differs from the prepared files")
    if report:
        success(expected, downloads, kit_only)


def success(expected, downloads, kit_only):
    scope = "kit downloads (media excluded)" if kit_only else "release downloads"
    with ZipFile(expected) as tag:
        print(f"[ok] {len(list(downloads.iterdir()))} {scope} match {archive_root(tag)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true", help="Stage files in a new folder before comparing")
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--media", type=Path, help="Original films and wallpapers to stage with --prepare")
    inputs.add_argument("--kit-only", action="store_true", help="Check the source kit before staging media")
    parser.add_argument("tag_archive", type=Path)
    parser.add_argument("downloads", type=Path)
    args = parser.parse_args()
    if args.media and not args.prepare:
        parser.error("--media is used only with --prepare")
    try:
        if args.prepare:
            prepare(args.tag_archive, args.downloads, args.media, kit_only=args.kit_only)
        else:
            check_release(args.tag_archive, args.downloads, kit_only=args.kit_only)
    except (OSError, BadZipFile, ValueError, KeyError) as error:
        sys.exit(f"[x] {error}")
