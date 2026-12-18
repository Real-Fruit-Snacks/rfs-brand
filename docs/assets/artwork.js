/* 07 · Serve the generated files directly, including the 400 px proof. */
(() => {
  const get = id => document.getElementById(id);
  const selected = name => document.querySelector('[name="' + name + '"]:checked').value;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const extension = file => file.split(".").pop().toUpperCase();
  function artURL(name) {
    const edition = /^(cover|social)-(dark|light)\.(png|svg)$/.test(name) ? "a91f6929c0" : "3.2.0";
    return "assets/" + name + "?v=" + edition;
  }
  let playing = false;
  let revision = 0;

  function banners() {
    const theme = selected("banner-theme");
    const kind = selected("banner-kind");
    const family = get("afterglow");
    family.dataset.edition = theme;
    family.querySelectorAll("[data-family]").forEach(image => {
      const src = artURL(image.dataset.family.replace("THEME", theme));
      if (image.getAttribute("src") !== src) image.src = src;
    });
    const live = playing && !reduced.matches && kind === "ambient";
    for (const panel of get("art-standards-tabs").querySelectorAll("[data-art]")) {
      panel.hidden = panel.id !== "art-panel-" + kind;
      if (panel.hidden) continue;
      const file = panel.dataset.art.replace("THEME", theme);
      const artwork = kind === "ambient" ? file.replace("-static.png", ".svg") : file;
      const image = panel.querySelector("img");
      const animated = live || (kind === "oneshot" && !reduced.matches);
      image.src = animated ? artURL(artwork) + "&play=" + ++revision : artURL(file.replace("-animated", ""));
      panel.querySelector("a").href = artURL(artwork);
      if (kind === "ambient") get("afterglow-still").href = artURL(file);
    }
    get("banner-replay").hidden = get("board-toggle-play").hidden = reduced.matches;
    get("banner-help").textContent = reduced.matches
      ? "[i] Reduced motion is on. The preview is still. You can download the animation."
      : "Choose Dark or Light to preview this artwork and the examples below.";
    get("board-toggle-play").textContent = live ? "Stop" : "Play Afterglow";
    get("board-state-badge").textContent = live ? "[i] Playing · 18 s loop" : "[i] Still preview";
  }
  get("art-standards-tabs").addEventListener("change", () => {
    playing = false;
    banners();
  });
  get("board-toggle-play").addEventListener("click", () => {
    playing = !playing;
    banners();
  });
  get("banner-replay").addEventListener("click", banners);

  const select = get("art-file");
  const stage = get("file-stage");
  const artwork = get("file-preview");
  const portrait = get("profile-option");
  function updateFileSize() {
    get("art-size").textContent = artwork.naturalWidth + " × " + artwork.naturalHeight + " px · " + extension(select.value);
  }
  const captions = [
    "This crop centers the sun above the reflection. Keep text clear of both.",
    "Use this banner at the top of an organization README.",
    "The sunrise plays once. Use the still banner for a static preview.",
    "Use the full frame for links to the organization.",
    "The wide header fits a three-to-one crop.",
    "Upload the square PNG to GitHub without zooming in. The circular crop keeps the sun, RFS letters and full bar in view.",
    "Afterglow at 1600 × 800 px. Keep the reflection centered when cropping.",
    "Afterglow loops every 18 seconds. Play the animation in Landscape & banners.",
  ];
  function downloads() {
    const theme = selected("download-theme");
    const file = select.value.replace("THEME", theme);
    const profile = portrait.selected;
    get("profile-samples").hidden = get("profile-svg").hidden = !profile;
    get("file-theme-label").textContent = profile ? "Preview background" : "Artwork theme";
    if (profile) stage.dataset.profile = theme;
    else delete stage.dataset.profile;
    const fallback = file.replace(/^(afterglow-\w+)\.svg$/, "$1-static.png");
    const src = reduced.matches ? fallback.replace("-animated", "") : fallback;
    const link = get("art-save");
    link.href = artURL(file);
    link.lastChild.textContent = " Download " + extension(file);
    get("art-name").textContent = file;
    get("where-cap").textContent = captions[select.selectedIndex];
    artwork.alt = select.selectedOptions[0].textContent;
    if (artwork.getAttribute("src") !== artURL(src)) {
      get("art-size").textContent = "[i] Loading";
      artwork.src = artURL(src);
    } else if (artwork.complete && artwork.naturalWidth) {
      // A still and an animated download can share a single preview image.
      updateFileSize();
    }
  }
  artwork.onload = updateFileSize;
  artwork.onerror = () => { get("art-size").textContent = "[x] Preview unavailable"; };
  get("art-downloads").addEventListener("change", event => {
    if (event.target.name !== "profile-crop") downloads();
  });
  // Reopening a search result for the current fragment skips hashchange.
  function openPortrait() {
    if (location.hash === "#profile-picture") {
      portrait.selected = true;
      downloads();
    }
  }
  window.addEventListener("hashchange", openPortrait);
  document.addEventListener("click", event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    if (event.target.closest('a[href="#profile-picture"]')) openPortrait();
  });

  const cover = get("cover-stage").querySelector("img");
  const purposes = {
    cover: "Choose one object that shows what your project does. The brass inset on this handbook holds the same Afterglow portrait as the manual header.",
    "sample-flow": "Flow shows the input, action and output. The social card keeps the route on one line.",
    "sample-terminal": "Terminal shows a real command and a selection of its output. The social card keeps the first result.",
    "sample-orbit": "Use Orbit for related tools or services. The paths pass behind the sun and above the valley.",
    "sample-contour": "Use Contour for maps, data and visual tools. The lines follow the slope of each ridge.",
  };
  const size = () => {
    if (!cover.naturalWidth) return;
    get("cover-result").textContent = "[i] " + cover.naturalWidth + " × " + cover.naturalHeight +
      " px · shown at " + Math.round(cover.getBoundingClientRect().width) + " px";
  };
  const cmd = window.RFSManual.codeSample("cmd-gen", "cover generation", "command", (out, text) => {
    out.replaceChildren(...text.split(" ").map((word, index) => {
      const token = document.createElement("span");
      token.className = "rfs-tok-" + (index === 0 ? "fn" : word.startsWith("--") ? "kw" : "str");
      token.textContent = (index ? " " : "") + word;
      return token;
    }));
  });
  function covers() {
    const kind = selected("cover-kind");
    const theme = selected("cover-theme");
    const format = get("cover-format").value;
    const base = format === "social" ? (kind === "cover" ? "social" : kind + "-social") : kind;
    const filename = base + "-" + theme + "." + (format === "social" ? "png" : format);
    const src = artURL(filename);
    cover.alt = kind === "cover"
      ? "Clothbound RFS manual with the Afterglow portrait and an orange pencil above the lake, " + theme + " theme"
      : "RFS brand " + kind.slice(7) + " cover, " + theme + " theme";
    cover.height = format === "social" ? 640 : 560;
    cover.width = format === "social" ? 1280 : 1200;
    const social = format === "social";
    const landscape = social && kind !== "cover";
    const caption = landscape && (kind === "sample-flow" || kind === "sample-terminal");
    const stage = get("cover-stage");
    stage.toggleAttribute("data-social", social);
    stage.toggleAttribute("data-wide-title", landscape);
    stage.toggleAttribute("data-caption", caption);
    const start = landscape ? 64 : social ? 112 : 72;
    get("cover-column").textContent = (landscape ? 630 : 480) + " px";
    get("cover-margin").textContent = "Start " + start + " px from the left edge." +
      (caption ? " Leave the lower band for the example." : " Keep the artwork clear of the title.");
    get("cover-purpose").textContent = purposes[kind];
    cover.src = src;
    get("cover-save").href = src;
    get("cover-save").lastChild.textContent = " Save " + extension(filename);
    get("cover-config").href = artURL(kind + ".toml");
    get("cover-config").textContent = "Download " + kind + ".toml";
    get("cover-instructions").hidden = kind !== "cover";
    cmd("python tools/make-cover.py docs/assets/" + kind + ".toml --out build/" + kind);
    resize();
  }
  function resize() {
    get("cover-stage").toggleAttribute("data-small", get("check-cover").checked);
    get("cover-stage").toggleAttribute("data-guides", get("cover-guides").checked);
    size();
  }
  get("covers").addEventListener("change", e => ["check-cover", "cover-guides"].includes(e.target.id) ? resize() : covers());
  cover.onload = size;
  cover.onerror = () => { get("cover-result").textContent = "[x] Cover unavailable"; };
  new ResizeObserver(size).observe(cover);
  reduced.addEventListener("change", () => { playing = false; banners(); downloads(); });
  banners();
  if (location.hash === "#profile-picture") portrait.selected = true;
  downloads();
  covers();
})();
