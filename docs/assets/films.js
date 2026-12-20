/* Local silent studies at 25 fps. A poster is the only asset requested before input. */
(() => {
  "use strict";
  const get = id => document.getElementById(id);
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const fps = 25;
  const playerHosts = new Set();
  const path = id => "assets/landscapes/" + id;
  function player(host) {
    host.replaceChildren(get("film-template").content.cloneNode(true));
    const find = selector => host.querySelector(".film-" + selector);
    const image = find("image"), poster = find("poster"), slider = find("position");
    const play = find("play"), slow = find("slow"), clock = find("clock");
    const message = find("status"), warning = find("warning");
    warning.id = host.id + "-warning";
    const warningText = window.RFS.reserveLabel(warning, "[!] Bright flash", "[!] Lightning");
    let movie, video, request, transfer, objectURL, waiting = false, pending = null;
    const duration = () => movie.seconds * fps;
    const time = frame => (frame / fps).toFixed(2);
    function report(label) {
      const status = label === "Complete" ? "ok" : "i";
      message.textContent = "[" + status + "] " + label + " · " + movie.title + " · Silent";
    }
    function display(frame) {
      slider.value = Math.min(duration() - 1, frame);
      slider.style.setProperty("--control-value", slider.value);
      const elapsed = time(frame) + " / " + movie.seconds + " s";
      slider.setAttribute("aria-valuetext", time(frame) + " of " + movie.seconds + " seconds");
      clock.textContent = elapsed;
    }
    function reset() {
      cancelAnimationFrame(request);
      waiting = false;
      transfer?.abort();
      if (objectURL) URL.revokeObjectURL(objectURL);
      transfer = objectURL = null;
      if (video) {
        const old = video;
        video = null;
        old.pause();
        old.removeAttribute("src");
        old.load();
        old.remove();
      }
      pending = null;
      poster.hidden = false;
    }
    function pause() {
      cancelAnimationFrame(request);
      if (!waiting && (!video || video.paused)) return;
      waiting = false;
      video.pause();
      if (pending === null && video.readyState) {
        display(Math.min(duration() - 1, Math.floor(video.currentTime * fps)));
      }
      play.textContent = "Resume";
      report("Paused");
    }
    function start(clip) {
      if (!waiting || clip !== video || pending !== null || !clip.readyState) return;
      clip.play().catch(error => { if (error.name !== "AbortError") fail(clip); });
    }
    async function source(clip) {
      const url = path(movie.id) + ".mp4";
      // Stream from range-capable hosts. On simple HTTP servers a request
      // for the first byte returns the whole preview. Buffer it locally
      // for seeking. The full-size release films never enter this player.
      if (location.protocol === "file:") {
        clip.src = url;
        return;
      }
      transfer = new AbortController();
      try {
        const response = await fetch(url, {signal: transfer.signal, headers: {Range: "bytes=0-0"}});
        if (!response.ok) return fail(clip);
        if (response.status === 206) {
          if (clip === video) clip.src = url;
          return;
        }
        const data = await response.blob();
        if (clip === video) {
          objectURL = URL.createObjectURL(data);
          clip.src = objectURL;
        }
      } catch (error) {
        if (error.name !== "AbortError") fail(clip);
      }
    }
    function fail(clip) {
      if (clip !== video) return;
      reset();
      display(0);
      play.textContent = "Retry";
      message.textContent = "[x] " + movie.title + " could not play. Retry or use a browser with MP4 support.";
    }
    function load() {
      if (video) return video;
      const clip = document.createElement("video");
      video = clip;
      clip.muted = true;
      clip.playsInline = true;
      clip.preload = "auto";
      clip.setAttribute("aria-label", movie.description);
      clip.addEventListener("error", () => {
        if (clip !== video) return;
        // Some native media backends only accept a file or HTTP URL.
        if (objectURL) {
          URL.revokeObjectURL(objectURL);
          objectURL = null;
          clip.src = path(movie.id) + ".mp4";
        } else fail(clip);
      });
      let retried = false;
      clip.addEventListener("canplay", () => {
        if (clip !== video) return;
        clip.playbackRate = slow.checked ? .5 : 1;
        if (pending !== null) clip.currentTime = pending;
        else {
          poster.hidden = true;
          start(clip);
        }
      }, {once: true});
      function reveal() {
        if (clip !== video || clip.seeking) return;
        if (pending !== null) {
          // Native decoders can acknowledge the first seek at time zero
          // while preparing the first keyframe. Retry on the next paint.
          if (Math.abs(clip.currentTime - pending) >= 1 / fps) {
            if (retried) return fail(clip);
            retried = true;
            requestAnimationFrame(() => {
              if (clip === video && pending !== null) clip.currentTime = pending;
            });
            return;
          }
          retried = false;
          pending = null;
          if (waiting) start(clip);
          else report("Still frame");
        }
        poster.hidden = true;
      }
      clip.addEventListener("seeked", reveal);
      clip.addEventListener("playing", () => {
        if (clip !== video || clip.paused) return;
        waiting = false;
        reveal();
        report("Playing");
        const tick = () => {
          if (clip !== video || clip.paused) return;
          display(Math.min(duration() - 1, Math.floor(clip.currentTime * fps)));
          request = requestAnimationFrame(tick);
        };
        cancelAnimationFrame(request);
        tick();
      });
      clip.addEventListener("ended", () => {
        if (clip !== video || !clip.ended) return;
        display(duration());
        play.textContent = "Replay";
        report("Complete");
      });
      image.prepend(clip);
      source(clip);
      return clip;
    }
    function seek(frame) {
      pause();
      const clip = load();
      // Seeking to the middle of a sample avoids rounding to the preceding frame.
      pending = (Math.min(frame, duration() - 1) + .5) / fps;
      if (clip.readyState) clip.currentTime = pending;
      display(frame);
      play.textContent = frame === duration() - 1 ? "Replay" : frame > 0 ? "Resume" : "Play";
      report("Loading frame");
    }
    function select(item) {
      reset();
      movie = item;
      poster.src = path(item.id) + "-start.webp";
      poster.alt = item.description;
      warning.hidden = !item.warning;
      warning.previousElementSibling.hidden = !!item.warning;
      warningText.textContent = item.warning ? "[!] " + item.warning : "";
      for (const el of [play, slider]) {
        if (item.warning) el.setAttribute("aria-describedby", warning.id);
        else el.removeAttribute("aria-describedby");
      }
      // The last sample starts one frame before the completion timestamp.
      slider.max = duration() - 1;
      slider.style.setProperty("--attr-min", "0");
      slider.style.setProperty("--attr-max", slider.max);
      slider.setAttribute("aria-label", item.title + " position, arrow keys step one frame");
      play.textContent = "Play";
      display(0);
      report("Still preview");
    }
    // A short viewport can reach Play with only the controls in view.
    // Preserve the scroll position unless the picture is nearly off screen.
    function revealFrame(control) {
      const scroller = get("page-scroll");
      const frame = image.getBoundingClientRect();
      const viewport = scroller.getBoundingClientRect();
      const controls = control.getBoundingClientRect();
      const room = viewport.height - (controls.bottom - frame.bottom) - 12;
      const visible = Math.min(frame.bottom, viewport.bottom) - Math.max(frame.top, viewport.top);
      if (room > 0 && visible < Math.min(room, frame.height) * .6) {
        const top = Math.max(frame.top - viewport.top, controls.bottom - viewport.bottom + 6);
        scroller.scrollBy({ top, behavior: "instant" });
      }
    }
    play.addEventListener("click", () => {
      if (waiting || (video && !video.paused)) return pause();
      for (const other of playerHosts) other.pause();
      revealFrame(play);
      if (slider.valueAsNumber === duration() - 1) seek(0);
      const clip = load();
      report("Loading");
      play.textContent = "Pause";
      waiting = true;
      start(clip);
    });
    slider.addEventListener("input", () => seek(slider.valueAsNumber));
    slider.addEventListener("keydown", event => {
      if (/^(Arrow(Left|Right|Up|Down)|Page(Up|Down)|Home|End)$/.test(event.key)) {
        revealFrame(slider);
      }
    });
    slow.addEventListener("change", () => { if (video) video.playbackRate = slow.checked ? .5 : 1; });
    reduced.addEventListener("change", pause);
    document.addEventListener("visibilitychange", () => { if (document.hidden) pause(); });
    new IntersectionObserver(entries => {
      if (!entries[0].isIntersecting) pause();
    }).observe(image);
    const controls = { select, pause, seek, unload: reset };
    playerHosts.add(controls);
    return controls;
  }
  const studies = {
    totality: {
      title: "Totality", seconds: 18, principle: "Trajectory",
      description: "The Moon crosses the Sun from lower left to upper right over a mountain lake.",
      points: [[5.8, "Approach"], [9, "Corona"], [12.2, "Exit"]],
      guide: "The Moon crosses on one diagonal. The shot slows for the corona and returns to the same speed on exit.",
      ui: "Keep a drawer on one axis when it reverses. Let the easing change its speed."
    },
    stormfront: {
      title: "Stormfront", seconds: 16, principle: "Depth", warning: "Lightning",
      description: "Wind drives clouds in front of the ridges. Lightning lights the lake and the sky together.",
      points: [[1.72, "Ridge"], [7.24, "Lightning"], [10.08, "Cloud cover"]],
      guide: "Watch the snow on the right disappear into cloud. The rock stays fixed while mist crosses in front.",
      ui: "Keep a workspace still as a panel slides over it. Let the shadow follow the moving edge."
    },
    skyfall: {
      title: "Skyfall", seconds: 26, principle: "Cause and effect", warning: "Bright flash",
      description: "Birds take flight as a meteor approaches the lake. An impact plume rises before a wave reaches shore.",
      points: [[4.8, "Approach"], [7.44, "Splash"], [20.4, "Wave"]],
      guide: "The flash reaches the lake first. Spray climbs above the impact before the wave reaches the foreground.",
      ui: "Start feedback on press. Confirm a save only after the write succeeds. Keep the result visible."
    }
  };
  const preview = player(get("study-player"));
  const stops = get("study-stops");
  const alternatives = Object.values(studies);
  const title = window.RFS.reserveLabel(get("study-title"),
    ...alternatives.map(item => item.principle + " · " + item.title));
  const guide = window.RFS.reserveLabel(get("study-guide"), ...alternatives.map(item => item.guide));
  const lesson = window.RFS.reserveLabel(get("study-ui"), ...alternatives.map(item => item.ui));

  function show(id) {
    const item = studies[id];
    preview.select({id, ...item});
    title.textContent = item.principle + " · " + item.title;
    guide.textContent = item.guide;
    lesson.textContent = item.ui;
    stops.replaceChildren(...item.points.map(([seconds, label]) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "rfs-btn rfs-btn-outline";
      const stamp = document.createElement("span");
      stamp.textContent = seconds.toFixed(2) + " s";
      if (item.warning) button.setAttribute("aria-describedby", "study-player-warning");
      button.append(label, stamp);
      button.addEventListener("click", () => preview.seek(Math.round(seconds * fps)));
      return button;
    }));
  }
  const choices = get("study-lab").querySelector("fieldset");
  choices.hidden = false;
  choices.addEventListener("change", event => show(event.target.value));
  show(choices.querySelector(":checked").value);
  window.RFSFilmPlayer = player;
})();
