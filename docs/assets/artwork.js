/* 07 · Serve the generated files directly, including the 400 px proof. */
(() => {
  const get = id => document.getElementById(id);
  const selected = name => document.querySelector('[name="' + name + '"]:checked').value;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const extension = file => file.split(".").pop().toUpperCase();
  function artURL(name) {
    // Reuse the exact URL already used by identity.css and the controls.
    return "assets/" + name + "?v=3.3.2";
  }
  const reserve = window.RFS.reserveLabel;
  const toggle = reserve(get("board-toggle-play"), "Stop");
  const board = reserve(get("board-state-badge"), "[i] Playing · 18 s loop");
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
      // The page background already loaded the Afterglow still from its plain address.
      const still = kind === "ambient" ? "assets/" + file.replace("-static.png", "-static.webp") : artURL(file.replace("-animated", ""));
      image.src = animated ? artURL(artwork) + "&play=" + ++revision : still;
      panel.querySelector("a").href = artURL(artwork);
      if (kind === "ambient") get("afterglow-still").href = artURL(file);
    }
    get("banner-replay").hidden = get("board-toggle-play").hidden = reduced.matches;
    window.RFSManual.setText(get("banner-help"), reduced.matches
      ? "[i] Reduced motion is on. The preview is still. You can download the animation."
      : "Choose Dark or Light to preview this artwork and the examples below.");
    toggle.textContent = live ? "Stop" : "Play Afterglow";
    board.textContent = live ? "[i] Playing · 18 s loop" : "[i] Still preview";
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
    dimensions.textContent = artwork.naturalWidth + " × " + artwork.naturalHeight + " px · " + extension(select.value);
  }
  const captions = [
    "This crop centers the sun above the reflection. Keep text clear of both.",
    "Use this banner at the top of an organization README.",
    "The sunrise plays once. Use the still banner for a static preview.",
    "Use the full frame for links to the organization.",
    "The wide header fits a three-to-one crop.",
    "Use this PNG for both GitHub themes. Keep the full square so the circle shows the sun, RFS letters and bar.",
    "Afterglow at 1600 × 800 px. Keep the reflection centered when cropping.",
    "Afterglow loops every 18 seconds. Play the animation in Landscape & banners.",
  ];
  const fileCaption = reserve(get("where-cap"), ...captions);
  const filename = reserve(get("art-name"), ...Array.from(select.options,
    option => option.value.replace("THEME", "light")));
  const dimensions = reserve(get("art-size"), "1600 × 800 px · SVG", "1500 × 500 px · PNG", "[x] Preview unavailable");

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
    filename.textContent = file;
    fileCaption.textContent = captions[select.selectedIndex];
    artwork.alt = select.selectedOptions[0].textContent;
    if (artwork.getAttribute("src") !== artURL(src)) {
      dimensions.textContent = "[i] Loading";
      artwork.src = artURL(src);
    } else if (artwork.complete && artwork.naturalWidth) {
      // A still and an animated download can share a single preview image.
      updateFileSize();
    }
  }
  artwork.onload = updateFileSize;
  artwork.onerror = () => { dimensions.textContent = "[x] Preview unavailable"; };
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
    "sample-photo-dawn": "Dawn keeps the warm reflection and the whole flock in frame. Use it to introduce a project.",
    "sample-photo-steel": "Steel draws the eye along the misty shoreline. Its quiet light suits developer tools.",
    "sample-photo-day": "Day pairs sunlit snow with a blue lake. Use the open sky for guides and learning materials.",
    "sample-flow": "Flow shows the input, action and output. The social card keeps the route on one line.",
    "sample-terminal": "Terminal shows a real command and a selection of its output. The social card keeps the first result.",
    "sample-orbit": "Use Orbit for related tools or services. The paths pass behind the sun and above the valley.",
    "sample-contour": "Use Contour for maps, data and visual tools. The lines follow the slope of each ridge.",
  };
  const guide = " The orange line follows the light and its reflection.";
  const purpose = reserve(get("cover-purpose"), ...Object.entries(purposes).map(([key, value]) =>
    value + (key.startsWith("sample-photo") ? guide : "")));
  const config = reserve(get("cover-config"), ...Object.keys(purposes).map(key => "Download " + key + ".toml"));
  const measured = reserve(get("cover-result"), "[i] 1200 × 560 px · shown at 1040 px · still preview");
  const margin = reserve(get("cover-margin"), "Start 112 px from the left edge. Keep the artwork clear of the title.",
    "Start 64 px from the left edge. Leave the lower band for the example.");
  const lighting = get("photo-light");
  let lastLight = "dawn";

  const size = () => {
    if (!cover.complete || !cover.naturalWidth) return;
    const result = measured;
    const text = "[i] " + cover.naturalWidth + " × " + cover.naturalHeight +
      " px · shown at " + Math.round(cover.getBoundingClientRect().width) + " px" +
      (reduced.matches && get("cover-format").value === "svg" ? " · still preview" : "");
    if (result.textContent !== text) result.textContent = text;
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
    const design = selected("cover-kind");
    const photo = design === "sample-photo";
    if (lighting.value) lastLight = lighting.value;
    lighting.value = photo ? lastLight : "";
    const light = lastLight;
    const kind = photo ? design + "-" + light : design;
    get("photo-instructions").hidden = !photo;
    get("diagram-instructions").hidden = photo || design === "cover";
    const theme = selected("cover-theme");
    const format = get("cover-format").value;
    const base = format === "social" ? (kind === "cover" ? "social" : kind + "-social") : kind;
    const filename = base + "-" + theme + "." + (format === "social" ? "png" : format);
    // Embedded SVGs may ignore the document's motion preference.
    const src = artURL(reduced.matches && format === "svg" ? filename.replace(/\.svg$/, ".png") : filename);
    cover.alt = kind === "cover"
      ? "Clothbound RFS manual with the Afterglow portrait and an orange pencil above the lake, " + theme + " theme"
      : photo ? "RFS brand field guide with " +
        ({ dawn: "five birds above the rising sun", steel: "a misty lake and a small sun", day: "blue water below sunlit peaks" })[light] +
        ", " + theme + " theme" : "RFS brand " + kind.slice(7) + " cover, " + theme + " theme";
    const social = format === "social";
    const width = social ? 1280 : 1200;
    const height = social ? 640 : 560;
    cover.height = height;
    cover.width = width;
    const landscape = social && kind !== "cover";
    const caption = landscape && (kind === "sample-flow" || kind === "sample-terminal");
    const stage = get("cover-stage");
    stage.toggleAttribute("data-social", social);
    stage.toggleAttribute("data-wide-title", landscape);
    stage.toggleAttribute("data-caption", caption);
    stage.toggleAttribute("data-photo", photo);
    // The same optical axis and wing clearance as photo_field in make-cover.py.
    const axis = light === "dawn" ? (width - 56 - (.875 - .559) * height * 16 / 9) / width : .765;
    stage.style.setProperty("--light-axis", axis * 100 + "%");
    const start = landscape ? 64 : social ? 112 : 72;
    get("cover-column").textContent = (landscape ? 630 : 480) + " px";
    margin.textContent = "Start " + start + " px from the left edge." +
      (caption ? " Leave the lower band for the example." : " Keep the artwork clear of the title.");
    purpose.textContent = purposes[kind] +
      (photo && get("cover-guides").checked ? guide : "");
    if (cover.getAttribute("src") !== src) {
      measured.textContent = "[i] Loading cover";
      cover.src = src;
    }
    get("cover-save").href = artURL(filename);
    get("cover-save").lastChild.textContent = " Save " + extension(filename);
    get("cover-config").href = artURL(kind + ".toml");
    config.textContent = "Download " + kind + ".toml";
    get("cover-instructions").hidden = kind !== "cover";
    cmd("python tools/make-cover.py docs/assets/" + kind + ".toml --out build/" + kind);
    resize();
  }
  function resize() {
    get("cover-stage").toggleAttribute("data-small", get("check-cover").checked);
    get("cover-stage").toggleAttribute("data-guides", get("cover-guides").checked);
    size();
  }
  get("covers").addEventListener("change", e => {
    if (e.target === lighting) get("covers").querySelector('[name="cover-kind"][value="sample-photo"]').checked = true;
    if (e.target.id === "check-cover") resize();
    else covers();
  });
  cover.onload = size;
  cover.onerror = () => { measured.textContent = "[x] Cover unavailable"; };
  // On narrow screens the dimensions can wrap, changing the manual's height.
  // Write after the current resize notifications have been delivered.
  new ResizeObserver(() => requestAnimationFrame(size)).observe(cover);
  reduced.addEventListener("change", () => { playing = false; banners(); downloads(); covers(); });
  banners();
  if (location.hash === "#profile-picture") portrait.selected = true;
  downloads();
  covers();
})();
