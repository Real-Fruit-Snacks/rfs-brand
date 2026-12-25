"""Exercise the shipped RFS review runner in disposable local checkouts."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "skills/rfs-brand/scripts/overhaul.py"
SPEC = importlib.util.spec_from_file_location("overhaul", RUNNER)
overhaul = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(overhaul)


class OverhaulTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name) / "sample repo"
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        self.folder = self.repo / ".git/rfs-overhaul"
        self.readme = self.repo / "README.md"
        self.readme.write_text("# sample-repo\n\nExample for testing\n\n[Help](https://example.org/issues)\n\n## License\n", encoding="utf-8")

    def cli(self, *args, code=0):
        result = subprocess.run([sys.executable, str(RUNNER), "--repo", str(self.repo), "--json", *args],
                                capture_output=True, text=True, encoding="utf-8", check=False)
        self.assertEqual(code, result.returncode, result.stderr or result.stdout[:500])
        if result.stdout:
            return json.loads(result.stdout)
        self.assertEqual(code, 2, result.stderr)

    def test_scopes_and_read_only_mode(self):
        for scope, count in (("local", 51), ("publish", 60), ("release", 67)):
            result = self.cli("--scope", scope, "--preview")
            self.assertEqual(result["counts"]["open"], count)
            self.assertEqual(len(result["remaining"]), count)
            self.assertFalse(result["ready"])
            self.assertFalse(result["online"])
        self.assertFalse(self.folder.exists())
        self.cli("--preview", "--record", "A01", "pass", "Should not write", code=2)
        self.assertFalse(self.folder.exists())

    def test_evidence_and_resume(self):
        self.cli("--record", "A01", "pass", "Baseline recorded", "--record", "D06", "na", "No extension",
                 "--record", "C03", "blocked", "No device available")
        result = self.cli("--check", code=1)
        self.assertEqual(result["counts"], dict(open=48, na=1, blocked=1, **{"pass": 1}))
        self.assertIn("C03", result["remaining"])
        self.assertEqual(result["items"]["A01"]["note"], "Baseline recorded")
        self.assertIn("No device available", (self.folder / "review.md").read_text(encoding="utf-8"))
        self.assertNotIn("rfs-overhaul", subprocess.check_output(["git", "-C", str(self.repo), "status", "--short"], text=True))
        expanded = self.cli("--scope", "release")
        self.assertEqual(expanded["counts"]["open"], 65)
        self.assertIn("A01", expanded["remaining"])
        self.assertEqual(expanded["items"]["D06"]["status"], "na")
        self.assertEqual(expanded["items"]["C03"]["status"], "blocked")
        self.cli("--scope", "local", code=2)
        self.assertEqual(self.cli()["scope"], "release")

    def test_invalid_batch_does_not_destroy_results(self):
        self.cli("--record", "A01", "pass", "Checked instructions")
        state = self.folder / "state.json"
        original = state.read_bytes()
        for row in [("G01", "na", "Skip"), ("A02", "pass", " "), ("H01", "pass", "Outside local"),
                    ("J01", "pass", "Premature"), ("A02", "maybe", "Result")]:
            self.cli("--record", "A01", "open", "Recheck", "--record", *row, code=2)
            self.assertEqual(state.read_bytes(), original)

    def test_restart_archives_previous_evidence(self):
        self.cli("--record", "A01", "pass", "First run")
        inventory = self.folder / "inventory.md"
        inventory.write_text("Toolbar controls reviewed", encoding="utf-8")
        self.cli()
        self.assertEqual(inventory.read_text(encoding="utf-8"), "Toolbar controls reviewed")
        self.assertEqual(self.cli("--new")["counts"]["open"], 51)
        history = list(self.folder.glob("*/state.json"))
        self.assertEqual(len(history), 1)
        self.assertEqual(json.loads(history[0].read_bytes())["items"]["A01"]["note"], "First run")
        self.assertEqual(history[0].with_name("inventory.md").read_text(encoding="utf-8"), "Toolbar controls reviewed")
        self.assertIn("README.md", history[0].with_name("public-files.md").read_text(encoding="utf-8"))
        self.assertNotIn("Toolbar controls reviewed", inventory.read_text(encoding="utf-8"))

    def test_public_files_are_classified_without_changing_source(self):
        def git(*args):
            return subprocess.check_output(["git", "-C", str(self.repo), *args])

        for name in ("AGENTS.md", "build.rs", "release notes.md", "local copy.txt", "design.md", ".env.example"):
            (self.repo / name).write_text("Private fixture contents " + name, encoding="utf-8")
        (self.repo / "copy.md").write_bytes(self.readme.read_bytes())
        git("add", "-f", ".")
        git("-c", "user.name=Fixture", "-c", "user.email=test@example.org", "-c", "commit.gpgsign=false",
            "commit", "--quiet", "-m", "Baseline")
        git("rm", "--cached", "--quiet", "design.md")
        (self.repo / ".gitignore").write_text("local copy.txt\ndesign.md\ncache/\n", encoding="utf-8")
        git("add", ".gitignore")
        (self.repo / "cache").mkdir()
        (self.repo / "cache/draft.txt").write_text("Ignored", encoding="utf-8")
        (self.repo / "release notes.md").unlink()
        (self.repo / "new file.txt").write_text("New", encoding="utf-8")
        before = git("ls-files", "--stage", "-z")
        files = self.cli("--preview", code=1)["public_files"]
        self.assertFalse(self.folder.exists())
        self.assertEqual(files["staged_removals"], ["design.md"])
        self.assertEqual(files["duplicate_groups"], [["README.md", "copy.md"]])
        self.assertEqual(files["untracked"], ["new file.txt"])
        self.assertIn(".gitignore", files["tracked"])
        self.assertNotIn("design.md", files["tracked"])
        self.assertIn("ignore rule", files["flags"]["local copy.txt"])
        self.assertIn("still in the index", files["flags"]["release notes.md"])
        self.assertIn("AGENTS.md", files["flags"])
        self.assertNotIn("build.rs", files["flags"])
        self.assertNotIn(".env.example", files["flags"])
        failed = self.cli("--record", "G06", "pass", "Previously tracked", code=1)
        self.assertEqual(failed["items"]["G06"]["status"], "blocked")
        self.assertTrue(any("AGENTS.md" in msg for msg in failed["audit"]["errors"]))
        report = (self.folder / "public-files.md").read_text(encoding="utf-8")
        self.assertIn("release notes.md", report)
        self.assertNotIn("Private fixture contents", report)
        self.assertNotIn("cache/draft.txt", report)
        self.assertEqual(before, git("ls-files", "--stage", "-z"))
        self.assertTrue((self.repo / "design.md").exists())

    def test_agent_files_must_be_ignored_and_untracked(self):
        def git(*args):
            subprocess.run(["git", "-C", str(self.repo), *args], check=True)

        nested = self.repo / "docs folder"
        nested.mkdir()
        sources = ["AGENTS.md", "docs folder/AGENTS.override.md"]
        for name in sources:
            (self.repo / name).write_text("For local use only", encoding="utf-8")
        (self.repo / "AGENTS.example.md").write_text("Public starter", encoding="utf-8")
        git("add", "-f", *sources)
        (self.repo / ".gitignore").write_text("AGENTS.md\nAGENTS.override.md\n", encoding="utf-8")
        result = self.cli("--preview", code=1)
        self.assertEqual(len(result["audit"]["errors"]), 2)
        self.assertEqual(result["items"]["G06"]["status"], "blocked")
        self.assertNotIn("For local use only", json.dumps(result))
        git("rm", "--cached", "-q", "--", *sources)
        self.assertTrue(self.cli("--preview")["audit"]["ok"])
        for name in sources:
            self.assertEqual((self.repo / name).read_text(encoding="utf-8"), "For local use only")
        (self.repo / ".gitignore").write_text("AGENTS.md\n", encoding="utf-8")
        result = self.cli("--preview", code=1)
        self.assertIn("docs folder/AGENTS.override.md", result["audit"]["errors"][0])

    def test_distribution_without_git_metadata(self):
        bundle = self.repo / "archive"
        bundle.mkdir()
        (bundle / "AGENTS.md").write_text("Working copy", encoding="utf-8")
        cmd = [sys.executable, str(RUNNER.with_name("verify-brand.py")), "--repo", str(bundle), "--json"]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=False)
        self.assertEqual(1, result.returncode)
        self.assertIn("AGENTS.md", json.loads(result.stdout)["errors"][0])

    def test_published_tree_must_match_the_reviewed_source(self):
        def git(*args):
            return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True).strip()

        git("remote", "add", "origin", "https://github.com/Real-Fruit-Snacks/example.git")
        git("add", "README.md")
        git("-c", "user.name=Fixture", "-c", "user.email=test@example.org", "-c", "commit.gpgsign=false",
            "commit", "--quiet", "-m", "Baseline")
        head, tree = git("rev-parse", "HEAD"), git("rev-parse", "HEAD^{tree}")
        real_run = subprocess.run

        def offline(cmd, **kwargs):
            if cmd[0] != "gh":
                return real_run(cmd, **kwargs)
            self.assertIn("repos/Real-Fruit-Snacks/example/commits/HEAD", cmd)
            return subprocess.CompletedProcess(cmd, 0, remote)

        with patch.object(overhaul.subprocess, "run", side_effect=offline):
            remote = tree
            self.assertIsNone(overhaul.check_published_tree(self.repo, head))
            remote = "a" * 40
            self.assertIn("different file tree", overhaul.check_published_tree(self.repo, head))
            remote = ""
            self.assertIn("could not read", overhaul.check_published_tree(self.repo, head))
            remote = tree
            self.readme.write_text("Changed", encoding="utf-8")
            git("add", "README.md")
            self.assertIn("index", overhaul.check_published_tree(self.repo, head))

    def test_public_review_is_required_and_reopens(self):
        for key in ("A06", "G06", "H09"):
            self.cli("--scope", "publish", "--record", key, "na", "Skip", code=2)
        self.cli("--scope", "publish", "--record", "G06", "pass", "Checked files",
                 "--record", "H09", "pass", "Compared published files")
        self.assertEqual(self.cli()["items"]["G06"]["status"], "pass")
        subprocess.run(["git", "-C", str(self.repo), "add", "README.md"], check=True)
        changed = self.cli()
        self.assertIn("G06", changed["remaining"])
        self.assertIn("H09", changed["remaining"])
        self.cli("--record", "G06", "pass", "Reviewed proposed README")
        self.readme.write_text(self.readme.read_text(encoding="utf-8") + "More details\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.repo), "add", "README.md"], check=True)
        self.assertIn("G06", self.cli()["remaining"])

    def test_publishing_and_release_evidence_belongs_to_one_revision(self):
        def git(*args):
            subprocess.run(["git", "-C", str(self.repo), *args], check=True)

        git("add", "README.md")
        evidence = ("--scope", "release", "--record", "A01", "pass", "Inventory",
                    "--record", "H06", "na", "No site", "--record", "H08", "pass", "Public links",
                    "--record", "I07", "pass", "Inspected package")
        self.cli(*evidence)
        self.assertEqual(self.cli()["items"]["I07"]["status"], "pass")
        git("-c", "user.name=Fixture", "-c", "user.email=test@example.org",
            "-c", "commit.gpgsign=false", "commit", "-qm", "First revision")
        result = self.cli()
        self.assertEqual(result["items"]["A01"]["status"], "pass")
        for key in ("H06", "H08", "I07"):
            self.assertIn(key, result["remaining"])
        self.cli(*evidence)
        self.readme.write_text("# Updated sample\n", encoding="utf-8")
        git("add", "README.md")
        self.assertIn("I07", self.cli()["remaining"])

    def test_completion_and_stale_work(self):
        # Simulated decisions exist only in this test repository.
        args = []
        for key in self.cli()["items"]:
            args.extend(("--record", key, "pass", "Fixture observation " + key))
        self.cli(*args, "--check", code=2)
        with (self.folder / "inventory.md").open("a", encoding="utf-8") as handle:
            handle.write("| C04 | Download | Dark | Hover | Visible | 8.37 to 1 | Fixture |\n")
        self.assertTrue(self.cli(*args, "--check")["ready"])
        self.assertTrue(self.cli("--check")["ready"])
        with (self.folder / "inventory.md").open("a", encoding="utf-8") as handle:
            handle.write("Additional evidence\n")
        self.assertEqual(self.cli("--check", code=1)["remaining"], ["J01", "J02"])
        self.cli("--record", "J01", "pass", "Reviewed evidence", "--record", "J02", "pass", "Recorded")
        with self.readme.open("a", encoding="utf-8") as handle:
            handle.write("Changed after review\n")
        stale = self.cli("--check", code=1)
        self.assertEqual(stale["remaining"], ["J01", "J02"])
        self.assertFalse(stale["ready"])
        self.cli("--record", "J01", "pass", "Reviewed change", "--record", "J02", "pass", "Recorded")
        reopened = self.cli("--record", "C03", "open", "Retest hover", "--check", code=1)
        self.assertEqual(reopened["remaining"], ["C03", "J01", "J02"])

    def test_stored_evidence_cannot_hide_real_failure(self):
        self.readme.write_text("# sample\n\nExample\n\n![badge](https://img.shields.io/badge/test)\n", encoding="utf-8")
        result = self.cli("--record", "G01", "blocked", "Fix the badge", code=1)
        self.assertFalse(result["audit"]["ok"])
        self.assertTrue(result["audit"]["errors"])
        self.assertEqual(result["items"]["G01"]["status"], "blocked")

    def test_mismatched_push_destination_blocks_online_review(self):
        def git(*args):
            subprocess.run(["git", "-C", str(self.repo), *args], check=True)
        git("remote", "add", "origin", "https://github.com/Real-Fruit-Snacks/example.git")
        git("remote", "set-url", "--push", "origin", "https://github.com/another-account/example.git")
        result = self.cli("--scope", "publish", "--github", "--preview", code=1)
        self.assertFalse(result["audit"]["ok"])
        self.assertTrue(any("origin" in s for s in result["audit"]["errors"]))


if __name__ == "__main__":
    unittest.main()
