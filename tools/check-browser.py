"""Run interaction checks against the manual and extracted developer ZIP on loopback."""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
from threading import Thread
from urllib.parse import urlsplit
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"


class Server(ThreadingHTTPServer):
    # Fresh browsers can request the whole stylesheet set in a single burst.
    request_queue_size = 64


class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass


@contextmanager
def serve(folder):
    with Server(("127.0.0.1", 0), partial(Handler, directory=str(folder))) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/"
        finally:
            server.shutdown()
            worker.join()


def choose(page, name, value):
    radio = page.locator(f'input[name="{name}"][value="{value}"]')
    radio.locator("..").click()
    expect(radio).to_be_checked()


def fits(page, selector):
    el = page.locator(selector)
    expect(el).to_be_visible()
    assert el.evaluate("e => e.scrollWidth <= e.clientWidth + 1"), f"Overflow in {selector}"


def manual(page, url):
    page.goto(url + "#composition")
    page.evaluate("document.fonts.ready")
    missing = page.evaluate("""Array.from(document.querySelectorAll('link[rel=stylesheet]'))
                                .filter(link => !link.sheet || !link.sheet.cssRules.length)
                                .map(link => link.href)""")
    assert not missing, f"Missing stylesheet content: {missing}"
    expect(page.locator('meta[name=color-scheme]')).to_have_attribute("content", "dark")
    chapters = page.locator(".menu-toggle")
    compact = chapters.is_visible()
    if compact:
        chapters.press("Enter")
    identity = page.locator('#chapters a[href="#identity"]')
    identity.press("/")
    expect(page.locator("#manual-search")).to_be_visible()
    page.keyboard.press("Escape")
    expect(chapters if compact else identity).to_be_focused()
    choose(page, "frame-light", "steel")
    page.select_option("#frame-shape", "phone")
    expect(page.locator("#frame-print")).to_have_attribute("data-shape", "phone")
    page.locator("#frame-print img").evaluate("img => img.decode()")
    fits(page, "#composition")

    page.locator("[data-theme-toggle]").click()
    expect(page.locator('meta[name=color-scheme]')).to_have_attribute("content", "light")
    choose(page, "editor-palette", "day")
    page.select_option("#editor-use", "diff-find")
    expect(page.locator("#editor-rows [data-highlight=matchRemoved]")).to_be_visible()
    exported = json.loads(page.locator("#editor-code").text_content())
    assert "[Cyclorama Day]" in exported["workbench.colorCustomizations"]
    fits(page, "#editor-colors")

    page.locator("#shell-browse").click()
    expect(page.locator("#shell-sort")).to_be_visible()
    fits(page, "#shell-example")
    choose(page, "scene-group", "ui")
    page.locator("#scene-range").press("End")
    clock = page.locator("#scene-range")
    expect(clock).to_have_value(clock.get_attribute("max"))
    choose(page, "study-kind", "skyfall")
    expect(page.locator("#study-stops button")).to_have_count(3)
    expect(page.locator("#study-player video")).to_have_count(0)

    expect(page.locator("#library-thumbs button")).to_have_count(12)
    page.select_option("#library-scene", "skyfall")
    choose(page, "library-view", "desktop")
    choose(page, "wall-take", "splash")
    page.select_option("#wall-crop", "portrait")
    page.locator("#wall-image").evaluate("img => img.decode()")
    expect(page.locator("#library-actions a")).to_have_attribute("download", "Skyfall-Splash-Desktop-4K.png")
    fits(page, "#library")

    choose(page, "cover-kind", "sample-photo")
    page.select_option("#photo-light", "day")
    page.locator("#cover-guides").check()
    image = page.locator("#cover-stage img")
    image.evaluate("img => img.decode()")
    assert "sample-photo-day-dark.png" in image.get_attribute("src")
    assert "sample-photo-day-dark.svg" in page.locator("#cover-save").get_attribute("href")
    page.select_option("#cover-format", "social")
    assert image.evaluate("img => img.decode().then(() => img.naturalWidth)") == 1280
    fits(page, "#covers")
    expected = {
        "art": ["afterglow.webp", "stillwater.webp", "alpine-day.webp", "rfs-artwork.zip", "rfs-captions.zip"],
        "existing": ["rfs.css", "rfs-components.css", "rfs-motion.js", "rfs-icons.svg", "rfs-fonts.zip"],
        "tokens": ["rfs.css", "rfs.tokens.json", "rfs.dtcg.json", "rfs-tailwind.css", "rfs-tokens.ts", "rfs-editor.json"],
        "start": ["index.html", "icon.svg", "favicon.ico", "manifest.webmanifest", "assets/",
                  "skills/rfs-brand/", "templates/repo/"],
    }
    for mode, files in expected.items():
        choose(page, "kit-task", mode)
        fits(page, "#setup")
        expect(page.locator("#kit-tree > *")).to_have_text(files)
        links = page.locator("#kit-tree a")
        expect(links).to_have_count(0 if mode == "start" else len(files))
        for link in links.all():
            filename = urlsplit(link.get_attribute("href")).path
            assert (DOCS / filename).is_file(), filename
            assert link.get_attribute("download") == Path(filename).name


def starter(page, url):
    page.goto(url)
    page.locator("#run").click()
    expect(page.locator("#result")).to_contain_text("[ok] All five")
    expect(page.locator("#checks li")).to_have_count(5)
    page.locator("#remove").click()
    expect(page.locator('#confirm-delete [value="cancel"]')).to_be_focused()
    page.keyboard.press("Escape")
    expect(page.locator("#checks li")).to_have_count(5)
    page.locator("#return").click()
    page.locator("#about-open").click()
    expect(page.locator("#about-title")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.locator("#about-open")).to_be_focused()
    fits(page, "#welcome")


def main():
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as engine:
        with ZipFile(DOCS / "assets/rfs-developer.zip") as archive:
            archive.extractall(folder)
        browser = engine.chromium.launch()
        with serve(DOCS) as manual_url, serve(folder) as starter_url:
            for width in (320, 1280):
                errors, media = [], []
                page = browser.new_page(viewport={"width": width, "height": 940},
                                        color_scheme="dark", reduced_motion="reduce")
                page.set_default_timeout(8000)
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.on("requestfailed", lambda req: errors.append((req.url, req.failure))
                        if req.resource_type in {"script", "stylesheet", "document", "font"} else None)
                page.on("response", lambda response: errors.append(response.url) if response.status >= 400 else None)
                page.on("request", lambda req: media.append(req.url) if ".mp4" in req.url else None)
                manual(page, manual_url)
                starter(page, starter_url)
                assert not media, f"Video requested without a play or seek action: {media}"
                assert not errors, errors
                page.close()
                print(f"[ok] Manual and developer kit at {width} px")
        browser.close()


if __name__ == "__main__":
    main()
