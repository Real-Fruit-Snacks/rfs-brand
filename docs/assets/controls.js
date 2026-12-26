(() => {
  "use strict";

  const { copyButton, showMarkup, nameIssue } = window.RFSManual;
  const area = document.querySelector("#controls");
  const find = selector => area.querySelector(selector);
  const lab = find(".control-lab");
  const tabs = find(".control-tabs");
  const stage = find(".control-stage");
  const variant = find("#control-style");
  const disabled = find("#control-disabled");
  const result = find("#control-result");
  const advice = find("#control-advice");
  const dependency = find("#control-dependency");
  const buttonCode = find("#snip-buttons");
  const formCode = find("#snip-forms");
  const action = find("#control-action");
  const dialog = find("#control-remove");
  const sample = find('[data-control="buttons"] img');
  const choices = find("#control-choices");
  const slider = find("#ctrl-fader-demo");
  const repo = find("#demo-repo-input");
  const repoHint = find("#demo-repo-hint");
  const nameFormat = repoHint.textContent;
  const cueSelect = find("#demo-cue-select");
  const groupLabels = {
    buttons: "Button style", checks: "Checkbox style", switches: "Switch style",
    radios: "Selection style", fields: "Field type", fader: "Step size", filters: "Filter chips",
  };
  const variants = {
    buttons: [
      ["beacon", "Beacon", "Use one bright button for the main action. Download SVG saves the Afterglow landscape."],
      ["steel", "Steel", "Use Steel for a routine action that should stand out less than the main button."],
      ["horizon", "Horizon", "Reserve the moving gradient for a featured action, such as a primary download."],
      ["outline", "Outline", "Use an outline for an alternative action beside a primary button."],
      ["ghost", "Ghost", "Use a quiet button for an optional action in a toolbar or compact panel."],
      ["copy", "Copy to clipboard", "Copy the artwork filename. A check replaces the copy icon when the clipboard accepts the text."],
      ["arm", "Two-step action", "Press once to prepare the download, then confirm within three seconds. The button returns to its initial state if you wait."],
      ["fault", "Fault", "Use this for the final action in a confirmation. This example only removes the preview."],
      ["fault-soft", "Soft fault", "Use a softer warning when the action sits alongside routine controls. The preview can be restored."],
      ["fault-outline", "Outlined fault", "Use a red outline for a secondary removal action. Confirm before changing anything."],
    ],
    checks: [
      ["rfs-check", "Ink draw", "Use checkboxes for independent choices. The dash means some files are selected. Select all files changes the group."],
      ["rfs-check-shutter", "Shutter", "A sliding fill marks the selection. Try unchecking one file to see the mixed state."],
      ["rfs-check-token", "Bracket", "The bracketed mark fits dense technical lists. The parent reflects the individual file choices."],
    ],
    switches: [
      ["rfs-switch", "Slide", "Use a switch when a change applies immediately. Light artwork affects this preview only."],
      ["rfs-switch-breaker", "Breaker", "The rocker changes position and shows its state in words. Use it for an on or off setting."],
      ["rfs-switch-patch", "Patch", "Use the square switch in compact tool panels. Its position and fill change together."],
    ],
    radios: [
      ["reticle", "Reticle jump", "Choose one size. The center follows the selection. Use the arrow keys to compare the icons at their actual sizes."],
      ["aperture", "Aperture hop", "A ring moves to the selected option. Use this for a short group of two to four choices."],
      ["plain", "Standard", "Use stationary markers when options wrap or sit far apart. One option stays selected."],
      ["segmented", "Segmented", "Use segments for short, related choices. Try the arrow keys, Home, or End while the control has focus."],
    ],
    fields: [
      ["text", "Text input", "Label the field and explain the format. Try spaces or uppercase letters to see the correction."],
      ["select", "Select menu", "Use a menu for a longer list. Each cue name includes its number so it is identifiable without the color."],
    ],
    fader: [
      ["1", "1% · Fine", "Use small steps for precise changes. Drag the handle or use the arrow keys to adjust the artwork opacity."],
      ["5", "5% · Medium", "Use five-point steps to compare nearby settings. The value rounds to the nearest step."],
      ["10", "10% · Coarse", "Use larger steps for quick comparisons. Home and End move to the limits."],
    ],
    filters: [
      ["chips", "Filter chips", "Use chips for filters that can be combined. Toggle either file type to change the list. The number on each chip is its file count."],
    ],
  };

  const size = window.RFS.reserveLabel;
  const nameHint = size(repoHint, ...window.RFSManual.nameMessages);
  const artworkName = size(find("#control-art-name"), "Light artwork");
  const variantLabel = size(find('label[for="control-style"]'), ...Object.values(groupLabels));
  const classLabel = size(find("#control-class"), ".rfs-btn-fault-outline", ".rfs-btn-copy-morph", ".rfs-switch-breaker");
  const adviceLabel = size(advice, ...Object.values(variants).flat().map(choice => choice[2]));
  const extra = {
    arm: "Handle the rfs:armed-confirm event to start your action.",
    fault: "Handle the dialog’s return value in your app.",
    filters: "Use each chip’s aria-pressed value to filter your own list.",
  };
  const dependencyLabel = size(dependency, ...Object.values(extra));
  const resultLabel = size(result, "[!] Confirm within 3 seconds", "[x] Clipboard unavailable", "[ok] Download requested");
  let type, panel, variantKey;
  let iconSize = 24;
  const saved = new Map();
  const cues = Array.from(document.querySelectorAll(".cyc-choices label"));
  for (const cue of cues) {
    const id = cue.querySelector("input").value;
    cueSelect.add(new Option("LX " + id + " · " + cue.querySelector("strong").textContent, id, id === "263", id === "263"));
  }

  function report(state, text) {
    result.dataset.state = state;
    resultLabel.textContent = "[" + state + "] " + text;
  }

  function sprite(name) {
    return '<svg class="rfs-icon rfs-icon-sm" aria-hidden="true"><use href="assets/rfs-icons.svg#rfs-i-' + name + '"/></svg>';
  }

  function buildAction() {
    sample.hidden = false;
    const path = sample.getAttribute("src");
    const icon = sprite("download");
    const unavailable = disabled.checked ? " disabled" : "";
    if (variantKey === "copy") {
      // Use the same paths as Chapter 04. A sprite use cannot animate the check stroke.
      const art = name => document.querySelector('[data-icon-name="' + name + '"] svg').cloneNode(true);
      const sheets = art("copy");
      sheets.querySelector(".rfs-p-chk")?.remove();
      const tick = art("check");
      sheets.setAttribute("class", "ico-clip");
      tick.setAttribute("class", "ico-check");
      action.innerHTML = '<button class="rfs-btn-copy-morph" type="button" aria-label="Copy filename" data-rfs-copy-text="rfs-horizon-dark.svg"' + unavailable + '>\n' +
        '  <span class="rfs-copy-ico" aria-hidden="true">' + sheets.outerHTML + tick.outerHTML + '</span>\n' +
        '  <span data-rfs-copy-label role="status">Copy filename</span>\n</button>';
    } else if (variantKey === "arm") {
      action.innerHTML = '<button type="button" class="rfs-btn-arm" data-rfs-arm data-arm-idle="Prepare SVG" ' +
        'data-arm-confirm="Confirm download" data-arm-done="[ok] Requested"' + unavailable + '>Prepare SVG</button>';
    } else if (variantKey.startsWith("fault")) {
      action.innerHTML = '<button type="button" class="rfs-btn rfs-btn-' + variantKey + '" command="show-modal" commandfor="control-remove"' + unavailable + '>\n  ' +
        sprite("trash") + '\n  Remove preview\n</button>';
    } else {
      const start = disabled.checked ? '<button type="button" disabled' : '<a href="' + path + '" download';
      action.innerHTML = start + ' class="rfs-btn rfs-btn-' + variantKey + '">\n  ' + icon +
        '\n  Download SVG\n' + (disabled.checked ? '</button>' : '</a>');
    }
    window.RFS.initMotion(action);
  }

  function buildRadios() {
    const sizes = [16, 24, 32];
    if (variantKey === "segmented") {
      choices.innerHTML = '<div class="rfs-segmented" data-rfs-segmented role="radiogroup" aria-label="Icon size">\n' +
        '  <div class="rfs-seg-indicator" aria-hidden="true"></div>\n' +
        sizes.map(n => '  <button type="button" role="radio" aria-checked="' + (iconSize === n) + '" value="' + n + '">' + n + ' px</button>').join("\n") +
        '\n</div>';
    } else {
      const jump = variantKey === "plain" ? "" : ' data-rfs-radio-jump="' + variantKey + '"';
      choices.innerHTML = '<div class="rfs-radio-group" role="radiogroup" aria-label="Icon size"' + jump + '>\n' +
        sizes.map(n => '  <label class="rfs-radio-label"><input type="radio" name="icon-size" class="rfs-radio" value="' + n + '"' +
          (iconSize === n ? ' checked' : '') + '>' + n + ' px</label>').join("\n") + '\n</div>';
    }
    window.RFS.initMotion(choices);
  }

  function applyVariant() {
    variantKey = variant.value;
    const choice = variants[type].find(row => row[0] === variantKey);
    adviceLabel.textContent = choice[2];
    dependencyLabel.textContent = "";
    switch (type) {
      case "buttons":
        buildAction();
        if (variantKey === "arm") dependencyLabel.textContent = extra.arm;
        else if (variantKey.startsWith("fault")) dependencyLabel.textContent = extra.fault;
        break;
      case "switches":
      case "checks":
        panel.querySelectorAll("input").forEach(input => input.className = variantKey);
        break;
      case "radios":
        buildRadios();
        break;
      case "fields":
        find("#control-slug").hidden = variantKey !== "text";
        find("#control-cue").hidden = variantKey !== "select";
        break;
      case "fader": {
        const value = Number(slider.value);
        slider.step = variantKey;
        slider.value = String(Math.round(value / Number(variantKey)) * Number(variantKey));
        slider.dispatchEvent(new Event("input"));
        break;
      }
      case "filters":
        dependencyLabel.textContent = extra.filters;
        break;
    }
    panel.querySelectorAll("input, select, button").forEach(control => { control.disabled = disabled.checked; });
    render();
  }

  function updatePreview() {
    if (type === "buttons") {
      report("i", variantKey === "arm" ? "Ready to prepare" : "Ready");
    } else if (type === "checks") {
      const files = panel.querySelectorAll('[name="files"]');
      const count = Array.from(files).filter(input => input.checked).length;
      report("i", count + " of " + files.length + " selected");
    } else if (type === "switches") {
      const light = find("#demo-auto-sync").checked;
      const mode = light ? "light" : "dark";
      panel.querySelector("img").src = "assets/rfs-horizon-" + mode + ".svg?v=3.3.2";
      artworkName.textContent = light ? "Light artwork" : "Dark artwork";
      report("i", light ? "On" : "Off");
    } else if (type === "radios") {
      iconSize = Number(choices.querySelector('input:checked, [aria-checked="true"]').value);
      panel.querySelector(".control-symbols").style.setProperty("--demo-size", iconSize + "px");
      report("i", iconSize + " × " + iconSize + " px");
    } else if (type === "fields" && variantKey === "text") {
      const issue = nameIssue(repo.value);
      repo.setCustomValidity(issue);
      repo.setAttribute("aria-invalid", String(Boolean(issue)));
      nameHint.textContent = issue || nameFormat;
      report(issue ? "x" : "ok", issue ? (repo.value ? "Check name" : "Name required") : "Valid format");
    } else if (type === "fields") {
      panel.querySelector(".control-gradient").style.background = "var(--rfs-lx-" + cueSelect.value + ")";
      report("i", "LX " + cueSelect.value);
    } else if (type === "fader") {
      panel.querySelector("img").style.opacity = slider.value / 100;
      report("i", "Range 0–100%");
    } else {
      const formats = Array.from(panel.querySelectorAll('[aria-pressed="true"] .k'), token => token.textContent.slice(1, -1));
      const rows = panel.querySelectorAll("li");
      let count = 0;
      for (const row of rows) {
        row.hidden = !formats.includes(row.textContent.split(".").pop());
        if (!row.hidden) count++;
      }
      panel.querySelector("p").hidden = count > 0;
      report("i", count + " of " + rows.length + " files");
    }
    if (disabled.checked) report("i", "Disabled");
  }

  // Copy the native state, omitting generated indicator positions, timers and
  // event-binding flags. All user input is serialized by the DOM as text.
  function portable(node) {
    // Keep starter-relative asset paths. Inert clones avoid extra requests.
    const clone = document.createElement("template").content.ownerDocument.importNode(node, true);
    const source = [node, ...node.querySelectorAll("*")];
    const targets = [clone, ...clone.querySelectorAll("*")];
    targets.forEach((el, index) => {
      const original = source[index];
      if (original === repoHint) el.textContent = nameFormat;
      if (el.matches("input")) {
        if (["radio", "checkbox"].includes(el.type)) el.toggleAttribute("checked", original.checked);
        else el.setAttribute("value", original.value);
        el.removeAttribute("aria-invalid");
        el.removeAttribute("aria-valuetext");
      }
      if (el.matches("option")) el.toggleAttribute("selected", original.selected);
      if (el.matches(".rfs-copy-ico svg")) el.before("\n    ");
      if (el.matches(".ico-check")) el.after("\n  ");
      for (const attr of Array.from(el.attributes)) {
        if (/^data-rfs-.*-bound$/.test(attr.name) ||
            ["style", "tabindex", "data-switch-fallback", "data-armed", "data-copied", "open"].includes(attr.name)) {
          el.removeAttribute(attr.name);
        }
      }
      if (el.matches("[data-rfs-arm]")) el.textContent = el.dataset.armIdle;
      if (el.matches("[data-rfs-copy-label]")) el.textContent = "Copy filename";
    });
    clone.querySelector(".rfs-radio-flyer")?.remove();
    if (clone.matches(".control-list, .control-files")) clone.removeAttribute("class");
    clone.querySelectorAll("#ctrl-indet-btn, #demo-auto-sync").forEach(el => el.removeAttribute("id"));
    if (clone.matches("select")) {
      for (const option of clone.options) option.before("\n  ");
      clone.append("\n");
    }
    // Trim only the source file's left margin. Keep the example's own nesting.
    const html = clone.outerHTML;
    const margin = html.match(/\n( +)<\/\w+>$/)?.[1];
    return margin ? html.split("\n" + margin).join("\n") : html;
  }

  function render() {
    updatePreview();
    let nodes, token;
    switch (type) {
      case "buttons":
        nodes = [action.firstElementChild];
        token = nodes[0].classList.item(nodes[0].classList.length - 1);
        if (variantKey.startsWith("fault")) nodes.push(dialog);
        break;
      case "checks":
        nodes = [panel.querySelector("[data-rfs-check-group]")];
        token = variantKey;
        break;
      case "switches":
        nodes = [panel.querySelector("label")];
        token = variantKey;
        break;
      case "radios":
        nodes = [choices.firstElementChild];
        token = variantKey === "segmented" ? "rfs-segmented" : "rfs-radio";
        break;
      case "fields":
        nodes = variantKey === "text" ? Array.from(find("#control-slug").children) : [panel.querySelector('label[for="demo-cue-select"]'), cueSelect];
        token = variantKey === "text" ? "rfs-input" : "rfs-select";
        break;
      case "fader":
        nodes = [panel.querySelector("label"), find("#ctrl-fader-out"), slider];
        token = "rfs-fader";
        break;
      case "filters":
        nodes = [panel.querySelector(".control-files")];
        token = "rfs-chip";
    }
    classLabel.textContent = "." + token;
    buttonCode.hidden = type !== "buttons";
    formCode.hidden = !buttonCode.hidden;
    const output = buttonCode.hidden ? formCode : buttonCode;
    showMarkup(output, nodes.map(portable).join("\n"));
    output.parentElement.scrollTop = 0;
  }

  function changeType() {
    if (type) saved.set(type, { variant: variant.value, disabled: disabled.checked });
    type = tabs.querySelector(":checked").value;
    panel = stage.querySelector('[data-control="' + type + '"]');
    Array.from(stage.children).forEach(item => { item.hidden = item !== panel; });
    variantLabel.textContent = groupLabels[type];
    variant.replaceChildren(...variants[type].map(([value, name]) => new Option(name, value)));
    variant.disabled = variants[type].length === 1;
    variant.value = saved.get(type)?.variant || variants[type][0][0];
    disabled.checked = saved.get(type)?.disabled || false;
    applyVariant();
  }

  action.addEventListener("click", event => {
    if (event.target.closest("a[download]")) report("ok", "Download requested");
    if (event.target.closest("[data-rfs-arm]")) {
      const button = action.querySelector("button");
      if (button.dataset.armed === "armed") {
        report("!", "Confirm within 3 seconds");
        setTimeout(() => {
          if (type === "buttons" && button.isConnected && button.dataset.armed === "idle") report("i", "Ready to prepare");
        }, 3010);
      }
    }
  });
  action.addEventListener("rfs:armed-confirm", () => {
    const link = document.createElement("a");
    link.href = sample.src;
    link.download = "rfs-horizon-dark.svg";
    link.click();
    report("ok", "Download requested");
  });
  action.addEventListener("rfs:copy", event => {
    report(event.detail.copied ? "ok" : "x", event.detail.copied ? "Filename copied" : "Clipboard unavailable");
  });
  dialog.addEventListener("close", () => {
    const removed = dialog.returnValue === "remove";
    dialog.returnValue = "";
    if (!removed) return report("i", "Preview kept");
    sample.hidden = true;
    report("ok", "Preview removed");
    const restore = document.createElement("button");
    restore.className = "rfs-btn rfs-btn-outline";
    restore.type = "button";
    restore.textContent = "Restore preview";
    restore.addEventListener("click", () => {
      applyVariant();
      action.firstElementChild.focus();
      report("ok", "Preview restored");
    });
    action.replaceChildren(restore);
    restore.focus();
  });

  tabs.addEventListener("change", changeType);
  variant.addEventListener("change", applyVariant);
  disabled.addEventListener("change", applyVariant);
  stage.addEventListener("change", render);
  stage.addEventListener("input", event => {
    if (event.target === slider || event.target === repo) render();
  });
  const copy = copyButton("current control", () => (buttonCode.hidden ? formCode : buttonCode).textContent, "HTML", lab);
  find(".control-code .rfs-code-head").append(copy);
  tabs.hidden = find(".control-inspector").hidden = find(".control-code").hidden = false;
  window.RFS.initMotion(lab);
  changeType();
})();

