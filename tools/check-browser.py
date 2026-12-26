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
CHAPTER_CODE = re.compile(r"/assets/(?!brand\b|chapters\b|rfs-motion\b)[\w-]+\.js")

# What the manual may load before the reader does anything, with text compressed as GitHub Pages
# sends it. It is 418 KiB in 21 requests. Raise a limit only for something the first view needs.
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


def resting_top(page, selector):
    """Where something stands in the window once the page has stopped moving."""
    return page.evaluate("""async selector => {
      const pane = document.querySelector("#page-scroll");
      for (let last = -1, still = 0; still < 6; last = pane.scrollTop) {
        await new Promise(done => setTimeout(done, 50));
        still = pane.scrollTop === last ? still + 1 : 0;
      }
      return document.querySelector(selector).getBoundingClientRect().top - pane.getBoundingClientRect().top;
    }""", selector)


def all_ready(page, missing=0):
    """The scripts run in idle time, which a busy computer has little of."""
    expect(page.locator(".doc-section[data-ready]")).to_have_count(len(CHAPTERS) - missing, timeout=20000)


@contextmanager
def held_code(page, files=CHAPTER_CODE):
    """Keep the chapters' scripts back until the block ends."""
    held, holding = [], True
    page.route(files, lambda route: held.append(route) if holding else route.continue_())
    yield
    holding = False
    for route in held:
        route.continue_()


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


def chapter_links(page, url):
    """Links, addresses and keys go to the same place as on a page that is complete from the start."""
    for link, section in (('.hero-actions a[href="#favicons"]', "#favicons"), (".hero-cue", "#assets")):
        page.goto(url)
        page.locator(link).click()
        all_ready(page)
        assert 0 <= resting_top(page, section) <= 60, f"The link missed {section}"
    page.goto(url + "starter.html")
    page.goto(url + "#type")
    top = resting_top(page, "#type")
    assert 0 <= top <= 60, "A direct address missed its chapter"
    page.mouse.move(700, 500)
    page.mouse.wheel(0, -300)
    all_ready(page)
    assert abs(resting_top(page, "#type") - top - 300) <= 2, "The page moved while the chapters loaded"
    # Chromium does not go to the address by itself on a reload.
    page.goto(url + "starter.html")
    page.goto(url + "#kit")
    resting_top(page, "#kit")
    page.reload()
    page.wait_for_function("document.querySelector('#page-scroll').scrollTop > 0")
    assert 0 <= resting_top(page, "#kit") <= 60, "A reload missed the section in the address"
    # The code of a section makes it taller, so its start has to stay in place, not the text further down.
    page.goto(url + "starter.html")
    with held_code(page):
        page.goto(url + "#contrast")
        top = resting_top(page, "#contrast")
    all_ready(page)
    assert abs(resting_top(page, "#contrast") - top) <= 2, "The section moved away from where its link went"
    # The last chapter grows when its code runs, which moves the end of the page.
    page.goto(url + "starter.html")
    page.goto(url)
    page.locator("#page-scroll").focus()
    page.keyboard.press("End")
    all_ready(page)
    resting_top(page, "#kit")
    left = page.locator("#page-scroll").evaluate("el => el.scrollHeight - el.clientHeight - el.scrollTop")
    assert left < 1, f"The End key stopped {left} px before the end"
    # On a busy computer a smooth scroll goes on without scroll events for a while.
    page.add_init_script("""let count = 0;
      addEventListener("scroll", event => { if (++count > 2) event.stopImmediatePropagation(); }, true);""")
    page.goto(url)
    page.locator(".hero-cue").click()
    all_ready(page)
    assert 0 <= resting_top(page, "#assets") <= 60, "A script cut the way to #assets short"


def chapter_places(page, url):
    """Text that somebody reads stays where it is when scripts add controls above it, in and around its chapter."""
    # The address, the width of the window, a text and how far down to bring it.
    for address, width, text, down in (
        ("", 1280, "#editor-colors h3", 440),
        ("", 1280, "#type h2", 440),
        ("", 1280, "#terminal h3", 440),
        ("#voice", 412, "#voice .voice-reason p", 440),
        ("#icons", 1280, "#editor-colors h3", 440),
        ("#motion", 1280, "#dialogs h3", 440),
        ("#kit", 1280, "#covers h3", 440),
        # The start of chapter 02 still shows at the lower edge.
        ("#color", 1280, "#naming h3", 440),
        # Its script hides the icons below this one, which are nearer to the middle.
        ("", 1280, '[data-icon-name="edit"]', 311),
    ):
        page.set_viewport_size({"width": width, "height": 900})
        page.goto(url + "starter.html")
        with held_code(page):
            page.goto(url + address)
            page.mouse.move(width / 2, 500)
            for _ in range(3):
                page.mouse.wheel(0, resting_top(page, text) - down)
            before = resting_top(page, text)
            assert abs(before - down) <= 2 and not ready(page), f"{text} is at {before:.0f} px, {ready(page)} ready"
        all_ready(page)
        moved = resting_top(page, text) - before
        # Less than a pixel per script adds up as well.
        assert abs(moved) <= 1, f"{text} moved {moved:.1f} px when the code ran, coming from {address or 'the cover'}"


