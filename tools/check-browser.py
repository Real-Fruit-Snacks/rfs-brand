"""Run interaction checks against the manual and extracted developer ZIP on loopback."""
from contextlib import contextmanager
from functools import partial
import gzip
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import tempfile
from threading import Thread
import time
from urllib.parse import urlsplit
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"
CHAPTERS = ("identity", "color", "type", "icons", "components", "motion", "art-covers", "kit")
CHAPTER_CODE = re.compile(r"/assets/(?!brand\b|rfs-motion\b)[\w-]+\.js")

# What the manual may load before the reader does anything, with text compressed as GitHub Pages
# sends it. It is 417 KiB in 20 requests. Raise a limit only for something the first view needs.
FIRST_VIEW_KIB = 460
FIRST_VIEW_REQUESTS = 24


class Server(ThreadingHTTPServer):
    # Fresh browsers can request the whole stylesheet set in a single burst.
    request_queue_size = 64


class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    code_delay = 0

    def do_GET(self):
        if CHAPTER_CODE.search(self.path):
            time.sleep(self.code_delay)
        super().do_GET()

    def log_message(self, *args):
        pass


class SlowHandler(Handler):
    code_delay = .4


@contextmanager
def serve(folder, handler=Handler):
    with Server(("127.0.0.1", 0), partial(handler, directory=str(folder))) as server:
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


def image_width(image):
    # A lazy image may still be below the viewport after its selector changes.
    image.scroll_into_view_if_needed()
    expect(image).to_have_js_property("complete", True)
    width = image.evaluate("img => img.naturalWidth")
    assert width > 0, f"Image failed to load: {image.get_attribute('src')}"
    return width


def steady_controls(page):
    """Compare real panel and control bounds without a click scrolling the page."""
    shifts = page.evaluate("""async () => {
      const errors = [];
      const one = s => document.querySelector(s);
      const ready = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      await document.fonts.ready;
      await ready();
      for (const [root, selector, fixed] of [
        ["#editor-colors", "[name=editor-palette]", "#editor-use"],
        ["#editor-colors", "#editor-use", "#editor-use"],
        ["#icon-grid-blueprint", "#grid-icon", "#grid-icon"],
        ["#controls", "[name=control-type]", ".control-tabs"],
        ["#durations", "#timing-duration", "#dur-scrub"],
        ["#film-studies", "[name=study-kind]", "#study-player .film-play"],
        ["#library", "[name=library-view]", "#library-scene"],
        ["#art-downloads", "#art-file", "#file-stage"],
        ["#covers", "#cover-format", "#cover-save"],
        ["#setup", "[name=kit-task]", "#kit-tree"],
        ["#syntax", "[name=syntax-type]", "#syntax-note"],
        ["#terminal", "#output-case", "#cli-result"],
        ["#standards", "#audit-mode", "#kit-checks"]
      ]) {
        const panel = one(root), el = one(selector), target = one(fixed);
        if (!panel || !el || !target) throw Error("Missing control in " + root);
        const read = node => {
          const {x, y, width, height} = node.getBoundingClientRect();
          const radius = getComputedStyle(node).borderRadius;
          return [x, y, width, height, radius];
        };
        const bounds = () => [...read(panel), ...read(target)];
        const select = el.tagName === "SELECT";
        const items = select ? [...el.options] : [...document.querySelectorAll(selector)];
        const original = items.find(i => select ? i.selected : i.checked);
        const choices = selector === "#grid-icon" ?
          items.filter(i => ["lock", "unlock", "arrow-up-right"].includes(i.value)) : items;
        if (choices.length < 2 || !original) throw Error("Missing alternatives in " + root);
        const previous = bounds();
        for (const choice of [...choices, original]) {
          if (select) {
            el.value = choice.value;
            el.dispatchEvent(new Event("input", {bubbles:true}));
            el.dispatchEvent(new Event("change", {bubbles:true}));
          } else choice.click();
          await ready();
          const current = bounds();
          if (current.some((v,i) => typeof v === "number" ?
            Math.abs(v - previous[i]) >= 1 : v !== previous[i])) {
            errors.push([selector, choice.value, previous, current]);
          }
        }
      }
      return errors;
    }""")
    assert not shifts, f"Selection moved the layout: {shifts[:4]}"