/* 05.2 · One export drives all four indicators. */
(() => {
  const { codeSample, setText, status } = window.RFSManual;
  const root = document.getElementById("loaders");
  const get = id => root.querySelector("#ld-" + id);
  const sample = codeSample("snip-loaders", "progress indicator");
  const input = get("scrub");
  const run = get("sim-btn");
  const loaderStatus = window.RFS.reserveLabel(get("status"),
    "[i] Reduced motion · set progress with the slider", "[i] Working · total unknown", "[ok] Export complete");
  const known = get("mode-det");
  const unknown = get("mode-ind");
  const choice = get("choice");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let timer, paused = false;

  function draw() {
    const value = Number(input.value);
    const busy = input.disabled;
    const done = !busy && value === 100;
    const label = busy ? "Working" : value + "%";
    const amount = busy ? "" : ' value="' + value + '"';
    const current = busy ? "" : ' aria-valuenow="' + value + '"';
    const led = busy ? "indeterminate" : value;
    const bar = cls => '<progress class="' + cls + '" max="100"' + amount + ' aria-label="Export"></progress>';
    const ring = busy ? "…" : done ? "OK" : label;
    for (const name of ["dmx", "beam", "ring"]) {
      if (busy) get(name).removeAttribute("value");
      else get(name).value = value;
      get(name).setAttribute("aria-valuetext", label);
    }
    window.RFS.setLadder(get("led"), busy ? null : value);
    root.dataset.done = String(done);
    setText(get("led-val"), busy ? label : get("led").querySelectorAll(".is-lit").length + " / 20");
    setText(get("dmx-val"), label);
    setText(get("beam-val"), label);
    setText(get("ring-txt"), ring);
    setText(get("scrub-out"), busy ? "—" : label);
    const examples = [
      '<div class="rfs-progress-dmx-shell">\n  ' + bar("rfs-progress-dmx") + '\n</div>',
      bar("rfs-progress"),
      '<div class="rfs-led-ladder" data-rfs-led-ladder data-rfs-led-value="' + led + '"\n  role="progressbar" aria-label="Export" aria-valuemin="0" aria-valuemax="100"' + current + '></div>',
      '<div class="rfs-ring-wrap">\n  ' + bar("rfs-progress-ring") + '\n  <span class="rfs-ring-label" aria-hidden="true">' + ring + '</span>\n</div>',
    ];
    sample(examples[choice.selectedIndex]);
    const state = busy ? "Working · total unknown" : done ? "Export complete" : reduced.matches ? "Reduced motion · set progress with the slider" :
      timer ? "Exporting" : paused ? "Paused" : "Export preview";
    if (get("status").textContent.slice(4) !== state) {
      status(loaderStatus, done ? "ok" : "i", state);
      get("status").dataset.state = loaderStatus.dataset.state;
    }
    run.disabled = busy || reduced.matches;
    run.textContent = timer ? "Pause" : paused ? "Resume" : done ? "Run again" : "Run demo";
  }
  function stop(pause = false) {
    clearInterval(timer);
    timer = null;
    paused = pause;
  }
  function toggle(busy) {
    stop();
    known.setAttribute("aria-pressed", String(!busy));
    unknown.setAttribute("aria-pressed", String(busy));
    input.disabled = busy;
    input.setAttribute("aria-valuetext", busy ? "Total unknown" : input.value + "%");
    draw();
  }
  known.addEventListener("click", () => toggle(false));
  unknown.addEventListener("click", () => toggle(true));
  reduced.addEventListener("change", () => { stop(); draw(); });
  choice.addEventListener("change", draw);
  input.addEventListener("input", e => {
    if (e.isTrusted) stop();
    draw();
  });
  run.addEventListener("click", () => {
    if (timer) {
      stop(true);
      draw();
      return;
    }
    if (!paused) input.value = 0;
    paused = false;
    timer = setInterval(() => {
      input.stepUp();
      if (input.value === "100") stop();
      input.dispatchEvent(new Event("input"));
    }, 40);
    input.dispatchEvent(new Event("input"));
  });
  window.RFS.initMotion(root);
  draw();
})();

