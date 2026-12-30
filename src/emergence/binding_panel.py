"""Terminal two-particle networks from the two positive-curvature experiments."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import networkx as nx
import numpy as np

from emergence.layout3d import packed, positions


# Target weight and fraction carried by the neighbors' mean curvature.
ARMS = {
    "coupled_2p": (16, 2 / 3),
    "ctrl_pt_B16_2p": (16, 0),
    "ctrl_pt_B8_2p": (8, 0),
    "null_B0_2p": (0, 0),
    "frozen_flat_2p": (16, 2 / 3),
}
SIZES = {36: 10, 48: 8}


def _terminal(series, row, archive):
    arm, n, seed = row["arm"], int(row["n"]), int(row["seed_idx"])
    key = f"{arm}_N{n}_s{seed}"
    weight, t = ARMS[arm]
    if (float(row["B0"]), float(row["t_mix"]), float(row["alpha_pos"])) != (weight, t, 3):
        raise ValueError(f"{series} {key} has different parameters")
    a = archive[key + "__A"]
    phi = archive[key + "__phi"]
    if (a.shape != (n, n) or not np.array_equal(a, a.T)
            or a.diagonal().any() or not np.isin(a, [0, 1]).all()):
        raise ValueError(f"{series} {key} has invalid links")
    graph = nx.from_numpy_array(a)
    if int(row["n_comp"]) != 1 or not nx.is_connected(graph):
        raise ValueError(f"{series} {key} has a disconnected graph")
    if (phi.shape != (n,) or not np.isin(phi, [0, 1]).all() or phi.sum() != 2
            or int(row["n_part"]) != 2 or int(row["n_part_final"]) != 2):
        raise ValueError(f"{series} {key} has invalid occupation")
    marked = np.flatnonzero(phi).tolist()
    path = nx.shortest_path(graph, *marked)
    if len(path) - 1 != int(row["d12_final"]):
        raise ValueError(f"{series} {key} has a different terminal distance")
    curvature = archive[key + "__R"]
    field = archive[key + "__Rbar"]
    if (curvature.shape != (n,) or field.shape != (n,)
            or not np.isfinite(curvature).all() or not np.isfinite(field).all()
            or not np.allclose(field, (1-t)*curvature + t*(a @ curvature)/a.sum(axis=1),
                               rtol=0, atol=1e-10)
            or not math.isclose(phi @ field, float(row["sum_phiRbar_final"]),
                                rel_tol=0, abs_tol=1e-10)):
        raise ValueError(f"{series} {key} has an inconsistent field")
    samples = 120 if series == "e" and arm == "frozen_flat_2p" else 30
    contact, mean = float(row["mean_P1"]), float(row["mean_d12"])
    if not (0 <= contact <= 1 and 2 - contact - 1e-10 <= mean <= n - 1
            and abs(samples * contact - round(samples * contact)) < 1e-10
            and abs(samples * mean - round(samples * mean)) < 1e-10):
        raise ValueError(f"{series} {key} has invalid sample statistics")
    return dict(series=series, arm=arm, n=n, seed=seed, samples=samples, contact=contact,
                mean=mean, marked=marked, path=path, e=list(graph.edges), p=packed(positions(graph)))


def binding_panel(root: Path) -> list[dict]:
    """Keep the original seed index within each series, size and condition."""
    records = []
    for series in "de":
        folder = Path(root) / "results" / f"EXP-062{series}"
        summary = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
        remaining = {(arm, n, seed) for arm in ARMS for n in SIZES for seed in range(SIZES[n])}
        with np.load(folder / "final_graphs.npz") as archive, (folder / "runs.csv").open(
                encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                if row["arm"] not in ARMS and int(row["n_part"]) != 2:
                    continue
                label = (row["arm"], int(row["n"]), int(row["seed_idx"]))
                if label not in remaining:
                    raise ValueError(f"Unexpected or duplicate two-particle run in {series}: {label}")
                remaining.remove(label)
                records.append(_terminal(series, row, archive))
        if remaining:
            raise ValueError(f"Missing runs in {series}: {sorted(remaining)}")
        for arm in ARMS:
            for n in SIZES:
                group = [r for r in records if (r["series"], r["arm"], r["n"]) == (series, arm, n)]
                reference = summary["arm_summary"][f"{arm}_N{n}"]
                for key, column in (("contact", "mean_P1"), ("mean", "mean_d12")):
                    if not math.isclose(sum(r[key] for r in group)/len(group), reference[column],
                                        rel_tol=0, abs_tol=1e-12):
                        raise ValueError(f"{series} {arm} N={n} disagrees with {column}")
    return records


BINDING_HTML = """
  <section class="figure" id="binding">
    <div class="fig-kicker">Figure 2d · Two particles at the end of a run</div>
    <h3 style="margin-top:0">How often did the two particles share a link?</h3>
    <p class="sec-lead">At both sizes in both studies, particles met more often when they responded to
      the shape of the surrounding network as well as their own sites. The comparison used the same
      total weight of 16. A weaker site-only rule also gave frequent contact in the first study.</p>
    <div class="controls">
      <label>Study <select id="bindingStudy" onchange="renderBinding()">
        <option value="d">First · 062d</option><option value="e">Follow-up · 062e</option>
      </select></label>
      <label>Size <select id="bindingSize" onchange="renderBinding()">
        <option value="36">36 dots</option><option value="48">48 dots</option>
      </select></label>
      <label>Condition <select id="bindingArm" onchange="renderBinding()">
        <option value="coupled_2p">Neighborhood · 16</option>
        <option value="ctrl_pt_B16_2p">Site only · 16</option>
        <option value="ctrl_pt_B8_2p">Site only · 8</option>
        <option value="null_B0_2p">No preference</option>
        <option value="frozen_flat_2p">Fixed flat network</option>
      </select></label>
      <label>Seed <select id="bindingSeed" onchange="renderBinding()"></select></label>
    </div>
    <div class="fig-stage">
      <canvas class="fig-canvas" id="bindingLinks" width="880" height="700" style="width:min(100%,450px)"
        role="img" aria-label="Final network with two black particles and a shortest path in yellow"></canvas>
      <div class="fig-aside">
        <h3 id="bindingShape" aria-live="polite"></h3>
        <p id="bindingStats"></p>
        <p id="bindingGroup" style="margin-bottom:4px"></p>
        <svg id="bindingBars" viewBox="0 0 338 126" style="width:100%;max-width:435px" role="img"
          aria-label="Mean share of observations with adjacent particles for each condition"></svg>
        <p id="bindingCaveat"></p>
        <div class="source-links">
          <a id="bindingSpec">Test criteria ↗</a>
          <a id="bindingRows">Measurements ↗</a>
          <a id="bindingArchive">Final networks ↗</a>
        </div>
      </div>
    </div>
    <div class="fig-cap"><b>Fig. 2d.</b> Only the view turns. Black dots mark the two particles at the
      final observation. Yellow marks a shortest path between them. The drawing uses path lengths to
      place dots in three dimensions. Drag to rotate. Each run has its own changing network except
      in the fixed comparison. Seeds are run labels within each condition.</div>
  </section>
