"""Render the manual's cover examples and package the matching art files."""
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

TOOLS = Path(__file__).resolve().parent
ASSETS = TOOLS.parent / "docs" / "assets"
SOCIAL = TOOLS.parent / "brand" / "social"


def build():
    items = ["cover.toml", "handbook.svg", "cover-art.svg", "cover-art-light.svg",
             "rfs-avatar-dark.svg", "rfs-avatar-dark-512.png"]
    for theme in ("dark", "light"):
        items += [
            f"rfs-horizon-{theme}.svg", f"rfs-banner-{theme}.svg", f"rfs-banner-{theme}-animated.svg",
            f"afterglow-{theme}.svg", f"afterglow-{theme}-static.png",
            f"rfs-header-{theme}-1500x500.png", f"rfs-social-org-{theme}-1280x640.png",
            f"cover-{theme}.png", f"cover-{theme}.svg", f"social-{theme}.png",
        ]
    for sample in ("flow", "terminal", "orbit", "contour", "photo-dawn", "photo-steel", "photo-day"):
        name = "sample-" + sample
        items.append(name + ".toml")
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sys.executable, str(TOOLS / "make-cover.py"), str(ASSETS / items[-1]),
                            "--out", folder], check=True, stdout=subprocess.DEVNULL)
            for path in sorted(Path(folder).glob("*.*")):
                filename = path.name.replace("cover-", name + "-").replace("social-", name + "-social-")
                (ASSETS / filename).write_bytes(path.read_bytes())
                items.append(filename)
    files = [ASSETS / name for name in items]
    files.extend(SOCIAL / f"rfs-avatar-dark-{size}.png" for size in (256, 1024))
    with zipfile.ZipFile(ASSETS / "rfs-artwork.zip", "w") as archive:
        for path in sorted(files, key=lambda f: f.name):
            info = zipfile.ZipInfo(path.name)
            info.create_system = 3
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())
    print(f"[ok] {len(files)} files in rfs-artwork.zip")


if __name__ == "__main__":
    build()