/* 05.3 · The shell preview uses the published scroll region. */
(() => {
  const shell = document.querySelector("#shell-example");
  const files = shell.querySelector(".rfs-scroll-region");
  const sort = shell.querySelector("#shell-sort");
  const back = shell.querySelector("#shell-back"), home = shell.querySelector("#shell-home");
  const browse = shell.querySelector("#shell-browse"), about = shell.querySelector("#shell-about");
  const info = document.querySelector("#shell-info");
  const position = window.RFS.reserveLabel(document.querySelector("#shell-position"),
    "[i] Welcome · 12 files", "[i] Files 10–12 of 12");
  const update = () => {
    if (files.hidden) return;
    const box = files.getBoundingClientRect();
    const links = Array.from(files.children);
    const visible = links.filter(el => {
      const rect = el.getBoundingClientRect();
      return rect.bottom > box.top && rect.top < box.bottom;
    });
    const start = links.indexOf(visible[0]) + 1;
    position.textContent = "[i] Files " + start + "–" + (start + visible.length - 1) + " of " + links.length;
  };
  function showHome(welcome, focus = true) {
    shell.toggleAttribute("data-home", welcome);
    home.hidden = about.hidden = !welcome;
    files.hidden = back.hidden = sort.hidden = welcome;
    if (welcome) {
      position.textContent = "[i] Welcome · " + files.children.length + " files";
    } else {
      files.scrollTop = 0;
      update();
    }
    if (focus) {
      const target = welcome ? browse : files;
      target.focus({ preventScroll: true });
      target.scrollIntoView({ block: "nearest", behavior: "instant" });
    }
  }
  const sorted = Array.from(files.children).sort((a, b) => a.textContent.trim().localeCompare(b.textContent.trim(), "en"));
  files.append(...sorted);
  showHome(true, false);
  browse.addEventListener("click", () => showHome(false));
  back.addEventListener("click", () => showHome(true));
  about.addEventListener("click", () => info.showModal());
  info.addEventListener("close", () => about.focus({ preventScroll: true }));
  shell.addEventListener("keydown", e => {
    if (!files.hidden && e.key === "Escape") { e.stopPropagation(); showHome(true); }
  });
  for (const radio of document.querySelectorAll('[name="app-width"]')) {
    radio.addEventListener("change", () => shell.toggleAttribute("data-phone", radio.value === "compact"));
  }
  document.querySelector("#shell-guides").addEventListener("change", e => shell.toggleAttribute("data-guides", e.target.checked));
  sort.addEventListener("click", () => {
    const reversed = sort.getAttribute("aria-pressed") === "true";
    sort.setAttribute("aria-pressed", String(!reversed));
    files.append(...(reversed ? sorted : [...sorted].reverse()));
    files.scrollTop = 0;
    update();
  });
  files.addEventListener("scroll", update, { passive: true });
  // Layout changes caused by the status belong to the next paint.
  new ResizeObserver(() => requestAnimationFrame(update)).observe(files);
  window.RFSManual.codeSample("shell-code", "app shell")(
    `<body class="rfs-shell">
  <header class="rfs-shell-header">
    <span id="back" hidden><button class="rfs-btn rfs-btn-ghost">Back</button></span>
    Artwork files
  </header>
  <main class="rfs-scroll-region" tabindex="0" aria-label="Artwork files">
    <section class="rfs-welcome" id="welcome" hidden>
      <div class="rfs-welcome-copy">
        <h1>Afterglow</h1>
        <button id="browse" class="rfs-btn rfs-btn-beacon">Browse files</button>
      </div>
      <img class="rfs-welcome-art" src="assets/landscapes/afterglow.webp" alt="">
    </section>
    <div id="files" tabindex="-1">
      <a class="rfs-btn rfs-btn-outline" href="assets/landscapes/afterglow.webp" download>Afterglow · WebP</a>
    </div>
  </main>
  <script>
    const get = id => document.getElementById(id);
    function showFiles(open, focus = true) {
      get("welcome").hidden = open;
      get("back").hidden = get("files").hidden = !open;
      document.querySelector("main").scrollTop = 0;
      if (focus) get(open ? "files" : "browse").focus();
    }
    get("browse").onclick = () => showFiles(true);
    get("back").querySelector("button").onclick = () => showFiles(false);
    showFiles(false, false);
  </script>
</body>`
  );
})();

