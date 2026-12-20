/* Keep the browser specimens, calculated contrast and downloadable settings together. */
(() => {
  "use strict";
  const get = id => document.getElementById(id);
  const lab = get("editor-lab");
  if (!window.RFSEditors) return;
  const settings = window.RFSManual.codeSample("editor-code", "theme settings", "JSON", (out, source) => {
    out.replaceChildren();
    for (const piece of source.split(/("[^"]*")/)) {
      if (!piece.startsWith('"')) out.append(piece);
      else {
        const token = document.createElement("span");
        token.className = piece.startsWith('"#') ? "rfs-tok-str" : "rfs-tok-kw";
        token.textContent = piece;
        out.append(token);
      }
    }
  });
  const cases = {
    select: [["selection", "Selected text"], ["inactive", "Inactive selection"],
      "Use a clear caret for the active selection. The quieter fill shows how a selection looks when the editor loses focus."],
    find: [["find", "Current result"], ["matchLine", "Match on active line"],
      "Frame the current result in amber. Check the second match over the line highlight, where the two fills overlap."],
    diff: [["removed", "Removed word"], ["inserted", "Added word"],
      "Tint the line first and the changed word second. Keep the minus and plus signs visible without color."],
    "diff-find": [["matchRemoved", "Match in deletion"], ["matchInserted", "Match in addition"],
      "Check a search result over the changed word. The text needs to stay readable through all three layers of color."]
  };
  const snippets = {
    dawn: ["js", "landscape.js", "comment", ["keyword", "let "], ["text", "y = "], ["number", "12"], ["text", "; "], ["comment", "// "], ["target", "horizon"]],
    steel: ["html", "landscape.html", "tag", ["text", "<"], ["target", "section"], ["keyword", " id"], ["text", "="], ["string", '"lake"'], ["text", ">"]],
    day: ["js", "landscape.js", "number", ["keyword", "const "], ["text", "width = "], ["target", "1920"], ["text", ";"]]
  };
  // A wrapped HTML example can occupy more lines than JavaScript on a phone.
  function sample(key, row) {
    return snippets[key].slice(3).map(([kind, text]) => {
      if (row === "removed" && kind === "target") {
        text = { dawn: "ridge", steel: "article", day: "1280" }[key];
      } else if (row === "alternate") {
        text = { "y = ": "x = ", "width = ": "height = ", '"lake"': '"sky"' }[text] ?? text;
      }
      return [kind, text];
    });
  }
  const lines = Object.keys(snippets).flatMap(key => ["normal", "removed", "alternate"].map(row =>
    sample(key, row).map(([, text]) => text).join("")));
  const reserve = window.RFS.reserveLabel;
  const legend = Object.values(cases);
  const palettes = Object.values(window.RFSEditors);
  function describe(palette, [[type], , detail]) {
    const role = palette.checks[type].style.toLowerCase().replace("html & xml", "HTML and XML");
    return "Lowest contrast on " + role + ". " + detail;
  }
  const note = reserve(get("editor-note"), ...palettes.flatMap(palette =>
    legend.map(example => describe(palette, example))));
  const filenames = reserve(get("editor-file"), ...Object.values(snippets).map(item => item[1]));
  const language = reserve(get("editor-lang"), "[js]", "[html]");
  const theme = reserve(get("editor-theme"), ...palettes.map(palette => palette.name));
  const readouts = [0, 1].map(index => {
    const item = document.createElement("div");
    const label = document.createElement("span");
    const value = document.createElement("b");
    item.append(label, value);
    get("editor-metrics").append(item);
    return { label: reserve(label, ...legend.map(example => example[index][1])), value };
  });

  function render() {
    const key = lab.querySelector("[name=editor-palette]:checked").value;
    const palette = window.RFSEditors[key];
    const mode = get("editor-use").value;
    const [first, second] = cases[mode];
    const [lang, file, role] = snippets[key];
    const rows = get("editor-rows");
    const demo = lab.querySelector(".editor-demo");
    demo.style.setProperty("--canvas", palette.bg);
    demo.style.setProperty("--ink", palette.text);
    demo.style.setProperty("--active", palette.settings["tab.activeBorderTop"]);
    language.textContent = "[" + lang + "]";
    filenames.textContent = file;
    theme.textContent = palette.name;
    rows.replaceChildren();
    for (const [name, label] of [first, second]) {
      const { ratio, fill, edge } = palette.checks[name];
      const line = document.createElement("code");
      const sign = document.createElement("span");
      const change = mode.startsWith("diff") ? (name === first[0] ? "removed" : "inserted") : "";
      if (change) {
        line.style.backgroundColor = palette.checks[change + "Line"].fill;
        sign.textContent = change === "removed" ? "−" : "+";
        sign.style.color = palette.checks[change].edge;
      } else {
        sign.textContent = name === first[0] ? "1" : "2";
        sign.setAttribute("aria-hidden", "true");
        if (name === "matchLine") line.style.backgroundColor = palette.line;
      }
      line.append(sign);
      const source = document.createElement("span");
      const content = reserve(source, ...lines);
      const row = (name === "matchLine" || name === "inactive") ? "alternate" : change;
      for (const [kind, text] of sample(key, row)) {
        const span = document.createElement("span");
        const focus = kind === "target";
        span.style.color = palette[focus ? role : kind];
        span.textContent = text;
        if (focus) {
          span.dataset.highlight = name;
          span.style.backgroundColor = fill;
          span.style.setProperty("--edge", edge);
        }
        content.append(span);
      }
      line.append(source);
      rows.append(line);
      const readout = readouts[name === first[0] ? 0 : 1];
      readout.label.textContent = label;
      readout.value.textContent = ratio.toFixed(2) + "∶1";
    }
    note.textContent = describe(palette, cases[mode]);
    settings(JSON.stringify({"workbench.colorCustomizations": {["[" + palette.name + "]"]:palette.settings}}, null, 2));
  }
  lab.addEventListener("change", render);
  render();
  lab.hidden = get("editor-snippet").hidden = false;
})();
