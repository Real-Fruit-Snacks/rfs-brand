/* Three lighting treatments. The page theme never recolors the artwork. */
(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const lab = byId("frame-lab");
  const print = byId("frame-print");
  const image = print.querySelector("img");
  const lights = {
    dawn: ["Afterglow", "An orange sun between blue ridges, reflected in the lake",
      "Dawn uses a warm reflection to draw attention to a flagship project.", 55.9],
    steel: ["Stillwater", "Low clouds over a quiet lake with a thin line of sunlight",
      "Steel keeps the light low for an app’s welcome screen. Leave the controls on a solid background.", 60.2],
    day: ["Alpine Day", "Sunlit snowfields and a blue lake between evergreen slopes",
      "Day pairs dark type with a bright sky for a guide or tutorial.", 63]
  };
  const captions = {
    wide: "Leave the left side clear for the title. Keep the light and its reflection together on the right.",
    square: "Center the valley below the title. Let the sky blend into the space behind the letters.",
    phone: "Move the title above the scene. A narrow crop can bring bright snow directly behind the letters."
  };
  const description = window.RFS.reserveLabel(byId("frame-style"), ...Object.values(lights).map(item => item[2]));
  const caption = window.RFS.reserveLabel(byId("frame-caption"), ...Object.values(captions));
  function frame() {
    const light = lab.querySelector("[name=frame-light]:checked").value;
    const shape = byId("frame-shape").value;
    const [title, alt, note, focus] = lights[light];
    const path = "assets/landscapes/" + title.toLowerCase().replace(" ", "-") + ".webp";
    print.dataset.light = light;
    print.dataset.shape = shape;
    print.toggleAttribute("data-guides", byId("frame-grid").checked);
    print.style.setProperty("--focal", focus + "%");
    print.querySelector("strong").textContent = title;
    if (image.getAttribute("src") !== path) image.src = path;
    image.alt = alt;
    byId("frame-source").href = path;
    if (description.textContent !== note) description.textContent = note;
    if (caption.textContent !== captions[shape]) caption.textContent = captions[shape];
  }
  function unavailable(failed) {
    const retrying = document.activeElement === byId("frame-retry");
    byId("frame-error").hidden = !failed;
    byId("frame-source").hidden = failed;
    if (!failed && retrying) byId("frame-source").focus();
  }
  lab.addEventListener("change", event => {
    if (event.target.id === "frame-grid") print.toggleAttribute("data-guides", event.target.checked);
    else frame();
  });
  byId("frame-retry").addEventListener("click", () => { image.src = image.src; });
  image.addEventListener("error", () => unavailable(true));
  image.addEventListener("load", () => unavailable(false));
  frame();
  if (image.complete && !image.naturalWidth) unavailable(true);
})();
