"""Check how the download ZIPs are written, compared and completed."""
from contextlib import redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from zipfile import ZIP_STORED, ZipFile

from PIL import Image
from zip_kit import contents, same_files, write_zip


downloads = runpy.run_path(str(Path(__file__).with_name("make-downloads.py")))
tokens = runpy.run_path(str(Path(__file__).with_name("make-tokens.py")))


def png(color, level):
    out = BytesIO()
    Image.new("RGBA", (64, 64), color).save(out, "PNG", compress_level=level)
    return out.getvalue()


def icon(color, sizes=((16, 16), (32, 32))):
    out = BytesIO()
    Image.new("RGBA", (32, 32), color).save(out, "ICO", sizes=sizes)
    return out.getvalue()


def zipped(files, compression=ZIP_STORED):
    out = BytesIO()
    with ZipFile(out, "w", compression) as kit:
        for name, data in files.items():
            kit.writestr(name, data)
    return out.getvalue()


class ZipTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "kits" / "example.zip"

    def test_current_zip_keeps_its_bytes(self):
        self.path.parent.mkdir()
        self.path.write_bytes(zipped({"a.txt": b"one", "b.txt": b"two"}))
        before = self.path.read_bytes()
        write_zip(self.path, [("b.txt", b"two"), ("a.txt", b"one")])
        self.assertEqual(self.path.read_bytes(), before)

    def test_changed_missing_and_damaged_zips_are_rewritten(self):
        files = {"a.txt": b"one"}
        for old in (None, zipped({"a.txt": b"old"}), zipped({"a.txt": b"one", "extra.txt": b""}), b"damaged"):
            if old is not None:
                self.path.write_bytes(old)
            write_zip(self.path, files.items())
            self.assertEqual(contents(self.path), files)

    def test_output_is_repeatable(self):
        write_zip(self.path, [("a.txt", b"one")])
        first = self.path.read_bytes()
        self.path.unlink()
        write_zip(self.path, [("a.txt", b"one")])
        self.assertEqual(self.path.read_bytes(), first)

    def test_equal_pixels_match_and_changes_do_not(self):
        kit = {"icon.png": png("red", 0), "favicon.ico": icon("red"), "head.html": b"<link>"}
        self.assertNotEqual(png("red", 0), png("red", 9))
        self.assertTrue(same_files(zipped(kit), zipped({**kit, "icon.png": png("red", 9)})))
        for change in ({"icon.png": png("blue", 0)}, {"favicon.ico": icon("blue")}, {"head.html": b"<link >"},
                       {"favicon.ico": icon("red", ((16, 16),))}, {"icon.png": b"not an image"}, {"new.txt": b""}):
            self.assertFalse(same_files(zipped(kit), zipped({**kit, **change})), change)
        self.assertFalse(same_files(zipped(kit), b"not a zip"))


class LicenseTest(unittest.TestCase):
    def test_developer_kit_carries_the_artwork_terms_if_there_are_any(self):
        with tempfile.TemporaryDirectory() as root:
            Path(root, "LICENSE").touch()
            files = tokens["license_files"]
            self.assertEqual(files(root), [("LICENSE", Path(root, "LICENSE"))])
            Path(root, "ARTWORK.md").touch()
            self.assertEqual(files(root), [(name, Path(root, name)) for name in ("LICENSE", "ARTWORK.md")])


class SourceKitTest(unittest.TestCase):
    """The release kit must include built files that Git does not track."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "repo"
        (self.root / "docs/assets/landscapes").mkdir(parents=True)
        (self.root / "docs/index.html").write_text("manual", encoding="utf-8")
        (self.root / "docs/assets/tracked.zip").write_bytes(zipped({"a": b"1"}))
        (self.root / ".gitignore").write_text("built.zip\n*.mp4\n", encoding="utf-8")
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "Start")
        (self.root / "docs/assets/built.zip").write_bytes(zipped({"b": b"2"}))
        (self.root / "docs/assets/landscapes/film.mp4").write_bytes(b"film")
        self.out = Path(tmp.name) / "kit.zip"

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def export(self):
        with redirect_stdout(StringIO()):
            downloads["export_kit"](self.out, "v1.2.3", root=self.root)

    def test_tracked_and_built_files_appear_once(self):
        self.export()
        with ZipFile(self.out) as kit:
            files = sorted(n for n in kit.namelist() if not n.endswith("/"))
        top = "rfs-brand-v1.2.3/"
        self.assertEqual(files, [top + ".gitignore", top + "docs/assets/built.zip", top + "docs/assets/landscapes/film.mp4",
                                 top + "docs/assets/tracked.zip", top + "docs/index.html"])

    def test_uncommitted_edits_are_refused(self):
        (self.root / "docs/index.html").write_text("edited", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "docs/index.html"):
            self.export()
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
