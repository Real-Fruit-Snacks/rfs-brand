"""Check the release contract with small, entirely local archives."""
from contextlib import redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
import runpy
import tempfile
import unittest
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED


release = runpy.run_path(str(Path(__file__).with_name("check-release.py")))
prepare = release["prepare"]
check = release["check_release"]
PREFIX = "rfs-brand-v3.2.0/"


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
        self.write_zip(self.source)
        prepare(self.source, self.folder)

    def write_zip(self, path):
        with ZipFile(path, "w") as z:
            for name, data in self.files.items():
                z.writestr(name, data)

    def test_matching_entries_with_different_compression(self):
        with ZipFile(self.folder / "rfs-brand.zip", "w", compression=ZIP_DEFLATED) as z:
            for name, data in reversed(self.files.items()):
                z.writestr(name, data)
        output = StringIO()
        with redirect_stdout(output):
            check(self.source, self.folder)
        self.assertIn("[ok] 13 release downloads", output.getvalue())

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            prepare(self.source, self.folder)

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

    def test_invalid_nested_zip_even_if_it_matches(self):
        self.files[PREFIX + "docs/assets/rfs-developer.zip"] = b"invalid"
        self.write_zip(self.source)
        broken = self.folder.parent / "broken"
        prepare(self.source, broken)
        with self.assertRaises(BadZipFile):
            check(self.source, broken)


if __name__ == "__main__":
    unittest.main()
