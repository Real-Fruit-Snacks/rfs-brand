(() => {
  "use strict";

  const specimen = document.getElementById("type-specimen");
  const input = specimen.querySelector("#type-tester-input");
  const { copyButton, showMarkup } = window.RFSManual;

  function sampleCSS(sample) {
    // Keep the responsive units, but include the font stack for use without rfs.css.
    return sample.getAttribute("style")
      .replace(/var\(--rfs-font-\w+\)/, getComputedStyle(sample).fontFamily)
      .replaceAll("; ", ";\n");
  }

  const rows = Array.from(specimen.querySelectorAll(".type-row"), row => {
    const heading = row.querySelector("dt");
    const sample = row.querySelector("dd");
    const metrics = document.createElement("span");
    metrics.className = "type-metrics";
    heading.append(metrics, copyButton(heading.textContent, () => sampleCSS(sample)));
    return { sample, metrics, example: sample.textContent };
  });

  // Use the Voice example as the single source. Keep the user's phrase and
  // the independently editable inline styles in place while comparing roles.
  const fromVoice = document.getElementById("voice-preview");
  const message = specimen.querySelector(".type-message");
  const toolbar = specimen.querySelector(".type-toolbar");
  const help = specimen.querySelector("#type-help");
  const instructions = help.textContent;
  const title = document.querySelector("#voice-error strong").textContent;
  const cause = document.getElementById("voice-cause").textContent;
  const recovery = document.getElementById("voice-recovery").textContent;
  const errorStyles = {
    display: title, headline: title, title, sans: cause, small: recovery,
    label: title, mono: document.getElementById("voice-error").textContent,
  };
  message.querySelector("h4").textContent = title;
  message.querySelector("p").textContent = cause;
  message.querySelector("a").textContent = recovery;
  message.querySelector(".type-message-actions").append(
    copyButton("the recovery message", () => message.querySelector(".rfs-callout").outerHTML, "HTML")
  );
  function preview() {
    const text = input.value.trim() ? input.value : "";
    for (const { sample, example } of rows) {
      sample.textContent = message.hidden ? text || example : errorStyles[sample.id.slice("type-out-".length)];
    }
  }
  function showMessage(visible) {
    message.hidden = !visible;
    toolbar.hidden = visible;
    help.textContent = visible
      ? "Compare the title, status and recovery link from Voice in all seven styles. The link downloads a sample PNG. Use Save link as to choose its folder."
      : instructions;
    preview();
  }
  fromVoice.addEventListener("click", () => showMessage(true));
  specimen.querySelector("#type-return").addEventListener("click", () => {
    showMessage(false);
    input.focus({ preventScroll: true });
  });

  function measure() {
    for (const { sample, metrics } of rows) {
      const style = getComputedStyle(sample);
      const size = parseFloat(style.fontSize);
      const leading = parseFloat(style.lineHeight) / size;
      const tracking = parseFloat(style.letterSpacing) / size;
      const parts = [
        Number(size.toFixed(2)) + " px",
        "Weight " + style.fontWeight,
        "Line height " + Number(leading.toFixed(2)),
      ];
      if (tracking) parts.push("Tracking +" + Number(tracking.toFixed(3)) + "em");
      parts.forEach((text, i) => {
        const item = metrics.children[i] || metrics.appendChild(document.createElement("span"));
        if (item.textContent !== text) item.textContent = text;
      });
    }
  }

  toolbar.hidden = false;
  input.addEventListener("input", preview);
  // The message may have been chosen in Voice before this script was here.
  if ("chosen" in fromVoice.dataset) showMessage(true);
  else preview();
  measure();
  window.addEventListener("resize", measure);

  // Read the scale from the same stylesheet as the layout. The fallback in
  // each copied declaration also lets it work without the token sheet.
  const board = document.querySelector(".space-board");
  const scale = board.querySelector(".space-scale");
  const footer = board.querySelector(".space-foot");
  const css = getComputedStyle(document.documentElement);
  const steps = [
    ["Labels", "between a field label and its hint."],
    ["Controls", "between a button’s icon and its label."],
    ["Controls", "on either side of the label inside a compact button."],
    ["Cards", "between related cards with one or two lines of text."],
    ["Cards", "between cards with images and descriptions."],
    ["Groups", "between groups of settings in the same panel."],
    ["Sections", "between short sections on a compact page."],
    ["Sections", "between a full-width preview and the next topic."],
    ["Chapters", "between major sections on a large screen."],
  ];

  const choices = steps.map(([context, advice], index) => {
    const token = "--rfs-space-" + (index + 1);
    const value = css.getPropertyValue(token).trim();
    const pixels = value.replace("px", " px");
    return { context, token, value, pixels, hint: "Leave " + pixels + " " + advice };
  });
  const stepName = window.RFS.reserveLabel(board.querySelector("#space-context"), ...choices.map(item => item.context));
  const stepHint = window.RFS.reserveLabel(board.querySelector("#space-advice"), ...choices.map(item => item.hint));
  choices.forEach(({context, token, value, pixels, hint}, index) => {
    const option = document.createElement("label");
    const radio = document.createElement("input");
    radio.type = "radio";
    radio.name = "spacing";
    radio.value = token;
    radio.checked = index === 4;
    const property = document.createElement("span");
    property.textContent = token;
    const bar = document.createElement("i");
    bar.style.width = "var(" + token + ")";
    const size = document.createElement("strong");
    size.textContent = pixels;
    option.append(radio, property, bar, size);
    scale.append(option);

    function showStep() {
      const gap = "var(" + token + ", " + value + ")";
      board.style.setProperty("--preview-gap", gap);
      board.querySelector("#space-token").textContent = token;
      board.querySelector(".space-guide span").textContent = pixels;
      stepName.textContent = context;
      stepHint.textContent = hint;
      footer.querySelector("button")?.remove();
      footer.append(copyButton(pixels + " gap", () => "gap: " + gap + ";"));
    }
    radio.addEventListener("change", showStep);
    if (radio.checked) showStep();
  });

  document.querySelectorAll(".radius-item").forEach(item => {
    const example = item.querySelector(".radius-example").firstElementChild;
    const label = item.querySelector("strong").textContent;
    const token = item.dataset.radius;
    const value = getComputedStyle(example).borderTopLeftRadius;
    const radius = token ? "var(--rfs-radius-" + token + ", " + value + ")" : value;
    item.append(copyButton(label + " radius", () => "border-radius: " + radius + ";"));
  });

  // 03.3 · Serialize the rendered examples. Keep entered text literal in
  // both the live element and the colorized source view.
  function enableHTMLCopy(output, role) {
    const header = output.closest(".rfs-code-card").querySelector(".rfs-code-head");
    header.append(copyButton(role, () => output.textContent, "HTML", output.closest(".inline-lab")));
  }

  const lab = document.querySelector(".inline-lab");
  const styles = lab.querySelector("fieldset");
  const fields = lab.querySelector(".inline-fields");
  const examples = lab.querySelectorAll(".inline-examples p");
  lab.querySelector(".inline-examples").classList.add("rfs-panel-stack");
  const output = lab.querySelector("#inline-html");
  const selectText = lab.querySelector("#inline-select");
  const selectionSpec = "Text selection · Steel and contrasting text";
  const spec = window.RFS.reserveLabel(lab.querySelector("#inline-spec"),
    selectionSpec, ...Array.from(examples, item => item.dataset.spec));
  const hintLabel = window.RFS.reserveLabel(lab.querySelector("#inline-hint"),
    ...Array.from(examples, item => item.dataset.hint));
  let current;

  function updateMarkup() {
    showMarkup(output, current.firstElementChild.outerHTML);
  }

  function textField(title, original, apply) {
    const label = document.createElement("label");
    const field = document.createElement("input");
    field.type = "text";
    field.className = "rfs-input";
    field.autocomplete = "off";
    field.placeholder = original;
    field.addEventListener("input", () => {
      apply(field.value.trim() || original);
      updateMarkup();
    });
    label.append(title, field);
    return label;
  }

  function linkField(link) {
    const label = document.createElement("label");
    const select = document.createElement("select");
    select.className = "rfs-select";
    for (const target of document.querySelectorAll(".toc-rail-nav a")) {
      const name = target.textContent.trim().replace(/^\d+\s+/, "");
      select.add(new Option(name, target.hash, false, target.hash === link.hash));
    }
    select.addEventListener("change", () => {
      link.setAttribute("href", select.value);
      link.textContent = select.selectedOptions[0].textContent;
      updateMarkup();
    });
    label.append("Manual section", select);
    return label;
  }

  // Keep the second row in the shared layout, including at enlarged text sizes.
  const abbreviation = lab.querySelector(".inline-examples abbr");
  const fullTerm = textField("Full term", abbreviation.title, text => { abbreviation.title = text; });
  examples.forEach((example, index) => {
    const element = example.firstElementChild;
    const { style, field, hint } = example.dataset;
    const option = document.createElement("label");
    const radio = document.createElement("input");
    radio.type = "radio";
    radio.name = "inline-style";
    radio.value = element.className;
    radio.checked = index === 0;
    option.append(radio, style);
    styles.append(option);

    // Retain each style's own fields and draft when switching examples.
    const control = element.matches("a") ? linkField(element) :
      textField(field, element.textContent, text => { element.textContent = text; });
    function activate() {
      current = example;
      examples.forEach(item => { item.hidden = item !== current; });
      fullTerm.inert = element !== abbreviation;
      fullTerm.style.visibility = fullTerm.inert ? "hidden" : "";
      fields.replaceChildren(control, fullTerm);
      hintLabel.textContent = hint;
      spec.textContent = current.dataset.spec;
      updateMarkup();
    }
    radio.addEventListener("change", activate);
    if (radio.checked) activate();
  });

  selectText.addEventListener("click", () => {
    const selection = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(current);
    selection.removeAllRanges();
    selection.addRange(range);
  });
  document.addEventListener("selectionchange", () => {
    const selection = window.getSelection();
    const selected = selection && !selection.isCollapsed && current.contains(selection.anchorNode);
    const description = selected ? selectionSpec : current.dataset.spec;
    if (spec.textContent !== description) spec.textContent = description;
  });
  enableHTMLCopy(output, "inline style");
  styles.hidden = selectText.hidden = false;
  lab.querySelector(".inline-settings").hidden = false;
  lab.querySelector(".inline-code").hidden = false;

  const messages = document.querySelector(".message-sheet");
  const messageCode = messages.querySelector("#snip-callouts");
  const snippets = messages.querySelectorAll(".badge-row .rfs-badge, .rfs-callout");
  showMarkup(messageCode, Array.from(snippets, item => item.outerHTML).join("\n"));
  enableHTMLCopy(messageCode, "badges and callouts");
  messages.querySelector("details").hidden = false;

  for (const item of document.querySelectorAll(".editorial-rules > div")) {
    const title = item.querySelector("strong").textContent;
    const rule = item.querySelector("hr, blockquote");
    item.append(copyButton(title, () => rule.outerHTML, "HTML"));
  }
})();
