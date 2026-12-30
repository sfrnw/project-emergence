// Exercise all terminal pairs, including the two different flat-network sampling schedules.
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");

module.exports = function checkBinding(context, document, script, root = path.join(__dirname, "..")) {
  const rows = new Map();
  for (const series of ["d", "e"]) {
    const csv = fs.readFileSync(path.join(root, "results", "EXP-062" + series, "runs.csv"), "utf8");
    const [names, ...lines] = csv.trim().split(/\r?\n/);
    // Both archives have simple unquoted labels and numeric columns.
    const fields = names.split(",");
    for (const line of lines) {
      const cells = line.split(",");
      assert.equal(cells.length, fields.length);
      const r = Object.fromEntries(fields.map((name, i) => [name, cells[i]]));
      if (r.n_part === "2") rows.set([series, r.arm, r.n, r.seed_idx].join("/"), r);
    }
  }
  const records = vm.runInContext("DATA.binding", context);
  assert.equal(records.length, 180);
  assert.equal(rows.size, 180);
  const el = id => document.getElementById(id);
  for (const run of records) {
    const key = [run.series, run.arm, run.n, run.seed].join("/");
    const raw = rows.get(key);
    assert.ok(raw, "Missing or duplicated " + key);
    rows.delete(key);
    el("bindingStudy").value = run.series;
    el("bindingArm").value = run.arm;
    el("bindingSize").value = String(run.n);
    el("bindingSeed").value = String(run.seed);
    const result = context.renderBinding();
    assert.equal(result.points, Number(raw.n));
    assert.equal(result.links, run.e.length);
    assert.ok(run.p.every(p => p.length === 3 && p.every(Number.isFinite)));
    assert.equal(run.path[0], run.marked[0]);
    assert.equal(run.path.at(-1), run.marked[1]);
    assert.equal(run.path.length - 1, Number(raw.d12_final));
    for (let j = 1; j < run.path.length; j++) {
      const [u, v] = [run.path[j-1], run.path[j]].sort((a,b) => a-b);
      assert.ok(run.e.some(([a,b]) => a === u && b === v));
    }
    const count = run.series === "e" && run.arm === "frozen_flat_2p" ? 120 : 30;
    assert.equal(run.samples, count);
    assert.equal(run.contact, Number(raw.mean_P1));
    assert.equal(run.mean, Number(raw.mean_d12));
    assert.ok(el("bindingShape").textContent.includes(raw.d12_final + " link"));
    assert.ok(el("bindingStats").textContent.includes(Math.round(count*run.contact) + " of " + count));
    assert.ok(el("bindingStats").textContent.includes(run.mean.toFixed(2) + " links"));
    assert.ok(el("bindingRows").href.endsWith("EXP-062" + run.series + "/runs.csv"));
    assert.equal((el("bindingBars").innerHTML.match(/%<\/text>/g) || []).length, 5);
    assert.doesNotMatch(el("bindingBars").innerHTML, /NaN|undefined/);
  }
  assert.equal(rows.size, 0);
  el("bindingSize").value = "36";
  el("bindingSeed").value = "9";
  context.renderBinding();
  el("bindingSize").value = "48";
  context.renderBinding();
  assert.equal(el("bindingSeed").value, "0");
  assert.equal(el("bindingSeed").countShown, 8);

  // The actual shared stage must turn this network, pause offscreen and honor reduced motion.
  for (const reduced of [false, true]) {
    let tick;
    const parts = new Map();
    const live = {
      document: {
        getElementById(id) {
          if (!parts.has(id)) parts.set(id, {appendChild() {}, addEventListener() {},
            setPointerCapture() {}, value: el(id).value});
          return parts.get(id);
        },
        createElement() { return {}; }
      },
      window: {requestAnimationFrame(f) { tick = f; }, matchMedia() { return {matches: reduced}; }}
    };
    vm.createContext(live);
    vm.runInContext(script, live);
    const stage = vm.runInContext("stage", live);
    assert.equal(typeof stage.draw.bindingLinks, "function");
    assert.equal(stage.shown.bindingLinks, true);
    for (let k = 1; k <= 60; k++) tick(k * 1000 / 60);
    const turned = stage.turn.bindingLinks || 0;
    if (reduced) assert.equal(turned, 0);
    else assert.ok(turned > .15);
    stage.shown.bindingLinks = false;
    tick(1050);
    assert.equal(stage.turn.bindingLinks || 0, turned);
  }
};
