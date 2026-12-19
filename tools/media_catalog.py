"""Read the manual's versioned media catalog without executing JavaScript."""
import hashlib
import json
from pathlib import Path
import re

MANIFEST_PATH = "docs/assets/landscape-data.js"
MANIFEST = Path(__file__).resolve().parents[1] / MANIFEST_PATH
VARIABLE = "window.RFSLandscapeData"


def load_manifest(data=None):
    text = MANIFEST.read_text(encoding="utf8") if data is None else data.decode("utf8")
    _, marker, body = text.partition(VARIABLE + " = ")
    if not marker:
        raise ValueError("Missing landscape catalog")
    catalog = json.loads(body.strip().removesuffix(";"))
    if not isinstance(catalog, dict) or not isinstance(catalog.get("files"), dict):
        raise ValueError("Missing landscape file list")
    if len(catalog["files"]) != 50:
        raise ValueError("Expected 50 media downloads")
    for name, item in catalog["files"].items():
        if (not re.fullmatch(r"[A-Z][a-z]+(?:-[A-Z][a-z]+){0,2}-(?:(?:4K|HD)\.mp4|(?:Artwork|Desktop)-4K\.png)", name)
                or not isinstance(item, dict) or not isinstance(item.get("sha256"), str)
                or not re.fullmatch(r"[0-9a-f]{64}", item["sha256"])
                or type(item.get("size")) is not int or not 0 < item["size"] < 2**31):
            raise ValueError(f"Bad media download record for {name}")
    return catalog


def file_digest(file):
    with file.open("rb") as stream:
        return {"size": file.stat().st_size, "sha256": hashlib.file_digest(stream, "sha256").hexdigest()}
