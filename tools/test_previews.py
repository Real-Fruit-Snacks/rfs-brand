"""Check the film preview downloads against a local server."""
from contextlib import redirect_stdout
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
import json
from pathlib import Path
import runpy
import tempfile
from threading import Thread
import unittest


previews = runpy.run_path(str(Path(__file__).with_name("get-previews.py")))


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class PreviewTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.remote, self.local = Path(tmp.name) / "film-previews-1", Path(tmp.name) / "films"
        self.remote.mkdir()
        self.local.mkdir()
        for name in ("afterglow.mp4", "deep-water.mp4"):
            (self.remote / name).write_bytes(name.encode() * 1000)
        self.catalog = {"release": "film-previews-1", "files": {
            file.name: previews["file_digest"](file) for file in sorted(self.remote.iterdir())}}
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=tmp.name))
        Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_port}"

    def fetch(self):
        output = StringIO()
        with redirect_stdout(output):
            previews["fetch"](self.local, self.catalog, self.base)
        return output.getvalue()

    def names(self):
        return sorted(path.name for path in self.local.iterdir())

    def test_missing_files_are_downloaded_once(self):
        self.assertIn("2 downloaded", self.fetch())
        self.assertEqual((self.local / "deep-water.mp4").read_bytes(), (self.remote / "deep-water.mp4").read_bytes())
        self.assertIn("0 downloaded", self.fetch())
        self.assertEqual(self.names(), ["afterglow.mp4", "deep-water.mp4"])

    def test_wrong_download_is_not_kept(self):
        (self.remote / "afterglow.mp4").write_bytes(b"other film")
        with self.assertRaisesRegex(ValueError, "afterglow.mp4 differs"):
            self.fetch()
        self.assertEqual(self.names(), [])

    def test_local_render_is_not_overwritten(self):
        (self.local / "afterglow.mp4").write_bytes(b"new render")
        with self.assertRaisesRegex(ValueError, "--refresh"):
            self.fetch()
        self.assertEqual((self.local / "afterglow.mp4").read_bytes(), b"new render")

    def test_catalog_names(self):
        path = self.local / "catalog.json"
        for bad in ({"release": "v3.3.2", "files": {}}, {"release": "film-previews-1", "files": {"../a.mp4": {}}}):
            path.write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaises(ValueError):
                previews["load_catalog"](path)


if __name__ == "__main__":
    unittest.main()
