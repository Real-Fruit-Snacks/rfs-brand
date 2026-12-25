"""Render the manual's cover examples and package the matching art files."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

TOOLS = Path(__file__).resolve().parent
ASSETS = TOOLS.parent / "docs" / "assets"
SOCIAL = TOOLS.parent / "brand" / "social"


SAMPLES = ("flow", "terminal", "orbit", "contour", "photo-dawn", "photo-steel", "photo-day")


def render_sample(sample):
    """Render one cover example into docs/assets and list its files."""
    name = "sample-" + sample
    names = [name + ".toml"]
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run([sys.executable, str(TOOLS / "make-cover.py"), str(ASSETS / names[0]),
                        "--out", folder], check=True, stdout=subprocess.DEVNULL)
        for path in sorted(Path(folder).glob("*.*")):
            filename = path.name.replace("cover-", name + "-").replace("social-", name + "-social-")
            (ASSETS / filename).write_bytes(path.read_bytes())
            names.append(filename)
    return names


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
    # Each cover renders in its own process, so a few can run side by side.
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        for names in pool.map(render_sample, SAMPLES):
            items += names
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
