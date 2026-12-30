// Drive a real Chrome over its debugging protocol. Checks that the dashboard animates and can store frames.
// Usage: node assets/film_dashboard.mjs <chrome> <page.html> <output folder> [frames]
import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const [chrome, page, out, count = "0"] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const port = 9333 + Math.floor(Math.random() * 500);
const child = spawn(chrome, ["--headless=new", "--hide-scrollbars", `--remote-debugging-port=${port}`,
  `--user-data-dir=${mkdtempSync(path.join(tmpdir(), "film-"))}`, "--window-size=1200,1000", "about:blank"], { stdio: "ignore" });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let target;
for (let k = 0; k < 60 && !target; k++) {
  await sleep(250);
  try { target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === "page"); } catch {}
}
const socket = new WebSocket(target.webSocketDebuggerUrl);
await new Promise(r => { socket.onopen = r; });
let id = 0;
const waiting = new Map();
socket.onmessage = m => { const q = JSON.parse(m.data); if (waiting.has(q.id)) { waiting.get(q.id)(q.result ?? q); waiting.delete(q.id); } };
const send = (method, params = {}) => new Promise(r => { waiting.set(++id, r); socket.send(JSON.stringify({ id, method, params })); });
const run = async expression => {
  const r = await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails.exception?.description ?? r.exceptionDetails));
  return r.result.value;
};
await send("Page.enable");
await send("Page.navigate", { url: pathToFileURL(page).href });
for (let k = 0; k < 80 && !(await run("typeof closing === 'object' && document.readyState === 'complete'").catch(() => false)); k++) await sleep(250);
await run("document.getElementById('closeLinks').scrollIntoView({block: 'center'})");
await sleep(600);
const a = await run("[closing.at, stage.turn.closeLinks, performance.now()]");
await sleep(2500);
const b = await run("[closing.at, stage.turn.closeLinks, performance.now()]");
const hidden = await run("stage.shown.capLinks");
await run("document.getElementById('closePlay').click()");
const c = await run("closing.at");
await sleep(500);
const d = await run("[closing.at, document.getElementById('closePlay').textContent]");
const shot = async name => writeFileSync(path.join(out, name), Buffer.from((await send("Page.captureScreenshot", { format: "png" })).data, "base64"));
console.log(JSON.stringify({ frameAdvance: b[0] - a[0], turnAdvance: b[1] - a[1], seconds: (b[2] - a[2]) / 1000, pausedDrift: d[0] - c, button: d[1], capacityVisible: hidden }));
if (!(b[0] > a[0] + .5 && b[1] > a[1] + .3 && Math.abs(d[0] - c) < 1e-9 && d[1] === "Play")) throw new Error("Animation check failed");
for (const [k, at] of [[0, 0], [1, 9], [2, 18.2], [3, 25]]) { await run(`closing.at = ${at}; stage.turn.closeLinks = 1; renderClosing(); 0`); await sleep(120); await shot(`still${k}.png`); }
const frames = Number(count);
for (let k = 0; k < frames; k++) {
  const share = k / (frames - 1), at = 25 * Math.min(1, share / .82);
  const url = await run(`stage.calm = true; closing.at = ${at}; stage.turn.closeLinks = ${share * 6.2832 * 1.5}; renderClosing(); document.getElementById('closeLinks').toDataURL('image/png')`);
  const text = await run("[document.getElementById('closeKind').textContent, document.getElementById('closeStats').textContent]");
  writeFileSync(path.join(out, `f${String(k).padStart(4, "0")}.png`), Buffer.from(url.split(",")[1], "base64"));
  writeFileSync(path.join(out, `f${String(k).padStart(4, "0")}.txt`), text.join("\n"));
}
await run("document.getElementById('exchange').scrollIntoView({block:'center'})");
await sleep(600);
await shot("exchange.png");
// The four EXP-062c movies change by discrete observations, independently of camera rotation.
await run("stage.calm = false; document.getElementById('gravity').scrollIntoView({block:'center'})");
await sleep(600);
const beforeGravity = await run("[gravity.at, stage.turn.gravityLinks]");
await sleep(2000);
const afterGravity = await run("[gravity.at, stage.turn.gravityLinks]");
if (!(afterGravity[0] > beforeGravity[0] + .5 && afterGravity[1] > beforeGravity[1] + .2))
  throw new Error("Gravity clock or camera stands still");