def steady_examples(page):
    """Check the changing controls inside the shared frame, including wrapped labels."""
    shifts = page.evaluate("""async () => {
      const one = s => document.querySelector(s);
      const frame = () => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
      const shifts = [];
      const bounds = selector => {
        const node = one(selector);
        const {x, y, width, height} = node.getBoundingClientRect();
        if (!width || !height) throw Error("Hidden demo control " + selector);
        return [x, y, width, height, getComputedStyle(node).borderRadius];
      };
      const measure = async (label, selectors, changes) => {
        await frame();
        const before = selectors.map(bounds);
        for (const change of changes) {
          change();
          await frame();
          selectors.forEach((selector, i) => {
            const after = bounds(selector);
            if (after.some((item, j) => typeof item === "number" ?
                Math.abs(before[i][j] - item) >= 1 : before[i][j] !== item)) {
              shifts.push([label, selector, before[i], after]);
            }
          });
        }
      };
      const options = selector => {
        const select = one(selector);
        const original = select.value;
        const values = Array.from(select.options, o => o.value);
        if (values.length < 2) throw Error("Missing alternatives in " + selector);
        return [...values, original].map(value => () => {
          select.value = value;
          select.dispatchEvent(new Event("change", {bubbles: true}));
        });
      };
      await document.fonts.ready;
      one('[name=library-view][value=desktop]').click();
      await measure("Wallpaper", ["#wall-ink", "#wall-crop", "#wall-shade"],
                    [...options("#wall-ink"), ...options("#wall-crop")]);
      const selections = name => {
        const radios = [...document.getElementsByName(name)];
        if (radios.length < 2) throw Error("Missing options for " + name);
        return [...radios, radios.find(r => r.checked)].map(r => () => r.click());
      };
      const repo = one("#repo-name");
      await measure("Naming", [".name-preview", ".name-preview button", "#name-copy", ".name-snippets"],
        ["configuration-synchronization-manager", repo.value].map(value => () => {
          repo.value = value;
          repo.dispatchEvent(new Event("input", {bubbles: true}));
          if (one("#name-copy").disabled) throw Error("Valid repository name rejected");
        }));
      await measure("Abbreviation", ["#inline-hint", ".inline-code"], selections("inline-style"));
      await measure("Icon help", ["#icon-browser", "#icon-embed-help"],
        [...selections("library-tone"), ...selections("icon-format")]);
      const original = one("[name=control-type]:checked");
      one('[name=control-type][value=switches]').click();
      const flip = () => one("#demo-auto-sync").click();
      await measure("Switch", ["#demo-auto-sync", "#control-art-name"], [flip, flip]);
      original.click();
      return shifts;
    }""")
    assert not shifts, f"Changing a demo moved a control: {shifts[:4]}"


def ready(page):
    return page.evaluate("Array.from(document.querySelectorAll('.doc-section[data-ready]'), el => el.id)")


def visit(page, chapter):
    """Go to a chapter as a link does and wait until its scripts have run."""
    page.evaluate("id => { location.hash = id; }", chapter)
    expect(page.locator(f"#{chapter}[data-ready]")).to_have_count(1)


def resting_top(page, section):
    """Where a section stands in the window once the page has stopped moving."""
    return page.evaluate("""async id => {
      const pane = document.querySelector("#page-scroll");
      for (let last = -1, still = 0; still < 6; last = pane.scrollTop) {
        await new Promise(done => setTimeout(done, 50));
        still = pane.scrollTop === last ? still + 1 : 0;
      }
      return document.getElementById(id).getBoundingClientRect().top - pane.getBoundingClientRect().top;
    }""", section)


def first_view(browser, url, width):
    """Keep the first view light: no chapter code and no more weight than the limits above."""
    page = browser.new_page(viewport={"width": width, "height": 900})
    responses = []
    page.on("response", lambda response: responses.append(response))
    page.goto(url, wait_until="networkidle")
    size = 0
    for response in responses:
        body = response.body()
        text = re.match(r"text/|application/(javascript|json|manifest)|image/svg", response.headers["content-type"])
        size += len(gzip.compress(body, 6) if text else body)
    chapter_code = [r.url for r in responses if CHAPTER_CODE.search(r.url)]
    assert not chapter_code and not ready(page), f"The first view runs chapter code: {chapter_code}"
    assert size <= FIRST_VIEW_KIB * 1024, f"The first view weighs {size / 1024:.0f} KiB, limit {FIRST_VIEW_KIB}"
    assert len(responses) <= FIRST_VIEW_REQUESTS, f"{len(responses)} requests, limit {FIRST_VIEW_REQUESTS}"
    page.close()
    print(f"[ok] First view at {width} px: {size / 1024:.0f} KiB in {len(responses)} requests")


