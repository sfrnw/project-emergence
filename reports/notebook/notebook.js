(() => {
  // Auto-start only once. Native controls keep a reader's pause in effect.
  if (!document.getElementById("find")) {
    const reduced = matchMedia("(prefers-reduced-motion: reduce)");
    if (!("IntersectionObserver" in window)) return;
    const auto = new WeakSet();
    const observer = new IntersectionObserver(entries => {
      for (const {target: film, intersectionRatio} of entries) {
        if (!reduced.matches && intersectionRatio >= 0.35 && auto.has(film)) {
          auto.delete(film);
          film.play().catch(() => {});
        } else if (intersectionRatio === 0 && !film.paused) {
          auto.add(film);
          film.pause();
        }
      }
    }, {threshold: [0, 0.35]});
    document.querySelectorAll("video").forEach(film => {
      const controls = document.createElement("div");
      controls.className = "playback";
      controls.innerHTML = '<button type="button">Play</button>' +
        '<input type="range" min="0" step="0.01" value="0" aria-label="Replay time in seconds">' +
        '<span></span><button type="button">Full screen</button>';
      const [play, seek, time, expand] = controls.children;
      function update() {
        if (!Number.isFinite(film.duration)) return;
        seek.max = film.duration;
        seek.value = film.currentTime;
        time.textContent = film.currentTime.toFixed(1) + " / " + film.duration.toFixed(1) + " s";
      }
      play.onclick = film.onclick = () => {
        auto.delete(film);
        if (film.paused) film.play().catch(() => { film.controls = true; });
        else film.pause();
      };
      film.onplay = () => { play.textContent = "Pause"; };
      film.onpause = () => { play.textContent = "Play"; };
      film.onloadedmetadata = film.ontimeupdate = update;
      seek.oninput = () => {
        auto.delete(film);
        film.pause();
        film.currentTime = Number(seek.value);
        update();
      };
      expand.hidden = !film.requestFullscreen;
      expand.onclick = () => film.requestFullscreen();
      film.onfullscreenchange = () => { film.controls = !!document.fullscreenElement; };
      film.after(controls);
      film.controls = false;
      update();
      auto.add(film);
      observer.observe(film);
    });
    return;
  }
  const box = document.querySelector("input");
  const rows = [...document.querySelectorAll("li[data-ref]")];
  const sections = [...document.querySelectorAll("section")];
  const output = document.querySelector("output");
  document.getElementById("find").hidden = false;
  function show() {
    const q = box.value.trim().toLowerCase();
    const number = q.match(/^(?:№|#)?\s*0*(\d+)$/);
    let count = 0;
    for (const row of rows) {
      const match = number ? row.id === "n" + Number(number[1]) :
        (row.textContent + " " + row.dataset.ref).toLowerCase().includes(q);
      row.hidden = !match;
      if (match) count++;
    }
    for (const s of sections) s.hidden = !s.querySelector("li:not([hidden])");
    output.textContent = !q ? "" : count ? count + (count === 1 ? " entry" : " entries") :
      "No entries found. Try a number or a shorter word.";
  }
  box.addEventListener("input", show);
  document.querySelectorAll(".tools nav a").forEach(a => a.addEventListener("click", () => {
    box.value = ""; show();
  }));
  window.addEventListener("pageshow", show);
  show();
})();