def chapter_hands(page, url):
    """Keys, the scrollbar and a reload keep their own place while the scripts arrive."""
    # A control with the focus, reached backwards from the next chapter.
    with held_code(page):
        # Without an address, because Safari can go back to that while the page loads.
        page.goto(url)
        page.locator("#type").focus()
        resting_top(page, "#type")
        page.keyboard.press("Shift+Tab")
        assert page.evaluate("document.activeElement.closest('#color') !== null")
        before = resting_top(page, ":focus")
    all_ready(page)
    assert abs(resting_top(page, ":focus") - before) <= 2, "The control with the focus moved"
    # One low in the window, with a table on its way into the space above it.
    page.goto(url + "starter.html")
    with held_code(page):
        page.goto(url)
        page.evaluate("""() => {
          const pane = document.querySelector("#page-scroll"), control = document.querySelector("#contrast summary");
          pane.scrollBy({ top: control.getBoundingClientRect().top - pane.getBoundingClientRect().top - 720, behavior: "instant" });
          control.focus({ preventScroll: true });
        }""")
        before = resting_top(page, ":focus")
        page.keyboard.press("Shift")
    all_ready(page)
    assert abs(resting_top(page, ":focus") - before) <= 2, "The control with the focus moved down"
    # Dragging the scrollbar while the scripts arrive.
    page.goto(url + "starter.html")
    page.goto(url)
    for left in range(20, 0, -1):
        page.evaluate("""left => {
          const pane = document.querySelector("#page-scroll"), text = document.querySelector("#editor-colors h3");
          const way = text.getBoundingClientRect().top - pane.getBoundingClientRect().top - 440;
          pane.scrollBy({ top: way / left, behavior: "instant" });
        }""", left)
        page.wait_for_timeout(40)
    all_ready(page)
    moved = resting_top(page, "#editor-colors h3") - 440
    assert abs(moved) <= 2, f"The text moved {moved:.0f} px after dragging the scrollbar"
    # End moves the cursor in a text field, not the page, also while the last chapter is on its way.
    page.goto(url + "starter.html")
    with held_code(page, "**/kit.js*"):
        page.goto(url + "#voice")
        page.locator("#voice-review summary").click()
        page.locator("#voice-draft").fill("Export failed")
        before = resting_top(page, "#voice-draft")
        page.keyboard.press("End")
        page.mouse.move(700, 500)
        page.mouse.wheel(0, 40)
        resting_top(page, "#voice-draft")
    all_ready(page)
    moved = resting_top(page, "#voice-draft") - before
    assert abs(moved + 40) <= 2, f"End in a text field moved the page by {-40 - moved:.0f} px"
    # A browser can restore a reading position on reload. The address must not overrule it.
    # Set in the first frame after loading, because Firefox goes to the address just before that.
    page.goto(url + "starter.html")
    page.add_init_script("""addEventListener("load", () => requestAnimationFrame(() => {
      document.querySelector("#page-scroll")?.scrollTo({ top: 900, behavior: "instant" }); }))""")
    page.goto(url + "#kit")
    page.wait_for_timeout(300)
    page.reload()
    assert resting_top(page, "#top") == -900, "A reload lost the reading position"