"""


BINDING_JS = """
function renderBinding() {
  const el = id => document.getElementById(id);
  const study = el('bindingStudy').value || 'd', n = Number(el('bindingSize').value || 36);
  const arm = el('bindingArm').value || 'coupled_2p';
  const labels = {
    coupled_2p: 'Neighborhood · 16', ctrl_pt_B16_2p: 'Site only · 16',
    ctrl_pt_B8_2p: 'Site only · 8', null_B0_2p: 'No preference', frozen_flat_2p: 'Fixed flat network'
  };
  const records = DATA.binding.filter(r => r.series === study && r.n === n);
  const active = records.filter(r => r.arm === arm);
  const control = el('bindingSeed'), requested = Number(control.value || 0);
  const run = active.find(r => r.seed === requested) || active.find(r => r.seed === 0);
  if (control.countShown !== active.length) {
    control.innerHTML = Array.from({length: active.length}, (_, i) =>
      '<option value="' + i + '">' + i + '</option>').join('');
    control.countShown = active.length;
  }
  control.value = String(run.seed);
  const steps = run.path.length - 1;
  el('bindingShape').textContent = 'Final pair · ' + steps + (steps === 1 ? ' link apart' : ' links apart');
  el('bindingStats').textContent = 'Seed ' + run.seed + ' · neighbors in ' +
    Math.round(run.samples * run.contact) + ' of ' + run.samples + ' samples · mean distance ' +
    run.mean.toFixed(2) + ' links.';
  el('bindingGroup').textContent = 'Contact across all ' + active.length + ' runs per condition · ' + n + ' dots';
  const bars = Object.entries(labels).map(([key, title], i) => {
    const group = records.filter(r => r.arm === key);
    const share = group.reduce((s, r) => s + r.contact, 0) / group.length;
    const color = key === arm ? '#D8402B' : '#1F56A5';
    return '<g transform="translate(0 ' + (i*25) + ')"><text x="0" y="16" fill="' + color + '">' + title +
      '</text><rect x="126" y="7" width="158" height="8" fill="#E8E1D1"/>' +
      '<rect x="126" y="7" width="' + (share*158).toFixed(2) + '" height="8" fill="' + color + '"/>' +
      '<text x="337" y="16" text-anchor="end" fill="#1C1A17">' + (100*share).toFixed(1) + '%</text></g>';
  });
  el('bindingBars').innerHTML = '<g font-family="IBM Plex Sans, sans-serif" font-size="12">' + bars.join('') + '</g>';
  el('bindingCaveat').textContent = study === 'd'
    ? 'The first study missed its required advantage over the weaker site-only rule.'
    : 'The follow-up tested against weight 16. Weight 8 was an exploratory comparison.';
  const base = window.location && window.location.protocol === 'file:' ? '..' :
    'https://github.com/sfrnw/project-emergence/blob/main';
  el('bindingSpec').href = base + '/experiments/EXP-062' + study + '/SPECIFICATION.md';
  el('bindingRows').href = base + '/results/EXP-062' + study + '/runs.csv';
  el('bindingArchive').href = base + '/results/EXP-062' + study + '/final_graphs.npz';
  const colors = run.p.map((_, i) => run.marked.includes(i) ? '#D8402B' : '#1F56A5');
  const edges = run.e.map(([i, j]) => {
    const a = run.path.indexOf(i), b = run.path.indexOf(j);
    const gold = a >= 0 && b >= 0 && Math.abs(a - b) === 1;
    return [i, j, gold ? '#D9A41E' : '#1F56A5', gold ? 1 : .65];
  });
  stage.draw.bindingLinks = () => drawNet('bindingLinks', run.p, edges, colors, run.marked);
  return stage.draw.bindingLinks();
}
renderBinding();
"""
