/* The preview stays local. Release media transfer starts only on a download. */
(() => {
  "use strict";
  const scenes = window.RFSLandscapeScenes;
  const data = window.RFSLandscapeData;
  if (!scenes || !data || !window.RFSFilmPlayer) return;
  const { codeSample, showStyles } = window.RFSManual;
  const get = id => document.getElementById(id);
  const field = name => document.querySelector('[name="' + name + '"]:checked').value;
  const panel = get("library-panel"), select = get("library-scene");
  const image = get("wall-image"), preview = get("wall-preview"), strip = get("wall-strip");
  const shade = get("wall-shade"), frame = get("wall-crop"), ink = get("wall-ink");
  const player = window.RFSFilmPlayer(get("library-player"));
  const sample = codeSample("wall-css", "desktop shade", "CSS", showStyles);
  const palette = {type: "#F4F5F8", mute: "#B3B5C0", white: "#FFFFFF"};
  const crops = {wide: "16 / 9", square: "1 / 1", portrait: "9 / 16"};
  const path = "assets/landscapes/";
  const release = "https://github.com/Real-Fruit-Snacks/rfs-brand/releases/download/" + data.release + "/";
  const number = n => String(n).padStart(2, "0");
  const ratio = n => n.toFixed(2) + "∶1";
  const titleCase = word => word[0].toUpperCase() + word.slice(1);
  let selected = 0;
  function stillName() {
    const scene = scenes[selected];
    return scene.name + (scene.splash && field("wall-take") === "splash" ? "-Splash" : "");
  }
  function describe() {
    const scene = scenes[selected];
    const splash = stillName() !== scene.name;
    const cropped = field("library-view") === "desktop" && frame.value !== "wide";
    image.alt = splash ? (cropped ? scene.splashAlt : scene.splash) : (cropped ? scene.cropAlt : scene.art);
    get("library-note").textContent = splash ? (cropped ? scene.splashNote : scene.splash) :
      (cropped ? scene.cropNote : scene.note);
  }
  function proof() {
    const group = data.proofs[stillName()][frame.value];
    const stats = group[ink.value];
    const text = palette[ink.value];
    const percent = 100 * stats.failing / group.pixels;
    const original = ratio(stats.min);
    const after = ratio(stats.after);
    shade.disabled = !stats.shade;
    if (shade.disabled) shade.checked = false;
    const applied = shade.checked && stats.shade;
    get("wall-shade-label").textContent = stats.shade ? "Preview " + stats.shade + "% shade" : "No shade needed";
    get("wall-min").textContent = original;
    get("wall-fraction").textContent = !stats.failing ? "0%" : percent < .01 ? "<0.01%" : percent.toFixed(2) + "%";
    get("wall-after").textContent = stats.shade ? after : "Unchanged";
    const message = get("wall-result");
    if (applied || !stats.shade) {
      message.dataset.state = "ok";
      message.textContent = "[ok] " + (applied ? after + " with shade" : original + " without shade");
    } else {
      message.dataset.state = "warn";
      message.textContent = "[!] " + original + " · Apply " + stats.shade + "% shade";
    }
    preview.dataset.crop = frame.value;
    preview.style.setProperty("--wall-ink", text);
    preview.style.setProperty("--wall-sample", group.sample + "%");
    preview.style.setProperty("--wall-shade", (applied || 0) + "%");
    const overlay = "linear-gradient(90deg in oklab, rgb(5 5 7 / " + stats.shade + "%) 15%, transparent 45%),\n    ";
    sample(".desktop {\n  color: " + text + ";\n  aspect-ratio: " + crops[frame.value] +
      ";\n  background-color: #050507;\n  background-image: " + (stats.shade ? "\n    " + overlay : "") +
      'url("' + stillName() + '-Desktop-4K.png");\n  background-position: center;\n  background-size: cover;\n}');
  }
  function download(filename, label, primary = false) {
    const link = document.createElement("a");
    const file = data.files[filename];
    link.className = "rfs-btn " + (primary ? "rfs-btn-beacon" : "rfs-btn-outline");
    link.href = file ? release + filename : path + filename;
    link.download = filename;
    link.textContent = label + (file ? " · " + (file.size / 1000000).toFixed(1) + " MB" : "");
    link.setAttribute("aria-label", "Download " + scenes[selected].title + " " + link.textContent);
    if (scenes[selected].warning && filename.endsWith(".mp4")) {
      link.setAttribute("aria-describedby", "library-player-warning");
    }
    return link;
  }
  function render() {
    const scene = scenes[selected], id = scene.name.toLowerCase();
    const mode = field("library-view"), film = mode === "film", desktop = mode === "desktop";
    const still = stillName();
    select.value = id;
    get("library-count").textContent = number(selected + 1) + " / " + scenes.length;
    get("wall-panel").hidden = film;
    get("library-player").hidden = !film;
    get("wall-moment").hidden = !scene.splash;
    get("wall-proof").hidden = get("wall-controls").hidden = strip.hidden = !desktop;
    get("library-title").textContent = (film || !scene.splash ? scene.title :
      scene.title + " · " + titleCase(field("wall-take"))) + " / " + titleCase(scene.palette);
    const actions = get("library-actions");
    const format = get("library-format"), help = get("library-help");
    for (const [i, thumb] of [...get("library-thumbs").children].entries()) {
      thumb.setAttribute("aria-pressed", i === selected);
    }
    if (film) {
      player.select({...scene, id});
      get("library-note").textContent = scene.description;
      format.textContent = "MP4 · 50 fps · Stereo";
      actions.replaceChildren(
        download(scene.name + "-4K.mp4", "4K", true),
        download(scene.name + "-HD.mp4", "Full HD"),
        download(id + ".en.vtt", "English VTT"));
      help.textContent = "The 25 fps preview is silent. Both downloads include sound. Open the VTT alongside either film for captions.";
    } else {
      player.unload();
      const edition = desktop ? "Desktop" : "Artwork";
      const src = path + still.toLowerCase() + (desktop ? "-desktop" : "") + ".webp";
      describe();
      if (image.getAttribute("src") !== src) {
        get("wall-error").hidden = true;
        image.src = src;
      }
      if (desktop) proof();
      else {
        preview.dataset.crop = "wide";
        preview.style.setProperty("--wall-shade", "0%");
      }
      actions.replaceChildren(download(still + "-" + edition + "-4K.png", edition + " PNG", true));
      actions.firstChild.setAttribute("aria-label", "Download " + still.replaceAll("-", " ") + " " + actions.firstChild.textContent);
      format.textContent = "3840 × 2160 · 4K";
      help.textContent = desktop ?
        "The PNG keeps the wide frame. The crop, guide, sample text and extra shade stay in this preview." :
        "The original frame has no labels or extra shading. Use Desktop to check text against a darker left edge.";
    }
  }
  function choose(index) {
    selected = (index + scenes.length) % scenes.length;
    get("wall-moment").querySelector("input").checked = true;
    render();
  }
  scenes.forEach((item, index) => {
    const id = item.name.toLowerCase();
    select.add(new Option(item.title, id));
    const thumb = document.createElement("button");
    thumb.type = "button";
    const picture = new Image(352,198);
    picture.loading = "lazy";
    picture.alt = "";
    picture.src = path + id + "-thumb.webp";
    thumb.append(picture, item.title);
    thumb.addEventListener("click", () => {
      choose(index);
      get("library-index").open = false;
      select.focus({preventScroll: true});
      panel.scrollIntoView({block: "start", behavior: "instant"});
    });
    get("library-thumbs").append(thumb);
  });
  get("library-index").addEventListener("toggle", () => {
    if (get("library-index").open) {
      for (const image of get("library-thumbs").querySelectorAll("img")) image.loading = "eager";
    }
  });
  select.addEventListener("change", () => choose(select.selectedIndex));
  get("library-next").addEventListener("click", () => choose(selected + 1));
  get("library-prev").addEventListener("click", () => choose(selected - 1));
  get("library-mode").addEventListener("change", render);
  get("wall-moment").addEventListener("change", render);
  frame.addEventListener("change", describe);
  for (const control of [shade, frame, ink]) control.addEventListener("change", proof);
  image.addEventListener("error", () => { get("wall-error").hidden = false; });
  image.addEventListener("load", () => {
    if (document.activeElement === get("wall-retry")) select.focus({preventScroll: true});
    get("wall-error").hidden = true;
  });
  get("wall-retry").addEventListener("click", () => { image.src = image.src; });
  if (image.complete && !image.naturalWidth) get("wall-error").hidden = false;
  panel.querySelector(".library-navigation").hidden = false;
  get("library-mode").hidden = get("library-index").hidden = get("library-downloads").hidden = false;
  render();
})();
