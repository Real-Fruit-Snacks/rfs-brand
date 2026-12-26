/* Local favicon generator. Only trusted manual paths and decoded PNG pixels enter the SVG. */
(() => {
  "use strict";
  const { setText } = window.RFSManual;
  const get = id => document.getElementById(id);
  const root = get("favicons");
  const picker = get("fav-symbol");
  const name = get("fav-name");
  const mask = get("fav-mask");
  const save = get("fav-build");
  const ico = get("fav-ico");
  const previewCaption = window.RFS.reserveLabel(get("fav-caption"), "App tile", "Circular mask");
  const feedback = get("fav-status");
  const messageText = window.RFS.reserveLabel(feedback,
    "[i] Ready to export · all files stay on this device.",
    "[x] Could not render this icon. Choose a different symbol or PNG.",
    "[ok] " + "x".repeat(name.maxLength) + ".ico · 16, 32 and 48 px");
  const report = (key, message) => {
    feedback.dataset.state = key;
    messageText.textContent = "[" + key + "] " + message;
  };
  const drawings = new Map();
  for (const tile of document.querySelectorAll("#icon-specimen-grid [data-icon-name]")) {
    const svg = tile.querySelector("svg").cloneNode(true);
    svg.querySelector(".rfs-p-chk")?.remove();
    drawings.set(tile.dataset.iconName, svg.innerHTML);
  }
  const master = get("product-symbols");
  const group = (label, items) => {
    const list = document.createElement("optgroup");
    list.label = label;
    for (const [key, title] of items) list.append(new Option(title, key));
    picker.append(list);
  };
  const products = Array.from(master.querySelectorAll('[id^="app-sym-"]'), n => n.id.slice(8));
  group("Product icons", products.map(key => ["product:" + key, key]));
  group("Library", [...drawings.keys()].sort().map(key => [key, key]));
  picker.value = "product:sketchbook";
  let png, busy = false;
  let suggestedName = name.defaultValue;
  picker.addEventListener("change", () => {
    const preset = picker.value.startsWith("product:") ? picker.value.slice(8) : name.defaultValue;
    if (name.value === suggestedName) name.value = preset;
    suggestedName = preset;
  });
  const tileTheme = () => root.querySelector('[name="fav-theme"]:checked').value;
  const layers = {
    image: '<path fill="var(--tile-ink)" d="M10 13h44v26l-6-6V19H16v17l-6 6Z"/>' +
      '<circle cx="37" cy="27" r="6" fill="var(--tile-beacon)"/>' +
      '<path fill="var(--tile-shade)" d="M10 47l14-17 9 11 8-9 13 15v4H10Z"/>' +
      '<path fill="var(--tile-sky)" d="M10 47l14-17-5 14h10l12-12-9 19H10Z"/>' +
      '<path fill="var(--tile-beacon)" d="M37 51l4-7h10l3 3v4Z"/>',
    play: '<path fill="var(--tile-sky)" d="M11 13h6v38h-6zm10-3 33 19v6L21 54V42l18-10-18-10Z"/>' +
      '<path fill="var(--tile-ink)" d="M21 10l33 19v6l-11 6 4-6-26-15Z"/>' +
      '<path fill="var(--tile-beacon)" d="M21 25l12 7-12 7Z"/>',
  };
  function illustration(id) {
    if (id === "custom") return '<image x="10" y="10" width="44" height="44" href="' + png + '"/>';
    if (id.startsWith("product:")) return get("app-sym-" + id.slice(8)).outerHTML;
    if (layers[id]) return layers[id];
    const paths = drawings.get(id).replace(/ class="[^"]*"/g, "").replaceAll("currentColor", "url(#cut)");
    return '<g transform="translate(9.2 9.2) scale(1.9)" fill="none" stroke="url(#cut)" stroke-width="2.25" stroke-linecap="square" stroke-linejoin="miter">' + paths + '</g>';
  }
  function drawing(shape, id = picker.value, theme = tileTheme()) {
    const square = shape === "maskable" || shape === "apple";
    const scale = shape === "maskable" ? .76 : shape === "apple" ? .92 : 1;
    const plate = get("app-ico-chassis").cloneNode(true);
    if (square) {
      plate.lastElementChild.remove();
      for (const rect of plate.children) rect.setAttribute("rx", "0");
    }
    const motif = shape === "base" ? "" : illustration(id);
    const cuts = motif.includes("url(#cut)") ?
      '<linearGradient id="cut" gradientUnits="userSpaceOnUse" x1="0" x2="24" y1="16" y2="8">' +
      '<stop offset=".29" stop-color="var(--tile-sky)"/><stop offset=".29" stop-color="var(--tile-ink)"/>' +
      '<stop offset=".68" stop-color="var(--tile-ink)"/><stop offset=".68" stop-color="var(--tile-beacon)"/></linearGradient>' : "";
    let svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">\n  <defs>' +
      get("app-ico-cyc-rise").outerHTML + cuts + '</defs>\n' + (shape === "cut" ? "" : plate.innerHTML) +
      (scale === 1 ? motif : '<g transform="translate(32 32) scale(' + scale + ') translate(-32 -32)">' + motif + '</g>') + '\n</svg>';
    const colors = master.dataset[theme].split(" ");
    ["ground", "ink", "sky", "shade", "beacon", "rim"].forEach((key, index) => {
      svg = svg.replaceAll("var(--tile-" + key + ")", colors[index]);
    });
    return svg.replace(/\n {12}/g, "\n").replace(/>\s+</g, ">\n<");
  }

  const product = () => document.querySelector('[name="product"]:checked').value;
  const surface = () => document.querySelector('[name="product-theme"]:checked').value;
  const sourceCode = window.RFSManual.codeSample("snip-app-icon", "icon source", "SVG");
  const links = window.RFSManual.codeSample("snip-favicon-head", "favicon links");
  const command = get("snip-favicon-command");
  command.closest(".rfs-code-card").querySelector(".rfs-code-head").append(
    window.RFSManual.copyButton("icon command", () => command.textContent, "command"));
  const iconLabel = window.RFS.reserveLabel(get("icon-selected"),
    ...products.flatMap(key => ["dark", "light"].map(mode => key + " · " + mode)));
  function updateGuide() {
    const id = "product:" + product();
    const theme = surface();
    iconLabel.textContent = product() + " · " + theme;
    for (const shape of ["base", "cut", "mask"]) {
      const svg = drawing(shape === "mask" ? "maskable" : shape, id, theme);
      get("icon-" + shape).src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
    }
    get("icon-cut").parentElement.style.backgroundColor = master.dataset[theme].split(" ")[0];
    sourceCode(drawing("tile", id, theme).replace(/></g, ">\n<"));
    links('<link rel="icon" href="favicon.ico" sizes="16x16 32x32 48x48">\n' +
      '<link rel="icon" href="icon.svg" type="image/svg+xml" sizes="any">\n' +
      '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n' +
      '<link rel="manifest" href="manifest.webmanifest">\n' +
      '<meta name="theme-color" content="' + master.dataset[theme].split(" ")[0] + '">');
  }
  get("app-icons").addEventListener("change", e => {
    if (e.target.name === "icon-guide") {
      get("product-layers").hidden = e.target.value !== "layers";
      get("product-files").hidden = e.target.value !== "files";
    } else if (["product", "product-theme"].includes(e.target.name)) updateGuide();
  });
  const edit = get("product-edit");
  const replace = get("fav-replace");
  const draftState = () => JSON.stringify([name.value, picker.value, tileTheme(), mask.checked]);
  let initial = draftState();
  function openProduct() {
    name.value = suggestedName = product();
    picker.value = "product:" + product();
    root.querySelector('[name="fav-theme"][value="' + surface() + '"]').checked = true;
    mask.checked = false;
    initial = draftState();
    preview();
    location.hash = root.id;
    root.focus({ preventScroll: true });
    root.scrollIntoView({ block: "start" });
  }
  edit.hidden = false;
  edit.addEventListener("click", () => {
    if (draftState() === initial) return openProduct();
    get("fav-replace-desc").textContent = "Opening " + product() + " in " + surface() +
      " mode will replace the app name, symbol and preview settings." +
      (png ? " Your image will still be available under My PNG." : "");
    replace.returnValue = "";
    replace.showModal();
  });
  replace.addEventListener("close", () => {
    if (replace.returnValue === "replace") openProduct();
  });
  updateGuide();

  function validate() {
    const text = name.value.trim();
    setText(get("fav-tab-name"), text || "App name");
    save.disabled = ico.disabled = busy || !text;
    name.setAttribute("aria-invalid", String(!text));
    if (!text) report("x", "Enter an app name.");
    else if (!busy) report("i", "Ready to export · all files stay on this device.");
  }
  let previews = [];
  function preview() {
    const source = shape => {
      const url = URL.createObjectURL(new Blob([drawing(shape)], { type: "image/svg+xml" }));
      previews.push(url);
      return url;
    };
    const old = previews;
    previews = [];
    const tile = source("tile");
    get("fav-main").src = mask.checked ? source("maskable") : tile;
    get("fav-main").toggleAttribute("data-mask", mask.checked);
    previewCaption.textContent = mask.checked ? "Circular mask" : "App tile";
    for (const image of root.querySelectorAll("[data-fav-size]")) image.src = tile;
    old.forEach(url => URL.revokeObjectURL(url));
    validate();
  }

  const canvas = px => {
    const c = document.createElement("canvas");
    c.width = c.height = px;
    return c;
  };
  const bytes = async (source, px) => {
    const c = canvas(px);
    const ctx = c.getContext("2d");
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(source, 0, 0, px, px);
    const blob = await new Promise(resolve => c.toBlob(resolve, "image/png"));
    return new Uint8Array(await blob.arrayBuffer());
  };
  async function raster(svg) {
    const image = new Image();
    const url = URL.createObjectURL(new Blob([svg], { type: "image/svg+xml" }));
    try {
      image.src = url;
      await image.decode();
      const c = canvas(1024);
      c.getContext("2d").drawImage(image, 0, 0, 1024, 1024);
      return c;
    } finally {
      URL.revokeObjectURL(url);
    }
  }
  get("fav-file").addEventListener("change", async e => {
    const file = e.target.files[0];
    if (!file) return;
    e.target.value = "";
    if (file.type !== "image/png") return report("x", "Choose a PNG image.");
    edit.disabled = true;
    try {
      const bitmap = await createImageBitmap(file);
      const c = canvas(512);
      const scale = 512 / Math.max(bitmap.width, bitmap.height);
      const w = bitmap.width * scale, h = bitmap.height * scale;
      c.getContext("2d").drawImage(bitmap, (512 - w) / 2, (512 - h) / 2, w, h);
      bitmap.close();
      png = c.toDataURL("image/png");
      if (!picker.querySelector('[value="custom"]')) picker.add(new Option("My PNG", "custom"), 0);
      picker.value = "custom";
      if (name.value === suggestedName) name.value = name.defaultValue;
      suggestedName = name.defaultValue;
      preview();
    } catch {
      report("x", "Could not read this PNG. Try another image.");
    } finally {
      edit.disabled = false;
    }
  });

  // ICO directory entries point at individual PNGs so every size is explicit.
  function directory(length) {
    const view = new DataView(new ArrayBuffer(length));
    return {
      u16: (pos, n) => view.setUint16(pos, n, true),
      u32: (pos, n) => view.setUint32(pos, n, true),
      data: new Uint8Array(view.buffer),
    };
  }
  function windows(frames) {
    const header = directory(6 + 16 * frames.length);
    header.u16(2, 1);
    header.u16(4, frames.length);
    let offset = header.data.length;
    frames.forEach(([size, data], i) => {
      const pos = 6 + i * 16;
      header.data[pos] = header.data[pos + 1] = size % 256;
      header.u16(pos + 4, 1);
      header.u16(pos + 6, 32);
      header.u32(pos + 8, data.length);
      header.u32(pos + 12, offset);
      offset += data.length;
    });
    const out = new Uint8Array(offset);
    out.set(header.data);
    offset = header.data.length;
    for (const [, data] of frames) {
      out.set(data, offset);
      offset += data.length;
    }
    return out;
  }

  // Stored ZIP entries. PNG payloads are already compressed.
  const encode = text => new TextEncoder().encode(text);
  function archive(files) {
    const records = [], index = [];
    let offset = 0, indexSize = 0;
    for (const [filename, data] of files) {
      const path = encode(filename);
      let crc = -1;
      for (const byte of data) {
        crc ^= byte;
        for (let bit = 0; bit < 8; bit++) crc = (crc >>> 1) ^ ((crc & 1) ? 0xedb88320 : 0);
      }
      const local = directory(30), central = directory(46);
      local.u32(0, 0x04034b50);
      local.u16(4, 20);
      local.u16(12, 33);
      local.u32(14, ~crc);
      local.u32(18, data.length);
      local.u32(22, data.length);
      local.u16(26, path.length);
      central.u32(0, 0x02014b50);
      central.u16(4, 20);
      central.data.set(local.data.subarray(4), 6);
      central.u32(42, offset);
      records.push(local.data, path, data);
      index.push(central.data, path);
      offset += 30 + path.length + data.length;
      indexSize += 46 + path.length;
    }
    const end = directory(22);
    end.u32(0, 0x06054b50);
    end.u16(8, files.size);
    end.u16(10, files.size);
    end.u32(12, indexSize);
    end.u32(16, offset);
    return new Blob([...records, ...index, end.data], { type: "application/zip" });
  }

  async function generate(full) {
    const app = name.value.trim();
    if (!app || busy) return;
    busy = true;
    validate();
    report("i", "Rendering icons…");
    const file = app.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "app";
    const theme = tileTheme() === "light" ? "#FFFFFF" : "#050507";
    const tile = drawing("tile"), apple = drawing("apple"), maskable = drawing("maskable");
    try {
      const main = await raster(tile);
      const files = new Map([["icon.svg", encode(tile)]]);
      const frames = [];
      for (const px of [16, 32, 48]) {
        const pngData = await bytes(main, px);
        frames.push([px, pngData]);
        files.set("favicon-" + px + ".png", pngData);
      }
      const icon = windows(frames);
      files.set("favicon.ico", icon);
      if (full) {
        for (const px of [20, 24, 40, 64, 128, 256]) frames.push([px, await bytes(main, px)]);
        files.set("app.ico", windows(frames.sort((a, b) => a[0] - b[0])));
        files.set("apple-touch-icon.png", await bytes(await raster(apple), 180));
        files.set("icon-192.png", await bytes(main, 192));
        files.set("icon-512.png", await bytes(main, 512));
        files.set("icon-maskable-512.png", await bytes(await raster(maskable), 512));
        const manifest = {
          name: app, short_name: app, theme_color: theme, background_color: theme,
          icons: [
            { src: "icon-192.png", sizes: "192x192", type: "image/png" },
            { src: "icon-512.png", sizes: "512x512", type: "image/png" },
            { src: "icon-maskable-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
          ],
        };
        files.set("manifest.webmanifest", encode(JSON.stringify(manifest, null, 2) + "\n"));
        files.set("head.html", encode('<link rel="icon" href="favicon.ico" sizes="16x16 32x32 48x48">\n' +
          '<link rel="icon" href="icon.svg" type="image/svg+xml" sizes="any">\n' +
          '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<link rel="manifest" href="manifest.webmanifest">\n' +
          '<meta name="theme-color" content="' + theme + '">\n'));
      }
      const a = document.createElement("a");
      a.href = URL.createObjectURL(full ? archive(files) : new Blob([icon], { type: "image/x-icon" }));
      a.download = file + (full ? "-icons.zip" : ".ico");
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 30000);
      report("ok", a.download + " · " + (full ? files.size + " files" : "16, 32 and 48 px"));
    } catch {
      report("x", "Could not render this icon. Choose a different symbol or PNG.");
    } finally {
      busy = false;
      save.disabled = ico.disabled = !name.value.trim();
    }
  }
  name.addEventListener("input", validate);
  for (const input of root.querySelectorAll('input[type="radio"], select, #fav-mask')) input.addEventListener("change", preview);
  ico.addEventListener("click", () => generate(false));
  save.addEventListener("click", () => generate(true));
  preview();
})();
