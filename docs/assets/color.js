(() => {
  "use strict";

  const { setText } = window.RFSManual;
  const palette = document.getElementById("palette");
  const table = palette.querySelector("tbody");
  const query = palette.querySelector("#palette-query");
  const groups = palette.querySelector("fieldset");
  const status = palette.querySelector("#palette-status");
  const count = palette.querySelector("#palette-count");
  const empty = palette.querySelector("#palette-empty");

  // Read the shipped values, including the theme-independent brand colors.
  // Referencing the raw theme tokens keeps the two columns stable when the
  // reader changes the theme of the manual.
  const css = getComputedStyle(document.documentElement);
  function value(key, theme) {
    const property = "--rfs-" + key;
    const raw = css.getPropertyValue(property + "-" + theme) || css.getPropertyValue(property);
    // Older cached styles do not include the new web selection roles.
    if (!raw.trim() && key === "selection") return value("steel-ink", theme);
    if (!raw.trim() && key === "on-selection") return theme === "dark" ? "#050507" : "#FFFFFF";
    const color = raw.trim();
    return color.startsWith("#") ? color.toUpperCase() : color;
  }

  const roles = {
    brand: {
      steel: "Glacial Steel for artwork and diagrams.",
      "steel-fill": "Solid blue buttons with white labels.",
      "steel-ink": "Links, section labels, and counts.",
      beacon: "Maritime Beacon Orange for artwork and highlights.",
      "beacon-wash": "Deep orange in the horizon gradient.",
      "beacon-ink": "Active links and selected labels.",
    },
    surfaces: {
      bg: "Page background.",
      rail: "Navigation and table headers.",
      surface: "Cards, panels, and dialogs.",
      raised: "Nested controls and hover backgrounds.",
      "code-bg": "Code blocks, terminal output, and key labels.",
    },
    text: {
      text: "Headings and body text.",
      mute: "Captions, file sizes, and secondary text.",
      line: "Dividers are translucent in CSS. JSON provides solid colors.",
      "line-strong": "Borders on inputs and outline buttons.",
      focus: "Keyboard focus outlines.",
      selection: "Selected text background on the web.",
      "on-selection": "Letters on selected text.",
    },
    actions: {
      primary: "Main action button background.",
      "primary-hover": "Main action under the pointer.",
      "primary-press": "Main action while pressed.",
      "on-primary": "Text and icons on the main action.",
      "on-steel": "Text and icons on a Steel button.",
    },
    status: {
      signal: "[ok] Mint marks a completed action.",
      accent: "[!] Amber flags a warning.",
      fault: "[x] Crimson marks an error or failed action.",
      "fault-fill": "Background for destructive actions.",
      "fault-fill-hover": "Destructive action under the pointer.",
      "on-fault": "Text and icons on a destructive button.",
    },
  };

  // The token file supplies a separate solid representation for the hairline.
  const solidLine = { dark: "#27272E", light: "#CFD5DC" };
  const icon = palette.querySelector(".palette-hex svg");
  function copyButton(label, text, description) {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.copyColor = text;
    button.setAttribute("aria-label", "Copy " + description);
    const caption = document.createElement("span");
    caption.textContent = label;
    button.append(caption, icon.cloneNode(true));
    return button;
  }

  function luminance(hex) {
    const channels = hex.slice(1).match(/../g).map(pair => parseInt(pair, 16) / 255);
    const [r, g, b] = channels.map(c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4);
    return .2126 * r + .7152 * g + .0722 * b;
  }

  function addValue(row, key, theme, color) {
    const cell = row.insertCell();
    const shared = theme === "both";
    if (shared) cell.colSpan = 2;
    const mode = shared ? "Both themes" : theme === "dark" ? "Dark" : "Light";
    const label = document.createElement("span");
    label.className = "palette-mode";
    label.textContent = mode;
    cell.append(label);

    const swatch = copyButton(color, color, mode + " " + key + " " + color);
    swatch.className = "palette-value";
    swatch.style.setProperty("--sample", color);
    const divider = key === "line";
    if (divider) cell.style.setProperty("--base", value("bg", theme));
    swatch.classList.toggle("on-dark", divider ? theme === "dark" : luminance(color) < .18);
    cell.append(swatch);

    if (divider) {
      const solid = solidLine[theme];
      const json = copyButton("JSON " + solid, solid, mode + " JSON divider " + solid);
      json.className = "palette-solid";
      cell.append(json);
    }
  }

  const entries = [];
  for (const [group, colors] of Object.entries(roles)) {
    for (const [key, usage] of Object.entries(colors)) {
      const row = table.insertRow();
      const title = document.createElement("th");
      title.scope = "row";
      const variable = "--rfs-" + key;
      const reference = "var(" + variable + ")";
      const button = copyButton(variable, reference, reference);
      button.className = "palette-name";
      const note = document.createElement("span");
      note.textContent = usage;
      title.append(button, note);
      row.append(title);
      const dark = value(key, "dark");
      const light = value(key, "light");
      if (dark === light) addValue(row, key, "both", dark);
      else {
        addValue(row, key, "dark", dark);
        addValue(row, key, "light", light);
      }
      const terms = [group, reference, usage, dark, light];
      if (key === "line") terms.push(solidLine.dark, solidLine.light);
      entries.push({ group, row, terms: terms.join(" ").toLowerCase() });
    }
  }

  for (const hero of palette.querySelectorAll("[data-color]")) {
    const hex = value(hero.dataset.color, "dark");
    setText(hero.querySelector(".palette-hex span"), hex);
    hero.dataset.copyColor = hex;
  }

  function filterColors() {
    const group = groups.querySelector(":checked").value;
    const words = query.value.trim().toLowerCase().split(/\s+/);
    let shown = 0;
    for (const item of entries) {
      item.row.hidden = (group !== "all" && item.group !== group) || !words.every(word => item.terms.includes(word));
      if (!item.row.hidden) shown++;
    }
    count.textContent = shown + " / " + entries.length;
    empty.hidden = shown !== 0;
    table.closest(".rfs-reading-area").scrollTop = 0;
    status.textContent = shown + (shown === 1 ? " color token" : " color tokens");
  }
  query.addEventListener("input", () => {
    groups.querySelector('[value="all"]').checked = true;
    filterColors();
  });
  function showGroup() {
    query.value = "";
    filterColors();
  }
  groups.addEventListener("change", showGroup);
  // Searching selects All, so choosing it again won't dispatch a change event.
  groups.querySelector('[value="all"]').addEventListener("click", () => {
    if (query.value) showGroup();
  });
  filterColors();
  palette.querySelector(".palette-browser").hidden = false;

  let timer;
  let previous;
  document.getElementById("color").addEventListener("click", async event => {
    const button = event.target.closest("[data-copy-color]");
    if (!button) return;
    const text = button.dataset.copyColor;
    let copied = false;
    try {
      await navigator.clipboard.writeText(text);
      copied = true;
    } catch {
      // Keep the displayed value available if the browser refuses clipboard access.
    }
    if (button.dataset.copyColor !== text) return;
    clearTimeout(timer);
    if (previous) previous.removeAttribute("data-feedback");
    const target = button.querySelector(".palette-hex") || button;
    previous = target;
    target.dataset.feedback = copied ? "[ok] Copied" : "[x] Copy failed";
    const feedback = button.closest(".sub-block").querySelector('[role="status"]');
    feedback.textContent = target.dataset.feedback + " " + text;
    timer = setTimeout(() => target.removeAttribute("data-feedback"), 1600);
  });

  // A pair is evaluated independently of the theme used to read the manual.
  const contrast = document.getElementById("contrast");
  const target = contrast.querySelector("fieldset");
  const surface = contrast.querySelector("select");
  const body = contrast.querySelector("tbody");
  const statusLine = contrast.querySelector("#contrast-status");
  const copy = contrast.querySelector("#contrast-copy");
  const caption = window.RFS.reserveLabel(copy.querySelector("span"), "[ok] Copied", "[x] Copy failed");
  const download = contrast.querySelector("#contrast-export");
  const themes = ["dark", "light"];
  const inks = [
    ["Primary text", "text"], ["Secondary text", "mute"],
    ["Steel ink", "steel-ink"], ["Beacon ink", "beacon-ink"],
    ["Mint", "signal"], ["Amber", "accent"], ["Crimson", "fault"],
    ["Glacial Steel", "steel"], ["Beacon Orange", "beacon"],
  ];
  const controls = [
    ["Control border", "line-strong"], ["Focus ring", "focus"], ["Divider", "line"],
  ];
  const buttons = [
    ["Primary", "on-primary", "primary"],
    ["Primary hover", "on-primary", "primary-hover"],
    ["Primary pressed", "on-primary", "primary-press"],
    ["Steel", "on-steel", "steel-fill"],
    ["Destructive", "on-fault", "fault-fill"],
    ["Destructive hover", "on-fault", "fault-fill-hover"],
  ];
  const checks = {
    text: { pairs: inks, aa: 4.5, aaa: 7, rule: "Body text needs 4.5:1 for AA and 7:1 for AAA." },
    large: { pairs: inks, aa: 3, aaa: 4.5, rule: "At 18 pt or 14 pt bold, text needs 3:1 for AA and 4.5:1 for AAA." },
    control: { pairs: controls, aa: 3, rule: "A boundary or state indicator needed to identify a control must reach 3:1 against adjacent colors." },
    button: { pairs: buttons, aa: 4.5, aaa: 7, rule: "Button labels need 4.5:1 for AA and 7:1 for AAA. Each state uses its own fill." },
  };

  function compare(fg, bg, theme) {
    const ink = value(fg, theme);
    const fill = value(bg, theme);
    // The CSS divider is translucent. Composite it over the selected surface
    // before measuring. The separate solid JSON divider is not used here.
    let effective = ink;
    if (ink.startsWith("rgba(")) {
      const rgba = ink.match(/[\d.]+/g).map(Number);
      effective = "#" + fill.slice(1).match(/../g).map((channel, i) =>
        Math.round(rgba[i] * rgba[3] + parseInt(channel, 16) * (1 - rgba[3]))
          .toString(16).padStart(2, "0")).join("").toUpperCase();
    }
    const a = luminance(effective);
    const b = luminance(fill);
    const ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
    return { ink, fill, effective, ratio };
  }

  function grade(ratio, check) {
    if (ratio < check.aa) return "Fail";
    return check.aaa && ratio >= check.aaa ? "AAA" : "AA";
  }

  const format = ratio => ratio.toFixed(2) + ":1";
  const reference = key => "var(--rfs-" + key + ")";
  const selected = { text: "steel-ink", control: "line-strong", button: "primary" };
  let declarations;
  let copyTimer;

  const reserve = window.RFS.reserveLabel;
  const pairName = reserve(contrast.querySelector(".contrast-vars"), ...[...inks,...controls,...buttons].map(
    ([,fg,bg]) => "--rfs-" + fg + " on --rfs-" + (bg || "code-bg")));
  const ruleText = reserve(contrast.querySelector("#contrast-rule"), ...Object.values(checks).map(check => check.rule));
  const tip = contrast.querySelector("#contrast-tip");
  const tipText = reserve(tip,
    "[x] Below 3:1 in both themes. Use the stronger border for inputs. Keep dividers decorative.",
    "[x] Below 3:1 in light mode. Use the stronger border for inputs. Keep dividers decorative.",
    "[ok] Destructive hover meets 4.5:1 in both themes.");
  function showPair(kind, pair, results) {
    const [label, fg, bg = surface.value] = pair;
    const isControl = kind === "control";
    const isButton = kind === "button";
    const prop = fg === "focus" ? "outline-color" : isControl ? "border-color" : "color";
    declarations = prop + ": " + reference(fg) + ";\nbackground-color: " + reference(bg) + ";";
    clearTimeout(copyTimer);
    caption.textContent = "Copy CSS";
    pairName.textContent = "--rfs-" + fg + " on --rfs-" + bg;
    const summary = [label + " on " + bg];
    const failures = [];
    for (const [i, mode] of contrast.querySelectorAll(".contrast-mode").entries()) {
      const { ink, fill, effective, ratio } = results[i];
      const rating = grade(ratio, checks[kind]);
      if (rating === "Fail") failures.push(themes[i]);
      mode.style.setProperty("--sample-ink", ink);
      mode.style.setProperty("--sample-bg", fill);
      mode.querySelector(".contrast-letters").hidden = isControl || isButton;
      mode.querySelector(".contrast-specimen svg").toggleAttribute("hidden", !isControl);
      const example = mode.querySelector(".contrast-button");
      example.hidden = !isButton;
      example.textContent = fg === "on-fault" ? "Delete" : "Save";
      mode.querySelector("strong").textContent = format(ratio);
      mode.querySelector(".contrast-values").textContent = effective + " on " + fill;
      summary.push(themes[i] + " " + format(ratio) + " " + rating);
    }
    if (failures.length) {
      const advice = fg === "line" ? "Use the stronger border for inputs. Keep dividers decorative."
        : fg === "steel" ? "Use Steel ink for text."
        : fg === "beacon" ? "Use Beacon ink for text." : "Choose a higher-contrast pair.";
      const where = failures.length === 2 ? "both themes" : failures[0] + " mode";
      tipText.textContent = "[x] Below " + checks[kind].aa + ":1 in " + where + ". " + advice;
    } else {
      tipText.textContent = "[ok] " + label + " meets " + checks[kind].aa + ":1 in both themes.";
    }
    tip.classList.toggle("is-fail", failures.length > 0);
    statusLine.textContent = summary.join(". ") + ". " + tip.textContent;
  }

  function showMatrix() {
    const kind = target.querySelector(":checked").value;
    const check = checks[kind];
    const group = kind === "large" ? "text" : kind;
    const isButton = kind === "button";
    surface.parentElement.hidden = isButton;
    contrast.querySelector(".contrast-fills").hidden = !isButton;
    contrast.querySelector("th").textContent = isButton ? "Button state" : "Foreground";
    ruleText.textContent = check.rule;
    body.replaceChildren();
    for (const pair of check.pairs) {
      const [label, fg, bg = surface.value] = pair;
      const results = themes.map(theme => compare(fg, bg, theme));
      const key = isButton ? bg : fg;
      const row = body.insertRow();
      const title = document.createElement("th");
      title.scope = "row";
      const choice = document.createElement("label");
      const input = document.createElement("input");
      input.type = "radio";
      input.name = "contrast-pair";
      input.value = key;
      input.checked = selected[group] === key;
      choice.append(input, label);
      title.append(choice);
      row.append(title);
      for (const [i, { ratio, effective, fill }] of results.entries()) {
        const cell = row.insertCell();
        const rating = grade(ratio, check);
        const fail = rating === "Fail";
        const swatch = document.createElement("span");
        swatch.className = "contrast-chip";
        swatch.style.backgroundColor = isButton ? fill : effective;
        const mark = document.createElement("span");
        mark.className = fail ? "is-fail" : "is-pass";
        mark.textContent = (fail ? "[x] " : "[ok] ") + rating;
        cell.title = themes[i] + " · " + effective + " on " + fill;
        const score = document.createElement("span");
        score.className = "contrast-score";
        score.textContent = format(ratio);
        cell.append(swatch, score, mark);
      }
      input.addEventListener("change", () => {
        selected[group] = key;
        showPair(kind, pair, results);
      });
      if (input.checked) showPair(kind, pair, results);
    }
  }

  target.addEventListener("change", showMatrix);
  surface.addEventListener("change", showMatrix);
  for (const step of contrast.querySelectorAll("[data-step]")) {
    step.addEventListener("click", () => {
      const options = Array.from(body.querySelectorAll("input"));
      const index = options.findIndex(input => input.checked);
      const input = options[(index + Number(step.dataset.step) + options.length) % options.length];
      input.click();
      // Reveal the chosen pair inside its own list. The page and the
      // previous/next buttons should stay put, even across the wrap.
      const pane = body.closest(".rfs-reading-area");
      const row = input.closest("tr").getBoundingClientRect();
      const frame = pane.getBoundingClientRect();
      const top = frame.top + pane.querySelector("thead").offsetHeight;
      if (row.top < top) pane.scrollTop += row.top - top;
      else if (row.bottom > frame.bottom) pane.scrollTop += row.bottom - frame.bottom;
    });
  }
  copy.addEventListener("click", async () => {
    const text = declarations;
    let message;
    try {
      await navigator.clipboard.writeText(text);
      message = "[ok] Copied";
    } catch {
      message = "[x] Copy failed";
    }
    if (text !== declarations) return;
    caption.textContent = message;
    statusLine.textContent = message + " " + text;
    clearTimeout(copyTimer);
    copyTimer = setTimeout(() => { caption.textContent = "Copy CSS"; }, 1600);
  });

  download.addEventListener("click", () => {
    const rows = [["Use", "Theme", "Foreground", "Background", "Rendered foreground", "Background hex", "Ratio", "AA minimum", "Result"]];
    for (const [kind, check] of Object.entries(checks)) {
      for (const [, fg, fixed] of check.pairs) {
        for (const bg of fixed ? [fixed] : Array.from(surface.options, option => option.value)) {
          for (const theme of themes) {
            const { effective, fill, ratio } = compare(fg, bg, theme);
            rows.push([kind, theme, reference(fg), reference(bg), effective, fill, ratio.toFixed(6), check.aa, grade(ratio, check)]);
          }
        }
      }
    }
    saveFile("rfs-contrast.csv", rows.map(row => row.join(",")).join("\r\n") + "\r\n", "text/csv");
    statusLine.textContent = "[i] Exported " + (rows.length - 1) + " contrast checks to CSV.";
  });
  showMatrix();
  contrast.querySelector(".contrast-tool").hidden = false;
  download.hidden = false;

  function saveFile(name, contents, type) {
    const file = new Blob([contents], { type: type + ";charset=utf-8" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(file);
    link.download = name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  }

  // 02.3. The accessible table is the data source for both plots and the CSV.
  const viz = document.getElementById("dataviz");
  const plot = viz.querySelector("#viz-plot");
  const dataset = viz.querySelector("table");
  const dayPicker = viz.querySelector(".viz-day");
  const gray = viz.querySelector("#viz-gray");
  const vizStatus = viz.querySelector("#viz-status");
  const svgButton = viz.querySelector("#viz-svg");
  const scheme = document.querySelector('meta[name="color-scheme"]');
  const days = Array.from(dataset.tHead.rows[0].cells).slice(1).map(cell => cell.textContent);
  const dayNames = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
  const series = [
    { name: "Steel", key: "steel-ink", use: "Baseline", shape: "M-4 0a4 4 0 1 0 8 0a4 4 0 1 0-8 0" },
    { name: "Beacon", key: "beacon-ink", use: "Comparison", shape: "M-4-4H4V4H-4Z" },
    { name: "Mint", key: "signal", use: "Completed", shape: "M0-5 5 0 0 5-5 0Z" },
    { name: "Amber", key: "accent", use: "Warning", shape: "M0-5 5 4H-5Z", dash: "9 4" },
    { name: "Crimson", key: "fault", use: "Error", shape: "M-4-4 4 4M-4 4 4-4", dash: "3 4" },
    { name: "Slate", key: "mute", use: "Reference", shape: "M-5 0H5M0-5V5", dash: "12 4 3 4" },
  ];
  for (const [i, row] of Array.from(dataset.tBodies[0].rows).entries()) {
    series[i].label = row.cells[0].textContent;
    series[i].data = Array.from(row.cells).slice(1).map(cell => Number(cell.textContent));
  }

  days.forEach((day, i) => {
    const label = document.createElement("label");
    const input = document.createElement("input");
    input.type = "radio";
    input.name = "viz-day";
    input.value = i;
    input.checked = i === days.length - 1;
    input.setAttribute("aria-label", dayNames[i]);
    label.append(input, day);
    dayPicker.querySelector("fieldset").append(label);
  });

  function svgElement(parent, tag, attrs, text) {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [key, val] of Object.entries(attrs)) node.setAttribute(key, val);
    if (text !== undefined) node.textContent = text;
    if (parent) parent.append(node);
    return node;
  }

  function marker(svg, item, x, y, ink, paper, scale) {
    svgElement(svg, "path", {
      d: item.shape, transform: "translate(" + x + " " + y + ") scale(" + scale + ")",
      stroke: ink, "stroke-width": 2.25, fill: paper, "stroke-linejoin": "round",
    });
  }

  // Use a neutral sRGB color with the same luminance for the grayscale proof.
  function neutral(hex) {
    const l = luminance(hex);
    const c = l <= .0031308 ? 12.92 * l : 1.055 * l ** (1 / 2.4) - .055;
    return "#" + Math.round(c * 255).toString(16).padStart(2, "0").repeat(3);
  }

  let view, theme, day;
  function tint(key) {
    const hex = value(key, theme);
    return gray.checked ? neutral(hex) : hex;
  }

  function gridColor() {
    const { effective } = compare("line", "surface", theme);
    return gray.checked ? neutral(effective) : effective;
  }

  // SVG presentation attributes keep the download independent of the manual.
  function drawChart(width) {
    const narrow = width < 510;
    const tiny = width < 360;
    const bars = view === "bars";
    const pad = tiny ? 10 : narrow ? 16 : 28;
    const top = narrow ? 88 : 94;
    const bottom = top + (narrow ? 252 : 278);
    const height = bottom + 48;
    const paper = tint("surface");
    const ink = tint("text");
    const muted = tint("mute");
    const grid = gridColor();
    const max = Math.ceil(Math.max(...series.flatMap(item => item.data)) / 50) * 50;
    const title = "File imports" + (bars ? " · " + dayNames[day] : "");
    const svg = svgElement(null, "svg", {
      width, height, viewBox: "0 0 " + width + " " + height, role: "img",
      "font-family": "Albert Sans, Arial, sans-serif", "font-size": narrow ? 12 : 15, fill: ink,
    });
    svgElement(svg, "title", {}, title + (bars ? ", bar chart" : ", Monday to Sunday line chart"));
    svgElement(svg, "desc", {}, "Sample file counts. Last week compares imports on the same weekday. " +
      series.map(item => item.label + " " + (bars ? item.data[day] : item.data.join(", "))).join(". "));
    svgElement(svg, "rect", { width, height, fill: paper });
    function label(x, y, text, attrs = {}) {
      svgElement(svg, "text", { x, y, ...attrs }, text);
    }
    const numeric = { "font-family": "Azeret Mono, monospace", "font-size": tiny ? 10 : narrow ? 11 : 13,
      style: "font-variant-numeric:tabular-nums" };
    label(pad, 36, title, { "font-size": narrow ? 19 : 23, "font-weight": 700 });
    label(pad, 59, bars ? "Sample file counts" : "Sample file counts by day", { fill: muted });
    const left = pad + (bars ? (narrow ? 65 : 96) : (narrow ? 23 : 39));
    const right = width - pad - (bars ? (narrow ? 30 : 44) : (narrow ? 99 : 148));
    const y = n => bottom - n / max * (bottom - top);
    const x = n => left + n / max * (right - left);
    const slot = i => left + i / (days.length - 1) * (right - left);
    if (!bars) {
      svgElement(svg, "rect", {
        x: slot(day) - 7, y: top - 7, width: 14, height: bottom - top + 14, rx: 3,
        fill: ink, opacity: .09,
      });
    }

    for (let n = 0; n <= max; n += 50) {
      const pos = Math.floor(bars ? x(n) : y(n)) + .5;
      svgElement(svg, "line", {
        x1: bars ? pos : left, x2: bars ? pos : right,
        y1: bars ? top : pos, y2: bars ? bottom : pos, stroke: n ? grid : tint("line-strong"),
      });
      label(bars ? pos : left - (narrow ? 5 : 14), bars ? bottom + 26 : pos + 4, n,
        { ...numeric, fill: muted, "text-anchor": bars ? "middle" : "end" });
    }

    if (!bars) days.forEach((d, i) =>
      label(slot(i), bottom + 27, tiny ? d.slice(0, 2) : d, { ...numeric, "text-anchor": "middle", fill: muted }));

    for (const [i, item] of series.entries()) {
      const color = tint(item.key);
      if (bars) {
        const mid = top + (i + .5) * (bottom - top) / series.length;
        const end = x(item.data[day]);
        label(pad, mid + 5, item.label, { "font-weight": 600 });
        svgElement(svg, "rect", { x: left, y: mid - 11, width: end - left, height: 22, rx: 2, fill: color });
        label(end + 8, mid + 4, item.data[day], { ...numeric, "font-weight": 600 });
      } else {
        const points = item.data.map((n, j) => [slot(j), y(n)]);
        svgElement(svg, "polyline", {
          points: points.map(p => p.join(",")).join(" "), fill: "none", stroke: color,
          "stroke-width": narrow ? 1.8 : 2.5, "stroke-dasharray": item.dash || "none",
        });
        points.forEach(([cx, cy], index) => {
          marker(svg, item, cx, cy, color, paper, (narrow ? .74 : 1) * (index === day ? 1.25 : 1));
        });
        const last = item.data.at(-1);
        label(right + (narrow ? 9 : 16), y(last) + 4, item.label, { fill: color, "font-weight": 700 });
        label(width - pad, y(last) + 4, last, { ...numeric, "font-weight": 600, "text-anchor": "end" });
      }
    }
    return svg;
  }

  const keyTitle = reserve(viz.querySelector(".viz-key h4"), "Series colors · Dark", "Series colors · Light");
  function showKey() {
    const list = viz.querySelector(".viz-key ol");
    list.replaceChildren();
    series.forEach((item, i) => {
      const card = document.createElement("li");
      const hex = value(item.key, theme);
      const key = "viz-" + (i + 1);
      card.style.setProperty("--ink", hex);
      const sample = svgElement(card, "svg", { viewBox: "0 0 132 42", "aria-hidden": "true" });
      const points = [[2,31],[34,16],[66,24],[98,10],[130,16]];
      const line = "M" + points.join("L");
      svgElement(sample, "path", { d: line + "V42H2Z", fill: hex, opacity: .09 });
      svgElement(sample, "path", { d: line, fill: "none", stroke: hex, "stroke-width": 2, "stroke-dasharray": item.dash || "none" });
      for (const [x, y] of points.slice(1,-1)) marker(sample, item, x, y, hex, value("surface", theme), .85);
      const heading = document.createElement("strong");
      heading.textContent = item.name;
      const number = document.createElement("small");
      number.textContent = "0" + (i + 1);
      const role = document.createElement("span");
      role.textContent = item.use;
      card.append(number, heading, role, copyButton("--rfs-" + key, reference(key), reference(key)),
        copyButton(hex, hex, item.name + " " + theme + " " + hex));
      list.append(card);
    });
    list.style.setProperty("--paper", value("surface", theme));
    keyTitle.textContent = "Series colors · " + (theme === "dark" ? "Dark" : "Light");
  }

  function renderPlot() {
    plot.replaceChildren(drawChart(Math.max(260, plot.clientWidth)));
  }
  const notes = {
    lines: "Use different markers and label the ends of the lines. Last week shows imports on the same weekday.",
    bars: "Start every bar at zero. Compare the same day’s imports with last week’s count.",
    table: "Align numbers by place value. Queued files are the sum of imported, skipped, and failed files.",
  };
  const chartNote = reserve(viz.querySelector("#viz-note"), ...Object.values(notes));
  function showChart() {
    const active = name => viz.querySelector('input[name="viz-' + name + '"]:checked').value;
    const nextTheme = active("theme");
    const updateKey = theme !== nextTheme;
    theme = nextTheme;
    view = active("view");
    day = Number(active("day"));
    const dataView = view === "table";
    plot.hidden = dataView;
    svgButton.disabled = dataView;
    dayPicker.hidden = false;
    dataset.classList.toggle("is-data-source", !dataView);
    for (const row of dataset.rows) {
      for (const cell of row.cells) cell.classList.toggle("viz-current-day", cell.cellIndex === day + 1);
    }
    dataset.style.backgroundColor = tint("surface");
    dataset.style.color = tint("text");
    dataset.style.setProperty("--grid", gridColor());
    for (const [i, row] of Array.from(dataset.tBodies[0].rows).entries()) {
      row.cells[0].style.color = tint(series[i].key);
    }
    renderPlot();
    if (updateKey) showKey();
    viz.querySelector("#viz-kind").textContent = view[0].toUpperCase() + view.slice(1);
    chartNote.textContent = notes[view];
    vizStatus.textContent = "[i] " + theme + " " + view + " for " + dayNames[day] +
      (gray.checked ? " in grayscale" : " in color");
  }

  svgButton.addEventListener("click", () => {
    const name = ["rfs-imports", view, view === "bars" ? days[day].toLowerCase() : "", theme,
      gray.checked ? "gray" : ""].filter(Boolean).join("-") + ".svg";
    const source = new XMLSerializer().serializeToString(drawChart(1000));
    saveFile(name, source, "image/svg+xml");
    vizStatus.textContent = "[i] Exported " + name;
  });
  viz.querySelector("#viz-csv").addEventListener("click", () => {
    const data = Array.from(dataset.rows, row => Array.from(row.cells, cell => cell.textContent).join(","));
    saveFile("rfs-imports.csv", data.join("\r\n") + "\r\n", "text/csv");
    vizStatus.textContent = "[i] Exported all seven days to rfs-imports.csv";
  });
  viz.addEventListener("change", showChart);
  // Start in the manual's theme. The preview switch only affects this chart.
  function followManual() {
    viz.querySelector('input[name="viz-theme"][value="' + scheme.content + '"]').checked = true;
    showChart();
  }
  new MutationObserver(followManual).observe(scheme, { attributes: true, attributeFilter: ["content"] });
  followManual();
  new ResizeObserver(renderPlot).observe(plot);
  for (const element of viz.querySelectorAll(".viz-controls, .viz-files, .viz-help, .viz-key")) element.hidden = false;

  // 02.4. One set of stops drives the thumbnails, preview and CSS exports.
  const lighting = document.getElementById("cyclorama");
  const stage = lighting.querySelector("#cyc-stage");
  const wash = document.createElement("div");
  wash.className = "cyc-wash";
  stage.prepend(wash);
  const choiceGroup = lighting.querySelector(".cyc-choices");
  const cueStops = lighting.querySelector("#cyc-stops");
  const cssButton = lighting.querySelector("#cyc-copy");
  const cueStatus = lighting.querySelector("#cyc-status");
  const guidance = {
    "001": ["Quiet backgrounds", "Use Blackout behind dense text or screenshots when the content needs most of the contrast."],
    "127": ["Documentation", "Use Glacial Steel for guide headers. Place the title on the left and a diagram on the right."],
    "263": ["Covers", "Use Beacon Horizon for the main RFS cover. Keep the title on the dark side of the gradient."],
    "389": ["Releases", "Use Maritime Flame for a release banner. Keep small text away from the orange edge."],
    "455": ["Case studies", "Use Warm Frost behind a project story. Pair it with dark text and a product image."],
    "512": ["Light covers", "Use Alabaster Day for the light version of an RFS cover. Set the title in dark ink."],
  };
  const cues = Array.from(choiceGroup.querySelectorAll("label"), label => {
    const input = label.querySelector("input");
    const lx = input.value;
    const name = label.querySelector("strong").textContent;
    const { mode, angle, stops } = label.dataset;
    const colors = stops.split(" ");
    const positions = label.dataset.positions.split(" ").map(value => value + "%");
    const gradient = getComputedStyle(label).getPropertyValue("--rfs-lx-" + lx).trim();
    label.style.setProperty("--cue-gradient", gradient);
    return { lx, name, mode, colors, positions, angle, gradient, input };
  });
  const declaration = cue => "background-image: " + cue.gradient + ";";

  let current;
  const cueLabel = cue => "LX " + cue.lx + " · " + cue.name + " · " + cue.angle + "° · Oklab";
  const cueSpec = reserve(lighting.querySelector("#cyc-spec-label"), ...cues.map(cueLabel));
  const cueUse = reserve(lighting.querySelector("#cyc-use"), ...Object.values(guidance).map(([use]) => use));
  const cueAdvice = reserve(lighting.querySelector("#cyc-advice"), ...Object.values(guidance).map(([, advice]) => advice));
  function chooseCue(cue) {
    if (cue === current) return;
    const [use, advice] = guidance[cue.lx];
    const label = "LX " + cue.lx + " · " + cue.name;
    const mode = cue.mode === "light" ? "Light" : "Dark";
    const isDefault = cue.lx === "263" || cue.lx === "512";
    cue.input.checked = true;
    stage.dataset.mode = cue.mode;
    stage.dataset.cue = cue.lx;
    stage.style.backgroundImage = current ? current.gradient : cue.gradient;
    wash.style.backgroundImage = cue.gradient;
    if (current && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
      const art = stage.querySelector(".cyc-art");
      for (const layer of [wash, art]) layer.getAnimations().forEach(animation => animation.cancel());
      art.animate([{ opacity: .45 }, {}], { duration: 320, easing: "ease-out" });
      wash.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 320, easing: "ease-out" });
    }
    current = cue;
    setText(lighting.querySelector("#cyc-code"), "LX " + cue.lx + " / " + mode + (isDefault ? " default" : ""));
    lighting.querySelector("#cyc-name").textContent = cue.name.replace(" ", "\n");
    cueUse.textContent = use;
    cueAdvice.textContent = advice;
    cueSpec.textContent = cueLabel(cue);
    cssButton.removeAttribute("data-feedback");
    cssButton.dataset.copyColor = declaration(cue);
    cueStops.replaceChildren(...cue.colors.map((hex, i) => {
      const button = copyButton(hex, hex, hex + " at " + cue.positions[i]);
      const position = document.createElement("span");
      position.textContent = cue.positions[i];
      button.style.setProperty("--stop", hex);
      button.querySelector("span").after(position);
      return button;
    }));
    cueStatus.textContent = "[i] " + label + ". " + advice;
  }

  choiceGroup.addEventListener("change", event => chooseCue(cues.find(cue => cue.input === event.target)));
  lighting.querySelector(".cyc-view").addEventListener("change", event => {
    stage.classList.toggle("is-gradient", event.target.value === "gradient");
  });
  lighting.querySelector("#cyc-export").addEventListener("click", () => {
    const classes = cues.map(cue =>
      "/* LX " + cue.lx + " · " + cue.name + " */\n.rfs-lx-" + cue.lx + " {\n  " + declaration(cue) + "\n}");
    saveFile("rfs-lighting-cues.css", classes.join("\n\n") + "\n", "text/css");
    cueStatus.textContent = "[i] Exported six gradients to rfs-lighting-cues.css";
  });

  // Pick an initial cue once. Navigation and theme changes preserve the user's choice.
  chooseCue(cues.find(cue => cue.lx === (scheme.content === "light" ? "512" : "263")));
  for (const element of lighting.querySelectorAll("[hidden]")) element.hidden = false;
})();
