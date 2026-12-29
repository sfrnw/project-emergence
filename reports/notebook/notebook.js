(() => {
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
