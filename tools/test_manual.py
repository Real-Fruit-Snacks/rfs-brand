"""Check the rules for download links in the Markdown guides."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import tempfile
import unittest


manual = runpy.run_path(str(Path(__file__).with_name("check-manual.py")))


class DownloadLinkTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "docs/assets").mkdir(parents=True)
        (self.root / "docs/assets/kit.zip").touch()

    def check(self, text):
        guide = self.root / "docs/USAGE.md"
        guide.write_text(text, encoding="utf-8")
        with redirect_stdout(StringIO()):
            manual["check_guides"](self.root)

    def test_published_downloads_pass(self):
        self.check("[Kit](https://real-fruit-snacks.github.io/rfs-brand/assets/kit.zip) and [tokens](assets/rfs.tokens.json)\n"
                   "[Theme](https://github.com/Real-Fruit-Snacks/other/releases/latest/download/theme.zip)\n")

    def test_links_into_the_repository_fail(self):
        for link in ("[Kit](assets/kit.zip)", "[Kit](<assets/kit.zip>)", "[Kit]: assets/kit.zip",
                     '<a href="assets/kit.zip">Kit</a>', "[Film](assets/landscapes/dawn.mp4#t=2)",
                     "[Kit](https://github.com/Real-Fruit-Snacks/rfs-brand/raw/main/docs/assets/kit.zip)"):
            with self.subTest(link), self.assertRaisesRegex(ValueError, "USAGE.md"):
                self.check(link)

    def test_published_download_must_exist(self):
        with self.assertRaisesRegex(ValueError, "missing.zip"):
            self.check("[Kit](https://real-fruit-snacks.github.io/rfs-brand/assets/missing.zip)")


if __name__ == "__main__":
    unittest.main()
