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
const context = {document, window: {}};
vm.runInNewContext(script, context);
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
console.log("Dashboard smoke test passed, 20 selections.");