def chapter_selection(page, url):
    """A click or a selection in a text does not move or change it when the scripts arrive."""
    text = "#type-out-display"
    with held_code(page):
        page.goto(url)
        page.mouse.move(640, 500)
        # To the middle, where it is the text that stays in place.
        for _ in range(3):
            page.mouse.wheel(0, resting_top(page, text) - 413)
        page.locator(text).dblclick(position={"x": 40, "y": 30})
        before = resting_top(page, text)
        selected = page.evaluate("getSelection().toString()")
        assert selected.strip().lower() == "built", f"The double click selected {selected!r}"
        page.evaluate("""() => {
          const walk = document.createTreeWalker(document.querySelector("#page-scroll"), NodeFilter.SHOW_TEXT);
          window.texts = [];
          for (let node; (node = walk.nextNode());) {
            const el = node.parentElement;
            if (node.data.trim() && el.checkVisibility() && !el.closest("button, .visually-hidden")) texts.push([el, node, node.data]);
          }
        }""")
    all_ready(page)
    moved = resting_top(page, text) - before
    assert abs(moved) <= 2, f"The text moved {moved:.0f} px after a click on it"
    assert page.evaluate("getSelection().toString()") == selected, "The selection is gone"
    # reserveLabel in rfs-motion.js has to put its text into a new element.
    rewritten = page.evaluate("""() => texts.filter(([el, node, data]) => !node.isConnected && el.isConnected &&
      el.textContent === data && !el.querySelector(".rfs-label-slot")).map(([, , data]) => data)""")
    assert not rewritten, f"Scripts wrote the same text again: {rewritten}"


def chapter_turns(page, url):
    """No script runs between a key that can scroll and the end of that scroll."""
    page.add_init_script("window.requestIdleCallback = step => { window.step = step; };")
    page.goto(url)
    page.keyboard.press("Shift")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(600)
    changes = """key => {
      const before = document.documentElement.outerHTML;
      if (key) dispatchEvent(new KeyboardEvent("keydown", { key }));
      step();
      return document.documentElement.outerHTML !== before;
    }"""
    assert not page.evaluate(changes, "End"), "A script ran although a key was just pressed"
    page.wait_for_timeout(600)
    assert page.evaluate(changes, ""), "No script ran after the pause"


def chapter_zoom(page, url):
    """Zoomed in on a phone, the text in the part that the reader sees stays in place."""
    if page.context.browser.browser_type.name != "chromium":
        return  # Only Chromium can zoom in a test.
    phone = page.context.browser.new_page(viewport={"width": 412, "height": 835}, is_mobile=True, has_touch=True)
    text = "#editor-colors h3"
    with held_code(phone):
        phone.goto(url)
        phone.evaluate("""([text]) => {
          const pane = document.querySelector("#page-scroll"), top = document.querySelector(text).getBoundingClientRect().top;
          pane.scrollBy({ top: top - pane.getBoundingClientRect().top - 130, behavior: "instant" });
        }""", [text])
        phone.context.new_cdp_session(phone).send("Emulation.setPageScaleFactor", {"pageScaleFactor": 2})
        before = resting_top(phone, text)
        assert phone.evaluate("visualViewport.height") < 450, "The page did not zoom in"
    all_ready(phone)
    moved = resting_top(phone, text) - before
    assert abs(moved) <= 2, f"{text} moved {moved:.0f} px while zoomed in"
    phone.close()


def chapter_requests(page, url):
    """The chapter that a reader goes to comes first, the rest a few at a time, and nothing waits without a reason."""
    asked, open_files, most = [], set(), 0

    def ask(request):
        nonlocal most
        if CHAPTER_CODE.search(request.url):
            asked.append(Path(urlsplit(request.url).path).name)
            open_files.add(request.url)
            most = max(most, len(open_files))

    page.on("request", ask)
    page.on("requestfinished", lambda request: open_files.discard(request.url))
    page.goto(url)
    page.locator(".hero-cue").click()
    all_ready(page)
    assert set(asked[:3]) <= {"films.js", "artwork.js", "landscapes.js"}, f"A link to chapter 07 asked for {asked[:3]} first"
    assert most <= 3, f"{most} scripts at once"
    # A chapter is complete only with all of its files, but the others must not wait for the one that is missing.
    missing = re.compile(r"/(favicons\.js|editor-colors\.js|repository-overhaul\.md)")
    ahead = page.locator('img[data-ahead][loading="eager"]')
    for again, lose in (("scroll", lambda route: route.abort()), ("online", lambda route: route.fulfill(body=""))):
        page.route(missing, lose)
        page.goto(url + "starter.html")
        page.goto(url + "#voice")
        all_ready(page, missing=3)
        page.locator("#voice-preview").click()
        expect(page.locator(".type-message")).to_be_visible()
        expect(page.locator("#palette-query")).to_be_visible()
        expect(page.locator("#kit-count")).to_contain_text("not loaded")
        # Without a connection an image would fail for good.
        assert ahead.count() == 0, "Images were asked for before the files were complete"
        resting_top(page, "#type")
        page.wait_for_timeout(1000)
        page.unroute(missing)
        if again == "scroll":
            page.mouse.move(700, 500)
            page.mouse.wheel(0, 100)
        else:
            page.evaluate("dispatchEvent(new Event('online'))")
        all_ready(page)
        expect(page.locator("#editor-use")).to_be_visible()
        expect(page.locator("#kit-count")).to_contain_text("0 of")
        expect(ahead).to_have_count(page.locator("img[data-ahead]").count())
    # The checklist is of no use before the script that shows it.
    page.goto(url + "starter.html")
    with held_code(page, re.compile(r"/kit\.js")):
        page.goto(url)
        with page.expect_response(re.compile("/repository-overhaul")):
            page.keyboard.press("Shift")
        all_ready(page, missing=1)
        page.wait_for_timeout(1000)
    all_ready(page)
    expect(page.locator("#kit-count")).to_contain_text("0 of")
    # Three requests without an answer fill every place in the queue. The limit is shorter here than in the manual.
    page.add_init_script("""const limit = AbortSignal.timeout;
      AbortSignal.timeout = () => limit.call(AbortSignal, 1500);""")
    page.goto(url + "starter.html")
    with held_code(page, re.compile(r"/(identity|favicons|color)\.js")):
        page.goto(url)
        page.keyboard.press("Shift")
        all_ready(page, missing=2)
    page.keyboard.press("Shift")
    all_ready(page)