/* 05.4 · Real recovery with a simulated initial error. */
(() => {
  const { codeSample, status } = window.RFSManual;
  const root = document.querySelector("#dialogs");
  const feedback = root.querySelector('[name="feedback-type"]').closest("fieldset");
  const samples = ["snip-dialog", "snip-accordion", "snip-states"].map(id => ({
    box: document.getElementById(id).closest(".rfs-code-card"),
    render: codeSample(id, "message example"),
  }));
  const source = {
    confirm: '<button command="show-modal" commandfor="rfs-confirm-delete-demo">Delete sample</button>\n' +
      document.getElementById("rfs-confirm-delete-demo").outerHTML.replace(/\n  /g, "\n"),
    notice: `<button type="button" class="rfs-btn rfs-btn-outline" popovertarget="save-notice">Show notification</button>
<div id="save-notice" class="rfs-toast-region" popover="auto" role="region" aria-label="Notifications">
  <div class="rfs-toast is-ok">
    <span role="status">[ok] Preview saved.</span>
    <button type="button" class="rfs-toast-close" popovertarget="save-notice"
      popovertargetaction="hide" aria-label="Dismiss notification">
      <svg class="rfs-icon rfs-icon-sm" aria-hidden="true">
        <use href="assets/rfs-icons.svg#rfs-i-close"/>
      </svg>
    </button>
  </div>
</div>`,
    loading: '<div aria-busy="true" aria-label="Loading details">\n  <span class="rfs-skeleton" style="width: 8rem"></span>\n</div>',
    recover: '<div class="rfs-state-box is-error">\n  <p role="status">[x] Preview unavailable</p>\n' +
      '  <button type="button" class="rfs-btn rfs-btn-beacon">Retry preview</button>\n</div>',
  };
  function select() {
    const type = feedback.querySelector(":checked").value;
    for (const panel of root.querySelectorAll("[data-message]")) panel.hidden = panel.dataset.message !== type;
    const selected = type === "confirm" ? 0 : type === "notice" ? 1 : 2;
    samples.forEach(({ box }, i) => box.hidden = i !== selected);
    samples[selected].render(source[type]);
    samples[selected].box.querySelector("pre").scrollTop = 0;
  }
  feedback.addEventListener("change", select);
  select();

  const button = root.querySelector("#retry-state-btn");
  const retryLabel = window.RFS.reserveLabel(button, "Show error again");
  const box = root.querySelector("#retry-box");
  const image = box.querySelector("img");
  const message = box.querySelector("[role=status]");
  const retryMessages = { x: "Preview unavailable", i: "Loading preview", ok: "Preview loaded" };
  const label = state => "[" + state + "] " + retryMessages[state];
  const retryText = window.RFS.reserveLabel(message, ...Object.keys(retryMessages).map(label));
  function setRetryState(state) {
    message.dataset.state = state;
    retryText.textContent = label(state);
  }
  function report(success) {
    button.disabled = false;
    image.hidden = !success;
    box.classList.toggle("is-error", !success);
    box.querySelector("p").hidden = success;
    setRetryState(success ? "ok" : "x");
    retryLabel.textContent = success ? "Show error again" : "Retry preview";
  }
  button.addEventListener("click", async () => {
    if (!image.hidden) return report(false);
    button.disabled = true;
    setRetryState("i");
    image.src = "assets/rfs-horizon-dark.svg?v=3.3.2";
    try {
      await image.decode();
      report(true);
    } catch {
      report(false);
    }
  });
})();
