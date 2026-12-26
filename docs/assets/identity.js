(() => {
  "use strict";

  const { setText } = window.RFSManual;
  const chapter = document.getElementById("identity");
  const find = selector => chapter.querySelector(selector);
  const settings = find(".logo-settings");
  const artwork = find("#proof-image");
  const notes = chapter.querySelectorAll("#logo-usage [data-variant]");

  // The account picture stays the same on either surface.
  function files(variant, surface) {
    if (variant === "profile") {
      return {
        aspect: 1,
        units: "1024 × 1024 u",
        pixels: "512 × 512 px",
        svg: "assets/rfs-avatar-dark.svg?v=3.3.2",
        png: "assets/rfs-avatar-dark-512.png?v=3.3.2",
      };
    }
    const name = "rfs-sunrise-" + variant + "-" + surface;
    const dimensions = {
      horizontal: [400, 64, 800, 128],
      stacked: [300, 180, 512, 308],
      small: [64, 64, 48, 48],
    };
    const [w, h, width, height] = dimensions[variant] || [64, 64, 1024, 1024];
    const version = variant === "small" ? "?v=sunrise-2" : "?v=3.3.2";
    return {
      aspect: w / h,
      svg: "assets/identity/" + name + ".svg" + version,
      png: "assets/identity/" + name + "-" + width + ".png" + version,
      units: w + " × " + h + " u",
      pixels: width + " × " + height + " px",
    };
  }

  const selected = name => settings.querySelector('input[name="' + name + '"]:checked');
  const label = input => input.labels[0].textContent.trim();
  const placement = find(".placement");
  const views = find(".placement-views");
  const art = find("#placement-art");
  const slider = find("#logo-width");
  const exact = find("#width-value");
  const sizes = { header: 320, cover: 240, profile: 192 };
  const layout = () => placement.querySelector('input[name="placement"]:checked').value;
  const area = find(".measure-area");
  const pageWidths = { header: 800, cover: 800, profile: 1024 };
  const clearance = (aspect, width) => Math.ceil(aspect === 1 ? width * 14 / 64 : width / aspect / 4);

  // Reserve room for the widest drawing, including its clear space. Keep the
  // same scale at every slider position, even when we switch to the tile.
  const maxWidth = Number(slider.max);
  const fullWidths = {}, fullHeights = {};
  for (const [context, variant] of Object.entries({ header: "horizontal", cover: "stacked", profile: "profile" })) {
    const { aspect } = files(variant, "dark");
    fullWidths[context] = maxWidth + 2 * clearance(aspect, maxWidth);
    // A compact tile just below the lockup threshold can be taller than the lockup.
    fullHeights[context] = Math.max(159 + 2 * clearance(1, 159),
      maxWidth / aspect + 2 * clearance(aspect, maxWidth));
  }
  function fitDrawing() {
    const available = area.clientWidth - 8;
    if (available <= 0) return;
    const fraction = Math.min(1, available / fullWidths[layout()],
      (area.clientHeight - 8) / fullHeights[layout()]);
    const percent = Math.max(1, Math.floor(100 * fraction));
    views.style.setProperty("--drawing-scale", percent / 100);
    find("#drawing-scale").textContent = percent === 100 ? "Actual size" : "Scale " + percent + "%";
  }
  new ResizeObserver(fitDrawing).observe(area);

  function drawPlacement() {
    const context = layout();
    const width = sizes[context];
    const profile = context === "profile";
    const variant = profile ? "profile" : width < 160 ? "tile" : context === "header" ? "horizontal" : "stacked";
    const name = { tile: "Tile", horizontal: "Horizontal", stacked: "Stacked", profile: "Profile" }[variant];
    const surface = selected("surface").value;
    const file = files(variant, surface);
    const height = width / file.aspect;
    // Round the clearance outwards. The artwork itself keeps the SVG's exact ratio.
    const gap = clearance(file.aspect, width);
    const artworkSize = width + " × " + Math.round(height * 10) / 10 + " px";
    const bounds = (width + 2 * gap) + " × " + (Math.ceil(height) + 2 * gap) + " px";

    views.dataset.layout = context;
    fitDrawing();
    views.style.setProperty("--logo-width", width);
    views.style.setProperty("--logo-aspect", file.aspect);
    views.style.setProperty("--logo-gap", gap);
    views.style.setProperty("--page-width", pageWidths[context]);
    find("#example-width").textContent = pageWidths[context] + " px wide";
    views.querySelectorAll(".placement-image").forEach(img => {
      if (img.getAttribute("src") !== file.svg) img.src = file.svg;
    });
    const title = profile ? "RFS Afterglow profile picture" : "RFS Sunrise / " + name + " on " + surface;
    find(".measured-art img").alt = title;
    find("#placement-label").textContent = name;
    find("#placement-size").textContent = artworkSize;
    find("#placement-inset").textContent = gap + " px";
    find("#placement-bounds").textContent = bounds;
    const download = find("#placement-file");
    download.href = profile ? file.png : file.svg;
    const action = profile ? "Save PNG" : "Source SVG";
    download.lastChild.textContent = action;
    download.setAttribute("aria-label", action + " · " + title);
    slider.setAttribute("aria-valuetext", width + " pixels");
    const guidance = variant === "tile" ? "compact" : context;
    const [topic, tip] = placementGuidance[guidance];
    placementTitle.textContent = topic;
    placementAdvice.textContent = profile
      ? "Leave " + gap + " px between the picture and nearby text. Upload the full square and let GitHub crop it."
      : tip;
  }
  const placementGuidance = {
    header: ["Site headers", "Keep text and controls at least a quarter of the logo’s height away from the artwork."],
    cover: ["Covers", "Center the stacked logo. Leave a quarter of its height clear on each side."],
    profile: ["GitHub profile"],
    compact: ["Narrow layouts", "The tile replaces the full name below 160 px. Increase the width to bring the name back."],
  };
  const placementTitle = window.RFS.reserveLabel(find("#placement-context"), ...Object.values(placementGuidance).map(([title]) => title));
  const placementAdvice = window.RFS.reserveLabel(find("#placement-tip"),
    ...Object.values(placementGuidance).map(([, tip]) => tip || "Leave 105 px between the picture and nearby text. Upload the full square and let GitHub crop it."));
  function announcePlacement() {
    find("#placement-status").textContent = "[i] " + find("#placement-label").textContent +
      " · " + find("#placement-size").textContent + ". Leave " + find("#placement-inset").textContent + " on each side. Total area " +
      find("#placement-bounds").textContent + ".";
  }
  function setWidth(width) {
    sizes[layout()] = width;
    slider.value = width;
    if (exact.valueAsNumber !== width) exact.value = width;
    drawPlacement();
  }
  slider.addEventListener("input", () => setWidth(slider.valueAsNumber));
  slider.addEventListener("change", announcePlacement);
  exact.addEventListener("input", () => {
    if (exact.value && exact.validity.valid) setWidth(exact.valueAsNumber);
  });
  exact.addEventListener("change", () => {
    // Use the range control's native bounds and step when completing a typed value.
    slider.value = exact.value || sizes[layout()];
    setWidth(slider.valueAsNumber);
    announcePlacement();
  });
  placement.querySelector("fieldset").addEventListener("change", () => {
    setWidth(sizes[layout()]);
    fitDrawing();
    announcePlacement();
  });
  art.addEventListener("change", () => {
    settings.querySelector('input[name="surface"][value="' + art.value + '"]').checked = true;
    render();
    announcePlacement();
  });

  function render() {
    const variant = selected("variant");
    const surface = selected("surface").value;
    const title = variant.value === "profile" ? "Afterglow / Profile" : "Sunrise / " + label(variant);
    const file = files(variant.value, surface);
    find(".logo-canvas").dataset.variant = variant.value;
    chapter.querySelectorAll(".logo-proof, .placement-views").forEach(proof => proof.dataset.surface = surface);
    chapter.querySelectorAll("[data-logo]").forEach(img => {
      img.src = files(img.dataset.logo, surface).svg;
    });
    artwork.src = file.svg;
    artwork.alt = "RFS " + title + " on " + surface;
    setText(find("#proof-title"), title);
    setText(find("#proof-spec"), file.units);
    setText(find("#proof-png"), file.pixels);
    notes.forEach(note => {
      note.hidden = note.dataset.variant !== variant.value;
    });
    const bundle = find("#logo-set");
    const profile = variant.value === "profile";
    bundle.href = profile ? bundle.dataset.portrait : bundle.dataset.sunrise;
    setText(bundle, profile ? "Download artwork · ZIP" : "Download Sunrise set · ZIP");
    const status = find("#logo-status");
    status.textContent = "[i] " + artwork.alt + ". PNG " + file.pixels;
    for (const format of ["svg", "png"]) {
      const link = find("#logo-" + format);
      link.href = file[format];
      link.title = file[format].split("/").pop();
      link.setAttribute("aria-label", "Download " + artwork.alt + " as " + format.toUpperCase());
    }
    art.value = surface;
    drawPlacement();
  }
  settings.addEventListener("change", render);
  render();
  placement.hidden = false;
  fitDrawing();

  // Product examples have their own appearance control and never change the organization logo.
  const products = find(".product-studio");
  const productVersion = new URL(products.querySelector("#product-image").src).search;
  const choices = Array.from(products.querySelectorAll("input[name=product]"));
  const descriptions = {
    "open-file": ["Chess rook", "Keep all three battlements the same color. The orange bevel sits just below them, clear of the two gaps."],
    "screen-mark": ["Capture frame", "Four open corners frame the orange arrow. The gaps keep it visible in a browser tab."],
    "port-sync": ["Sync arrows", "The two arrows point in opposite directions so the symbol still reads in one color."],
    "identity-gen": ["ID card", "The orange portrait and two short lines suggest an ID card without tiny lettering."],
    "shell-tunnel": ["Terminal prompt", "The steel hexagon frames a prompt. The orange cursor stays separate from the chevron."],
    "theme-check": ["Split dial", "The steel and orange halves stand for dark and light mode. A gap separates the check from both colors."],
    sketchbook: ["Bound sketchbook", "Two steel loops mark the spine. The orange sun and peaked skyline fit inside the page."],
    certapi: ["Verification shield", "The check sits clear of the shield so the two shapes stay distinct at 16 px."],
  };
  const productShape = window.RFS.reserveLabel(find("#product-shape"), ...Object.values(descriptions).map(([title]) => title));
  const productAdvice = window.RFS.reserveLabel(find("#product-tip"), ...Object.values(descriptions).map(([, tip]) => tip));
  function renderProduct() {
    const choice = products.querySelector("input[name=product]:checked");
    const slug = choice.value;
    const theme = products.querySelector("input[name=product-theme]:checked").value;
    const asset = (app, suffix) => "assets/identity/products/" + app + "-" + theme + suffix + productVersion;
    const [shape, tip] = descriptions[slug];
    const title = slug + " · " + theme;
    find(".product-views").dataset.surface = theme;
    find("#product-image").src = asset(slug, "-icon.svg");
    find("#product-image").alt = slug + " icon, " + shape.toLowerCase();
    productShape.textContent = shape;
    productAdvice.textContent = tip;
    products.querySelectorAll("[data-product-name]").forEach(el => setText(el, slug));
    choices.forEach(input => {
      input.labels[0].querySelector("img").src = asset(input.value, "-icon.svg");
    });
    find(".product-window").setAttribute("aria-label", slug + " in a browser tab at 16 px and in an app header at 32 px");
    products.querySelectorAll("[data-neighbor]").forEach(img => {
      const index = (choices.indexOf(choice) + Number(img.dataset.neighbor)) % choices.length;
      img.src = asset(choices[index].value, "-favicon-16.png");
    });
    products.querySelectorAll("[data-product-file]").forEach(img => {
      img.src = asset(slug, "-" + img.dataset.productFile);
      const link = img.closest("a");
      if (link) {
        link.href = img.getAttribute("src");
        link.setAttribute("aria-label", "Download " + title + " " + img.width + " px PNG");
      }
    });
    for (const [format, suffix] of [["svg", "-icon.svg"], ["ico", "-favicon.ico"], ["zip", ".zip"]]) {
      const download = find("#product-" + format);
      download.href = asset(slug, suffix);
      download.setAttribute("aria-label", "Download " + title + " " + (format === "zip" ? "icon kit ZIP" : format.toUpperCase()));
    }
    find("#product-status").textContent = "[i] " + title + ". " + shape + ". " + tip;
  }
  products.addEventListener("change", event => {
    if (event.target.type === "radio") renderProduct();
  });
  renderProduct();

  // The examples are ordinary text in the manual. Enhance them in place so
  // copying, reading without JavaScript and the comparison use the same words.
  const voicePicker = find(".voice-picker");
  const examples = chapter.querySelectorAll(".voice-example");
  examples.forEach(example => example.querySelector("h4").classList.add("visually-hidden"));
  const copyExample = find(".voice-results .copy-wrap");
  function showExample() {
    const selected = find("#voice-" + voicePicker.querySelector(":checked").value);
    const current = selected.closest(".voice-example");
    examples.forEach(example => example.hidden = example !== current);
    const button = copyExample.querySelector("button");
    button.setAttribute("commandfor", selected.id);
    button.removeAttribute("data-copied");
    button.removeAttribute("data-failed");
    copyExample.querySelector(".copy-tip").textContent = "";
    selected.parentElement.append(copyExample);
    find("#voice-status").textContent = "RFS version. " + selected.innerText;
  }
  voicePicker.addEventListener("change", showExample);
  showExample();
  find(".voice-results").classList.add("rfs-panel-stack");
  voicePicker.hidden = false;
  copyExample.hidden = false;
  // Chapter 03 shows this message in every type style. Its code can arrive after the click.
  const typePreview = find("#voice-preview");
  typePreview.hidden = false;
  typePreview.addEventListener("click", () => { typePreview.dataset.chosen = ""; });

  const draft = find("#voice-draft");
  const feedback = find("#voice-feedback");
  const promotional = /\b(?:all-in-one|awesome|blazing(?:-fast)?|modern|powerful|seamless(?:ly)?|supercharg(?:e|ed|ing)|coming soon)\b/gi;
  // Plain copyright and trademark symbols also have emoji presentations.
  const emoji = /\p{Emoji_Presentation}|\p{Emoji}\uFE0F|\u20E3/u;
  const vaguePhrases = [
    [/\bsomething went wrong\b/i, "Name the failed action and give a way to recover."],
    [/\bnothing here yet\b/i, "Say what belongs here and how to add it."],
    [/\bare you sure\b/i, "Name the action, its target, and the consequence."],
    [/^(?:success|done|completed|saved|copied)[.!\s]*$/i, "Say what changed and where to find the result."],
    [/\bimproved (?:performance|speed|reliability|image export)\b/i, "Describe a change the reader can verify."],
    [/\bclick here\b/i, "Name the destination or action in the link."],
  ];
  function checkDraft() {
    const text = draft.value.trim();
    const wording = text.replace(/^\[(?:i|x|ok|!)\]\s*/i, "");
    const notes = [];
    for (const [phrase, advice] of vaguePhrases) {
      const match = wording.match(phrase);
      if (match) notes.push("“" + match[0] + "” — " + advice);
    }
    const hype = text.match(promotional);
    if (hype) {
      const words = [...new Set(hype.map(word => word.toLowerCase()))].join(", ");
      notes.push("Replace promotional wording (“" + words + "”) with a feature or a result.");
    }
    if (/[!！]/.test(text.replaceAll("[!]", ""))) notes.push("Remove exclamation marks from headings and descriptions.");
    if (emoji.test(text)) notes.push("Remove emoji. Use words to describe the result.");

    const warning = notes.length > 0;
    if (!warning) notes.push(wording ? "No flagged wording found. Check the facts and the next step." : "Enter a draft to check its wording.");
    feedback.replaceChildren(...notes.map(message => {
      const item = document.createElement("li");
      const prefix = document.createElement("span");
      prefix.className = warning ? "rfs-icon-warn" : wording ? "rfs-icon-ok" : "rfs-icon-steel";
      prefix.textContent = warning ? "[!]" : wording ? "[ok]" : "[i]";
      item.append(prefix, " " + message);
      return item;
    }));
  }
  draft.addEventListener("input", checkDraft);
  checkDraft();
  find("#voice-review").hidden = false;

  // One source for the project preview and each file's name and description.
  const repository = find("#repo-name");
  const description = find("#repo-description");
  const suggestion = find("#name-suggestion");
  const snippetCopy = find("#name-copy");
  const pathCopy = find(".name-preview button");
  const formats = { md: "Markdown", toml: "TOML", json: "JSON" };

  const formatLabel = window.RFS.reserveLabel(find("#name-language"), ...Object.values(formats));
  function result(input, message, success) {
    const hint = find('output[for="' + input.id + '"]');
    const status = message ? "[!] " + message : "[ok] " + success;
    if (hint.textContent !== status) hint.textContent = status;
    input.setAttribute("aria-invalid", String(Boolean(message)));
  }
  const { nameIssue } = window.RFSManual;
  function summaryIssue(text, length) {
    if (!text.trim()) return "Add a one-line description.";
    if (/[\r\n]/.test(text)) return "Keep the description on one line.";
    if (text.trim() !== text) return "Remove spaces at the start or end.";
    if (length > 60) return "Shorten the description to 60 characters.";
    if (/[!！]/.test(text)) return "Remove exclamation marks.";
    if (text.endsWith(".")) return "Remove the final period.";
    if (emoji.test(text)) return "Remove emoji from the description.";
    if (/^\p{Ll}/u.test(text)) return "Start with a capital letter.";
    if (/\p{Lu}/u.test(text) && /\s/.test(text) && !/\p{Ll}/u.test(text)) return "Use sentence case for the description.";
    const hype = text.match(promotional);
    if (hype) return "Replace “" + hype[0] + "” with a concrete detail.";
    return "";
  }
  function renderNaming() {
    const slug = repository.value;
    const text = description.value;
    const count = Array.from(text).length;
    const nameError = nameIssue(slug);
    const summaryError = summaryIssue(text, count);
    result(repository, nameError, slug.split("-").length + " lowercase words");
    result(description, summaryError, "Fits the README summary");
    find("#name-count").textContent = count + " / 60";

    const candidate = slug.replace(/([a-z0-9])([A-Z])/g, "$1-$2").toLowerCase()
      .replace(/[\s_-]+/g, "-").replace(/^-|-$/g, "").replace(/^my-|-tool$/g, "");
    suggestion.hidden = !nameError || Boolean(nameIssue(candidate));
    suggestion.value = candidate;
    suggestion.textContent = "Use " + candidate;

    const title = find("#name-title");
    title.textContent = slug.trim() || "Project name";
    title.classList.toggle("is-long", slug.split("-").some(word => word.length > 10));
    find("#name-summary").textContent = text.trim() || "What the project does";
    find("#name-path b").textContent = slug.trim() || "…";
    pathCopy.disabled = Boolean(nameError);
    snippetCopy.disabled = Boolean(nameError || summaryError);
    find("#name-prompt").hidden = !snippetCopy.disabled;

    const format = find('input[name="name-format"]:checked').value;
    const code = find("#name-" + format);
    formatLabel.textContent = formats[format];
    snippetCopy.setAttribute("commandfor", code.id);
    // Restart at the title and the first line when a preview changes.
    for (const pane of chapter.querySelectorAll(".name-check .rfs-reading-area")) pane.scrollTop = 0;
    for (const pre of chapter.querySelectorAll(".name-snippets pre")) {
      pre.hidden = snippetCopy.disabled || pre !== code.parentElement;
      const raw = pre.querySelector("#name-md");
      const encode = value => raw ? value : JSON.stringify(value).replace(/\x7f/g, "\\u007f");
      pre.querySelector("[data-name-key]").textContent = encode(slug);
      pre.querySelector("[data-name-description]").textContent = encode(text);
    }
    for (const button of [pathCopy, snippetCopy]) {
      button.removeAttribute("data-copied");
      button.removeAttribute("data-failed");
      button.nextElementSibling.textContent = "";
    }
  }
  suggestion.addEventListener("click", () => {
    repository.value = suggestion.value;
    repository.focus();
    renderNaming();
  });
  repository.addEventListener("input", renderNaming);
  description.addEventListener("input", renderNaming);
  find(".name-snippets fieldset").addEventListener("change", renderNaming);
  renderNaming();
  find(".name-check").hidden = false;
})();
