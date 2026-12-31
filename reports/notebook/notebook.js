(() => {
  if (!document.getElementById("find")) {
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    // Bars grow from zero when they come into view. Without scripts they are simply there.
    if (!calm && "IntersectionObserver" in window) {
      const grow = new IntersectionObserver(q => q.forEach(e => {
        if (e.isIntersecting) { e.target.classList.remove("wait"); grow.unobserve(e.target); }
      }), {threshold: .25});
      document.querySelectorAll(".plate").forEach(p => {
        if (!p.querySelector(".measure, .changes")) return;
        p.classList.add("wait");
        p.querySelectorAll(".track").forEach((t, k) => t.querySelectorAll("i").forEach((i, j) => {
          i.style.transitionDelay = (t.children.length > 1 ? 60*j : 90*k) + "ms";
        }));
        requestAnimationFrame(() => grow.observe(p));
      });
    }
    // Figures with rounds can be played, paused and moved by hand.
    document.querySelectorAll(".plate").forEach(plate => {
      const grids = [...plate.querySelectorAll("[data-rounds]")], plots = [...plate.querySelectorAll("[data-reveal]")];
      if (!grids.length && !plots.length) return;
      const first = grids.length ? Number(grids[0].dataset.rounds) : 0;
      const last = grids.length ? 10 : Number(plots[0].dataset.reveal.split(" ")[2]);
      const covers = plots.map((svg, k) => {
        const [x0, x1] = svg.dataset.reveal.split(" ").map(Number), box = svg.viewBox.baseVal;
        const clip = document.createElementNS("http://www.w3.org/2000/svg", "clipPath"), rect = document.createElementNS("http://www.w3.org/2000/svg", "rect");
        clip.id = "reveal" + k; rect.setAttribute("y", box.y); rect.setAttribute("height", box.height); rect.setAttribute("x", 0);
        clip.append(rect); svg.prepend(clip);
        svg.querySelectorAll("polyline, circle").forEach(q => q.setAttribute("clip-path", "url(#" + clip.id + ")"));
        const marks = [...svg.querySelectorAll("g.fix > text:last-child, g.alt > text:last-child")].filter(q => q.textContent.includes("%"));
        return {rect, x0, x1, marks};
      });
      const bar = document.createElement("div");
      bar.className = "round-bar";
      bar.innerHTML = '<button type="button" class="round-play"></button><input type="range" min="0" step="0.02" aria-label="Round"><output></output>';
      plate.querySelector("figcaption").before(bar);
      const [play, range, out] = bar.children;
      range.max = last;
      const unit = plots.length && plots[0].dataset.unit, ends = unit && plots[0].dataset.values.split(" ").map(Number);
      if (unit) range.setAttribute("aria-label", unit);
      let at = calm ? last : 0, on = !calm, seen = false, hold = 0, then = 0;
      function paint() {
        const k = Math.floor(at + 1e-6);
        grids.forEach(g => [...g.children].forEach(row => [...row.children].forEach((cell, j) => cell.classList.toggle("later", j >= k))));
        covers.forEach(c => {
          c.rect.setAttribute("width", c.x0 + (c.x1 - c.x0)*at/last + (last > 30 ? 1 : 7));
          c.marks.forEach(m => { m.style.opacity = at >= last ? 1 : 0; });
        });
        range.value = at;
        play.textContent = on ? "Pause" : "Play";
        const now = unit && ends[0] + (ends[1] - ends[0])*at/last;
        out.textContent = unit ? ends[1] > 10 ? now.toFixed(0) + " " + unit : unit + " " + now.toFixed(2) : k ? "round " + (first ? first + k - 1 : k) : "before the first round";
      }
      play.onclick = () => { if (!on && at >= last) at = 0; on = !on; paint(); };
      range.oninput = () => { on = false; at = Number(range.value); paint(); };
      new IntersectionObserver(q => { seen = q[0].isIntersecting; }).observe(plate);
      const step = now => {
        const dt = Math.min(.1, (now - then)/1000 || 0); then = now;
        if (on && seen) {
          if (at >= last) { hold += dt; if (hold > 3) { at = 0; hold = 0; } } else at = Math.min(last, at + Math.max(1.5, last/10)*dt);
          paint();
        }
        requestAnimationFrame(step);
      };
      paint(); requestAnimationFrame(step);
    });
    // Two switches for the exclusive-or entry.
    const xor = document.querySelector("[data-xor]");
    if (xor) {
      const box = document.createElement("div");
      box.className = "xor";
      box.innerHTML = '<button type="button" aria-label="First bit"></button> ⊕ <button type="button" aria-label="Second bit"></button> = <b></b>';
      xor.before(box);
      const [one, two] = box.querySelectorAll("button"), sum = box.querySelector("b"), bit = [0, 1];
      const paint = () => {
        [one, two].forEach((b, i) => { b.textContent = bit[i]; b.classList.toggle("on", !!bit[i]); });
        sum.textContent = bit[0] ^ bit[1]; sum.classList.toggle("on", !!(bit[0] ^ bit[1]));
        [...xor.children].forEach(d => d.classList.toggle("now", d.dataset.a == bit[0] && d.dataset.b == bit[1]));
      };
      one.onclick = () => { bit[0] ^= 1; paint(); };
      two.onclick = () => { bit[1] ^= 1; paint(); };
      paint();
    }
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