await run("document.getElementById('gravityPlay').click()");
const fixed = await run("gravity.at");
await sleep(400);
if (await run("gravity.at") !== fixed) throw new Error("Gravity pause failed");
console.log(JSON.stringify({ gravityFrameAdvance: afterGravity[0]-beforeGravity[0], gravityTurn: afterGravity[1]-beforeGravity[1] }));
for (const [arm, frame] of [[0, 5], [0, 17], [1, 17], [2, 14], [3, 7]]) {
  const reading = await run('(() => {' +
    'const select = document.getElementById("gravityRun"), step = document.getElementById("gravityStep");' +
    'select.value = "' + arm + '"; select.dispatchEvent(new Event("change"));' +
    'step.value = "' + frame + '"; step.dispatchEvent(new Event("input"));' +
    'return document.getElementById("gravityStats").textContent; })()');
  if (!reading.includes("snapshot " + (frame + 1) + " of 18")) throw new Error("Bad gravity timeline " + reading);
  await sleep(120);
  await shot("gravity-" + arm + "-" + frame + ".png");
}
await run("document.getElementById('binding').scrollIntoView({block:'center'})");
await sleep(650);
const beforeBinding = await run("stage.turn.bindingLinks");
for (const [study, size, arm] of [["d", "36", "coupled_2p"], ["e", "48", "ctrl_pt_B16_2p"]]) {
  const values = JSON.stringify({bindingStudy: study, bindingSize: size, bindingArm: arm});
  await run("Object.entries(" + values + ").forEach(([id, value]) => {document.getElementById(id).value=value;}); renderBinding(); 0");
  await sleep(600);
  await shot("binding-" + study + ".png");
}
if (await run("stage.turn.bindingLinks") < beforeBinding + .12) throw new Error("Binding view did not rotate");
await run("document.getElementById('transport').scrollIntoView({block:'center'})");
await sleep(550);
const priorWalk = await run("walk.frame");
await sleep(1050);
if (priorWalk === await run("walk.frame")) throw new Error("Exchange paths did not advance");
await run("document.getElementById('walkSeed').value='3'; walk.play=false; walk.at=74; drawWalk(true)");
await sleep(350);
if (await run("walk.frame") !== 74) throw new Error("Transport did not pause");
await shot("transport.png");
for (const arm of ["fix","alt"]) {
  const reading = await run("document.getElementById('walkSeed').value='0'; document.getElementById('walkArm').value='" + arm + "'; drawWalk(true); document.getElementById('walkOn').textContent");
  if (!reading.includes("full trip")) throw new Error(reading);
  await sleep(250);
  await shot("walk-" + arm + ".png");
}
await run("document.getElementById('occupancy').scrollIntoView({block:'center'})");
await sleep(550);
const priorTime = await run("timing.frame");
await sleep(1550);
if (priorTime === await run("timing.frame")) throw new Error("Final rounds did not advance");
for (const n of [36,48]) {
  await run("document.getElementById('timeN').value='" + n + "'; timing.play=false; timing.at=9; drawTime(true)");
  await sleep(250);
  if (await run("timing.frame") !== 9) throw new Error("Final rounds did not pause");
  await shot("time-" + n + ".png");
}
for (const mode of ["AA-OA","OA-OO"]) {
  const reading = await run("document.getElementById('timeStudy').value='" + mode + "'; drawTime(true); document.getElementById('timePhase').disabled");
  if (!reading) throw new Error("Unmeasured pre-exchange mode");
  await sleep(220);
  await shot("time-" + mode + ".png");
}
for (const size of [36,48]) {
  const count = await run("document.getElementById('timeN').value='"+size+"'; document.getElementById('timeStudy').value='marked'; drawTime(true); document.querySelectorAll('#timeChart circle').length");
  if (count < 1) throw new Error("Missing walker marks");
  await sleep(220);
  await shot("marked-" + size + ".png");
}
await run("document.getElementById('passage').scrollIntoView({block:'center'})");
await sleep(550);
const priorPass = await run("passage.frame");
await sleep(1550);
if (priorPass === await run("passage.frame")) throw new Error("First-passage chart did not advance");
await run("passage.play=false; passage.at=9; drawPass(true)");
await sleep(270);
if (await run("passage.frame") !== 9) throw new Error("First-passage pause failed");
await shot("passage.png");
await run("document.getElementById('walker').scrollIntoView({block:'center'})");
await sleep(500);
const startWalk = await run("walker.frame");
await sleep(1550);
if (startWalk === await run("walker.frame")) throw new Error("Walker chart did not advance");
await run("walker.play=false; walker.at=10; drawWalker(true)");
await sleep(270);
await shot("walker.png");
socket.close();
child.kill();
process.exit(0);
