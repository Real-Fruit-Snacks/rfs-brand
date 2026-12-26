/* Chapter 08 · Local setup, code samples, terminal output and release checks. */
(() => {
  "use strict";
  const { copyButton, codeSample, status, showStyles } = window.RFSManual;
  const reserve = window.RFS.reserveLabel;
  const get = id => document.getElementById(id);
  const value = name => document.querySelector('[name="' + name + '"]:checked').value;
  const card = id => get(id).closest(".rfs-code-card");
  const listen = (id, fn) => {
    get(id).addEventListener("change", fn);
    fn();
  };
  function mark(output, text, pattern, roles) {
    const out = document.createDocumentFragment();
    let i = 0;
    for (const match of text.matchAll(pattern)) {
      const span = document.createElement("span");
      span.className = "rfs-tok-" + roles[match.slice(1).findIndex(group => group !== undefined)];
      span.textContent = match[0];
      out.append(text.slice(i, match.index), span);
      i = match.index + match[0].length;
    }
    out.append(text.slice(i));
    output.replaceChildren(out);
  }
  const shell = (el, source) => mark(el, source, /^(\S+)|(-{1,2}[\w-]+)|(\S+)/gm, ["fn", "kw", "str"]);
  const syntax = (el, source) => mark(el, source,
    /(^\/\/.*$)|("(?:[^"\\]|\\.)*")|(\b(?:const|function|return|export|true|false|let)\b)|(\b\d+\b)|([\w-]+)(?=\(|\s*=|:)/gm,
    ["com", "str", "kw", "num", "fn"]);
  const run = codeSample("kit-run", "local server", "command", shell);
  const head = codeSample("kit-head", "existing site");
  run("python -m http.server 8264 --bind 127.0.0.1 --protocol HTTP/1.1");
  head('<meta name="color-scheme" content="dark">\n' +
    '<link rel="stylesheet" href="assets/rfs.css">\n<link rel="stylesheet" href="assets/rfs-components.css">\n' +
    '<link rel="stylesheet" href="assets/rfs-fonts.css">\n<script defer src="assets/rfs-motion.js"></script>');
  for (const code of get("release-cards").querySelectorAll("code")) {
    const title = card(code.id).querySelector(".rfs-code-head");
    title.append(copyButton(title.textContent.trim(), () => code.textContent, "command"));
  }
  const tasks = {
    start: {
      files: ["index.html", "icon.svg", "favicon.ico", "manifest.webmanifest", "assets/", "skills/rfs-brand/", "templates/repo/"],
      heading: get("kit-heading").textContent, copy: get("kit-copy").textContent, hint: get("kit-hint").textContent,
    },
    existing: {
      files: ["rfs.css", "rfs-components.css", "rfs-motion.js", "rfs-icons.svg", "rfs-fonts.zip"],
      heading: "Add the local assets",
      copy: "Put the files under assets/ beside your page. Extract the font ZIP there so the fonts folder sits beside rfs-fonts.css.",
      hint: "Paste the snippet inside the page head. Load your own stylesheet last.",
    },
    tokens: {
      files: ["rfs.css", "rfs.tokens.json", "rfs.dtcg.json", "rfs-tailwind.css", "rfs-tokens.ts", "rfs-editor.json"],
      heading: "Choose a token format",
      copy: "Use CSS variables on the web, JSON for a build script or DTCG for a design tool. The TypeScript export contains typed values.",
      hint: "For Tailwind v4, import Tailwind and rfs.css before rfs-tailwind.css. For VS Code, merge just the overrides for your installed Cyclorama theme.",
    },
    art: {
      files: ["landscapes/afterglow.webp", "landscapes/stillwater.webp", "landscapes/alpine-day.webp",
        "rfs-artwork.zip", "rfs-captions.zip"],
      heading: "Choose an image for the space",
      copy: "Use the three WebP stills in welcome screens and About dialogs. Keep them in assets/landscapes/ when using the starter.",
      hint: "The artwork ZIP contains banners, covers and TOML settings. The caption ZIP pairs English sound descriptions with recording credits. Download films and 4K wallpapers separately.",
    },
  };
  const alternatives = Object.values(tasks);
  const kitFilename = reserve(get("kit-filename"), "Download files");
  const setupHeading = reserve(get("kit-heading"), ...alternatives.map(item => item.heading));
  const setupCopy = reserve(get("kit-copy"), ...alternatives.map(item => item.copy));
  const setupHint = reserve(get("kit-hint"), ...alternatives.map(item => item.hint));
  codeSample("kit-css", "card colors", "CSS", showStyles)(
    ".card {\n  color: var(--rfs-text);\n  background: var(--rfs-surface);\n  border: 1px solid var(--rfs-line);\n}");
  codeSample("kit-img", "Afterglow artwork")(
    '<img src="assets/landscapes/afterglow.webp"\n  width="1920" height="1080"\n  alt="Sunrise over an alpine lake"\n  style="display:block;max-width:100%;height:auto">');
  listen("setup", () => {
    const mode = value("kit-task");
    const task = tasks[mode];
    setupHeading.textContent = task.heading;
    setupCopy.textContent = task.copy;
    setupHint.textContent = task.hint;
    get("kit-start-links").hidden = mode !== "start";
    get("kit-token-links").hidden = mode !== "tokens";
    get("kit-art-links").hidden = mode !== "art";
    kitFilename.textContent = mode === "start" ? "rfs-developer.zip" : "Download files";
    get("kit-tree").replaceChildren(...task.files.map(file => {
      const row = document.createElement(mode === "start" ? "span" : "a");
      if (mode !== "start") {
        row.href = "assets/" + file + "?v=3.3.2";
        row.download = file.split("/").pop();
      }
      const icon = get("setup").querySelector("svg").cloneNode(true);
      if (mode === "start") icon.querySelector("use").setAttribute("href","assets/rfs-icons.svg#rfs-i-" + (file.endsWith("/") ? "folder" : "file"));
      row.append(icon, file.replace(/^landscapes\//, ""));
      return row;
    }));
    get("kit-tree").scrollTop = 0;
    get("kit-site-links").hidden = mode !== "existing";
    card("kit-css").hidden = mode !== "tokens";
    card("kit-img").hidden = mode !== "art";
    card("kit-run").hidden = mode !== "start";
    card("kit-head").hidden = mode !== "existing";
  });

  const live = get("syntax-live");
  const mermaid = ["cmd-mermaid","cmd-mermaid-light"].map(id => codeSample(id, "diagram", "Mermaid", (el, text) =>
    mark(el, text, /(^---$)|("[^"]*")|(\b(?:flowchart|LR|TD|base|style|linkStyle)\b)|([\w-]+)(?=:)/gm, ["com","str","kw","fn"])));
  const flow = get("syntax-flow");
  const nodes = [...flow.children];
  const connector = "steel-ink";
  flow.style.setProperty("--connector", "var(--rfs-" + connector + ")");
  for (const node of nodes) node.style.setProperty("--node-ink", "var(--rfs-" + node.dataset.ink + ")");
  function diagramSource() {
    if (flow.hidden) return;
    const theme = value("syntax-theme");
    const css = getComputedStyle(flow);
    const color = role => css.getPropertyValue("--rfs-" + role).trim();
    const dir = css.flexDirection === "column" ? "TD" : "LR";
    const ids = ["A", "B", "C"];
    const surface = color("surface"), ink = color("text");
    mermaid[theme === "dark" ? 0 : 1]([
      "---", "config:", "  theme: base", "  themeVariables:",
      '    fontFamily: "Albert Sans, sans-serif"', '    fontSize: "16px"',
      '    background: "' + color("bg") + '"', '    primaryColor: "' + surface + '"',
      '    primaryTextColor: "' + ink + '"', '    lineColor: "' + color(connector) + '"',
      "---", "flowchart " + dir, "  " + nodes.map((n,i) => ids[i] + "[" + n.textContent + "]").join(" --> "),
      ...nodes.map((n,i) => "  style " + ids[i] + " fill:" + surface + ",color:" + ink +
        ",stroke:" + color(n.dataset.ink) + ",stroke-width:2px"),
      "  linkStyle default stroke:" + color(connector) + ",stroke-width:2px",
    ].join("\n"));
  }
  new ResizeObserver(diagramSource).observe(flow);
  const source = '// Export a still cover\nexport function cover(theme = "dark") {\n  const width = 1200\n  return { theme, width, animated: false }\n}';
  const diff = '  export function cover(theme = "dark") {\n-   const width = 1200\n+   const width = 1280\n    return { theme, width, animated: false }\n  }';
  const exampleLabel = reserve(get("syntax-label"), "[diff]");
  const changes = get("syntax-diff");
  syntax(live, source);
  mark(changes, diff, /^(-.*$)|^(\+.*$)/gm, ["del", "add"]);
  get("syntax-copy").append(copyButton("code example", () =>
    value("syntax-type") === "diff" ? diff : source, "source", get("syntax")));
  const legend = get("syntax-key");
  const notes = {
    mermaid: "Open the source to copy the flowchart and its theme together.",
    js: "Copy the JavaScript without the highlighting markup.",
    diff: "Keep the + and − signs so changes remain visible in plain text.",
  };
  const description = reserve(get("syntax-note"), ...Object.values(notes));
  for (const mode of Object.keys(notes)) {
    const row = document.createElement("div");
    row.dataset.legend = mode;
    const keys = mode === "mermaid" ? nodes.map((node, i) => [["Input", "Action", "Result"][i], node.dataset.ink])
      : mode === "js" ? [["Keyword","syn-kw"],["Function","syn-fn"],["String","syn-str"],["Number","syn-num"],["Comment","syn-com"]]
      : [["Added","syn-add"],["Removed","syn-del"]];
    row.replaceChildren(...keys.map(([label, role]) => {
      const entry = document.createElement("span");
      const token = "--rfs-" + role;
      entry.style.color = "var(" + token + ")";
      entry.textContent = label + " · " + token;
      return entry;
    }));
    legend.append(row);
  }
  get("mermaid-source").addEventListener("click", () => {
    diagramSource();
    get("mermaid-dialog").showModal();
  });
  listen("syntax", () => {
    const theme = value("syntax-theme");
    const mode = value("syntax-type");
    const diagram = mode === "mermaid";
    const preview = get("syntax-preview");
    const css = getComputedStyle(document.documentElement);
    const color = role => css.getPropertyValue("--rfs-" + role + "-" + theme).trim();
    for (const role of ["bg","surface","code-bg","text","steel-ink","beacon-ink","mute","signal","fault","accent","line"]) {
      preview.style.setProperty("--rfs-" + role, color(role));
    }
    preview.dataset.tone = theme;
    get("syntax-card").hidden = get("syntax-copy").hidden = diagram;
    get("syntax-flow").toggleAttribute("hidden", !diagram);
    exampleLabel.textContent = mode === "diff" ? "[diff]" : "[js]";
    card("cmd-mermaid").hidden = !diagram || theme !== "dark";
    card("cmd-mermaid-light").hidden = !diagram || theme === "dark";
    if (diagram) diagramSource();
    live.parentElement.hidden = mode === "diff";
    changes.parentElement.hidden = mode !== "diff";
    get("mermaid-source").hidden = !diagram;
    for (const row of legend.children) row.hidden = row.dataset.legend !== mode;
    description.textContent = notes[mode];
  });

  const toml = codeSample("cmd-term-toml", "terminal cover", "TOML", syntax);
  const transcripts = [
    ["$ render cover.toml", "[i] Reading cover.toml", "[ok] Saved cover-dark.png", "[ok] Saved cover-light.png"],
    ["$ render cover.toml", "[i] Reading cover.toml", "[!] Output folder is read-only", "[x] Choose a writable folder and run again."],
    ["$ render", "[x] Missing configuration file", "[i] Usage: render <file.toml>"],
  ];
  const output = get("cli-log");
  card("cli-log").querySelector(".rfs-code-head").append(copyButton("terminal transcript", () => output.textContent, "text", get("terminal")));
  const result = get("cli-result");
  const exitLabel = reserve(result, "[ok] Exit 0", "[x] Exit 1", "[x] Exit 2");
  const environment = reserve(get("cli-env-meta"), "stdout · non-interactive", "stdout · interactive");
  const badge = reserve(get("cli-mode-badge"), "24-bit color", "NO_COLOR=1", "Piped");
  listen("terminal", () => {
    const mode = value("output-mode");
    const exit = Number(get("output-case").value);
    const lines = transcripts[exit];
    const text = lines.join("\n");
    output.parentElement.scrollTop = 0;
    badge.textContent = {tty:"24-bit color",plain:"NO_COLOR=1",pipe:"Piped"}[mode];
    get("cli-live-demo").dataset.nocolor = String(mode !== "tty");
    environment.textContent = mode === "pipe" ? "stdout · non-interactive" : "stdout · interactive";
    result.dataset.state = exit ? "x" : "ok";
    exitLabel.textContent = "[" + result.dataset.state + "] Exit " + exit;
    if (mode === "tty") mark(output, text, /^(\$)|(\[i\])|(\[ok\])|(\[!\])|(\[x\])/gm, ["fn","kw","add","str","del"]);
    else output.textContent = text;
    toml('[panel]\nkind = "terminal"\ntitle = "shell"\nlines = [\n  ' + lines.map(line => JSON.stringify(line)).join(",\n  ") + "\n]");
  });

  const audit = codeSample("cmd-audit", "brand audit", "command", shell);
  const folder = get("audit-name");
  const scope = get("audit-scope"), mode = get("audit-mode"), prompt = get("audit-prompt");
  const checklist = get("kit-checks"), save = get("export-review");
  // A single JSON object per folder let a stale tab overwrite every other check.
  // Keep the old record read-only for upgrades. An explicit empty value unchecks it.
  const unsaved = new Map();
  const storageKey = () => "rfs:overhaul:" + folder.value.toLowerCase();
  const scoped = id => id === "A01" || /^[HIJ]/.test(id);
  const checkKey = id => storageKey() + ":" + (scoped(id) ? scope.value + ":" : "") + id;
  const plans = {
    local: "Keep the work local. Report what is ready to publish.",
    publish: "After checks pass, publish the approved changes to the repository and Pages as Real-Fruit-Snacks. Verify the live results. Do not release new builds.",
    release: "After checks pass, publish the repository, Pages and a new release for supported platforms as Real-Fruit-Snacks. Verify the live results and distributed builds.",
  };
  get("prompt-action").append(copyButton("repository overhaul", () => prompt.textContent, "prompt", get("templates")));
  function offline() {
    get("review-storage").textContent = "Browser storage is unavailable. Use Save progress to keep a Markdown copy of your review.";
  }
  function readCheck(key) {
    if (unsaved.has(key)) return unsaved.get(key);
    try { return localStorage.getItem(key); } catch { offline(); return null; }
  }
  function recordCheck(id, value) {
    const key = checkKey(id);
    try {
      localStorage.setItem(key, value);
      unsaved.delete(key);
    } catch {
      unsaved.set(key, value);
      offline();
    }
  }
  function previousChecks() {
    // Older checklists have no recorded scope. Reconfirm their approvals.
    try { return JSON.parse(readCheck(storageKey())) || {}; } catch { return {}; }
  }
  const groups = [];
  function countChecks() {
    let total = 0, checked = 0;
    for (const group of groups) {
      if (group.box.hidden) continue;
      const n = group.rows.filter(row => row.input.checked).length;
      total += group.rows.length;
      checked += n;
      group.count.textContent = n + " / " + group.rows.length;
      group.count.dataset.state = n === group.rows.length ? "ok" : "i";
    }
    if (!total) return;
    get("kit-progress").value = 100 * checked / total;
    status(get("kit-count"), checked === total ? "ok" : "i", checked + " of " + total + " reviewed");
  }
  function loadChecks() {
    const valid = folder.validity.valid;
    const previous = valid ? previousChecks() : {};
    for (const group of groups) {
      const id = group.rows[0].id[0];
      group.box.hidden = (id === "H" && scope.value === "local") || (id === "I" && scope.value !== "release");
      for (const { id, input, text } of group.rows) {
        const legacy = scoped(id) ? null : previous[id];
        input.checked = valid && (readCheck(checkKey(id)) ?? legacy) === text;
        input.disabled = !valid;
      }
    }
    save.disabled = !valid || !groups.length;
    countChecks();
  }
  window.addEventListener("storage", event => {
    const prefix = storageKey();
    if (event.key === null || event.key === prefix || event.key.startsWith(prefix + ":")) loadChecks();
  });
  window.addEventListener("pageshow", event => { if (event.persisted) loadChecks(); });
  function addReview(source) {
    const content = document.createDocumentFragment();
    for (const part of source.split(/^## (?=\d\d · )/m).slice(1)) {
      const title = part.split("\n")[0].trim();
      const box = document.createElement("details"), summary = document.createElement("summary");
      const count = document.createElement("span");
      count.className = "wk-status";
      summary.append(title, count);
      box.append(summary);
      const rows = [];
      for (const [, id, text] of part.matchAll(/^- \[ \] \*\*([A-Z]\d\d)\*\* (.+)$/gm)) {
        const input = document.createElement("input"), label = document.createElement("label");
        const number = document.createElement("span"), body = document.createElement("span");
        input.type = "checkbox";
        input.className = "rfs-check";
        label.className = "rfs-check-label";
        number.className = "wk-mono";
        number.textContent = id;
        body.textContent = text;
        label.append(input, number, body);
        box.append(label);
        rows.push({id, input, text});
        input.addEventListener("change", () => {
          recordCheck(id, input.checked ? text : "");
          countChecks();
        });
      }
      if (!rows.length) throw new Error("Incomplete section");
      groups.push({box, count, title, rows});
      content.append(box);
    }
    if (!groups.length) throw new Error("Missing sections");
    checklist.replaceChildren(content);
    loadChecks();
  }
  save.addEventListener("click", () => {
    loadChecks();
    const lines = ["# " + folder.value + " · " + scope.selectedOptions[0].textContent, "", "Manual review only. See the local runner for verification evidence."];
    for (const group of groups.filter(item => !item.box.hidden)) {
      lines.push("", "## " + group.title, "");
      for (const {id, input, text} of group.rows) lines.push("- [" + (input.checked ? "x" : " ") + "] **" + id + "** " + text);
    }
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([lines.join("\n") + "\n"], {type:"text/markdown;charset=utf-8"}));
    a.download = folder.value + "-" + scope.value + "-review.md";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  });
  const hint = {
    invalid: "[x] Enter one folder name. Leave out paths, outer spaces and trailing dots.",
    prompt: "Use the existing folder name, even if the project will be renamed. Choose a publishing scope only for live changes.",
    command: "Use the existing folder name. Run the command from the developer kit beside that folder. It never publishes changes.",
  };
  const advice = reserve(get("audit-hint"), ...Object.values(hint));
  let previousScope = scope.value;
  function prepare() {
    folder.setCustomValidity(/^\s|[. ]$/.test(folder.value) ? "Enter a folder name." : "");
    const valid = folder.validity.valid;
    folder.setAttribute("aria-invalid", String(!valid));
    const isPrompt = mode.value === "prompt";
    get("agent-request").hidden = !valid || !isPrompt;
    get("audit-format").hidden = isPrompt;
    get("prompt-format").hidden = !isPrompt;
    card("cmd-audit").hidden = !valid || isPrompt;
    advice.textContent = !valid ? hint.invalid : isPrompt ? hint.prompt : hint.command;
    get("review-invalid").hidden = valid;
    if (previousScope !== scope.value) get("kit-checks").scrollTop = 0;
    previousScope = scope.value;
    prompt.scrollTop = get("cmd-audit").parentElement.scrollTop = 0;
    if (valid) {
      prompt.textContent = "Use $rfs-brand to overhaul " + folder.value + ". Run the " + scope.value +
        " checklist. Review every tracked file and proposed addition for a public purpose. Check site and release contents separately. Improve the actual product, icons, site, README and repository presentation. Test every selection and page change for moving controls at narrow widths and larger text sizes. Fix and retest each issue, record evidence and continue through every applicable check. " + plans[scope.value];
      const fileOnly = mode.value === "audit";
      const script = fileOnly ? "verify-brand.py" : "overhaul.py";
      const path = "../" + folder.value;
      audit("python skills/rfs-brand/scripts/" + script + " --repo " + (path.includes(" ") ? '"' + path + '"' : path) +
        (fileOnly ? "" : " --scope " + scope.value) + (mode.value === "check" ? " --check" : "") +
        (get("audit-json").checked ? " --json" : ""));
    }
    loadChecks();
  }
  for (const el of [folder, scope, mode, get("audit-json")]) el.addEventListener("input", prepare);
  prepare();
  // chapters.js sends the text of the checklist once this script ran, whenever it arrives.
  addEventListener("rfs:checklist", ({ detail }) => {
    try { addReview(detail); }
    catch { status(get("kit-count"), "x", "Cannot load checks. Download the full checklist above."); }
  });
  codeSample("cmd-skill", "published brand skill", "command", shell)("npx skills add Real-Fruit-Snacks/rfs-brand");
  const rules = codeSample("cmd-brand-rules", "brand rules", "Markdown", (el, text) =>
    mark(el, text, /^(#+ .+)$|(\x60[^\x60\n]+\x60)|(\*\*.+?\*\*)/gm, ["kw","str","fn"]));
  const ruleCard = card("cmd-brand-rules");
  ruleCard.hidden = true;
  ruleCard.closest("details").addEventListener("toggle", async event => {
    if (!event.currentTarget.open || !ruleCard.hidden) return;
    try {
      const response = await fetch("assets/BRAND-RULES.md");
      if (!response.ok) throw new Error();
      rules(await response.text());
      ruleCard.hidden = false;
    } catch {
      ruleCard.previousElementSibling.textContent = "[x] Cannot display the rules here. Use Brand rules · MD above.";
    }
  });
})();
