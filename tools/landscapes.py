#!/usr/bin/env python3
"""Check the library and optionally remeasure released full-size assets.

Small previews, proof data and captions live in Git. Full-size downloads
are separate, versioned release assets. Only --media needs NumPy.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs/assets"
ART = ASSETS / "landscapes"
MANIFEST = ASSETS / "landscape-data.js"
VARIABLE = "window.RFSLandscapeData"
RELEASE = "v3.3.0"
CROPS = {"wide": 3840, "square": 2160, "portrait": 1215}
INKS = {"type": (244, 245, 248), "white": (255, 255, 255), "mute": (179, 181, 192)}
SCENES = json.loads((ASSETS / "landscape-scenes.js").read_text(encoding="utf8")
                    .split("window.RFSLandscapeScenes = ", 1)[1].strip().removesuffix(";"))


def load_manifest(data=None):
    text = MANIFEST.read_text(encoding="utf8") if data is None else data.decode("utf8")
    return json.loads(text.split(VARIABLE + " = ", 1)[1].strip().removesuffix(";"))


def file_digest(file):
    with file.open("rb") as stream:
        return {"size": file.stat().st_size, "sha256": hashlib.file_digest(stream, "sha256").hexdigest()}


def image_size(path, dimensions):
    with Image.open(path) as im:
        if im.size != dimensions or im.format != path.suffix[1:].upper():
            raise ValueError(f"Unexpected image format or size in {path.name}")
        if im.getexif() or any(k.lower() in ("xmp", "author", "location", "comment") for k in im.info):
            raise ValueError(f"Review metadata in {path.name}")
        im.load()


def movie(path, seconds, resolution, fps, stereo):
    """Check timing, channels and both stream types. Return the audio packet digest."""
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-of", "json", "-show_streams",
                                     "-show_format", str(path)])
    metadata = json.loads(probe)
    tags = [entry.get("tags", {}) for entry in [*metadata["streams"], metadata["format"]]]
    if re.search(r"(?i)[A-Z]:\\|/Users/|/home/|@users\.noreply|\.gemini", json.dumps(tags)):
        raise ValueError(f"Review metadata in {path.name}")
    streams = metadata["streams"]
    v = streams[0]
    if (len(streams) != (2 if stereo else 1) or v["codec_name"] != "h264"
            or (v["width"], v["height"]) != resolution or v["r_frame_rate"] != f"{fps}/1"
            or int(v["nb_frames"]) != seconds * fps or float(v["duration"]) != seconds):
        raise ValueError(f"Video format mismatch in {path.name}")
    if stereo:
        a = streams[1]
        if (a["codec_name"] != "aac" or a["channels"] != 2 or int(a["sample_rate"]) != 48000
                or abs(float(a["duration"]) - seconds) > .04):
            raise ValueError(f"Audio format mismatch in {path.name}")
        return subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path),
                                        "-map", "0:a", "-c", "copy", "-f", "hash", "-"])


def captions(path, seconds):
    def timestamp(raw):
        h, m, s = ("0:" + raw).split(":")[-3:]
        return 3600 * int(h) + 60 * int(m) + float(s)

    header, *cues = path.read_text(encoding="utf8").strip().split("\n\n")
    if header != "WEBVTT" or not cues:
        raise ValueError(f"Missing captions in {path.name}")
    previous = 0
    for cue in cues:
        timing, description = cue.split("\n", 1)
        start, end = map(timestamp, timing.split(" --> "))
        if not (previous <= start < end <= seconds and description.strip()):
            raise ValueError(f"Bad cue in {path.name}: {timing}")
        previous = end


def strip_bounds(width):
    # Count both fractional edge pixels when a centered crop starts at a
    # half-pixel. A 1215px phone crop touches source columns 1312 through 1494.
    left = (3840 - width) / 2
    return math.floor(left), math.ceil(left + width * .15)


def measure(path):
    """Sample every pixel of the left rail. Never round a failing ratio up to 4.50."""
    import numpy as np

    v = np.arange(256) / 255
    linear = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    weights = np.array([.2126, .7152, .0722])

    def luminance(rgb):
        return linear[rgb[..., 0]] * weights[0] + linear[rgb[..., 1]] * weights[1] + linear[rgb[..., 2]] * weights[2]

    with Image.open(path) as im:
        if im.mode not in ("RGB", "RGBA") or ("A" in im.getbands() and im.getextrema()[3][0] != 255):
            raise ValueError(f"Expected opaque RGB for {path.name}")
        pixels = np.array(im)[:, :, :3]
    results = {}
    for crop, width in CROPS.items():
        x0, x1 = strip_bounds(width)
        strip = pixels[:, x0:x1]
        light = luminance(strip)
        # Locate a bright 208-row patch for the sample letters.
        patch = light[:, round(width * .036):round(width * .114)]
        row = int(np.convolve(patch.mean(axis=1), np.ones(208), "valid").argmax()) + 104
        result = {"sample": round(row / 21.6, 1), "pixels": light.size}
        for name, rgb in INKS.items():
            ink = float(linear[list(rgb)] @ weights) + .05

            def ratios(luma):
                return np.maximum(ink, luma + .05) / np.minimum(ink, luma + .05)

            def shaded(step):
                amount = step * .05
                mixed = np.rint(strip * (1 - amount) + np.array([5, 5, 7]) * amount).astype("uint8")
                return float(ratios(luminance(mixed)).min())

            all_pixels = ratios(light)
            original = float(all_pixels.min())
            failing = int(np.count_nonzero(all_pixels < 4.5))
            lo, hi = 0, 20 if failing else 0
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if shaded(mid) < 4.5:
                    lo = mid
                else:
                    hi = mid
            final = shaded(hi) if hi else original
            if final < 4.5 or (hi and shaded(hi - 1) >= 4.5):
                raise ValueError(f"Invalid shade for {path.name} / {name} / {crop}")
            result[name] = {"min": math.floor(original * 100) / 100, "failing": failing,
                            "shade": hi * 5, "after": math.floor(final * 100) / 100}
        results[crop] = result
    return results


def check_library(media=None, refresh=False, inspect=False):
    if refresh and not media:
        raise ValueError("--refresh requires --media")
    catalog = {"release": RELEASE, "files": {}, "proofs": {}} if refresh else load_manifest()
    if catalog["release"] != RELEASE or len(SCENES) != 12:
        raise ValueError("Wrong release or missing films")
    files, stills, previews = set(), set(), set()

    def download(name):
        files.add(name)
        if media:
            record = file_digest(media / name)
            if refresh:
                catalog["files"][name] = record
            if catalog["files"][name] != record:
                raise ValueError(f"Different download: {name}")
        item = catalog["files"][name]
        if not re.fullmatch(r"[0-9a-f]{64}", item["sha256"]) or not 0 < item["size"] < 2**31:
            raise ValueError(f"Bad file record for {name}")

    for scene in SCENES:
        name, seconds = scene["name"], scene["seconds"]
        if not re.fullmatch(r"[A-Z][a-z]+(?:-[A-Z][a-z]+)?", name) or scene["palette"] not in ("dawn", "steel", "day"):
            raise ValueError(f"Invalid scene {name}")
        slug = name.lower()
        previews.update(slug + ext for ext in (".mp4", ".en.vtt", "-start.webp", "-thumb.webp"))
        image_size(ART / (slug + "-thumb.webp"), (352, 198))
        image_size(ART / (slug + "-start.webp"), (1152, 648))
        captions(ART / (slug + ".en.vtt"), seconds)
        if inspect:
            movie(ART / (slug + ".mp4"), seconds, (1152, 648), 25, False)
        audio = set()
        for quality, size in (("4K", (3840, 2160)), ("HD", (1920, 1080))):
            file = f"{name}-{quality}.mp4"
            download(file)
            if media:
                audio.add(movie(media / file, seconds, size, 50, True))
        if len(audio) > 1:
            raise ValueError(f"Stereo tracks differ in {name}")
        for still in ([name, name + "-Splash"] if "splash" in scene else [name]):
            stills.add(still)
            for kind in ("Artwork", "Desktop"):
                file = f"{still}-{kind}-4K.png"
                download(file)
                if media:
                    image_size(media / file, (3840, 2160))
                small = still.lower() + ("-desktop" if kind == "Desktop" else "") + ".webp"
                previews.add(small)
                image_size(ART / small, (1920, 1080))
            if media:
                proof = measure(media / (still + "-Desktop-4K.png"))
                if refresh:
                    catalog["proofs"][still] = proof
                if catalog["proofs"][still] != proof:
                    raise ValueError(f"Stale crop data for {still}")
            for crop in CROPS:
                group = catalog["proofs"][still][crop]
                start, end = strip_bounds(CROPS[crop])
                if group["pixels"] != 2160 * (end - start) or not 0 < group["sample"] < 100:
                    raise ValueError(f"Invalid proof area for {still} / {crop}")
                for ink in INKS:
                    m = group[ink]
                    if (not 0 <= m["failing"] <= group["pixels"] or m["shade"] not in range(0, 101, 5)
                            or (m["min"] < 4.5) != bool(m["shade"]) or bool(m["failing"]) != bool(m["shade"])
                            or not 1 <= m["min"] <= m["after"] <= 21 or m["after"] < 4.5):
                        raise ValueError(f"Invalid proof for {still} / {crop} / {ink}")
        print(f"[ok] {name} · {seconds} s")
    if len(stills) != 13 or len(files) != 50 or set(catalog["proofs"]) != stills or set(catalog["files"]) != files:
        raise ValueError("Library inventory mismatch")
    if previews != {p.name for p in ART.iterdir()}:
        raise ValueError("Unexpected preview files or missing artwork")
    if refresh:
        output = json.dumps(catalog, indent=2, ensure_ascii=False)
        MANIFEST.write_text(f"/* Generated by tools/landscapes.py */\n{VARIABLE} = {output};\n",
                            encoding="utf8", newline="\n")
    print("[ok] 12 films, 26 wallpapers, 117 contrast checks and 50 release assets")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--media", type=Path, help="Folder with all 50 original downloads (requires ffprobe, ffmpeg and NumPy)")
    ap.add_argument("--refresh", action="store_true", help="Replace the manifest using --media")
    ap.add_argument("--inspect", action="store_true", help="Probe local MP4 previews with ffprobe")
    try:
        args = ap.parse_args()
        check_library(args.media, args.refresh, args.inspect)
    except (ValueError, OSError, KeyError, ImportError, subprocess.CalledProcessError) as exc:
        sys.exit(f"[x] {exc}")
