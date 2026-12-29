// Exercise the generated dashboard without loading external chart resources.
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const html = fs.readFileSync(path.join(__dirname, "../docs/index.html"), "utf8");
const script = html.split("<script>").pop().split("</script>")[0];
const elements = new Map();
const document = {
  getElementById(id) {
    if (!elements.has(id)) {
      assert.ok(html.includes('id="' + id + '"'), "Unknown element " + id);
      elements.set(id, {appendChild() {}});
    }
    return elements.get(id);
  },
  createElement() { return {}; }
};
document.getElementById("nodes").value = 100;
document.getElementById("mass").value = 90;
const defaults = {pulseCase: "0", selection: "L", pairSeed: "0", appear: "5", capArm: "A", capSeed: "0", curvKind: "grid", curvRun: "0", closeRun: "0", closeStep: "0", crystalArm: "torus_compact"};
for (const [id, value] of Object.entries(defaults)) document.getElementById(id).value = value;
const context = {document, window: {}};
vm.createContext(context);
vm.runInContext(script, context);
const table = document.getElementById("curves");
assert.ok(table.innerHTML.includes("33.2%"));
for (const n of [36, 64, 100, 144]) {
  for (const level of [50, 75, 90, 95, 99]) {
    document.getElementById("nodes").value = n;
    document.getElementById("mass").value = level;
    context.renderMass();
    assert.equal(table.innerHTML.split("<tr>").length, 7);
    assert.doesNotMatch(table.innerHTML, /NaN|undefined/);
    if (n === 144 && level === 90) assert.ok(table.innerHTML.includes("44.83"));
  }
}
const stats = document.getElementById("capStats");
const reach = {A: [62, 64], D: [5, 11], E: [14, 15]};
for (const [arm, [low, high]] of Object.entries(reach)) {
  for (let seed = 0; seed < 12; seed++) {
    document.getElementById("capArm").value = arm;
    document.getElementById("capSeed").value = String(seed);
    assert.equal(context.renderCapacity().points, 64);
    assert.doesNotMatch(stats.textContent, /NaN|undefined/);
    const size = Number(stats.textContent.match(/largest group (\d+)/)[1]);
    assert.ok(size >= low && size <= high, arm + seed + " " + size);
  }
}
for (const name of ["0", "1", "2", "3", "4", "5"]) {
  document.getElementById("pulseCase").value = name;
  context.renderPulse();
  assert.doesNotMatch(document.getElementById("pulseRows").innerHTML, /NaN|undefined/);
}
const pieces = {grid: 100, chance: 100, even: 40, odd: 42, free: 60, joined: 60};
for (const [kind, size] of Object.entries(pieces)) {
  for (let run = 0; run < 6; run++) {
    document.getElementById("curvKind").value = kind;
    document.getElementById("curvRun").value = String(run);
    assert.equal(context.renderCurvature().points, size);
    for (const id of ["curvChart", "curvTable", "curvStats"]) {
      const item = document.getElementById(id);
      assert.doesNotMatch((item.innerHTML || "") + (item.textContent || ""), /NaN|undefined/);
    }
  }
}
const closing = vm.runInContext("closing", context);
for (let run = 0; run < 3; run++) {
  document.getElementById("closeRun").value = String(run);
  let first = null, last = null;
  for (let at = 0; at < 30; at += .3) {
    closing.at = at;
    last = context.renderClosing();
    first = first || last;
    assert.ok(last.links >= last.all && last.points * 2 === last.all, "Frame is incomplete");
    for (const id of ["closeStats", "closeKind", "closeTrace"]) {
      const item = document.getElementById(id);
      assert.doesNotMatch((item.innerHTML || "") + (item.textContent || ""), /NaN|undefined/);
    }
    if (at > 24.95 && at < 25.1) break;
  }
  closing.at = 24.99 + (run === 0 ? 1 : 0);
  last = context.renderClosing();
  assert.ok(first.good < first.all / 2, "The film must start with a tangle");
  assert.equal(last.good, last.all, "The film must end with a perfect surface");
  assert.equal(document.getElementById("closeKind").textContent, "Perfect torus");
}
for (const slug of ["torus_compact", "klein_bottle", "torus_std", "control_nospin"]) {
  document.getElementById("crystalArm").value = slug;
  const drawn = context.renderCrystal();
  assert.equal(drawn.points, 36);
  for (const id of ["crystalTitle", "crystalStats", "crystalCaption"]) {
    assert.doesNotMatch(document.getElementById(id).textContent || "", /NaN|undefined/);
  }
}
const exchange = vm.runInContext("DATA.exchange", context);
assert.equal(exchange.length, 46);
for (const [i, run] of exchange.entries()) {
  document.getElementById("exchangeRun").value = String(i);
  const drawn = context.renderExchange();
  assert.equal(drawn.points, Number(run.label.match(/(\d+) dots/)[1]));
  assert.equal(drawn.links, run.e.length);
  assert.ok(run.p.every(p => p.length === 3 && p.every(Number.isFinite)));
  assert.doesNotMatch(document.getElementById("exchangeStats").textContent, /NaN|undefined/);
}
// Run the animation clock by hand. Shapes must turn and the film must advance, and Pause must hold the film.
{
  let tick = null, now = 0;
  const parts = new Map();
  const view = {
    getElementById(id) {
      if (!parts.has(id)) parts.set(id, {appendChild() {}, addEventListener() {}, setPointerCapture() {}, value: defaults[id]});
      return parts.get(id);
    },
    createElement() { return {}; }
  };
  view.getElementById("nodes").value = 100;
  view.getElementById("mass").value = 90;
  const live = {document: view, window: {requestAnimationFrame(f) { tick = f; }}};
  vm.createContext(live);
  vm.runInContext(script, live);
  const film = vm.runInContext("closing", live), stage = vm.runInContext("stage", live);
  const play = seconds => { for (let k = 0; k < seconds * 60; k++) tick(now += 1000 / 60); };
  play(5);
  assert.ok(film.at > 2, "The film stands still");
  for (const id of ["closeLinks", "crystalLinks", "exchangeLinks", "capLinks", "curvLinks"]) assert.ok(stage.turn[id] > .5, id + " does not turn");
  film.play = false;
  const at = film.at;
  play(2);
  assert.equal(film.at, at, "Pause does not hold the film");
}
console.log("Dashboard smoke test passed, 20 mass selections, 36 capacity runs, 36 curvature graphs, 6 pulse cases.");
