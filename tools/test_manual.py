"""Check the rules for download links in the Markdown guides."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import Mock, patch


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


class VersionTest(unittest.TestCase):
    def test_old_version_fails(self):
        check = manual["check_versions"]
        check({"index.html": '<img src="a.svg?v=2.0.0"><img src="b.svg?v=sunrise-2">', "art.js": 'name + "?v=2.0.0"'}, "2.0.0")
        with self.assertRaisesRegex(ValueError, "art.js asks for a file of version 1.9.0"):
            check({"index.html": "a.svg?v=2.0.0", "art.js": 'name + "?v=1.9.0"'}, "2.0.0")


class ChapterFilesTest(unittest.TestCase):
    PAGE = """<section class="doc-section" id="color"></section><section class="doc-section" id="kit"></section>
      <template><script data-chapter="color" src="assets/data.js?v=1"></script>
      <script data-chapter="color" data-needs="assets/data.js" src="assets/editor.js?v=1"></script>
      <script data-chapter="kit" src="assets/kit.js?v=1"></script>
      <link data-chapter="kit" data-needs="assets/kit.js" href="assets/checks.md?v=1"></template>"""
    SCRIPTS = {"data.js": "window.RFSData = {};", "editor.js": "use(window.RFSData, window.RFSManual);",
               "kit.js": 'addEventListener("rfs:checklist", show);', "brand.js": "window.RFSManual = {};"}

    def check(self, old="", new="", scripts=()):
        page = manual["Manual"]()
        self.assertIn(old, self.PAGE)
        page.feed(self.PAGE.replace(old, new))
        with redirect_stdout(StringIO()):
            manual["check_chapter_files"](page, {**self.SCRIPTS, **dict(scripts)})

    def test_complete_list_passes(self):
        self.check()

    def test_the_page_is_checked(self):
        for name in ("check_versions", "check_chapter_files"):
            stop = Mock(side_effect=ValueError(name))
            with (self.subTest(name), patch.dict(manual["check_page"].__globals__, {name: stop}),
                  self.assertRaisesRegex(ValueError, name)):
                manual["check_page"]()

    def test_unknown_chapter_and_empty_chapter_fail(self):
        for old, new in (('data-chapter="kit"', 'data-chapter="kits"'), ('data-chapter="kit"', 'data-chapter="color"')):
            with self.subTest(new), self.assertRaisesRegex(ValueError, "data-chapter"):
                self.check(old, new)

    def test_checklist_and_its_script_belong_together(self):
        for old, new in ((' data-needs="assets/kit.js"', ""), ('data-needs="assets/kit.js"', 'data-needs="assets/data.js"')):
            with self.subTest(new), self.assertRaisesRegex(ValueError, "checks.md has to come after"):
                self.check(old, new)
        with self.assertRaisesRegex(ValueError, "one checklist"):
            self.check(scripts={"kit.js": ""})
        with self.assertRaisesRegex(ValueError, "one checklist"):
            self.check('<link data-chapter="kit" data-needs="assets/kit.js" href="assets/checks.md?v=1">')

    def test_no_file_is_listed_twice(self):
        with self.assertRaisesRegex(ValueError, "listed twice"):
            self.check("<link", '<script data-chapter="kit" src="assets/kit.js?v=1"></script><link')

    def test_second_space_fails(self):
        # chapters.js would look for a file or a chapter without a name.
        with self.assertRaisesRegex(ValueError, "editor.js has to come after"):
            self.check('data-needs="assets/data.js"', 'data-needs="assets/data.js "')
        with self.assertRaisesRegex(ValueError, "data-chapter"):
            self.check('data-chapter="kit" src', 'data-chapter="color  kit" src')

    def test_shared_data_must_be_named_and_come_first(self):
        for old, new in ((' data-needs="assets/data.js"', ""), ('data-needs="assets/data.js"', 'data-needs="assets/dat.js"')):
            with self.subTest(new), self.assertRaisesRegex(ValueError, "editor.js has to come after"):
                self.check(old, new)
        data = '<script data-chapter="color" src="assets/data.js?v=1"></script>'
        page = self.PAGE.replace(data, "").replace('<script data-chapter="kit"', data + '<script data-chapter="kit"')
        with patch.object(self, "PAGE", page), self.assertRaisesRegex(ValueError, "editor.js has to come after"):
            self.check()
        with self.assertRaisesRegex(ValueError, "data.js has to come after"):
            self.check(scripts={"data.js": "window.RFSData = window.RFSKit;", "kit.js": self.SCRIPTS["kit.js"] + "window.RFSKit = {};"})

    def test_scripts_that_need_nothing_do_not_wait(self):
        with self.assertRaisesRegex(ValueError, "kit.js has to come after"):
            self.check('data-chapter="kit" src', 'data-chapter="kit" data-needs="assets/data.js" src')


if __name__ == "__main__":
    unittest.main()
