(() => {
  "use strict";

  const root = document.documentElement;
  const metaScheme = document.querySelector('meta[name="color-scheme"]');
  const $$ = (sel, el = document) => Array.from(el.querySelectorAll(sel));

  // ---- 1. Two-state Theme Switch (Dark LX 263 default; Light LX 512 opt-in) ----
  const renderedScheme = () => (metaScheme && metaScheme.content === "light" ? "light" : "dark");

  const syncThemeUI = () => {
    const mode = renderedScheme();
    const isLight = mode === "light";
    $$("[data-theme-toggle]").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(isLight));
    });
    $$("[data-next-theme]").forEach((el) => {
      el.textContent = isLight ? "LX 263 Dark" : "LX 512 Light";
    });
    $$('meta[name="theme-color"]').forEach((m) => {
      m.content = isLight ? "#f5f7f9" : "#050507";
    });
  };

  const toggleTheme = (triggerEl, evt) => {
    const target = renderedScheme() === "dark" ? "light" : "dark";
    const apply = () => {
      try {
        if (target === "dark") {
          localStorage.removeItem("rfs-theme");
          localStorage.removeItem("color-scheme");
        } else {
          localStorage.setItem("rfs-theme", "light");
          localStorage.setItem("color-scheme", "light");
        }
      } catch {}
      if (metaScheme) metaScheme.content = target;
      syncThemeUI();
    };
    if (matchMedia("(prefers-reduced-motion: reduce)").matches || !document.startViewTransition || !triggerEl) {
      apply();
      return;
    }
    const r = triggerEl.getBoundingClientRect();
    const x = evt && evt.clientX ? evt.clientX : r.left + r.width / 2;
    const y = evt && evt.clientY ? evt.clientY : r.top + r.height / 2;
    const end = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    // Set CSS custom properties synchronously BEFORE startViewTransition so @keyframes rfs-vt-circle runs reliably on frame 0
    root.style.setProperty("--vt-x", `${x.toFixed(1)}px`);
    root.style.setProperty("--vt-y", `${y.toFixed(1)}px`);
    root.style.setProperty("--vt-r", `${end.toFixed(1)}px`);
    const transition = document.startViewTransition(apply);
    // A viewport resize can cancel the animation after the theme has changed.
    transition.ready.catch(error => {
      if (error.name !== "InvalidStateError" && error.name !== "AbortError") throw error;
    });
  };

  $$("[data-theme-toggle]").forEach((btn) => {
    btn.hidden = false;
    btn.addEventListener("click", (evt) => toggleTheme(btn, evt));
  });
  addEventListener("storage", (e) => {
    if ((e.key !== "rfs-theme" && e.key !== "color-scheme") || !metaScheme) return;
    metaScheme.content = e.newValue === "light" ? "light" : "dark";
    syncThemeUI();
  });
  syncThemeUI();

  // ---- 2. Scrollspy & Immediate Keyboard Scroll inside App-Shell (.page-scroll) ----
  const pageScroll = document.getElementById("page-scroll");
  if (pageScroll) {
    // Guard against legacy browsers scrolling the root viewport on #hash fragment jumps
    const clampRoot = () => {
      if (window.scrollX !== 0 || window.scrollY !== 0) window.scrollTo(0, 0);
    };
    window.addEventListener("scroll", clampRoot, { passive: true });
    window.addEventListener("hashchange", () => requestAnimationFrame(clampRoot));

    const SCROLL_KEYS = new Set(["ArrowDown", "ArrowUp", "PageDown", "PageUp", "Home", "End", " "]);
    document.addEventListener("keydown", (e) => {
      if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || !SCROLL_KEYS.has(e.key)) return;
      if (document.activeElement === document.body || document.activeElement === document.documentElement) {
        pageScroll.focus({ preventScroll: true });
      }
    });
  }
  const outline = document.querySelector(".outline");
  const wide = matchMedia("(min-width: 76em)");
  const setOutline = () => { outline.open = wide.matches; };
  setOutline();
  wide.addEventListener("change", setOutline);
  outline.addEventListener("click", (event) => {
    if (!wide.matches && event.target.closest("a")) outline.open = false;
  });

  // Follow the reading position even when the chapter menu is collapsed.
  // Some subheadings sit inside other targets (e.g. loaders within controls).
  const entries = $$(".toc-rail-nav a").map((link) => ({
    link,
    target: document.getElementById(link.hash.slice(1)),
    group: link.closest(".toc-group"),
  }));
  // Reveal a deep destination on explicit navigation only. Reading and
  // scrolling never expand, collapse or scroll the outline.
  let active;
  const rail = outline.querySelector(".toc-rail-nav");
  // A link to a specific preview belongs to the surrounding manual section.
  const destination = () => document.getElementById(location.hash.slice(1));
  const revealDestination = (event) => {
    if (!wide.matches || !outline.open) return;
    const section = destination()?.closest(".sub-block, .doc-section");
    const entry = event.type === "toggle" && active
      ? active : entries.find(({ target }) => target === section);
    if (!entry) {
      if (!location.hash || location.hash === "#top") rail.scrollTop = 0;
      return;
    }
    const bounds = rail.getBoundingClientRect();
    const item = entry.link.getBoundingClientRect();
    if (item.top < bounds.top || item.bottom > bounds.bottom) {
      const chapter = entry.group.getBoundingClientRect();
      rail.scrollTop += (chapter.height < bounds.height ? chapter.top : item.top) - bounds.top - 12;
    }
  };
  window.addEventListener("hashchange", revealDestination);
  window.addEventListener("pageshow", revealDestination);
  outline.addEventListener("toggle", revealDestination);

  // Match the content column on platforms that reserve space for a scrollbar.
  new ResizeObserver(() => {
    const gutter = pageScroll.offsetWidth - pageScroll.clientWidth;
    document.documentElement.style.setProperty("--page-gutter", gutter + "px");
  }).observe(pageScroll);

  const navLinks = $$(".section-nav a");
  const syncOutline = () => {
    const edge = pageScroll.getBoundingClientRect().top + Math.min(pageScroll.clientHeight / 4, 96);
    const atEnd = pageScroll.scrollTop > 0 &&
      pageScroll.scrollHeight - pageScroll.clientHeight - pageScroll.scrollTop < 2;
    const current = atEnd ? entries.at(-1)
      : entries.findLast(({ target }) => target.getBoundingClientRect().top <= edge);
    if (active === current) return;
    active?.link.removeAttribute("aria-current");
    active?.group.classList.remove("in-view");
    active = current;
    active?.link.setAttribute("aria-current", "location");
    active?.group.classList.add("in-view");
    const chapter = active?.group.querySelector(".toc-ch").hash || "#top";
    navLinks.forEach((link) => {
      if (link.hash === chapter) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  };
  pageScroll.addEventListener("scroll", syncOutline, { passive: true });
  // Recheck the final position after a smooth jump or a preview changes height.
  pageScroll.addEventListener("scrollend", syncOutline);
  new ResizeObserver(syncOutline).observe(document.querySelector(".manual-content"));
  window.addEventListener("resize", syncOutline);
  // Mark the overview before the first section reaches the reading edge.
  navLinks[0].setAttribute("aria-current", "location");
  syncOutline();

  // Compact chapter navigation and local search share the manual's anchors.
  const menu = document.querySelector(".menu-toggle");
  const headerTools = document.querySelector(".header-tools");
  const chapterNav = document.getElementById("chapters");
  const compact = matchMedia("(max-width: 72em)");
  const setMenu = (open) => menu.setAttribute("aria-expanded", String(open));
  menu.hidden = false;
  // Keep natural tab order and the menu directly before its links at both widths.
  function arrangeHeader() {
    const active = document.activeElement;
    if (compact.matches) menu.before(headerTools);
    else if (chapterNav.nextElementSibling !== headerTools) chapterNav.after(headerTools);
    setMenu(compact.matches && chapterNav.contains(active));
    if (headerTools.contains(active)) active.focus({ preventScroll: true });
    if (!compact.matches && active === menu) navLinks[0].focus({ preventScroll: true });
  }
  arrangeHeader();
  compact.addEventListener("change", arrangeHeader);
  menu.addEventListener("click", () => setMenu(menu.getAttribute("aria-expanded") !== "true"));
  document.addEventListener("click", (event) => {
    if (!menu.contains(event.target)) setMenu(false);
  });
  document.addEventListener("focusin", (event) => {
    if (!event.target.closest(".menu-toggle, .section-nav")) setMenu(false);
  });

  const search = document.getElementById("manual-search");
  const searchButton = document.querySelector(".search-trigger");
  const query = search.querySelector("input");
  const results = search.querySelector(".search-results");
  const resultStatus = search.querySelector(".search-status");
  function searchEntry(chapter, title, target, headings = []) {
    const aliases = target.dataset.aliases?.split("|") || [];
    const task = target.dataset.task;
    const terms = [title, target.id, target.dataset.keywords, task, ...aliases, ...headings].join(" ").toLowerCase();
    return { chapter, title, href: "#" + target.id, terms, aliases, task };
  }
  const searchEntries = entries.flatMap(({ link, target, group }) => {
    const chapter = group.querySelector(".toc-n").textContent;
    const title = link.textContent.trim().replace(/^\d+\s+/, "");
    const headings = $$("h2, h3, h4", target).filter((heading) =>
      heading.closest(".sub-block, .doc-section") === target
    );
    const previews = $$("[data-search-title]", target)
      .filter(el => el.closest(".sub-block, .doc-section") === target)
      .map(el => searchEntry(chapter, el.dataset.searchTitle, el));
    return [searchEntry(chapter, title, target, headings.map(h => h.textContent)), ...previews];
  });

  const updateResults = () => {
    const phrase = query.value.trim().toLowerCase().replace(/\s+/g, " ");
    const words = phrase.split(/\s+/);
    const rank = ({ title, aliases }) => {
      if (!phrase) return 0;
      if (title.toLowerCase() === phrase || aliases.includes(phrase)) return 3;
      if (title.toLowerCase().startsWith(phrase) || aliases.some(alias => alias.startsWith(phrase))) return 2;
      return Number(title.toLowerCase().includes(phrase));
    };
    const matches = searchEntries
      .filter(({ terms }) => words.every((word) => terms.includes(word)))
      .sort((a, b) => rank(b) - rank(a));
    resultStatus.textContent = matches.length
      ? "[i] " + matches.length + (matches.length === 1 ? " section" : " sections")
      : "[!] No matches. Try a chapter name or a shorter term.";
    results.replaceChildren(...matches.map(({ chapter, title, href, task }) => {
      const link = document.createElement("a");
      const number = document.createElement("span");
      number.textContent = chapter;
      link.href = href;
      const label = document.createElement("div");
      label.textContent = title;
      if (task && phrase) {
        const detail = document.createElement("small");
        detail.textContent = task;
        label.append(detail);
      }
      link.append(number, label);
      return link;
    }));
    results.scrollTop = 0;
  };

  const openSearch = () => {
    query.value = "";
    updateResults();
    search.showModal();
  };
  searchButton.hidden = false;
  search.addEventListener("close", () => { search.returnValue = ""; });
  searchButton.addEventListener("click", openSearch);
  query.addEventListener("input", updateResults);
  results.addEventListener("click", (event) => {
    if (event.target.closest("a")) search.close();
  });
  search.addEventListener("keydown", (event) => {
    if (event.isComposing) return;
    // Search fields can consume Escape to clear their text before the
    // dialog sees it. Always dismiss in one step, even with a query.
    if (event.key === "Escape") {
      event.preventDefault();
      event.stopPropagation();
      search.close();
      return;
    }
    if (event.target === query && event.key === "Enter") results.firstElementChild?.click();
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      if (event.target !== query && !results.contains(event.target)) return;
      event.preventDefault();
      if (event.key === "ArrowDown") {
        (event.target === query ? results.firstElementChild : event.target.nextElementSibling)?.focus();
      } else {
        (event.target.previousElementSibling?.closest("a") || query).focus();
      }
    }
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
      setMenu(false);
      menu.focus();
    }
    if (event.key !== "/" || event.defaultPrevented || event.metaKey || event.ctrlKey || event.altKey) return;
    if (document.querySelector("dialog[open]") || event.target.closest("input, textarea, select, [contenteditable]")) return;
    event.preventDefault();
    // The dialog restores focus to its opener. A collapsed chapter link is hidden.
    if (compact.matches && chapterNav.contains(document.activeElement)) {
      menu.focus({ preventScroll: true });
    }
    setMenu(false);
    openSearch();
  });

  // Shared code previews and copy feedback for the type and icon chapters.
  const copyIcon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const use = document.createElementNS(copyIcon.namespaceURI, "use");
  use.setAttribute("href", "assets/rfs-icons.svg#rfs-i-copy");
  copyIcon.setAttribute("class", "rfs-icon rfs-icon-sm");
  copyIcon.setAttribute("aria-hidden", "true");
  copyIcon.append(use);

  function copyButton(role, getText, format = "CSS", editor = null) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "type-copy";
    const caption = "Copy " + format;
    button.setAttribute("aria-label", caption + " for " + role);
    const host = document.createElement("span");
    host.setAttribute("role", "status");
    host.textContent = caption;
    const label = window.RFS.reserveLabel(host, "[ok] Copied", "[x] Failed");
    button.append(copyIcon.cloneNode(true), host);
    let timer;
    function clearFeedback() {
      clearTimeout(timer);
      if (!button.dataset.result) return;
      delete button.dataset.result;
      label.textContent = caption;
    }
    editor?.addEventListener("input", clearFeedback);
    button.addEventListener("click", async () => {
      const text = getText();
      try {
        await navigator.clipboard.writeText(text);
        if (text !== getText()) return;
        button.dataset.result = "ok";
        label.textContent = "[ok] Copied";
      } catch {
        button.dataset.result = "fail";
        label.textContent = "[x] Failed";
      }
      clearTimeout(timer);
      timer = setTimeout(clearFeedback, 1800);
    });
    return button;
  }

  function showMarkup(output, source) {
    const highlighted = document.createDocumentFragment();
    let offset = 0;
    for (const match of source.matchAll(/(<\/?[\w-]+|>)|([\w-]+)(?==")|("[^"]*")/g)) {
      const token = document.createElement("span");
      token.className = "rfs-tok-" + (match[1] ? "kw" : match[2] ? "fn" : "str");
      token.textContent = match[0];
      highlighted.append(source.slice(offset, match.index), token);
      offset = match.index + match[0].length;
    }
    highlighted.append(source.slice(offset));
    output.replaceChildren(highlighted);
  }

  // Keep the visible sample and the clipboard in sync.
  function codeSample(id, name, format = "HTML", render = showMarkup) {
    const output = document.getElementById(id);
    const box = output.closest(".rfs-code-card");
    const copy = copyButton(name, () => output.textContent, format, box);
    box.querySelector(".rfs-code-head").append(copy);
    return source => {
      if (output.textContent === source) return;
      box.dispatchEvent(new Event("input"));
      render(output, source);
      output.parentElement.scrollTop = 0;
    };
  }

  function status(el, state, message) {
    el.dataset.state = state;
    el.textContent = "[" + state + "] " + message;
  }

  function showStyles(output, text) {
    const tokens = /(--[\w-]+|@[\w-]+)|([a-z-]+)(?=\s*[:(])|(#[\da-f]{3,8}|\b\d+(?:\.\d+)?(?:ms|px|%)?)|(\.[\w-]+)/gi;
    const fragment = document.createDocumentFragment();
    let end = 0;
    for (const item of text.matchAll(tokens)) {
      const span = document.createElement("span");
      span.className = "rfs-tok-" + (item[1] ? "kw" : item[2] ? "fn" : "str");
      span.textContent = item[0];
      fragment.append(text.slice(end, item.index), span);
      end = item.index + item[0].length;
    }
    fragment.append(text.slice(end));
    output.replaceChildren(fragment);
  }

  // Both the naming editor and the form example judge the same public slug.
  const nameChecks = [
    [slug => !slug.trim(), "Enter a repository name."],
    [slug => !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug), "Use lowercase letters, digits and single hyphens."],
    [slug => slug.startsWith("my-") || slug.endsWith("-tool"), "Drop the my- prefix or -tool suffix."],
    [slug => {
      const words = slug.split("-").length;
      return words < 2 || words > 3 || !/[a-z]/.test(slug);
    }, "Use two or three words with at least one letter."],
  ];
  const nameMessages = nameChecks.map(([, message]) => message);
  function nameIssue(slug) {
    return nameChecks.find(([matches]) => matches(slug))?.[1] || "";
  }
  window.RFSManual = { copyButton, showMarkup, codeSample, status, showStyles, nameIssue, nameMessages };

  // ---- 3. Copy Buttons via Invoker Commands (--copy) + Fallback ----
  const globalStatus = document.getElementById("copy-status");
  const copyTimers = new WeakMap();
  let lastAnnouncement = "";

  const reportCopy = (btn, ok) => {
    const tip = btn.nextElementSibling;
    clearTimeout(copyTimers.get(btn));
    btn.removeAttribute("data-copied");
    btn.removeAttribute("data-failed");
    let msg = ok ? "Copied" : "Copy failed";
    if (msg === lastAnnouncement) msg += "\u00A0";
    lastAnnouncement = msg;
    if (tip) tip.textContent = "";
    void btn.offsetWidth;
    btn.setAttribute(ok ? "data-copied" : "data-failed", "");
    if (tip) requestAnimationFrame(() => (tip.textContent = msg));
    copyTimers.set(
      btn,
      setTimeout(() => {
        btn.removeAttribute("data-copied");
        btn.removeAttribute("data-failed");
        if (tip) tip.textContent = "";
      }, 1900)
    );
  };

  const runCopy = async (btn, target) => {
    if (!target) return;
    const text = target.matches("input, textarea") ? target.value : target.innerText.trim();
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text);
      reportCopy(btn, true);
    } catch {
      reportCopy(btn, false);
    }
  };

  if ("CommandEvent" in window) {
    document.addEventListener(
      "command",
      (event) => {
        if (event.command === "--copy") runCopy(event.source, event.target);
      },
      true
    );
  } else {
    document.addEventListener("click", (event) => {
      if (event.defaultPrevented) return;
      const btn = event.target.closest('button[command="--copy"]');
      if (!btn) return;
      const target = document.getElementById(btn.getAttribute("commandfor"));
      runCopy(btn, target);
    });
  }

  // ---- 8. §13 System Standards Interactive Specimens ----
  // 8c. Native <progress> determinate stepper
  const stepProgBtn = document.getElementById("step-progress-btn");
  const detProg = document.getElementById("std-prog-det");
  const detVal = document.getElementById("std-prog-val");
  if (stepProgBtn && detProg) {
    const label = window.RFS.reserveLabel(stepProgBtn, "Start again");
    stepProgBtn.addEventListener("click", () => {
      const cur = Number(detProg.value) || 0;
      const next = cur >= 100 ? 0 : Math.min(100, cur + 25);
      detProg.value = next;
      label.textContent = next === 100 ? "Start again" : "Advance 25%";
      if (detVal) detVal.textContent = String(next);
    });
  }

  // ---- 9. §13E Branded Native <dialog> Confirmation Controller & Fallbacks ----
  // Feature-detected Invoker Commands fallback for show-modal / close (zero external CDN)
  if (!("commandForElement" in HTMLButtonElement.prototype)) {
    document.addEventListener("click", (event) => {
      if (event.defaultPrevented) return;
      const btn = event.target.closest('button[command="show-modal"], button[command="close"]');
      if (!btn) return;
      const dlg = document.getElementById(btn.getAttribute("commandfor"));
      if (!(dlg instanceof HTMLDialogElement)) return;
      if (btn.getAttribute("command") === "show-modal" && !dlg.open) dlg.showModal();
      else if (btn.getAttribute("command") === "close" && dlg.open) dlg.close();
    });
  }

  // Detect true discrete display transition support (guards Firefox bug 1882408)
  let supportsDisplayTransition;
  const canTransitionDisplay = () => {
    if (supportsDisplayTransition !== undefined) return supportsDisplayTransition;
    if (!window.CSS?.supports?.("transition-behavior", "allow-discrete") || !document.body) {
      return false;
    }
    const probe = document.createElement("div");
    probe.style.cssText = "transition: display 1s allow-discrete !important; display: block;";
    document.body.appendChild(probe);
    getComputedStyle(probe).display;
    probe.style.display = "none";
    supportsDisplayTransition = getComputedStyle(probe).display === "block";
    probe.remove();
    return supportsDisplayTransition;
  };
  const supportsTopLayerExit = () =>
    Boolean(window.CSS?.supports?.("overlay", "auto") && canTransitionDisplay());

  const closeTopLayer = async (dlg, returnVal) => {
    if (!supportsTopLayerExit()) {
      dlg.setAttribute("data-closing", "");
      const anims = dlg.getAnimations({ subtree: true });
      if (anims.length > 0) {
        await Promise.race([
          Promise.allSettled(anims.map((a) => a.finished)),
          new Promise((r) => setTimeout(r, 1000)),
        ]);
      }
      if (!dlg.hasAttribute("data-closing")) return;
      dlg.removeAttribute("data-closing");
    }
    dlg.close(returnVal);
  };

  // Fallback light-dismiss when closedby="any" is unsupported (press AND release outside rect)
  if (!("closedBy" in HTMLDialogElement.prototype)) {
    const isOutside = (e, dlg) => {
      const r = dlg.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    $$('dialog[closedby="any"]').forEach((dlg) => {
      let pressedOut = false;
      dlg.addEventListener("pointerdown", (e) => {
        pressedOut = isOutside(e, dlg);
      });
      dlg.addEventListener("pointerup", (e) => {
        if (pressedOut && isOutside(e, dlg)) closeTopLayer(dlg, "");
      });
    });
  }

  const delDialog = document.getElementById("rfs-confirm-delete-demo");
  const delItem = document.getElementById("confirm-demo-item");
  const delTrigger = document.getElementById("confirm-demo-trigger");
  const delReset = document.getElementById("confirm-demo-reset");
  const delStatus = document.getElementById("confirm-demo-status");

  if (delDialog) {
    if (!supportsTopLayerExit()) {
      delDialog.addEventListener("cancel", (e) => {
        e.preventDefault();
        closeTopLayer(delDialog, "");
      });
    }
    delDialog.addEventListener("close", () => {
      const action = delDialog.returnValue;
      // Reset returnValue immediately so stale choices never leak on subsequent Esc dismiss
      delDialog.returnValue = "";
      if (action === "delete") {
        if (delItem) delItem.classList.add("is-deleted");
        if (delTrigger) delTrigger.hidden = true;
        if (delReset) {
          delReset.hidden = false;
          document.querySelector('[name="feedback-type"][value="confirm"]').click();
          delReset.focus();
        }
        document.querySelector('[data-menu-action="delete"]').disabled = true;
        if (delStatus) {
          delStatus.innerHTML =
            '<span class="rfs-badge b-ok"><span class="k">[ok]</span> Sample removed</span>';
        }
      } else {
        if (delStatus) {
          delStatus.innerHTML =
            '<span class="rfs-badge b-steel"><span class="k">[i]</span> Sample kept</span>';
        }
      }
    });
  }

  if (delReset) {
    delReset.addEventListener("click", () => {
      if (delItem) delItem.classList.remove("is-deleted");
      if (delTrigger) delTrigger.hidden = false;
      delReset.hidden = true;
      document.querySelector('[data-menu-action="delete"]').disabled = false;
      delTrigger.focus();
      if (delStatus) {
        delStatus.innerHTML =
          '<span class="rfs-badge b-steel"><span class="k">[i]</span> Sample restored</span>';
      }
    });
  }

  // ---- 10. Tier 2 Primitives: Switch fallback, Toasts, Action Panel, Tooltips & Tabs ----
  // 10a. Native <input type="checkbox" switch> progressive fallback (zero CDN)
  if (!("switch" in HTMLInputElement.prototype)) {
    $$('input[type="checkbox"][switch]').forEach((el) => {
      el.setAttribute("role", "switch");
      el.setAttribute("data-switch-fallback", "");
    });
  }

  // Demo notices belong to this example, even when visitors navigate away.
  const toastStack = document.getElementById("rfs-toast-stack");
  let lastToastTrigger = null;
  const TOAST_PRESETS = {
    clipboard: { cls: "is-fail", tone: "b-fail", tag: "[x]", msg: "Could not copy the URL." },
    ok:     { cls: "is-ok",   tone: "b-ok",    tag: "[ok]", msg: "Preview saved to the sample folder." },
    warn:   { cls: "is-warn", tone: "b-warn",  tag: "[!]",  msg: "One file was skipped. Check the file type." },
    fail:   { cls: "is-fail", tone: "b-fail",  tag: "[x]",  msg: "Export failed. Choose a writable folder." },
    info:   { cls: "is-info", tone: "b-steel", tag: "[i]",  msg: "The original artwork stays on this device." },
    copy:   { cls: "is-ok",   tone: "b-ok",    tag: "[ok]", msg: "Repository URL copied." },
    export: { cls: "is-info", tone: "b-steel", tag: "[i]",  msg: "Cover download requested." },
  };

  const announceToast = (text) => {
    if (typeof document.ariaNotify === "function") {
      try {
        document.ariaNotify(text);
        return;
      } catch {}
    }
    if (globalStatus) {
      let msg = text;
      if (msg === lastAnnouncement) msg += "\u00A0";
      lastAnnouncement = msg;
      globalStatus.textContent = msg;
    }
  };

  const showToast = (kind, triggerEl) => {
    if (!toastStack || toastStack.closest("[hidden]") || document.querySelector("dialog[open]")) return;
    const cfg = TOAST_PRESETS[kind] || TOAST_PRESETS.ok;
    if (triggerEl) lastToastTrigger = triggerEl;

    const item = document.createElement("div");
    item.className = `rfs-toast ${cfg.cls}`;
    item.dataset.notice = kind;
    item.innerHTML =
      `<span class="notice-text">` +
      `<span class="rfs-badge ${cfg.tone}"><span class="k">${cfg.tag}</span></span>` +
      `<span>${cfg.msg}</span></span>` +
      `<button type="button" class="rfs-toast-close" aria-label="Dismiss notification. ${cfg.msg}">` +
      `<svg class="rfs-icon rfs-icon-sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12"/><path d="M18 6L6 18"/></svg>` +
      `</button>`;

    const dismiss = () => {
      const hadFocus = item.contains(document.activeElement);
      const next = item.nextElementSibling || item.previousElementSibling;
      item.remove();
      if (hadFocus) {
        const targetBtn = next ? next.querySelector(".rfs-toast-close") : lastToastTrigger;
        if (targetBtn && typeof targetBtn.focus === "function") targetBtn.focus();
      }
    };

    item.querySelector(".rfs-toast-close").addEventListener("click", dismiss);
    // Replaying one example must not push an undismissed error off the stack.
    toastStack.querySelector('[data-notice="' + kind + '"]')?.remove();
    toastStack.appendChild(item);
    toastStack.scrollTop = toastStack.scrollHeight;
    announceToast(`${cfg.tag} ${cfg.msg}`);
  };

  toastStack?.closest("[data-message]").addEventListener("keydown", event => {
    if (event.key !== "Escape" || !toastStack.childElementCount || event.defaultPrevented) return;
    if ("showPopover" in HTMLElement.prototype && event.currentTarget.querySelector(":popover-open")) return;
    event.preventDefault();
    const restore = toastStack.contains(document.activeElement);
    toastStack.replaceChildren();
    if (restore) lastToastTrigger?.focus();
    announceToast("Notifications dismissed.");
  });

  $$("[data-demo-toast]").forEach((btn) => {
    btn.addEventListener("click", () => showToast(btn.dataset.demoToast, btn));
  });

  // 10b2. Interactive KV Metadata <-> Skeleton Loader Toggle
  const skelToggleBtn = document.getElementById("toggle-kv-skeleton");
  const skelCard = document.getElementById("kv-skeleton-card");
  const skelLoaded = document.getElementById("kv-loaded-list");
  const skelRows = document.getElementById("kv-skeleton-list");
  if (skelToggleBtn && skelLoaded && skelRows) {
    const label = window.RFS.reserveLabel(skelToggleBtn, "Show details");
    skelToggleBtn.addEventListener("click", () => {
      const loading = skelToggleBtn.getAttribute("aria-pressed") !== "true";
      skelToggleBtn.setAttribute("aria-pressed", String(loading));
      label.textContent = loading ? "Show details" : "Show loading";
      skelLoaded.hidden = loading;
      skelRows.hidden = !loading;
      if (skelCard) skelCard.dataset.loading = String(loading);
    });
  }

  // 10c. Anchored Popover Action Panel items
  const actionPanel = document.getElementById("demo-action-panel");
  if (actionPanel) {
    $$("[data-menu-action]", actionPanel).forEach((item) => {
      item.addEventListener("click", async () => {
        const act = item.dataset.menuAction;
        const trigger = document.querySelector('[popovertarget="demo-action-panel"]');
        actionPanel.hidePopover();
        if (act === "delete") {
          delDialog.showModal();
        } else if (act === "copy") {
          try {
            await navigator.clipboard.writeText("https://github.com/Real-Fruit-Snacks/rfs-brand");
            showToast("copy", trigger);
          } catch {
            showToast("clipboard", trigger);
          }
        } else if (act === "export") {
          const a = document.createElement("a");
          a.href = "assets/cover-dark.png?v=3.3.2";
          a.download = "cover-dark.png";
          a.click();
          showToast("export", trigger);
        }
      });
    });
  }

  // 10d. Interest-triggered Tooltip / Toggletip ARIA upfront wiring + Safari hint->auto fallback
  const hintProbe = document.createElement("div");
  if ("popover" in hintProbe) {
    hintProbe.popover = "hint";
    if (hintProbe.popover !== "hint") {
      document.addEventListener(
        "beforetoggle",
        (ev) => {
          const t = ev.target;
          if (
            ev.newState === "open" &&
            t instanceof HTMLElement &&
            t.getAttribute("popover") === "hint" &&
            t.id &&
            document.querySelector(`[popovertarget="${CSS.escape(t.id)}"]`)
          ) {
            t.popover = "auto";
          }
        },
        true
      );
    }
  }
  const ownedHintTriggers = new Map();
  $$("[interestfor]").forEach((trigger) => {
    const id = trigger.getAttribute("interestfor");
    const tip = id ? document.getElementById(id) : null;
    if (!tip || tip.getAttribute("popover") !== "hint") return;
    if (!tip.hasAttribute("role")) tip.setAttribute("role", "tooltip");
    const isToggletip = trigger.getAttribute("popovertarget") === id;
    if (isToggletip) {
      if (!trigger.hasAttribute("aria-expanded")) {
        trigger.setAttribute("aria-expanded", String(tip.matches(":popover-open")));
        ownedHintTriggers.set(trigger, id);
      }
    } else if (!trigger.hasAttribute("aria-describedby")) {
      trigger.setAttribute("aria-describedby", id);
    }
  });
  document.addEventListener(
    "toggle",
    (ev) => {
      const t = ev.target;
      if (!(t instanceof HTMLElement) || !t.id) return;
      const open = ev.newState === "open";
      ownedHintTriggers.forEach((id, trigger) => {
        if (id === t.id) trigger.setAttribute("aria-expanded", String(open));
      });
    },
    true
  );

  // 10e. Native/TUI Drop-in Tabs controller
  const ntTabsRoot = document.getElementById("native-tui-tabs");
  if (ntTabsRoot) {
    const tablist = ntTabsRoot.querySelector('[role="tablist"]');
    const tabs = $$('[role="tab"]', tablist);
    const panels = $$('[role="tabpanel"]', ntTabsRoot);
    const selectNtTab = (targetTab, moveFocus = false) => {
      const idx = tabs.indexOf(targetTab);
      if (idx < 0) return;
      tabs.forEach((tab, i) => {
        const active = i === idx;
        tab.setAttribute("aria-selected", String(active));
        tab.tabIndex = active ? 0 : -1;
      });
      panels.forEach((panel, i) => {
        panel.hidden = i !== idx;
      });
      if (moveFocus) targetTab.focus();
    };
    tabs.forEach((tab) => tab.addEventListener("click", () => selectNtTab(tab)));
    panels.forEach((panel, i) => panel.addEventListener("beforematch", () => selectNtTab(tabs[i])));
    tablist.addEventListener("keydown", (e) => {
      const cur = tabs.indexOf(document.activeElement);
      if (cur < 0) return;
      let next = -1;
      if (e.key === "ArrowRight") next = (cur + 1) % tabs.length;
      else if (e.key === "ArrowLeft") next = (cur - 1 + tabs.length) % tabs.length;
      else if (e.key === "Home") next = 0;
      else if (e.key === "End") next = tabs.length - 1;
      if (next >= 0) {
        e.preventDefault();
        selectNtTab(tabs[next], true);
      }
    });
  }

  // ---- 11. Chapter code ----
  // A chapter reads as plain text until its scripts run. Run them just before the reader
  // arrives, so the first view does not pay for all eight chapters.
  const sections = $$(".doc-section");
  const files = $$("[data-chapter]", document.getElementById("chapter-files").content).map((el) => ({
    url: el.getAttribute("src") || el.getAttribute("href"),
    chapters: el.dataset.chapter.split(" "),
    script: el.matches("script"),
    text: null, loading: null, done: false,
  }));
  const scriptsOf = (section) => files.filter(({ script, chapters }) => script && chapters.includes(section.id));
  const isReady = (section) => section.hasAttribute("data-ready");
  const isDownloaded = (section) => scriptsOf(section).every(({ text }) => text !== null);
  const topOf = (el) => el.getBoundingClientRect().top;
  // The chapter in the middle of the window, or the whole page on the cover.
  const reading = () => sections.findLast((section) =>
    topOf(section) <= topOf(pageScroll) + pageScroll.clientHeight / 2) || document.getElementById("top");

  function download(file) {
    file.loading ??= fetch(file.url)
      .then((response) => response.ok ? response.text() : Promise.reject(new Error(response.status)))
      .then((text) => { file.text = text; })
      // Without a connection the chapter stays readable. Allow another try.
      .catch(() => { setTimeout(() => { file.loading = null; }, 2000); });
    return file.loading;
  }
  // The review checklist in chapter 08 travels with the scripts, so it prints and works offline too.
  window.RFSManual.readText = async (url) => {
    const file = files.find((item) => item.url === url);
    await download(file);
    if (file.text === null) throw new Error("Cannot load " + url);
    return file.text;
  };

  // The first scroll, tap or key press fetches the rest. A quiet page does so after ten
  // seconds. From then on every chapter works without a connection.
  function downloadAll() {
    files.forEach(download);
    $$("img[data-ahead]").forEach((image) => { image.loading = "eager"; });
  }

  function run(section) {
    if (isReady(section)) return;
    section.dataset.ready = "";
    const place = reading();
    const top = topOf(place);
    // The text is held below. The browser's own correction would come on top of that.
    pageScroll.style.overflowAnchor = "none";
    for (const file of scriptsOf(section)) {
      if (file.done) continue;
      file.done = true;
      const script = document.createElement("script");
      script.textContent = file.text + "\n//# sourceURL=" + new URL(file.url, document.baseURI);
      document.head.append(script);
    }
    // Hold the text in place when a chapter above it changes height.
    const shift = topOf(place) - top;
    if (shift) pageScroll.scrollBy({ top: shift, behavior: "instant" });
    moved();
  }

  // Runs before it returns when the code is already here.
  async function openChapter(section) {
    if (isReady(section)) return;
    if (!isDownloaded(section)) await Promise.all(scriptsOf(section).map(download));
    if (isDownloaded(section)) run(section);
  }

  // A link passes other chapters on its way. Leave those alone until the page has arrived,
  // because a change in height would move the destination.
  let arrival = null;
  let pause = 0;
  function lookAround() {
    // Some browsers get here before the stylesheets, when every chapter seems to be in view.
    // The observer below calls again once they apply.
    if (arrival || pageScroll.clientHeight > innerHeight) return;
    const view = pageScroll.getBoundingClientRect();
    const margin = view.height / 4;
    for (const section of sections) {
      if (isReady(section)) continue;
      const { top, bottom } = section.getBoundingClientRect();
      if (top > view.bottom + margin || bottom < view.top - margin) continue;
      // Holding the place would stop a scroll that is still moving. Wait for a pause.
      if (pause && top < view.top) continue;
      openChapter(section);
    }
  }
  function rest() {
    pause = 0;
    if (arrival?.waiting || (arrival && document.readyState !== "complete")) return;
    // A busy computer can start a smooth scroll late. Finish it before other chapters run.
    arrival?.align?.("instant");
    arrival = null;
    pageScroll.style.overflowAnchor = "";
    lookAround();
  }
  function moved() {
    clearTimeout(pause);
    pause = setTimeout(rest, 150);
  }
  async function arrive(hash, section, align) {
    const current = arrival = { hash, align, waiting: true };
    const late = section && !isReady(section) && !isDownloaded(section);
    if (section) await openChapter(section);
    current.waiting = false;
    if (arrival !== current) return;
    if (late) align?.("auto");
    moved();
  }
  function follow(hash, clicked) {
    const target = document.getElementById(hash.slice(1));
    // A click changes the address as well. One arrival is enough.
    if (!target || arrival?.hash === hash) return;
    const section = target.closest(".doc-section");
    const align = (behavior) => target.scrollIntoView({ block: "start", behavior });
    // The Back button may return to another place in a chapter that already runs.
    arrive(hash, section, clicked || (section && !isReady(section)) ? align : null);
  }

  if (location.protocol === "file:") {
    // Browsers do not let a page opened from disk fetch its neighbors.
    for (const { url } of files.filter(({ script }) => script)) {
      const script = document.createElement("script");
      script.async = false;
      script.src = url;
      document.head.append(script);
    }
    sections.forEach((section) => { section.dataset.ready = ""; });
  } else {
    document.addEventListener("click", (event) => {
      const link = event.target.closest?.('a[href^="#"]');
      if (link && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) follow(link.hash, true);
    }, true);
    addEventListener("hashchange", () => follow(location.hash, false));
    for (const type of ["wheel", "touchmove", "pointerdown", "keydown"]) {
      addEventListener(type, () => {
        if (!arrival) return;
        arrival = null;
        moved();
      }, { capture: true, passive: true });
    }
    // The last chapter grows when its code runs, which moves the end of the page.
    document.addEventListener("keydown", (event) => {
      if (event.key !== "End" || event.defaultPrevented) return;
      const start = pageScroll.scrollTop;
      arrive("", sections.at(-1), (behavior) => {
        // The key may have moved a text cursor or a smaller region instead.
        if (pageScroll.scrollTop !== start) pageScroll.scrollTo({ top: pageScroll.scrollHeight, behavior });
      });
    });
    for (const type of ["scroll", "pointerdown", "keydown"]) {
      addEventListener(type, downloadAll, { capture: true, once: true, passive: true });
    }
    addEventListener("load", () => setTimeout(downloadAll, 10000));
    pageScroll.addEventListener("scroll", () => { moved(); lookAround(); }, { passive: true });
    new ResizeObserver(lookAround).observe(pageScroll);
    addEventListener("online", () => setTimeout(lookAround, 2000));
    // Find in page and printing cover the whole manual.
    document.addEventListener("keydown", (event) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "f") sections.forEach(openChapter);
    });
    addEventListener("beforeprint", () => {
      for (const file of files.filter(({ text }) => text === null)) {
        // Printing does not wait for a promise.
        const request = new XMLHttpRequest();
        request.open("GET", file.url, false);
        try {
          request.send();
          if (request.status !== 200) continue;
          file.text = request.responseText;
          file.loading = Promise.resolve();
        } catch {}
      }
      downloadAll();
      sections.filter(isDownloaded).forEach(run);
    });
  }

  // Land on the section in the address once the page has loaded.
  const target = destination();
  if (target) {
    const revisit = performance.getEntriesByType("navigation")[0]?.type === "back_forward";
    arrive(location.hash, target.closest(".doc-section"), () => {
      // Respect a reading position that the browser has already restored.
      if (!revisit || !pageScroll.scrollTop) target.scrollIntoView({ block: "start", behavior: "instant" });
    });
  }
  addEventListener("pageshow", moved);
  lookAround();
})();
