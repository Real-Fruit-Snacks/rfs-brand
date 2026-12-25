/* Motion lab. Sample the browser's easing function, including linear() stops. */
(() => {
  "use strict";
  const { codeSample, status } = window.RFSManual;
  const get = id => document.getElementById(id);
  const motion = get("motion");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const tokens = getComputedStyle(document.documentElement);
  const token = name => tokens.getPropertyValue("--rfs-" + name).trim();
  const range = get("curve-scrub");
  const slow = get("timing-slow");
  const duration = get("timing-duration");
  const code = codeSample("timing-css", "transition", "CSS", window.RFSManual.showStyles);
  const descriptions = [
    "Start quickly and slow down as a panel arrives.",
    "Move slightly beyond the target, then settle. Use for switches and short selections.",
    "Start and finish gently when one view replaces another.",
    "Accelerate as a panel leaves the screen.",
    "Keep a constant pace for a timer or playhead.",
  ];
  const curves = Array.from(get("ease-tracks").querySelectorAll("i"), (marker, index) => {
    const name = marker.dataset.track;
    const distance = document.createElement("output");
    distance.setAttribute("aria-live", "off");
    marker.closest(".time-lane").append(distance);
    const value = token(name);
    const easing = CSS.supports("animation-timing-function", value) ? value : token("ease-detent-fallback");
    const effect = new KeyframeEffect(null, [], { duration: 1000, easing, fill: "both" });
    const sampler = new Animation(effect, null);
    return { name, marker, distance, easing, description: descriptions[index], at(t) {
      sampler.currentTime = t * 1000;
      return effect.getComputedTiming().progress;
    }};
  });
  const lengths = Array.from(get("duration-tracks").querySelectorAll("i"), (marker, i) => {
    const name = marker.dataset.track;
    const amount = parseFloat(token(name));
    const label = duration.options[i].textContent + " · " + amount + " ms";
    duration.options[i].textContent = label;
    marker.closest(".time-lane").firstElementChild.textContent = label;
    marker.parentElement.style.setProperty("--width", amount / parseFloat(token("dur-slow")) * 100 + "%");
    return { marker, name, amount };
  });
  const maxTime = Math.max(...lengths.map(item => item.amount));
  let curve, chosen;
  const place = (marker, x) => marker.parentElement.style.setProperty("--progress", x * 100 + "%");
  const attr = (id, attrs) => {
    for (const [key, value] of Object.entries(attrs)) get(id).setAttribute(key, value);
  };
  const selectTrack = (items, selected) => {
    for (const item of items) item.marker.closest(".time-lane").classList.toggle("is-selected", item === selected);
  };
  const reserve = window.RFS.reserveLabel;
  const timingLabel = reserve(get("dur-summary"), ...Array.from(duration.options, option => option.textContent));
  const curveName = reserve(get("curve-token"), ...curves.map(item => "--rfs-" + item.name));
  const desc = reserve(get("curve-desc"), ...curves.map(item => item.description));
  const formula = reserve(get("curve-formula"), ...curves.map(item => item.easing));
  const timing = reserve(get("timing-status"), "[i] Reduced motion · drag the slider to compare durations",
    "[ok] Complete · 520 ms at 0.25× takes 2080 ms", "[i] Playing · 520 ms at 0.25× takes 2080 ms");
  const timingPair = reserve(get("timing-pair"), "Crossfade · 520 ms");

  function plot() {
    const points = Array.from({ length: 201 }, (_, i) => (i / 2) + " " + (100 - curve.at(i / 200) * 100).toFixed(3));
    attr("curve-path", { d: "M" + points.join("L") });
    attr("curve-area", { d: "M" + points.join("L") + "V100H0Z" });
    get("curve-title").textContent = "Progress over time for " + curve.name;
    desc.textContent = curve.description;
    formula.textContent = curve.easing;
    curveName.textContent = "--rfs-" + curve.name;
  }
  function draw(t) {
    const v = curve.at(t);
    const cx = t * 100;
    const cy = (1 - v) * 100;
    attr("curve-dot", { cx, cy });
    get("curve-clock").textContent = (t * 2).toFixed(2) + " / 2.00 s";
    attr("curve-guide-x", { x1: cx, x2: cx, y2: cy });
    attr("curve-guide-y", { x1: cx, y1: cy, y2: cy });
    range.setAttribute("aria-valuetext", Math.round(cx) + "% time, " + +(v * 100).toFixed(1) + "% travel");
    get("curve-time").textContent = "Time " + Math.round(cx) + "%";
    get("curve-value").textContent = "Travel " + +(v * 100).toFixed(1) + "%";
    for (const c of curves) {
      const travel = c === curve ? v : c.at(t);
      // Leave the same 10% of headroom as the vertical plot axis.
      place(c.marker, travel / 1.1);
      c.distance.textContent = +(travel * 100).toFixed(1) + "%";
    }
  }
  // Every player has one clock. Scrubbing seeks the same frames that playback uses.
  function player(buttonId, slider, paint, speed, idle, announce = () => {}) {
    const button = get(buttonId);
    let frame, previous, ready = false, position = slider.valueAsNumber / slider.max;
    function show(t) {
      position = t;
      slider.value = Math.round(t * slider.max);
      slider.style.setProperty("--attr-max", slider.max);
      slider.style.setProperty("--control-value", slider.value);
      // Use exactly the displayed frame when the user pauses or seeks.
      paint(slider.valueAsNumber / slider.max);
    }
    function stop(initial = false) {
      ready = initial;
      cancelAnimationFrame(frame);
      frame = previous = undefined;
      button.disabled = reduced.matches;
      button.textContent = ready || reduced.matches ? "Play" : position > 0 && position < 1 ? "Resume" : idle;
      announce(false, position);
    }
    function tick(now) {
      const dt = previous === undefined ? 0 : now - previous;
      previous = now;
      show(Math.min(1, position + dt / speed()));
      if (position < 1) frame = requestAnimationFrame(tick);
      else stop();
    }
    function play(start = 0) {
      ready = false;
      cancelAnimationFrame(frame);
      previous = undefined;
      if (reduced.matches) return seek(position);
      show(start);
      button.textContent = "Pause";
      announce(true, start);
      frame = requestAnimationFrame(tick);
    }
    function seek(t, initial = false) { show(t); stop(initial); }
    button.addEventListener("click", () => frame ? stop() : play(ready || position === 1 ? 0 : position));
    slider.addEventListener("input", () => seek(slider.valueAsNumber / slider.max));
    reduced.addEventListener("change", () => seek(position));
    // A hidden tab must not silently finish an example during a frame inspection.
    document.addEventListener("visibilitychange", () => {
      if (document.hidden && frame !== undefined) stop();
    });
    return { play, seek, refresh: () => announce(frame !== undefined, position) };
  }

  const timeline = get("dur-scrub");
  timeline.max = maxTime;
  function showLengths(t) {
    const elapsed = Math.round(t * maxTime);
    for (const item of lengths) {
      const fraction = Math.min(elapsed / item.amount, 1);
      place(item.marker, fraction);
      item.marker.parentElement.classList.toggle("is-done", fraction >= 1);
    }
    // Duration is elapsed time. Eased displacement is shown in the curve study.
    const progress = Math.min(elapsed, chosen.amount);
    timeline.setAttribute("aria-valuetext", elapsed + " of " + maxTime + " milliseconds");
    const route = get("dur-tile").parentElement;
    route.style.setProperty("--finish", chosen.amount / maxTime * 100 + "%");
    route.style.setProperty("--elapsed", progress / maxTime * 100 + "%");
    get("dur-meter").textContent = progress + " / " + chosen.amount + " ms";
    get("dur-clock").textContent = Math.round(elapsed) + " / " + maxTime + " ms";
  }
  const easePlayer = player("play-curve", range, draw, () => 2000, "Replay");
  const durationPlayer = player("play-dur-race", timeline, showLengths, () => maxTime * (slow.checked ? 4 : 1), "Replay",
    (running, t) => {
      const label = reduced.matches ? "Reduced motion" : running ? "Playing" : t === 1 ? "Complete" : get("play-dur-race").textContent === "Play" ? "Ready" : "Paused";
      get("timing-status").dataset.state = !reduced.matches && t === 1 ? "ok" : "i";
      if (reduced.matches) return status(timing, "i", "Reduced motion · drag the slider to compare durations");
      status(timing, t === 1 ? "ok" : "i", label + " · " + chosen.amount + " ms at " + (slow.checked ? "0.25×" : "1×") +
        " takes " + (chosen.amount * (slow.checked ? 4 : 1)) + " ms");
    });
  function configure(event) {
    const input = motion.querySelector('[name="timing-curve"]:checked');
    curve = curves.find(c => c.name === input.value);
    chosen = lengths[duration.selectedIndex];
    selectTrack(curves, curve);
    selectTrack(lengths, chosen);
    timingLabel.textContent = duration.selectedOptions[0].textContent;
    if (event?.target === slow) {
      if (timeline.valueAsNumber === maxTime) durationPlayer.play();
      else durationPlayer.refresh();
    } else if (event?.target === duration) durationPlayer.play();
    else {
      plot();
      durationPlayer.seek(100 / maxTime, true);
      if (event) easePlayer.play();
      else easePlayer.seek(.25, true);
    }
    timingPair.textContent = input.labels[0].textContent + " · " + chosen.amount + " ms";
    code("@media (prefers-reduced-motion: no-preference) {\n  .panel {\n    transition: transform var(--rfs-" + chosen.name + ") var(--rfs-" + curve.name + ");\n  }\n}");
  }
  motion.querySelectorAll('[name="timing-curve"], #timing-duration, #timing-slow').forEach(input => input.addEventListener("change", configure));
  function updateSpeedControls() {
    slow.disabled = get("scene-slow").disabled = reduced.matches;
  }
  reduced.addEventListener("change", updateSpeedControls);
  updateSpeedControls();
  configure();

  const icons = ["open-file", "screen-mark", "port-sync", "identity-gen"];
  const scenes = {
    text: [
      ["Title reveal", "Bring the heading into place, then draw the rule from the reading edge.", 1100,
        '<div class="sc-title"><b>Afterglow</b><i></i></div>',
        tween => {
          tween("b", { transform: ["translateY(24px)", "translateY(0)"], opacity: [0,1] }, 0, 520);
          tween("i", { transform: ["scaleX(0)", "scaleX(1)"] }, 250, 700);
        }],
      ["Highlight", "Keep the link underlined throughout. Fade in the highlight behind the important words.", 1150,
        '<div class="sc-prose">Start with <strong>Sunrise</strong>.<br>See the <u>logo guide</u>.</div>',
        tween => tween("strong", { backgroundColor: ["#f06e2b00","#f06e2b59"] }, 100, 750, "ease-in-out")],
      ["Command output", "Show the command before the result. Keep the final status legible when playback stops.", 1800,
        '<div class="sc-terminal"><b>$ python make-cover.py cover.toml</b><span>Rendering two themes…</span><strong>[ok] 6 files saved</strong></div>',
        tween => {
          tween("b", { clipPath: ["inset(0 100% 0 0)","inset(0 0% 0 0)"] }, 0, 660, "steps(33)");
          tween("span", { opacity: [0,1] }, 710, 180);
          tween("strong", { opacity: [0,1], transform: ["translateY(8px)","translateY(0)"] }, 1150, 340);
        }],
      ["Copy feedback", "Let the confirmation appear beside the action. Reserve its space so the button stays still.", 1400,
        '<div class="sc-copy"><code>#F06E2B</code><b>Copy</b><span>[ok] Copied</span></div>',
        tween => {
          tween("b", {transform: ["scale(1)", "scale(.91)", "scale(1)"]}, 80, 300, "ease-in-out");
          tween("span", {opacity:[0,1], transform:["translateY(10px)","translateY(0)"]}, 300, 340, "ease-detent");
        }]
    ],
    art: [
      ["Landscape reveal", "Open the frame from the horizon and pull back to reveal the lake.", 2200,
        '<img class="sc-pan" src="assets/afterglow-dark-static.webp" alt="">',
        tween => tween("img", { clipPath:["inset(49% 0)","inset(0% 0)"], transform:["scale(1.18)","scale(1)"] },0,2000,"ease-in-out")],
      ["Icon sequence", "Offset the same entrance by 150 ms per icon to guide the eye from left to right.", 1300,
        '<div class="sc-grid">' + icons.map(n => '<img src="assets/identity/products/' + n + '-dark-icon.svg" alt="">').join("") + '</div>',
        tween => icons.forEach((_, i) => tween("img:nth-child(" + (i+1) + ")", { opacity:[0,1],transform:["translateY(30px) scale(.75)","translateY(0) scale(1)"] }, i*150, 550, "ease-detent"))],
      ["Crossfade", "Align both horizons before fading from night into daylight.", 2400,
        '<img class="sc-pan" src="assets/afterglow-dark-static.webp" alt=""><img class="sc-pan" src="assets/afterglow-light-static.webp" alt="">',
        tween => tween("img:last-child", { opacity:[0,1] }, 200, 1900, "ease-in-out")],
      ["Connected steps", "Follow the direction of the line. Reveal each output when its path arrives.", 1550,
        '<svg viewBox="0 0 360 150" class="sc-flow"><g fill="none" stroke="var(--rfs-steel-ink)" stroke-width="3"><path pathLength="1" d="M82 75C183 75 145 35 255 35"/><path pathLength="1" d="M82 75C183 75 145 115 255 115"/></g><text x="8" y="81">File</text><text x="275" y="41">SVG</text><text x="275" y="121">PNG</text></svg>',
        tween => [0,1].forEach(i => {
          tween("path:nth-child("+(i+1)+")", {strokeDashoffset:[1,0]}, i*220, 780, "ease-in-out");
          tween("text:nth-of-type("+(i+2)+")", {opacity:[0,1]},780+i*220,320);
        })]
    ],
    ui: [
      ["Theme change", "Reveal the new theme from the switch. The logo, title and horizon stay in place.", 1300,
        ["dark","light"].map(t => '<div class="sc-theme '+t+'">' +
          '<img class="sc-pan" src="assets/afterglow-'+t+'-static.webp" alt="">' +
          '<div><img class="manual-portrait" src="assets/rfs-avatar-dark-512.png?v=3.3.2" alt=""><b>Brand Manual</b>' +
          '<svg class="rfs-icon" aria-hidden="true"><use href="assets/rfs-icons.svg#rfs-i-'+(t === "dark" ? "sun" : "moon")+'"/></svg></div></div>').join(""),
        tween => {
          // A CSS circle percentage uses the normalized diagonal. 150% covers
          // the opposite corner even at the widest aspect ratio.
          tween(".light", {clipPath:["circle(0% at 92% 13%)","circle(150% at 92% 13%)"]}, 80, 1080, "ease-in-out");
          tween(".dark", {visibility:["visible","hidden"]}, 1160, 1, "steps(1, end)");
        }],
      ["Adjust levels", "Start the sliders 225 ms apart. Steel settles at 75%, Sky at 40% and Beacon at 92%.", 1600,
        '<div class="sc-mixer">' + ["Steel","Sky","Beacon"].map(n => '<div>'+n+'<span><i></i></span></div>').join("") + '</div>',
        tween => [75, 40, 92].forEach((value, i) => {
          tween(`.sc-mixer > div:nth-child(${i + 1}) > span > i`,
            {width: ["13%", value + "%"]}, i * 225, 780, "ease-detent");
        })],
      ["Press and focus", "Keep the focus ring visible through the press and release. Only the button moves.", 1500,
        '<div class="sc-action"><b>Save changes</b></div>',
        tween => {
          tween("div", {outlineColor:["transparent","var(--rfs-focus)"]}, 100, 200);
          tween("b", {transform:["translateY(0)","translateY(3px) scale(.96)","translateY(0)"]}, 480, 470, "ease-in-out");
        }],
      ["Drawer", "Ease the details panel in from the edge. Use a shorter exit to return to the artwork.", 2100,
        '<img class="sc-pan" src="assets/afterglow-dark-static.webp" alt=""><div class="sc-drawer"><small>Artwork</small><b>Afterglow</b><span>Two themes</span><span>SVG &amp; PNG</span></div>',
        tween => tween("div", [{transform:"translateX(100%)",easing:token("ease")},{transform:"translateX(0)",offset:.35},{transform:"translateX(0)",offset:.75,easing:token("ease-exit")},{transform:"translateX(100%)"}], 0, 2100,"linear")]
    ]
  };
  const stage = get("scene-live"), scrub = get("scene-range"), options = get("scene-options");
  const examples = Object.values(scenes).flat();
  const sceneName = reserve(get("scene-name"), ...examples.map(([title]) => title));
  const sceneGuide = reserve(get("scene-guide"), ...examples.map(item => item[1]));
  let effects = [];
  const playerScenes = player("scene-play", scrub, t => {
    const ms = Math.round(t * scrub.max);
    scrub.setAttribute("aria-valuetext", ms + " of " + scrub.max + " milliseconds");
    for (const effect of effects) effect.currentTime = ms;
    get("scene-clock").textContent = ms + " / " + scrub.max + " ms";
    get("scene-progress").textContent = ms === Number(scrub.max) ? "Final frame" :
      ms === 0 ? "First frame" : Math.floor(t * 100) + "% elapsed";
  }, () => scrub.max * (get("scene-slow").checked ? 2 : 1), "Replay");
  function scene(selected, [title, note, length, html, build], play) {
    for (const button of options.children) button.setAttribute("aria-pressed", button === selected);
    for (const effect of effects) effect.cancel();
    effects = [];
    sceneName.textContent = title;
    sceneGuide.textContent = note;
    scrub.max = length;
    stage.innerHTML = html;
    build((selector, frames, delay, duration, easing = "ease") => {
      const animation = new Animation(new KeyframeEffect(stage.querySelector(selector), frames,
        { duration, delay, easing: curves.find(c => c.name === easing)?.easing || easing, fill: "both" }), document.timeline);
      // A detached timeline can paint the preceding sample on a single seek.
      animation.pause();
      effects.push(animation);
    });
    if (play && !reduced.matches) playerScenes.play();
    else playerScenes.seek(title === "Drawer" ? .55 : 1);
  }
  function group(key, play) {
    options.replaceChildren();
    for (const [index, item] of scenes[key].entries()) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = item[0];
      reserve(button, ...Object.values(scenes).map(entries => entries[index][0]));
      const time = document.createElement("small");
      time.textContent = (item[2] / 1000).toFixed(2) + " s";
      button.append(time);
      button.addEventListener("click", () => scene(button, item, true));
      options.append(button);
    }
    scene(options.firstChild, scenes[key][0], play);
  }
  motion.querySelectorAll('[name="scene-group"]').forEach(input => input.addEventListener("change", () => group(input.value, true)));
  // The clock reads the speed on every tick. Changing speed preserves a held frame.
  motion.querySelectorAll("[data-seek]").forEach(button => {
    button.addEventListener("click", () => playerScenes.seek(Number(button.dataset.seek)));
  });
  group("text", false);
})();
