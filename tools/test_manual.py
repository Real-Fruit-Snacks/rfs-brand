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

    def check(self, text, name="docs/USAGE.md"):
        guide = self.root / name
        guide.parent.mkdir(parents=True, exist_ok=True)
        guide.write_text(text, encoding="utf-8")
        with redirect_stdout(StringIO()):
            manual["check_guides"](self.root)

    def test_published_downloads_pass(self):
        self.check("[Kit](https://real-fruit-snacks.github.io/rfs-brand/assets/kit.zip) and [tokens](assets/rfs.tokens.json)\n"
                   "[Theme](https://github.com/Real-Fruit-Snacks/other/releases/latest/download/theme.zip)\n"
                   "| Kit | https://real-fruit-snacks.github.io/rfs-brand/assets/kit.zip. |\n"
                   "https://github.com/Real-Fruit-Snacks/rfs-brand/releases/latest/download/rfs-brand.zip\n"
                   "https://github.com/Real-Fruit-Snacks/rfs-brand/archive/refs/tags/v3.3.2.zip\n"
                   "Run `python tools/make-downloads.py --kit ../rfs-brand.zip` to build docs/assets/kit.zip.\n"
                   "[Latest](../../releases/latest/download/rfs-brand.zip) and [source](../../../archive/refs/tags/v3.3.2.zip)\n"
                   "[In this guide](#kit.zip), [in another](DESIGN.md#kit.zip) and\n"
                   "[on GitHub](https://github.com/Real-Fruit-Snacks/rfs-brand/blob/main/docs/DESIGN.md#kit.zip)\n"
                   "Write `[Kit](assets/kit.zip)` or:\n\n```md\n[Kit](assets/kit.zip)\n```\n\n"
                   "1. Or:\n\n   ~~~~html\n   ~~~\n   <a href=\"assets/kit.zip\">Kit</a>\n   ~~~~\n")

    def test_links_into_the_repository_fail(self):
        for link in ("[Kit](assets/kit.zip)", "[Kit](<assets/kit.zip>)", "[Kit]: assets/kit.zip",
                     '<a href="assets/kit.zip">Kit</a>', "[Film](assets/landscapes/dawn.mp4#t=2)",
                     "<a href=assets/kit.zip>Kit</a>", "[Kit](/docs/assets/kit.zip)",
                     "[Kit](https://github.com/Real-Fruit-Snacks/rfs-brand/raw/main/docs/assets/kit.zip)",
                     "| Kit | https://github.com/Real-Fruit-Snacks/rfs-brand/raw/main/docs/assets/kit.zip |",
                     "<https://github.com/Real-Fruit-Snacks/rfs-brand/blob/main/docs/assets/kit.zip?raw=true>",
                     "[Kit](http://github.com/Real-Fruit-Snacks/rfs-brand/raw/main/docs/assets/kit.zip)",
                     "[Kit](https://github.com/real-fruit-snacks/RFS-Brand/raw/main/docs/assets/kit.zip)",
                     "curl -LO https://raw.githubusercontent.com/Real-Fruit-Snacks/rfs-brand/main/docs/assets/kit.zip",
                     "```sh\ncurl -LO https://github.com/Real-Fruit-Snacks/rfs-brand/raw/main/docs/assets/kit.zip\n```",
                     "[Kit](https://www.github.com/Real-Fruit-Snacks/rfs-brand/raw/main/docs/assets/kit.zip)",
                     "[Kit](<assets/my kit.zip>)", "[Kit]: <assets/my kit.zip>", '<a href="assets/my kit.zip">Kit</a>',
                     "[Kit](assets/kit(1).zip)", "[Kit](assets/kit[1].zip)", "[`kit.zip`](assets/kit.zip)",
                     "[`kit`]: assets/kit.zip", "```md\nsample\n```\n[Kit](assets/kit.zip)\n```md\nsample\n```",
                     "[Releases](../../releases/latest), [Kit](../../assets/kit.zip)"):
            with self.subTest(link), self.assertRaisesRegex(ValueError, "USAGE.md"):
                self.check(link)

    def test_published_download_must_exist(self):
        for link in ("[Kit](https://real-fruit-snacks.github.io/rfs-brand/assets/missing.zip)",
                     "Kit: https://real-fruit-snacks.github.io/rfs-brand/assets/missing.zip",
                     "[Kit](http://real-fruit-snacks.github.io/rfs-brand/assets/missing.zip)",
                     "<https://Real-Fruit-Snacks.github.io/rfs-brand/assets/missing.zip>"):
            with self.subTest(link), self.assertRaisesRegex(ValueError, "missing.zip"):
                self.check(link)

    def test_every_guide_is_read(self):
        for name in ("BRAND.md", "brand/README.md", "docs/assets/BRAND-RULES.md", "docs/llms.txt",
                     "skills/rfs-brand/references/afterglow.md", "templates/repo/.github/PULL_REQUEST_TEMPLATE.md"):
            with self.subTest(name), self.assertRaisesRegex(ValueError, name):
                self.check("[Kit](assets/kit.zip)", name)
            (self.root / name).unlink()

    def test_other_folders_are_skipped(self):
        for name in (".venv/lib/README.md", "node_modules/kit/README.md", "AGENTS.md"):
            self.check("[Kit](assets/kit.zip)", name)


if __name__ == "__main__":
    unittest.main()
