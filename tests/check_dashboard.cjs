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
const defaults = {pulseCase: "0", selection: "L", pairSeed: "0", appear: "5", capArm: "A", capSeed: "0", curvKind: "grid", curvRun: "0", closeRun: "0", closeStep: "0", gravityRun: "0", gravityStep: "0", crystalArm: "torus_compact"};
for (const [id, value] of Object.entries(defaults)) document.getElementById(id).value = value;
const context = {document, window: {}};
vm.createContext(context);
vm.runInContext(script, context);
// The shared engine must find exactly the squares of a small known grid.
{
  const net = vm.runInContext("Net", context), id = (x, y) => (x%4)*4 + y%4, l = [];
  for (let x=0;x<4;x++) for (let y=0;y<4;y++) l.push(id(x,y), id(x+1,y), 1, id(x,y), id(x,y+1), 1);
  assert.equal(net.find(16, l).length, 24, "A closed 4 by 4 grid has 16 faces and 8 loops of length four");
  assert.equal(net.find(3, [0,1,1, 1,2,1, 0,2,1]).length, 0);
  // No WebGL in this test document. A disabled graphics context must still show every dot.
  const positions = Array.from({length: 16}, (_, i) => [(i%4-1.5)/4, (Math.floor(i/4)-1.5)/4, 0]);
  const frame = net.scene({p: positions, l, m: [0]}, null, "none");
  const dots = [];
  const pen = new Proxy({arc(x, y) { dots.push([x, y]); }}, {
    get(target, key) { return target[key] || (() => {}); }
  });
  const pose = {yaw: .6, pitch: .4, view: "tiles"};
  net.draw(pen, 500, 400, frame, pose);
  assert.equal(dots.length, 16);
  assert.equal(JSON.stringify(dots.at(-1)), JSON.stringify(net.where(500, 400, frame, pose)[0]));
}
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
// Check every saved network, particle location and readout against the original observations.
const movies = JSON.parse(fs.readFileSync(path.join(__dirname, "../results/EXP-062c/movie_trajectories.json"), "utf8"));
const gravityRuns = vm.runInContext("DATA.gravity", context);
const gravity = vm.runInContext("gravity", context);
assert.equal(gravityRuns.length, 4);
for (const [i, run] of gravityRuns.entries()) {
  document.getElementById("gravityRun").value = String(i);
  assert.equal(run.frames.length, 18);
  for (const [k, frame] of run.frames.entries()) {
    const snap = movies[run.key][k];
    gravity.at = k;
    const drawn = context.renderGravity();
    assert.equal(drawn.points, 36);
    assert.equal(drawn.links, snap.edges.length);
    assert.ok(frame.p.every(q => q.length === 3 && q.every(Number.isFinite)));
    const edges = new Set(snap.edges.map(([a,b]) => a+":"+b));
    for (const [a,b] of frame.e) assert.ok(edges.has(a+":"+b));
    assert.deepEqual(Array.from(frame.marked), snap.phi.flatMap((p,j) => p ? [j] : []));
    assert.equal(frame.path.length-1, snap.d12);
    for (let j = 1; j < frame.path.length; j++) {
      const a = frame.path[j-1], b = frame.path[j];
      assert.ok(edges.has(Math.min(a,b)+":"+Math.max(a,b)));
    }
    assert.equal(frame.T, snap.T);
    assert.equal(frame.curvature, snap.R_matter);
    assert.equal(document.getElementById("gravityStep").value, String(k));
    assert.ok(document.getElementById("gravityStats").textContent.includes("snapshot "+(k+1)+" of 18"));
    assert.ok(document.getElementById("gravityShape").textContent.includes(
      snap.d12 === -1 ? snap.R_matter.toFixed(3) : snap.d12 + " link"));
    assert.doesNotMatch(document.getElementById("gravityTrace").innerHTML, /NaN|undefined/);
  }
  if (run.key.startsWith("frozen")) assert.equal(run.frames[7].phase, "Warm-up round 80");
}
for (const arm of ['on','alt','fix']) for (const n of [36,48]) for (let j=0; j<8; j++) {
  document.getElementById("walkArm").value = arm;
  document.getElementById("walkN").value = String(n);
  document.getElementById("walkSeed").value = String(j);
  const walk = vm.runInContext("walk", context);
  for (let t=0; t<75; t++) {
    walk.at = t;
    context.drawWalk(true);
    const graph = document.getElementById("walkChart").innerHTML;
    assert.equal(graph.match(/<polyline/g).length, n===36 ? 7 : 8);
    assert.doesNotMatch(graph, /undefined|NaN/);
    assert.equal(document.getElementById("walkStep").value, String(t+1));
    assert.equal(document.getElementById("walkOther").hidden, arm==='on');
    assert.equal(document.getElementById("walkStory").href, arm==='on'?'notebook/075.html':'notebook/076.html');
    for (const id of ['walkArrival','walkOn','walkOff']) {
      assert.doesNotMatch(document.getElementById(id).textContent, /undefined|NaN/);
    }
  }
}
for (const n of [36,48]) for (const phase of ['0','1']) {
  document.getElementById('timeN').value = String(n);
  document.getElementById('timePhase').value = phase;
  const timing = vm.runInContext('timing',context);
  for (let t=0;t<10;t++) {
    timing.at = t;
    context.drawTime(true);
    const chart = document.getElementById('timeChart').innerHTML;
    assert.equal(chart.match(/<rect /g).length,240);
    assert.equal((chart.match(/fill="none"/g)||[]).length,24*(9-t));
    assert.equal(document.getElementById('timeStep').value,String(t+66));
    assert.doesNotMatch(chart,/undefined|NaN/);
    if (t===9 && phase==='1') {
      const expected = n===36 ? 'lead in 7 pairs, trail in 0 and tie in 5' : 'lead in 5 pairs, trail in 1 and tie in 6';
      assert.ok(document.getElementById('timePairs').textContent.includes(expected));
    }
  }
}
for (const n of [36,48]) for (const mode of ['AA-AO','OA-OO','AA-OA','AO-OO']) {
  document.getElementById('timeStudy').value = mode;
  document.getElementById('timeN').value = String(n);
  const timing = vm.runInContext('timing',context);
  const groups = vm.runInContext('DATA.crossed',context)[n];
  for (let t=0;t<10;t++) {
    timing.at = t;
    context.drawTime(true);
    assert.ok(document.getElementById('timePhase').disabled);
    const chart = document.getElementById('timeChart').innerHTML;
    assert.equal(chart.match(/<rect /g).length,240);
    const totals = mode.split('-').map(a=>groups.reduce((v,r)=>v+r[a][t],0));
    const message = document.getElementById('timeScore').textContent;
    assert.ok(message.includes(totals[0]+' of 12 runs on the left and '+totals[1]+' of 12 on the right'));
    assert.equal(document.getElementById('timeStory').href,'notebook/078.html');
  }
}
for (const n of [36,48]) {
  document.getElementById('timeStudy').value = 'marked';
  document.getElementById('timeN').value = String(n);
  const timing = vm.runInContext('timing',context), rows = vm.runInContext('DATA.marked',context)[n];
  for (let t=0;t<10;t++) {
    timing.at = t;
    context.drawTime(true);
    const chart = document.getElementById('timeChart').innerHTML;
    assert.equal(chart.match(/<rect /g).length,320);
    assert.equal((chart.match(/<circle /g)||[]).length,rows.reduce((v,r)=>v+r.trace.slice(0,t+1).filter(Boolean).length,0));
    assert.equal((chart.match(/[*]</g)||[]).length,n===36?11:4);
    assert.equal(document.getElementById('timeStory').href,'notebook/079.html');
    assert.ok(document.getElementById('timeScore').textContent.includes('of '+(n===36?11:4)+' runs'));
  }
}
for (const n of [7,8]) for (const p of ['0','1/5','1/2','4/5','1']) for (let start=1;start<n;start++) {
  for (const [id,value] of Object.entries({passN:n,passP:p,passStart:start})) document.getElementById(id).value = String(value);
  const passage = vm.runInContext('passage',context);
  for (let t=0;t<10;t++) {
    passage.at = t;
    context.drawPass(true);
    const chart = document.getElementById('passChart').innerHTML;
    assert.equal(chart.match(/<circle /g).length,2*(t+1));
    assert.doesNotMatch(chart,/undefined|NaN/);
    if (p==='1' && t===9) {
      assert.equal(document.getElementById('passAlt').textContent, 'Alternating order · '+(start===2?'100.00':'0.00')+'%');
      assert.equal(document.getElementById('passFixed').textContent,'Fixed order · 100.00%');
    }
  }
}
for (const n of ['36','48']) {
  document.getElementById('walkerN').value = n;
  const walker = vm.runInContext('walker',context);
  for (let t=0;t<=10;t++) {
    walker.at = t;
    context.drawWalker(true);
    const chart = document.getElementById('walkerChart').innerHTML;
    assert.equal(chart.match(/<polyline /g).length,32);
    assert.doesNotMatch(chart,/undefined|NaN/);
  }
  for (const arm of ['FIX','ALT']) assert.ok(document.getElementById('walker'+arm).textContent.endsWith((n==='36'?1:3)+' of 16 arrived'));
}
require('./check_binding.cjs')(context, document, script);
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
  for (const id of ["closeLinks", "crystalLinks", "exchangeLinks", "gravityLinks", "capLinks", "curvLinks"]) assert.ok(stage.turn[id] > .5, id + " does not turn");
  const walker = vm.runInContext('walker',live);
  assert.ok(walker.frame>=5, 'Walker paths stand still');
  const heldWalk = walker.at;
  walker.play = false;
  play(1);
  assert.equal(walker.at,heldWalk);
  const passage = vm.runInContext('passage',live);
  assert.ok(passage.frame>=5);
  const fixed = passage.at;
  passage.play = false;
  play(1);
  assert.equal(passage.at,fixed);
  passage.play = true;
  stage.shown.passChart=false;
  play(1);
  assert.equal(passage.at,fixed);
  const timing = vm.runInContext("timing",live);
  assert.ok(timing.frame >= 5, "Final rounds did not advance");
  const frozen = timing.at;
  stage.shown.timeChart = false;
  play(1);
  assert.equal(timing.at,frozen);
  stage.shown.timeChart = true;
  timing.play = false;
  play(1);
  assert.equal(timing.at,frozen);
  const walk = vm.runInContext("walk", live);
  assert.ok(walk.frame >= 18, "Exchange paths did not play");
  const frame = walk.frame;
  walk.play = false;
  play(1);
  assert.equal(walk.frame, frame);
  walk.play = true;
  stage.shown.walkChart = false;
  play(1);
  assert.equal(walk.frame, frame);
  stage.shown.walkChart = true;
  const gravityFilm = vm.runInContext("gravity", live);
  assert.ok(gravityFilm.at > 2 && Number(parts.get("gravityStep").value) > 2, "Gravity snapshots stand still");
  const paused = gravityFilm.at;
  gravityFilm.play = false;
  play(1);
  assert.equal(gravityFilm.at, paused);
  gravityFilm.play = true;
  stage.shown.gravityLinks = false;
  play(1);
  assert.equal(gravityFilm.at, paused, "Gravity movie should pause offscreen");
  stage.shown.gravityLinks = true;
  gravityFilm.at = 17.9;
  play(1);
  assert.ok(gravityFilm.at < 1, "Gravity movie did not loop");
  film.play = false;
  const at = film.at;
  play(2);
  assert.equal(film.at, at, "Pause does not hold the film");
}
console.log("Dashboard smoke test passed, 20 mass selections, 36 capacity runs, 36 curvature graphs, 72 gravity snapshots, 6 pulse cases.");