def chapter_handover(page, url):
    """A message chosen in Voice shows up in chapter 03, even if that script arrives after the click."""
    with held_code(page, "**/typography.js*"):
        page.goto(url + "#voice")
        page.locator("#voice-preview").click()
    all_ready(page)
    expect(page.locator(".type-message")).to_be_visible()
    expect(page.locator("#type-tester-input")).to_be_hidden()


def chapter_print(page, url):
    """Printing shows the whole manual once, whichever of its files are there."""

    def print_page():
        page.evaluate("dispatchEvent(new Event('beforeprint'))")
        assert ready(page) == list(CHAPTERS), "Printing left out a chapter"
        # The loader gives this back when the browser is idle.
        page.wait_for_function("!document.getElementById('page-scroll').style.overflowAnchor")
        return page.locator("#kit-count").text_content()

    page.goto(url)
    count = print_page()
    assert "0 of" in count, count
    assert print_page() == count, "Printing again changed the checklist"
    # An empty answer is not the file. The browser may keep it, so the next request goes to the server.
    page.add_init_script("""const load = window.fetch;
      window.modes = [];
      window.answers = 0;
      window.fetch = async (url, options) => {
        modes.push(options.cache);
        const answer = await load(url, options);
        const text = await answer.text();
        // Counted once the page has dealt with it.
        answer.text = async () => { setTimeout(() => answers++); return text; };
        return answer;
      };""")
    total = page.locator("#chapter-files").evaluate("template => template.content.children.length")
    files = re.compile(CHAPTER_CODE.pattern + r"|/repository-overhaul")
    printed = []

    def empty(route):
        if route.request.resource_type == "xhr":
            printed.append(route.request.headers.get("cache-control"))
        route.fulfill(body="")

    def reopen():
        page.goto(url + "starter.html")
        page.goto(url)

    page.route(files, empty)
    reopen()
    for _ in range(2):
        page.evaluate("dispatchEvent(new Event('beforeprint'))")
    page.wait_for_function(f"answers === {total}")
    assert not ready(page), "An empty file counts as one that ran"
    assert printed == [None] * total + ["no-cache"] * total, "Printing again asked the browser, not the server"
    assert page.evaluate("modes") == ["reload"] * total, "The download after printing asked the browser, not the server"
    reopen()
    # A tap starts the download and asks for nothing again by itself, however long the requests take.
    page.evaluate("dispatchEvent(new PointerEvent('pointerdown'))")
    page.wait_for_function(f"answers === {total}")
    printed.clear()
    page.evaluate("dispatchEvent(new Event('beforeprint'))")
    assert printed == ["no-cache"] * total, "Printing after the download asked the browser, not the server"
    page.unroute(files)
    page.evaluate("dispatchEvent(new Event('online'))")
    all_ready(page)
    assert page.evaluate("modes") == ["default"] * total + ["reload"] * total, "Asked the browser again, not the server"
    # The first part of the checklist has arrived when somebody prints.
    page.add_init_script("""const read = Response.prototype.text;
      Response.prototype.text = async function () {
        const text = await read.call(this);
        if (this.url.includes("repository-overhaul")) await new Promise(done => { window.arrive = done; });
        return text;
      };""")
    page.goto(url + "starter.html")
    page.goto(url)
    page.keyboard.press("Shift")
    page.wait_for_function("!!window.arrive")
    assert print_page() == count, "Printing changed the checklist"
    page.evaluate("arrive()")
    page.wait_for_timeout(1000)
    assert page.locator("#kit-count").text_content() == count, "The checklist arrived twice"


