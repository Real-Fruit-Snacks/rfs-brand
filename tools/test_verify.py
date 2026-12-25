"""Check which folders the brand verifier reads and how it waits for Git."""
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest.mock import patch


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


class SlowGitTest(unittest.TestCase):
    def files_listed_after(self, seconds):
        """Run the instruction file check with a Git that needs this long to answer."""
        def run(command, timeout, **_):
            if seconds > timeout:
                raise subprocess.TimeoutExpired(command, timeout)
            return subprocess.CompletedProcess(command, 0, b"README.md\0", b"")

        report = verify["Reporter"](as_json=True)
        with tempfile.TemporaryDirectory() as repo, patch("subprocess.run", run):
            Path(repo, ".git").mkdir()
            verify["check_agent_files"](repo, report)
        return report.errors

    def test_busy_computer_is_not_an_error(self):
        self.assertEqual(self.files_listed_after(120), [])

    def test_timeout_is_named(self):
        errors = self.files_listed_after(3600)
        self.assertEqual(len(errors), 1)
        self.assertIn("timed out", errors[0])


if __name__ == "__main__":
    unittest.main()
