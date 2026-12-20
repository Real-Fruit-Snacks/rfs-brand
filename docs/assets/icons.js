(() => {
  "use strict";

  const study = document.querySelector(".icon-study");
  const drawing = study.querySelector("#icon-drawing");
  const art = drawing.querySelector("#bp3-art");
  const ink = drawing.querySelector("#bp3-ink");
  const picker = study.querySelector("#grid-icon");
  const sizes = study.querySelector(".study-sizes");
  const captions = {
    grid: "At 24 px, one grid unit equals one CSS pixel. The stroke scales with the icon.",
    keylines: "The solid guides fit round and square shapes. The dashed rectangles fit wider or taller shapes.",
    target: "The hatched area belongs to the button. Measure from the icon box to the button edge.",
  };
  const sizeTitle = window.RFS.reserveLabel(sizes.querySelector("legend"), "Icon size · 44 px targets", "Actual sizes");
  const drawingTip = window.RFS.reserveLabel(study.querySelector("#grid-tip"), ...Object.values(captions));
  const download = document.querySelector("#grid-download");
  const status = document.querySelector("#drawing-status");
  const icons = new Map();

  // Reuse the browser's inline paths so a drawing is editable offline, with
  // no dependency on an external sprite or on the browser's current filters.
  for (const tile of document.querySelectorAll("#icon-specimen-grid [data-icon-name]")) {
    icons.set(tile.dataset.iconName, tile.querySelector("svg"));
  }
  for (const name of [...icons.keys()].sort()) {
    picker.add(new Option(name, name, name === "lock", name === "lock"));
  }

  function cloneIcon(name, animated = false) {
    const icon = icons.get(name).cloneNode(true);
    // The copy icon contains a second path for its animated success state.
    if (!animated) icon.querySelector(".rfs-p-chk")?.remove();
    return icon;
  }

  const gridFile = window.RFS.reserveLabel(study.querySelector("#grid-file"),
    ...[...icons.keys()].map(name => name + ".svg"));

  function chooseIcon() {
    const name = picker.value;
    const icon = cloneIcon(name);
    art.replaceChildren(...icon.children);
    for (const use of sizes.querySelectorAll("use")) {
      use.setAttribute("href", "assets/rfs-icons.svg#rfs-i-" + name);
    }
    const pivot = name === "lock" || name === "unlock";
    drawing.querySelector("#bp3-pivot").setAttribute("display", pivot ? "inline" : "none");
    study.querySelector("#pivot-note").hidden = !pivot;
    gridFile.textContent = name + ".svg";
    render();
  }

  // In this view the same 24-unit plotting square represents the entire
  // 44 px button. Scale both the path and its stroke about the center.
  function drawTarget(size) {
    const space = (44 - size) / 2;
    const factor = size / 44;
    const side = 24 * factor;
    const start = (24 - side) / 2;
    const end = start + side;
    const frame = drawing.querySelector("#target-frame");
    frame.setAttribute("x", start);
    frame.setAttribute("y", start);
    frame.setAttribute("width", side);
    frame.setAttribute("height", side);
    ink.setAttribute("transform", "translate(12 12) scale(" + factor + ") translate(-12 -12)");
    const ticks = [0, start, end, 24].map(x => "M" + x + " 25.25V26.15").join("");
    drawing.querySelector("#target-ruler").setAttribute("d", "M0 25.7H24" + ticks);
    drawing.querySelector("#target-left").setAttribute("x", start / 2);
    drawing.querySelector("#target-right").setAttribute("x", 24 - start / 2);
    drawing.querySelector("#target-left").textContent = space;
    drawing.querySelector("#target-right").textContent = space;
    drawing.querySelector("#target-icon").textContent = size + " px";
    study.querySelector("#grid-size").textContent = size + " × " + size + " px";
    study.querySelector("#grid-space").textContent = space + " px";
    study.querySelector("#grid-stroke").textContent = Number((1.75 * size / 24).toFixed(2)) + " px";
  }

  function render() {
    const view = study.querySelector('[name="drawing-view"]:checked').value;
    const size = Number(sizes.querySelector(":checked").value);
    const target = view === "target";
    study.dataset.view = view;
    for (const layer of drawing.querySelectorAll("[data-drawing]")) {
      const visible = layer.dataset.drawing.split(" ").includes(view);
      layer.setAttribute("display", visible ? "inline" : "none");
    }
    for (const panel of study.querySelectorAll("[data-notes]")) {
      panel.hidden = panel.dataset.notes !== view;
    }
    sizeTitle.textContent = target ? "Icon size · 44 px targets" : "Actual sizes";
    for (const radio of sizes.querySelectorAll("input")) {
      radio.hidden = radio.disabled = !target;
    }
    ink.setAttribute("opacity", view === "keylines" ? ".22" : "1");
    if (target) drawTarget(size);
    else ink.removeAttribute("transform");

    const titles = {
      grid: "on a 24 by 24-unit grid with a two-unit inset",
      keylines: "with circular, square and rectangular keylines",
      target: "at " + size + " px in a 44 px square button",
    };
    drawingTip.textContent = captions[view];
    drawing.querySelector("title").textContent = picker.value + " " + titles[view] + ".";
    status.textContent = "[i] " + drawing.querySelector("title").textContent;
  }

  function exportDrawing() {
    const svg = drawing.cloneNode(true);
    svg.querySelectorAll('[display="none"]').forEach(node => node.remove());
    const colors = getComputedStyle(drawing);
    const source = new XMLSerializer().serializeToString(svg)
      .replace(/var\((--[\w-]+)\)/g, (_, token) => colors.getPropertyValue(token).trim());
    const size = sizes.querySelector(":checked").value;
    const view = study.dataset.view === "target" ? "target-" + size + "px" : study.dataset.view;
    const filename = "rfs-" + picker.value + "-" + view + ".svg";
    saveSVG(source, filename);
    status.textContent = "[i] Download requested for " + filename;
  }

  function saveSVG(source, filename) {
    const url = URL.createObjectURL(new Blob([source], { type: "image/svg+xml" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  chooseIcon();
  picker.addEventListener("change", chooseIcon);
  study.querySelector(".logo-options").addEventListener("change", render);
  sizes.addEventListener("change", render);
  download.addEventListener("click", exportDrawing);
  study.querySelector(".study-tools").hidden = download.hidden = false;

  // 04.2 · The library uses the same paths as the construction drawing.
  const library = document.querySelector(".icon-library");
  const grid = library.querySelector("#icon-specimen-grid");
  const tiles = Array.from(grid.querySelectorAll(".icon-tile"));
  const search = library.querySelector("#icon-search");
  const category = library.querySelector("#icon-category");
  const categories = new Map(Array.from(category.options, option => [option.value, option.label.toLowerCase()]));
  const previous = library.querySelector("#icon-prev");
  const next = library.querySelector("#icon-next");
  const count = library.querySelector("#icon-count");
  const inspector = library.querySelector(".icon-inspector");
  const stage = library.querySelector(".icon-stage");
  const play = library.querySelector("#icon-play");
  const slow = library.querySelector("#icon-motion-slow");
  const cascade = library.querySelector("#icon-motion-cascade");
  const cascadeCaption = window.RFS.reserveLabel(cascade.querySelector("span"), "Stop");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const embed = library.querySelector(".icon-embed");
  const code = embed.querySelector("#cmd-icon-sprite");
  const help = document.querySelector("#icon-embed-help");
  // Measure the actual links and code fonts, including their line breaks.
  const spriteHelp = document.createElement("span");
  spriteHelp.append(...help.childNodes);
  const motionHelp = document.createElement("span");
  motionHelp.innerHTML = 'Load <a href="assets/rfs-motion.js" download>rfs-motion.js</a> for the button. Keep the SVG inside it so its parts can move.';
  const gradientHelp = document.createElement("span");
  gradientHelp.textContent = "The inline SVG includes the Horizon gradient.";
  help.classList.add("rfs-panel-stack");
  help.append(spriteHelp, motionHelp, gradientHelp);
  const { copyButton, showMarkup } = window.RFSManual;

  const toneTokens = {
    text: "--rfs-text", steel: "--rfs-steel-ink", beacon: "--rfs-beacon-ink",
    ok: "--rfs-signal", warn: "--rfs-accent", fail: "--rfs-fault", horizon: "--rfs-horizon-rule",
  };
  const sizeClasses = { 16: " rfs-icon-sm", 20: "", 24: " rfs-icon-lg", 32: " rfs-icon-xl" };
  let selected, size, tone;
  let matches = tiles;
  let page = 0;
  let columns, perPage;
  let speed = 1;
  let cascadeTimer;

  // Build downloads from clean artwork, independent of any motion in progress.
  function iconSVG(animated = false) {
    const name = selected.dataset.iconName;
    const svg = cloneIcon(name, animated);
    if (tone === "horizon") {
      const gradient = document.querySelector("#rfs-icon-grad-horizon").cloneNode(true);
      gradient.id = "rfs-" + name + "-horizon";
      const defs = document.createElementNS(svg.namespaceURI, "defs");
      defs.append(gradient);
      svg.prepend(defs);
      const paint = "url(#" + gradient.id + ")";
      svg.setAttribute("stroke", paint);
      svg.querySelectorAll('[fill="currentColor"]').forEach(node => node.setAttribute("fill", paint));
    }
    return svg;
  }

  function standalone() {
    const svg = iconSVG();
    svg.removeAttribute("class");
    svg.removeAttribute("aria-hidden");
    svg.setAttribute("width", size);
    svg.setAttribute("height", size);
    svg.setAttribute("fill", "none");
    svg.setAttribute("stroke-width", "1.75");
    svg.setAttribute("stroke-linecap", "square");
    svg.setAttribute("stroke-linejoin", "miter");
    if (tone !== "horizon") {
      // The exported SVG must keep its chosen ink even in a system contrast theme.
      const scheme = document.querySelector('meta[name="color-scheme"]').content;
      const color = getComputedStyle(library).getPropertyValue(toneTokens[tone] + "-" + scheme).trim();
      svg.setAttribute("stroke", color);
      svg.querySelectorAll('[fill="currentColor"]').forEach(node => node.setAttribute("fill", color));
    }
    return new XMLSerializer().serializeToString(svg);
  }

  function updateExample() {
    if (!selected) return;
    const name = selected.dataset.iconName;
    const animated = embed.querySelector(":checked").value === "motion";
    const inline = tone === "horizon" || animated;
    const classes = "rfs-icon" + sizeClasses[size] + " rfs-icon-" + tone;
    embed.querySelector("#icon-static-format").textContent = tone === "horizon" ? "Inline SVG" : "Sprite";
    let markup;
    if (inline) {
      const svg = iconSVG(animated);
      svg.setAttribute("class", classes);
      // Inline gradient paint takes precedence over the kit's shared definition.
      if (tone === "horizon") {
        svg.setAttribute("style", "stroke: " + svg.getAttribute("stroke"));
        svg.removeAttribute("stroke");
      }
      // Give each drawing part a line, without the manual's indentation.
      const parts = Array.from(svg.children, node => "  " + node.outerHTML.replace(/>\s+</g, "><"));
      svg.replaceChildren();
      markup = svg.outerHTML.replace("</svg>", "\n" + parts.join("\n") + "\n</svg>");
    } else {
      markup = '<svg class="' + classes + '" aria-hidden="true">\n' +
        '  <use href="assets/rfs-icons.svg#rfs-i-' + name + '"/>\n</svg>';
    }
    if (animated) {
      markup = '<button type="button" class="rfs-btn rfs-btn-outline rfs-icon-live"\n' +
        '  aria-label="Play ' + name.replaceAll("-", " ") + ' animation"\n' +
        '  data-rfs-motion="' + selected.dataset.rfsMotion + '" data-rfs-icon-click>\n' +
        '  ' + markup.replaceAll("\n", "\n  ") + '\n</button>';
    }
    motionHelp.hidden = !animated;
    gradientHelp.hidden = animated || !inline;
    spriteHelp.hidden = animated || inline;
    showMarkup(code, markup);
    code.parentElement.scrollTop = 0;
  }

  function updateStyle() {
    size = Number(library.querySelector('[name="library-size"]:checked').value);
    const choice = library.querySelector('[name="library-tone"]:checked');
    tone = choice.value;
    library.style.setProperty("--icon-size", size + "px");
    library.querySelector("#icon-tone-name").textContent = choice.getAttribute("aria-label");
    for (const svg of [...icons.values(), stage.querySelector("svg")]) {
      if (svg) svg.setAttribute("class", "rfs-icon rfs-icon-" + tone);
    }
    updateExample();
  }

  function showCue() {
    play.disabled = slow.disabled = reduced.matches;
    cascade.disabled = reduced.matches || !matches.length;
    if (!selected) return;
    const { label, duration } = window.RFS.getIconMotion(selected);
    library.querySelector("#icon-cue").textContent = duration ? label + " · " + duration + " ms" : "Reduced motion";
  }

  function selectIcon(tile, preview = false) {
    if (preview && tile === selected) return playSelection();
    if (selected) {
      stopPage();
      window.RFS.stopIconMotion(selected, true);
      selected.setAttribute("aria-pressed", "false");
      selected.tabIndex = -1;
    }
    selected = tile;
    if (!selected) return;
    selected.setAttribute("aria-pressed", "true");
    selected.tabIndex = 0;
    const name = selected.dataset.iconName;
    library.querySelector("#icon-name").textContent = name + ".svg";
    const host = document.createElement("div");
    host.className = "rfs-icon-live";
    host.dataset.rfsMotion = selected.dataset.rfsMotion;
    host.append(icons.get(name).cloneNode(true));
    stage.replaceChildren(host);
    showCue();
    if (preview) playSelection();
    updateExample();
    library.dispatchEvent(new Event("input"));
  }

  // The tile and the enlarged drawing play the same parts on the same clock.
  function playSelection() {
    if (!selected || reduced.matches) return;
    stopPage();
    window.RFS.triggerIconMotion(selected);
    window.RFS.triggerIconMotion(stage.firstElementChild);
  }

  function stopPage() {
    clearTimeout(cascadeTimer);
    for (const host of library.querySelectorAll("[data-rfs-playing]")) {
      window.RFS.stopIconMotion(host);
    }
    if (!cascade.hasAttribute("data-playing")) return;
    for (const host of library.querySelectorAll("[data-rfs-toggled], [data-rfs-cue], [data-rfs-deg]")) {
      window.RFS.stopIconMotion(host, true);
    }
    cascade.removeAttribute("data-playing");
    cascadeCaption.textContent = "Play page";
    cascade.querySelector("use").setAttribute("href", "assets/rfs-icons.svg#rfs-i-play");
  }

  cascade.addEventListener("click", () => {
    if (cascade.hasAttribute("data-playing")) return stopPage();
    stopPage();
    const visible = tiles.filter(tile => !tile.hidden);
    cascade.setAttribute("data-playing", "");
    cascadeCaption.textContent = "Stop";
    cascade.querySelector("use").setAttribute("href", "assets/rfs-icons.svg#rfs-i-close");
    let index = 0;
    let finish = 0;
    function step() {
      const tile = visible[index++];
      window.RFS.triggerIconMotion(tile);
      if (tile === selected) window.RFS.triggerIconMotion(stage.firstElementChild);
      finish = Math.max(finish, performance.now() + window.RFS.getIconMotion(tile).duration);
      if (index < visible.length) cascadeTimer = setTimeout(step, 85 * speed);
      else cascadeTimer = setTimeout(stopPage, finish - performance.now() + 50);
    }
    step();
  });
  play.addEventListener("click", playSelection);
  slow.addEventListener("click", () => {
    speed = speed === 1 ? 4 : 1;
    slow.setAttribute("aria-pressed", String(speed === 4));
    library.style.setProperty("--rfs-motion-speed", speed);
    library.dataset.rfsMotionSpeed = speed;
    showCue();
    playSelection();
  });
  reduced.addEventListener("change", () => {
    stopPage();
    showCue();
  });

  function showPage(keepSelection = false) {
    stopPage();
    const start = page * perPage;
    const visible = matches.slice(start, start + perPage);
    for (const tile of tiles) tile.hidden = !visible.includes(tile);
    const empty = !matches.length;
    grid.hidden = empty;
    library.querySelector("#icon-empty-state").hidden = !empty;
    library.classList.toggle("is-empty", empty);
    // Keep the inspector useful when the filter returns no results.
    // The visitor may still copy or save the last selection.
    inspector.hidden = embed.hidden = help.closest(".icon-help").hidden = false;
    cascade.disabled = empty || reduced.matches;
    previous.disabled = page === 0;
    next.disabled = start + perPage >= matches.length;
    count.textContent = matches.length > perPage
      ? (start + 1) + "–" + (start + visible.length) + " of " + matches.length
      : matches.length + (matches.length === 1 ? " icon" : " icons");
    if (!empty && (!keepSelection || !visible.includes(selected))) selectIcon(visible[0]);
  }

  function filter() {
    const terms = search.value.trim().toLowerCase().split(/\s+/);
    matches = tiles.filter(tile => {
      const { iconName, iconCat, iconTags, rfsMotion } = tile.dataset;
      const text = [iconName, iconCat, categories.get(iconCat), iconTags, rfsMotion.replace(/^part-/, "")].join(" ");
      return (category.value === "all" || iconCat === category.value) &&
        terms.every(term => text.includes(term));
    });
    const exact = matches.find(tile => tile.dataset.iconName === terms.join("-"));
    const preferred = exact || (matches.includes(selected) ? selected : matches[0]);
    page = Math.floor(Math.max(0, matches.indexOf(preferred)) / perPage);
    showPage(true);
    if (exact && exact !== selected) selectIcon(exact);
  }

  function focusTile() {
    if (!selected) return;
    selected.focus({ preventScroll: true });
    selected.scrollIntoView({ block: "nearest", inline: "nearest", behavior: "instant" });
  }

  // Keep the selected icon in view when the column count changes.
  function fitPage() {
    const styles = getComputedStyle(library);
    const cols = Number(styles.getPropertyValue("--columns"));
    const capacity = cols * Number(styles.getPropertyValue("--rows"));
    if (columns === cols && perPage === capacity) return;
    columns = cols;
    perPage = capacity;
    page = Math.floor(Math.max(0, matches.indexOf(selected)) / perPage);
    showPage(true);
    if (selected === document.activeElement) focusTile();
  }

  for (const tile of tiles) {
    tile.classList.add("rfs-icon-live");
    tile.tabIndex = -1;
    tile.setAttribute("aria-pressed", "false");
    tile.addEventListener("click", () => selectIcon(tile, true));
  }
  grid.addEventListener("keydown", event => {
    const start = page * perPage;
    const end = Math.min(matches.length, start + perPage) - 1;
    const index = matches.indexOf(event.target);
    const moves = {
      ArrowRight: index + 1, ArrowLeft: index - 1, ArrowDown: index + columns,
      ArrowUp: index - columns, Home: start, End: end,
    };
    if (!Object.hasOwn(moves, event.key) || event.altKey || event.ctrlKey || event.metaKey) return;
    event.preventDefault();
    const target = moves[event.key];
    if (target < start || target > end) return;
    selectIcon(matches[target], true);
    focusTile();
  });
  function turnPage(direction) {
    const trigger = direction > 0 ? next : previous;
    const focused = document.activeElement === trigger;
    page += direction;
    showPage();
    if (focused && trigger.disabled) (direction > 0 ? previous : next).focus({ preventScroll: true });
  }

  previous.addEventListener("click", () => turnPage(-1));
  next.addEventListener("click", () => turnPage(1));
  search.addEventListener("input", filter);
  category.addEventListener("change", filter);
  library.querySelector("#icon-clear-filter").addEventListener("click", () => {
    category.value = "all";
    search.value = "";
    filter();
    search.focus({ preventScroll: true });
  });
  for (const input of library.querySelectorAll(".icon-tones input")) {
    input.parentElement.style.setProperty("--swatch", "var(" + toneTokens[input.value] + ")");
  }
  library.querySelector(".icon-settings").addEventListener("change", updateStyle);
  embed.querySelector("fieldset").addEventListener("change", updateExample);

  const copy = copyButton("selected icon", standalone, "SVG", library);
  copy.className = "rfs-btn rfs-btn-beacon";
  inspector.querySelector(".icon-save").prepend(copy);
  embed.querySelector(".rfs-code-head").append(copyButton("selected icon", () => code.textContent, "HTML", library));
  library.querySelector("#icon-download").addEventListener("click", () => {
    const filename = "rfs-" + selected.dataset.iconName + "-" + tone + "-" + size + "px.svg";
    saveSVG(standalone(), filename);
    inspector.querySelector("#icon-copy-status").textContent = "[i] Download requested for " + filename;
  });
  library.querySelector(".icon-filters").hidden = false;
  library.querySelector(".icon-browse-footer").hidden = false;
  updateStyle();
  fitPage();
  new ResizeObserver(fitPage).observe(library);
})();
