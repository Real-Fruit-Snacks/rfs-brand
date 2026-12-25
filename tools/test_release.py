"""Check the release contract with small, entirely local archives."""
from contextlib import redirect_stdout
from io import BytesIO, StringIO
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED


release = runpy.run_path(str(Path(__file__).with_name("check-release.py")))
prepare = release["prepare"]
check = release["check_release"]
PREFIX = "rfs-brand-v3.3.0/"


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "tag.zip"
        self.folder = Path(tmp.name) / "downloads"
        kit = BytesIO()
        with ZipFile(kit, "w") as z:
            z.writestr("test.txt", "starter")
        self.files = {PREFIX + f: kit.getvalue() if f.endswith(".zip") else f.encode()
                      for f in release["FILES"]}
        self.files[PREFIX + "docs/index.html"] = b"current manual"
        self.media = self.folder.parent / "media"
        self.media.mkdir()
        self.manifest = {"release": "v3.3.0", "files": {}}
        for i in range(13):
            stem = "Example-" + chr(65 + i) + "test"
            suffixes = ["Artwork-4K.png", "Desktop-4K.png"]
            if i < 12:
                suffixes += ["HD.mp4", "4K.mp4"]
            for suffix in suffixes:
                file = self.media / (stem + "-" + suffix)
                file.write_text(file.name, encoding="ascii")
                self.manifest["files"][file.name] = release["file_digest"](file)
        self.write_zip(self.source)
        with redirect_stdout(StringIO()):
            prepare(self.source, self.folder, self.media)

    def write_zip(self, path):
        data = "window.RFSLandscapeData = " + json.dumps(self.manifest) + ";"
        self.files[PREFIX + release["MANIFEST_PATH"]] = data.encode()
        with ZipFile(path, "w") as z:
            for name, data in self.files.items():
                z.writestr(name, data)

    def test_matching_entries_with_different_compression(self):
        with ZipFile(self.folder / "rfs-brand.zip", "w", compression=ZIP_DEFLATED) as z:
            for name, data in reversed(self.files.items()):
                z.writestr(name, data)
        digests = {f.name: release["file_digest"](f) for f in self.folder.iterdir() if f.name != "SHA256SUMS"}
        (self.folder / "SHA256SUMS").write_bytes(release["checksums"](digests))
        output = StringIO()
        with redirect_stdout(output):
            check(self.source, self.folder)
        self.assertIn("[ok] 66 release downloads", output.getvalue())

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            prepare(self.source, self.folder, self.media)

    def test_extra_or_missing_file(self):
        (self.folder / "rfs.css").rename(self.folder / "local-notes.txt")
        with self.assertRaisesRegex(ValueError, "local-notes.txt, rfs.css"):
            check(self.source, self.folder)

    def test_stale_kit_with_same_name(self):
        (self.folder / "rfs-artwork.zip").write_bytes(b"older artwork")
        with self.assertRaisesRegex(ValueError, "rfs-artwork.zip differs"):
            check(self.source, self.folder)

    def test_wrong_file_in_full_archive(self):
        self.files[PREFIX + "docs/index.html"] = b"old manual"
        self.write_zip(self.folder / "rfs-brand.zip")
        with self.assertRaisesRegex(ValueError, "docs/index.html"):
            check(self.source, self.folder)

    def republish(self, kit):
        """Replace one nested kit in the published archive and as a standalone download."""
        self.files[PREFIX + "docs/assets/rfs-artwork.zip"] = kit
        self.write_zip(self.folder / "rfs-brand.zip")
        (self.folder / "rfs-artwork.zip").write_bytes(kit)
        digests = {f.name: release["file_digest"](f) for f in self.folder.iterdir() if f.name != "SHA256SUMS"}
        (self.folder / "SHA256SUMS").write_bytes(release["checksums"](digests))

    def test_nested_kit_with_different_compression(self):
        kit = BytesIO()
        with ZipFile(kit, "w", compression=ZIP_DEFLATED) as z:
            z.writestr("test.txt", "starter")
        self.republish(kit.getvalue())
        with redirect_stdout(StringIO()):
            check(self.source, self.folder)

    def test_nested_kit_with_different_files(self):
        kit = BytesIO()
        with ZipFile(kit, "w") as z:
            z.writestr("test.txt", "changed")
        self.republish(kit.getvalue())
        with self.assertRaisesRegex(ValueError, "rfs-artwork.zip"):
            check(self.source, self.folder)

    def test_standalone_kit_differs_from_the_published_archive(self):
        (self.folder / "rfs-icons.zip").write_bytes((self.folder / "rfs-icons.zip").read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "rfs-icons.zip differs"):
            check(self.source, self.folder)

    def test_unexpected_asset_paths(self):
        files = self.manifest["files"]
        files["../Clip-HD.mp4"] = files.pop(next(iter(files)))
        self.write_zip(self.source)
        destination = self.folder.parent / "untrusted"
        with self.assertRaisesRegex(ValueError, "Bad media download"):
            prepare(self.source, destination, self.media)
        self.assertFalse(destination.exists())

    def test_missing_or_changed_media(self):
        with self.assertRaisesRegex(ValueError, "--media"):
            prepare(self.source, self.folder.parent / "missing")
        name = next(iter(self.manifest["files"]))
        (self.folder / name).write_bytes(b"X" * len(name))
        with self.assertRaisesRegex(ValueError, "Media file differs"):
            check(self.source, self.folder)

    def test_corrupt_original_does_not_leave_partial_downloads(self):
        file = next(iter(self.media.iterdir()))
        file.write_bytes(b"X" * file.stat().st_size)
        destination = self.folder.parent / "incomplete"
        with self.assertRaisesRegex(ValueError, "Media file differs"):
            prepare(self.source, destination, self.media)
        self.assertFalse(destination.exists())

    def test_incorrect_checksums(self):
        (self.folder / "SHA256SUMS").write_bytes(b"old sums")
        with self.assertRaisesRegex(ValueError, "SHA256SUMS"):
            check(self.source, self.folder)

    def test_version_and_preflight(self):
        destination = self.folder.parent / "kit-only"
        with redirect_stdout(StringIO()):
            prepare(self.source, destination, kit_only=True)
            check(self.source, destination, kit_only=True)
        with self.assertRaisesRegex(ValueError, "Missing or extra"):
            check(self.source, destination)
        self.manifest["release"] = "v3.2.0"
        self.write_zip(self.source)
        with self.assertRaisesRegex(ValueError, "version"):
            check(self.source, self.folder)

    def test_private_instructions(self):
        self.files[PREFIX + "docs/AGENTS.md"] = b"local instructions"
        self.write_zip(self.source)
        with self.assertRaisesRegex(ValueError, "local instructions"):
            prepare(self.source, self.folder.parent / "with-local", self.media)

    def test_invalid_nested_zip_even_if_it_matches(self):
        self.files[PREFIX + "docs/assets/rfs-developer.zip"] = b"invalid"
        self.write_zip(self.source)
        broken = self.folder.parent / "broken"
        with self.assertRaises(BadZipFile):
            prepare(self.source, broken, self.media)
        self.assertFalse(broken.exists())


if __name__ == "__main__":
    unittest.main()
