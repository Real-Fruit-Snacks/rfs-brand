/* Loads and runs the chapters' code after the first view. Until then a chapter reads as plain text,
   so the cover does not wait for all eight. The files are listed in the chapter-files template. */
(() => {
  "use strict";
  const pane = document.getElementById("page-scroll");
  const chapters = Array.from(document.querySelectorAll(".doc-section"));
  const files = Array.from(document.getElementById("chapter-files").content.children, (el) => {
    const url = el.getAttribute("src") || el.getAttribute("href");
    const script = el.matches("script");
    return {
      url, script, name: url.split("?")[0], chapters: el.dataset.chapter.split(" "),
      needs: el.dataset.needs ? el.dataset.needs.split(" ") : [],
      text: null, request: null, done: !script,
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
  const failed = new Set();
  let retryDelay = 2000;
  let open = 0;
  function request(file) {
    file.request ??= fetch(file.url)
      .then((response) => response.ok ? response.text() : Promise.reject(new Error("Cannot load " + file.url)))
      .then((text) => (file.text ??= text))
      .catch((error) => {
        file.request = null;
        throw error;
      });
    return file.request;
  }
  // The review checklist of chapter 08 comes with the scripts, so it prints and works offline too.
  (window.RFSManual ??= {}).readText = async (name) => {
    const file = files.find((item) => item.name === name);
    return file.text ?? request(file);
  };
  // Three at a time leaves room for what the reader asks for meanwhile.
  function download() {
    while (open < 3) {
      const file = inOrder((item) => item.text === null && !item.request && !failed.has(item));
      const image = file ? null : images.shift();
      if (!file && !image) return;
      open++;
      const wait = file ? request(file).then(soon, () => tryLater(file)) : new Promise((resolve) => {
        image.addEventListener("load", resolve, { once: true });
        image.addEventListener("error", resolve, { once: true });
        image.loading = "eager";
        if (image.complete) resolve();
      });
      wait.then(() => { open--; download(); });
    }
  }
  function retry() {
    failed.clear();
    download();
  }
  // Without this file its part of the chapter stays plain text. After about a minute only a new connection helps.
  function tryLater(file) {
    if (!failed.size && retryDelay < 60000) setTimeout(retry, retryDelay *= 2);
    failed.add(file);
  }

  // ---- Run, one script at a time ----
  // A script waits only for the ones in its data-needs, so one missing file does not stop the rest.
  const canRun = ({ text, done, needs }) => text !== null && !done &&
    needs.every((name) => files.find((file) => file.name === name).done);
  function run(file) {
    file.done = true;
    const script = document.createElement("script");
    script.textContent = file.text + "\n//# sourceURL=" + new URL(file.url, document.baseURI);
    // In the head or directly in the body it would make the browser check the style of the whole page.
    footer.append(script);
    script.remove();
    for (const { id, dataset } of chapters) {
      if (files.every((item) => item.done || !item.chapters.includes(id))) dataset.ready = "";
    }
  }

  // Scripts add controls and make a chapter taller. Keep what the reader is looking at where it is: the focused
  // control, else the section a link went to, else the end of the page, else the text nearest the middle.
  const TEXT = "h1, h2, h3, h4, h5, p, li, dt, dd, th, td, figcaption, summary, label, button, a, img";
  const parts = Array.from(document.querySelectorAll(".doc-section, .site-footer"));
  let atEnd = false;
  let owed = 0;
  let held = -1;
  function hold(change) {
    const view = pane.getBoundingClientRect();
    const middle = view.top + view.height / 2;
    const measure = (el) => ({ el, box: el.getBoundingClientRect() });
    const inView = ({ box }) => box.height && box.bottom > view.top && box.top < view.bottom;
    // The outline beside the chapters never moves, so it is not among these.
    const seen = parts.filter((el) => inView(measure(el)));
    const chosen = [document.activeElement, pane.querySelector(":target")]
      .filter((el) => seen.some((part) => part.contains(el))).map(measure)
      .filter((mark) => inView(mark) && mark.box.top >= view.top);
    const nearest = atEnd ? [] : seen.flatMap((el) => Array.from(el.querySelectorAll(TEXT), measure)).filter(inView)
      .sort((a, b) => Math.abs(a.box.top - middle) - Math.abs(b.box.top - middle));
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
    if (waiting || still) return;
    waiting = true;
    if (window.requestIdleCallback) requestIdleCallback(step, { timeout: 500 });
    else setTimeout(step, 30);
  }
  function step() {
    waiting = false;
    // Some browsers get here before the stylesheets. The load event calls again.
    if (still || getComputedStyle(pane).overflowY === "visible") return;
    const file = inOrder(canRun);
    if (file) {
      hold(() => run(file));
      soon();
      return;
    }
    // Some parts settle their height a moment after their script.
    if (atEnd) hold(() => {});
    pane.style.overflowAnchor = "";
  }
  // Not while the page moves. A change in height would end a smooth scroll early or move its destination.
  function pause(wait) {
    clearTimeout(still);
    still = setTimeout(() => {
      still = 0;
      next = chapterOnScreen();
      atEnd = pane.scrollTop > 0 && pane.scrollHeight - pane.clientHeight - pane.scrollTop < 2;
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
  // Most keys can scroll. Somebody who tabs along needs the next controls soon.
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
      try {
        ask.send();
        if (ask.status === 200) file.text = ask.responseText;
      } catch {}
    }
    download();
    hold(() => { for (let file; (file = files.find(canRun));) run(file); });
  });
})();