def chapter_code(browser, url):
    """The manual must read the same whenever a chapter's scripts arrive."""
    errors = []
    for motion in ("no-preference", "reduce"):
        context = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion=motion)
        page = context.new_page()
        page.set_default_timeout(20000)
        page.on("pageerror", lambda error: errors.append(str(error)))
        # The cover's own links, before any code is here. The chapters in between stay asleep.
        page.goto(url)
        page.locator('.hero-actions a[href="#favicons"]').click()
        page.wait_for_selector("#identity[data-ready]", state="attached")
        assert 0 <= resting_top(page, "favicons") <= 60, "The favicon link missed its section"
        page.goto(url + "starter.html")
        page.goto(url)
        page.locator(".hero-cue").click()
        page.wait_for_selector("#art-covers[data-ready]", state="attached")
        assert 0 <= resting_top(page, "assets") <= 60, "The artwork link missed its section"
        assert "color" not in ready(page), "A link ran the chapters that it passed"
        # Reading upwards into a chapter that grows. The text in view has to stay in place.
        page.goto(url + "starter.html")
        page.goto(url + "#type")
        page.wait_for_selector("#color[data-ready]", state="attached")
        top = resting_top(page, "type")
        assert 0 <= top <= 60, "A direct address missed its chapter"
        page.mouse.move(700, 500)
        page.mouse.wheel(0, -300)
        assert abs(resting_top(page, "type") - top - 300) <= 2, "The page moved while a chapter loaded"
        # The End key, with the last chapter still to grow.
        page.goto(url + "starter.html")
        page.goto(url)
        page.locator("#page-scroll").focus()
        page.keyboard.press("End")
        page.wait_for_selector("#kit[data-ready]", state="attached")
        resting_top(page, "kit")
        left = page.locator("#page-scroll").evaluate("el => el.scrollHeight - el.clientHeight - el.scrollTop")
        assert left <= 2, "The End key stopped before the end"
        # Every script has been fetched after the first scroll, so the connection can go.
        page.wait_for_load_state("networkidle")
        context.set_offline(True)
        for chapter in reversed(CHAPTERS):
            visit(page, chapter)
        context.set_offline(False)
        # Printing right after loading covers the whole manual.
        page.goto(url + "starter.html")
        page.goto(url)
        page.evaluate("dispatchEvent(new Event('beforeprint'))")
        assert ready(page) == list(CHAPTERS), "Printing left out a chapter"
        context.close()
    assert not errors, errors
    print("[ok] Chapter code with a slow connection, links, scrolling up, offline and print")


def manual(page, url):
    page.goto(url + "#composition")
    page.evaluate("document.fonts.ready")
    missing = page.evaluate("""Array.from(document.querySelectorAll('link[rel=stylesheet]'))
                                .filter(link => !link.sheet || !link.sheet.cssRules.length)
                                .map(link => link.href)""")
    assert not missing, f"Missing stylesheet content: {missing}"
    expect(page.locator('meta[name=color-scheme]')).to_have_attribute("content", "dark")
    for chapter in CHAPTERS:
        visit(page, chapter)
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
    image_width(page.locator("#frame-print img"))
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
    image_width(page.locator("#wall-image"))
    expect(page.locator("#library-actions a")).to_have_attribute("download", "Skyfall-Splash-Desktop-4K.png")
    fits(page, "#library")

    choose(page, "cover-kind", "sample-photo")
    page.select_option("#photo-light", "day")
    page.locator("#cover-guides").check()
    image = page.locator("#cover-stage img")
    image_width(image)
    assert "sample-photo-day-dark.png" in image.get_attribute("src")
    assert "sample-photo-day-dark.svg" in page.locator("#cover-save").get_attribute("href")
    page.select_option("#cover-format", "social")
    assert image_width(image) == 1280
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
            for width in (412, 1350):
                first_view(browser, manual_url, width)
            with serve(DOCS, SlowHandler) as slow_url:
                chapter_code(browser, slow_url)
            for width in (320, 550, 1280):
                errors, media = [], []
                page = browser.new_page(viewport={"width": width, "height": 940},
                                        color_scheme="dark", reduced_motion="reduce")
                page.set_default_timeout(8000)
                page.set_default_navigation_timeout(45000)
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.on("requestfailed", lambda req: errors.append((req.url, req.failure))
                        if req.resource_type in {"script", "stylesheet", "document", "font"} else None)
                page.on("response", lambda response: errors.append(response.url) if response.status >= 400 else None)
                page.on("request", lambda req: media.append(req.url) if ".mp4" in req.url else None)
                manual(page, manual_url)
                page.evaluate("document.querySelector('#page-scroll').scrollTo({top:0,behavior:'instant'})")
                steady_controls(page)
                steady_examples(page)
                if width == 320:
                    page.add_style_tag(content="html { font-size: 200% !important; }")
                    steady_controls(page)
                    steady_examples(page)
                starter(page, starter_url)
                assert not media, f"Video requested without a play or seek action: {media}"
                assert not errors, errors
                page.close()
                print(f"[ok] Manual and developer kit at {width} px")
        browser.close()


if __name__ == "__main__":
    main()
