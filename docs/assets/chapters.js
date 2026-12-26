/* Loads and runs the chapters' code after the first view. Until then a chapter reads as plain text,
   so the cover does not wait for all eight. The files are listed in the chapter-files template. */
(() => {
  "use strict";
  const pane = document.getElementById("page-scroll");
  const chapters = Array.from(document.querySelectorAll(".doc-section"));
  const files = Array.from(document.getElementById("chapter-files").content.children, (el) => {
    const url = el.getAttribute("src") || el.getAttribute("href");
    return {
      url, script: el.matches("script"), name: url.split("?")[0], chapters: el.dataset.chapter.split(" "),
      needs: el.dataset.needs ? el.dataset.needs.split(" ") : [],
      // null until the file is here, empty once it ran.
      text: null, asked: false, cache: "default",
    };
  });
  const footer = document.querySelector(".site-footer");
  const images = Array.from(document.querySelectorAll("img[data-ahead]"));
  const topOf = (el) => el.getBoundingClientRect().top;

  // The chapter the reader is going to comes first, then the others from first to last.
  let next = null;
  const inOrder = (test) => files.find((file) => file.chapters.includes(next) && test(file)) || files.find(test);
  const chapterOf = (hash) => {
    const target = hash.length > 1 && document.getElementById(hash.slice(1));
    return target ? target.closest(".doc-section")?.id || null : null;
  };
  const chapterOnScreen = () =>
    chapters.filter((el) => topOf(el) <= topOf(pane) + pane.clientHeight / 2).pop()?.id || null;

  // ---- Download ----
  const failed = [];
  let open = 0;
  async function request(file) {
    file.asked = true;
    open++;
    try {
      // A lost connection can leave a request without an answer.
      const response = await fetch(file.url, { cache: file.cache, signal: AbortSignal.timeout?.(30000) });
      // An empty answer is not the file. It would also count as one that ran.
      const text = response.ok ? await response.text() : "";
      if (!text) throw new Error("Cannot load " + file.url);
      // Printing can have brought the file meanwhile.
      file.text ??= text;
      soon();
    } catch {
      // The browser may have kept the bad answer.
      file.cache = "reload";
      failed.push(file);
    }
    open--;
    download();
  }
  // Three at a time leaves room for what the reader asks for meanwhile.
  function download() {
    for (let file; open < 3 && (file = inOrder(({ text, asked }) => text === null && !asked));) request(file);
    // Not earlier, because browsers do not try an image again.
    if (files.every(({ text }) => text !== null)) for (const image of images.splice(0)) image.loading = "eager";
  }
  // Without one of its files a part of a chapter stays plain text, so ask again whenever the page comes to rest.
  function retry() {
    for (const file of failed.splice(0)) file.asked = false;
    download();
  }

  // ---- Run, one file at a time ----
  // A file waits only for the ones in its data-needs, so one missing file does not stop the rest.
  const canRun = ({ text, needs }) => text && needs.every((name) => files.find((file) => file.name === name).text === "");
  function run(file) {
    const { text } = file;
    file.text = "";
    if (file.script) {
      const script = document.createElement("script");
      script.textContent = text + "\n//# sourceURL=" + new URL(file.url, document.baseURI);
      // In the head or directly in the body it would make the browser check the style of the whole page.
      footer.append(script);
      script.remove();
    } else dispatchEvent(new CustomEvent("rfs:checklist", { detail: text }));
    for (const { id, dataset } of chapters) {
      if (files.every((item) => item.text === "" || !item.chapters.includes(id))) dataset.ready = "";
    }
  }

  // Scripts add controls and make a chapter taller. Keep what the reader is looking at where it is: the focused
  // control, else the section a link went to while its start is in the upper half, else the end of the page, else the
  // text nearest the middle.
  const TEXT = "h1, h2, h3, h4, h5, p, li, dt, dd, th, td, figcaption, summary, label, button, a, img";
  const parts = Array.from(document.querySelectorAll(".doc-section, .site-footer"));
  let atEnd = false;
  let owed = 0;
  let held = -1;
  function hold(change) {
    // Zoomed in on a phone, the reader sees only a part of the pane.
    const zoom = window.visualViewport || { offsetTop: 0, height: Infinity };
    const pageBox = pane.getBoundingClientRect();
    const top = Math.max(pageBox.top, zoom.offsetTop);
    const bottom = Math.min(pageBox.bottom, zoom.offsetTop + zoom.height);
    const middle = (top + bottom) / 2;
    const measure = (el) => ({ el, box: el.getBoundingClientRect() });
    const inView = ({ box }) => box.height && box.bottom > top && box.top < bottom;
    // The outline beside the chapters never moves, so it is not among these.
    const seen = parts.filter((el) => inView(measure(el)));
    // A click on plain text gives the focus to the section around it, which is not a control.
    const chosen = [pane.querySelector(':focus:not([tabindex="-1"])'), pane.querySelector(":target")]
      .filter((el) => seen.some((part) => part.contains(el))).map(measure)
      .filter((mark) => inView(mark) && mark.box.top >= top && (mark.box.top <= middle || !mark.el.matches(":target")));
    const nearest = atEnd ? [] : seen.flatMap((el) => Array.from(el.querySelectorAll(TEXT), measure)).filter(inView)
      .sort((a, b) => Math.abs(a.box.top - middle) - Math.abs(b.box.top - middle));
    // Until the last script ran, or Safari corrects the same change once more.
    pane.style.overflowAnchor = "none";
    change();
    // A script can replace or hide the text that was nearest.
    const mark = [...chosen, ...nearest].find(({ el }) => el.isConnected && el.getClientRects().length);
    if (mark) {
      const moved = () => topOf(mark.el) - mark.box.top + owed;
      pane.scrollBy({ top: moved(), behavior: "instant" });
      // Some browsers scroll by whole pixels only. Add the rest to the next step.
      const rest = moved();
      owed = Math.abs(rest) < 1 ? rest : 0;
    } else if (atEnd) pane.scrollTo({ top: pane.scrollHeight, behavior: "instant" });
    held = pane.scrollTop;
  }

  let waiting = false;
  let still = 0;
  function soon() {
    if (waiting) return;
    waiting = true;
    if (window.requestIdleCallback) requestIdleCallback(step, { timeout: 500 });
    else setTimeout(step, 30);
  }
  function step() {
    waiting = false;
    // Safari can get here before the stylesheets. The load event calls again.
    if (still || getComputedStyle(pane).overflowY === "visible") return;
    const file = inOrder(canRun);
    if (file) {
      hold(() => run(file));
      soon();
      return;
    }
    pane.style.overflowAnchor = "";
    // Safari can go back to the address after every change in the page, until the window itself has to scroll.
    scrollTo(0, 1);
  }
  // Not while the page moves. A change in height would end a smooth scroll early or move its destination.
  function pause(wait) {
    clearTimeout(still);
    still = setTimeout(() => {
      still = 0;
      next = chapterOnScreen();
      atEnd = pane.scrollTop > 0 && pane.scrollHeight - pane.clientHeight - pane.scrollTop < 2;
      retry();
      soon();
    }, wait);
  }

  if (location.protocol === "file:") {
    // Browsers do not let a page opened from disk fetch its neighbors.
    for (const { url } of files.filter(({ script }) => script)) {
      const script = document.createElement("script");
      script.async = false;
      script.src = url;
      document.head.append(script);
    }
    for (const { dataset } of chapters) dataset.ready = "";
    // They run after the browser went to the section in the address and make the page above it taller.
    addEventListener("load", () => pane.querySelector(":target")?.scrollIntoView({ block: "start", behavior: "instant" }));
    return;
  }

  function follow(hash) {
    next = chapterOf(hash) || next;
    pause(500);
  }
  for (const type of ["pointerdown", "click"]) {
    addEventListener(type, (event) => {
      const link = event.target.closest?.('a[href^="#"]');
      if (link) follow(link.hash);
    }, { capture: true, passive: true });
  }
  addEventListener("hashchange", () => follow(location.hash));
  addEventListener("keydown", ({ key }) => { if (key !== "Tab") pause(500); }, { capture: true, passive: true });
  // A busy computer leaves long gaps between two scroll events, so wait for the event that ends the scroll.
  // Browsers without it get a longer pause.
  const wait = "onscrollend" in window ? 3000 : 500;
  pane.addEventListener("scroll", () => { if (pane.scrollTop !== held) pause(wait); }, { passive: true });
  pane.addEventListener("scrollend", () => { if (still) pause(150); });

  // The first scroll, tap or key press starts the download. A quiet page does it after ten seconds.
  // From then on every chapter works without a connection, and find in page reaches all of it.
  for (const type of ["pointerdown", "keydown", "scroll"]) {
    addEventListener(type, download, { capture: true, once: true, passive: true });
  }
  addEventListener("load", () => {
    soon();
    setTimeout(download, 10000);
  });
  addEventListener("online", retry);
  next = chapterOf(location.hash);
  if (next) download();

  // Printing covers the whole manual and does not wait for a promise.
  addEventListener("beforeprint", () => {
    for (const file of files.filter(({ text }) => text === null)) {
      const ask = new XMLHttpRequest();
      ask.open("GET", file.url, false);
      if (file.cache === "reload") ask.setRequestHeader("Cache-Control", "no-cache");
      try {
        ask.send();
        if (ask.status === 200) file.text = ask.responseText || null;
      } catch {}
      if (file.text === null) file.cache = "reload";
    }
    download();
    hold(() => { for (let file; (file = files.find(canRun));) run(file); });
    soon();
  });
})();