def chapter_coverage(page, url):
    """Without a connection and for a browser's own search, the whole manual is there."""
    page.goto(url)
    page.mouse.move(700, 500)
    page.mouse.wheel(0, 100)
    all_ready(page)
    page.wait_for_load_state("networkidle")
    page.context.set_offline(True)
    page.locator('#chapters a[href="#kit"]').evaluate("link => link.click()")
    expect(page.locator("#kit-count")).to_contain_text("0 of")
    page.context.set_offline(False)
    # A page that nobody touches, so a search from the browser's menu finds everything.
    page.goto(url + "starter.html")
    page.clock.install()
    page.goto(url, wait_until="networkidle")
    assert not ready(page)
    page.clock.run_for(10000)
    for _ in range(100):
        page.clock.run_for(100)
        page.wait_for_timeout(50)
    all_ready(page)
    assert resting_top(page, "#top") == 0, "The quiet page moved"


def chapter_browsers(page, url):
    """An older browser has no findLast. Zooming in on a phone makes innerHeight smaller than the page.
    Safari runs the scripts of the page before its stylesheets are there."""
    page.add_init_script("delete Array.prototype.findLast; Object.defineProperty(window, 'innerHeight', { get: () => 300 });")
    page.goto(url + "#icons")
    all_ready(page)
    expect(page.locator('#chapters a[href="#icons"]')).to_have_attribute("aria-current", "location")
    size = page.locator(".type-metrics").first.inner_text()
    page.route(url + "index.html", lambda route: route.fulfill(
        content_type="text/html", body=route.fetch().text().replace('rel="stylesheet"', 'rel="stylesheet" media="not all"')))
    page.goto(url + "index.html#type")
    page.wait_for_load_state("networkidle")
    assert not ready(page), "Scripts ran before the stylesheets"
    page.evaluate("""() => {
      for (const link of document.querySelectorAll('link[rel="stylesheet"]')) link.media = "all";
    }""")
    page.wait_for_function("getComputedStyle(document.querySelector('#page-scroll')).overflowY !== 'visible'")
    page.evaluate("dispatchEvent(new Event('load'))")
    all_ready(page)
    assert page.locator(".type-metrics").first.inner_text() == size, "A script measured the page without its styles"


def chapter_disk(page, url):
    """The manual also works when it is opened from disk, and a link into it goes to its section."""
    page.goto((DOCS / "index.html").as_uri() + "#library")
    page.wait_for_load_state()
    expect(page.locator("#library-title")).to_have_text("Afterglow / Dawn")
    assert abs(resting_top(page, "#library")) <= 60, "The address missed its section"


def chapter_code(browser, url, slow_url):
    """The manual must read the same whenever the chapters' scripts arrive."""
    for check, address, motion in (
        (chapter_links, slow_url, "no-preference"),
        (chapter_links, slow_url, "reduce"),
        (chapter_places, url, "no-preference"),
        (chapter_hands, url, "reduce"),
        (chapter_selection, url, "no-preference"),
        (chapter_turns, url, "no-preference"),
        (chapter_zoom, url, "no-preference"),
        (chapter_requests, slow_url, "no-preference"),
        (chapter_handover, url, "no-preference"),
        (chapter_print, url, "no-preference"),
        (chapter_coverage, url, "no-preference"),
        (chapter_browsers, url, "no-preference"),
        (chapter_disk, url, "no-preference"),
    ):
        errors = []
        page = browser.new_page(viewport={"width": 1280, "height": 900}, reduced_motion=motion)
        page.set_default_timeout(20000)
        page.on("pageerror", lambda error: errors.append(str(error)))
        check(page, address)
        assert not errors, (check.__name__, errors)
        page.close()
        print(f"[ok] {check.__doc__.splitlines()[0]}")


def manual(page, url):
    page.goto(url + "#composition")
    page.evaluate("document.fonts.ready")
    missing = page.evaluate("""Array.from(document.querySelectorAll('link[rel=stylesheet]'))
                                .filter(link => !link.sheet || !link.sheet.cssRules.length)
                                .map(link => link.href)""")
    assert not missing, f"Missing stylesheet content: {missing}"
    expect(page.locator('meta[name=color-scheme]')).to_have_attribute("content", "dark")
    all_ready(page)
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
                chapter_code(browser, manual_url, slow_url)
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
