"""Write the download ZIPs the same way everywhere, and compare them by content."""
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile, ZipInfo


def contents(archive):
    """Map each entry name to its bytes. Accepts a path or the bytes of a ZIP."""
    with ZipFile(BytesIO(archive) if isinstance(archive, bytes) else archive) as kit:
        return {name: kit.read(name) for name in kit.namelist()}


def write_zip(path, files):
    """Write (name, bytes) pairs. A ZIP that already holds the same files keeps its bytes."""
    path, files = Path(path), list(files)
    try:
        if path.is_file() and contents(path) == dict(files):
            return
    except BadZipFile:
        pass
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, "w") as archive:
        for name, data in files:
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o644 << 16
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED)


def frames(data):
    """Decode every size in a PNG or ICO."""
    from PIL import Image

    with Image.open(BytesIO(data)) as image:
        if image.format != "ICO":
            return [(image.size, image.convert("RGBA").tobytes())]
        return [(size, image.ico.getimage(size).convert("RGBA").tobytes()) for size in sorted(image.info["sizes"])]


def same_files(first, second):
    """Compare two ZIPs. Image encoders can pack equal pixels differently on Windows and Linux."""
    try:
        first, second = contents(first), contents(second)
    except BadZipFile:
        return False
    if first.keys() != second.keys():
        return False
    for name, data in first.items():
        if data == second[name]:
            continue
        if not name.endswith((".png", ".ico")):
            return False
        try:
            if frames(data) != frames(second[name]):
                return False
        except (OSError, SyntaxError, ValueError):
            return False
    return True
