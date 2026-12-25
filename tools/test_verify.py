"""Check which folders the brand verifier reads."""
from pathlib import Path
import runpy
import tempfile
import unittest


verify = runpy.run_path(str(Path(__file__).with_name("verify-brand.py")))


class SourceScanTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, name):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("a { background: linear-gradient(90deg in oklch, red, blue) }", encoding="utf-8")

    def test_installed_and_built_files_are_skipped(self):
        for folder in (".git", ".venv", "node_modules", "dist", "target", "__pycache__"):
            self.write(f"{folder}/lib/viewer.css")
            self.write(f"packages/app/{folder}/viewer.css")
        self.assertEqual(verify["kit_regressions"](str(self.root), str(self.root)), [])

    def test_source_files_are_still_read(self):
        self.write("docs/assets/page.css")
        self.write(".venv/page.css")
        hits = verify["kit_regressions"](str(self.root), str(self.root))
        self.assertEqual([h.replace("\\", "/") for h in hits], ["in oklch gradient in docs/assets/page.css"])


if __name__ == "__main__":
    unittest.main()
