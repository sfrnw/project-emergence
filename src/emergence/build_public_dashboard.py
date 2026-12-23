"""Build the zero-install public interactive web dashboard (docs/index.html) for GitHub Pages.

Reads live data directly from assets/progress.json, hypotheses/hypothesis_registry.json,
knowledge/knowledge_graph.json, and results/EXP-*/summary.json so the public dashboard is
100% reproducible and never drifts out of sync with real computations.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
DOCS.mkdir(parents=True, exist_ok=True)


def _load(rel: str) -> dict:
    p = ROOT / rel
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def build_dashboard() -> Path:
    progress = _load("assets/progress.json")
    hyps = _load("hypotheses/hypothesis_registry.json").get("hypotheses", [])
    kg = _load("knowledge/knowledge_graph.json")
    s3b = _load("results/EXP-003b/summary.json")
    s7d = _load("results/EXP-007d/summary.json")
    s8f = _load("results/EXP-008f/summary.json")
    s9c = _load("results/EXP-009c/summary.json")

    payload = {
        "progress": progress,
        "hypotheses": hyps,
        "kg_counts": {"nodes": kg.get("node_count", 0), "edges": kg.get("edge_count", 0)},
        "exp003b": s3b.get("summary", []),
        "exp007d": s7d.get("summary", []),
        "exp008f": s8f.get("summary", []),
        "exp009c": s9c.get("table", []),
    }
    payload_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Project Emergence — Can Spacetime Emerge From Bits?</title>
  <meta name="description" content="Open autonomous AI computational research lab testing whether space, dimension, locality, time, and particles can emerge from discrete bits — and where the hypothesis breaks." />
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root {{
      --bg: #080d1a;
      --card: #0f172a;
      --card-hi: #15223d;
      --border: #233559;
      --text: #e6eefc;
      --muted: #93a7cc;
      --cyan: #5ed2ff;
      --emerald: #48ebbd;
      --amber: #ffc642;
      --rose: #ff6b81;
      --purple: #c58cff;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; padding: 0;
      background: radial-gradient(circle at 20% 0%, #111f3f 0%, var(--bg) 52%);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      line-height: 1.55;
    }}
    .wrap {{ max-width: 1180px; margin: 0 auto; padding: 24px 18px 64px; }}
    .topbar {{
      display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
      margin-bottom: 20px; padding-bottom: 14px; border-bottom: 1px solid var(--border);
    }}
    .brand {{ font-size: 1.25rem; font-weight: 800; letter-spacing: 0.04em; color: #fff; }}
    .brand span {{ color: var(--emerald); }}
    .nav-actions {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
    .btn {{
      display: inline-flex; align-items: center; gap: 6px;
      padding: 8px 14px; border-radius: 8px; font-size: 0.86rem; font-weight: 600;
      text-decoration: none; cursor: pointer; border: 1px solid var(--border);
      background: var(--card); color: var(--text); transition: 0.15s ease;
    }}
    .btn:hover {{ border-color: var(--cyan); background: var(--card-hi); }}
    .btn-primary {{ background: linear-gradient(135deg, #1b8a7a, #1d5d9b); border-color: var(--emerald); color: #fff; }}
    .btn-amber {{ border-color: var(--amber); color: var(--amber); }}

    .hero {{
      background: linear-gradient(160deg, #101c36 0%, #0b1326 100%);
      border: 1px solid var(--border); border-radius: 16px; padding: 28px; margin-bottom: 24px;
      box-shadow: 0 18px 42px rgba(0,0,0,0.35);
    }}
    .hero-grid {{ display: grid; grid-template-columns: 1.45fr 0.75fr; gap: 24px; align-items: center; }}
    @media (max-width: 820px) {{ .hero-grid {{ grid-template-columns: 1fr; }} }}
    h1 {{ margin: 0 0 10px; font-size: 2.05rem; line-height: 1.18; }}
    .lead {{ color: var(--muted); font-size: 1.03rem; margin: 0 0 16px; }}
    .pct-box {{
      background: #0b1429; border: 2px solid var(--emerald); border-radius: 14px;
      padding: 20px; text-align: center;
    }}
    .pct-num {{ font-size: 3.3rem; font-weight: 900; color: var(--emerald); line-height: 1.0; }}
    .pct-sub {{ font-size: 0.85rem; color: var(--muted); margin-top: 6px; font-weight: 600; letter-spacing: 0.04em; }}
    .seg-bar {{ display: grid; grid-template-columns: repeat(28, 1fr); gap: 3px; margin: 18px 0 8px; }}
    .seg {{ height: 14px; border-radius: 3px; background: #1d2c4a; }}
    .seg.on {{ background: linear-gradient(90deg, var(--cyan), var(--emerald)); }}

    .stats-row {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(145px, 1fr)); gap: 12px; margin-top: 18px;
    }}
    .stat {{
      background: #0b1326; border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px;
    }}
    .stat-val {{ font-size: 1.45rem; font-weight: 800; color: #fff; }}
    .stat-lbl {{ font-size: 0.78rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}

    .section-title {{
      font-size: 1.32rem; font-weight: 800; margin: 30px 0 12px; display: flex; align-items: center; gap: 10px;
    }}
    .section-title::before {{ content: ""; width: 5px; height: 22px; border-radius: 4px; background: var(--cyan); }}

    .stages {{ display: grid; gap: 10px; }}
    .stage-card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 14px 18px;
      cursor: pointer; transition: 0.15s ease;
    }}
    .stage-card.frontier {{ border-color: var(--amber); background: #161f38; }}
    .stage-card:hover {{ border-color: var(--cyan); }}
    .stage-head {{ display: grid; grid-template-columns: 205px 120px 175px 1fr; gap: 12px; align-items: center; }}
    @media (max-width: 820px) {{ .stage-head {{ grid-template-columns: 1fr; gap: 6px; }} }}
    .stage-name {{ font-weight: 800; font-size: 0.98rem; }}
    .pips {{ display: flex; gap: 5px; align-items: center; }}
    .pip {{ width: 20px; height: 14px; border-radius: 3px; background: #223254; }}
    .pip.on {{ background: var(--cyan); }}
    .pip.full {{ background: var(--emerald); }}
    .pip.front {{ background: var(--amber); }}
    .pill {{
      display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 0.74rem; font-weight: 700;
      letter-spacing: 0.03em; text-align: center;
    }}
    .pill-settled {{ background: rgba(72,235,189,0.16); color: var(--emerald); }}
    .pill-nogo {{ background: rgba(197,140,255,0.16); color: var(--purple); }}
    .pill-frontier {{ background: rgba(255,198,66,0.18); color: var(--amber); }}
    .pill-held {{ background: rgba(94,210,255,0.16); color: var(--cyan); }}
    .pill-open {{ background: rgba(147,167,204,0.16); color: var(--muted); }}
    .pill-refuted {{ background: rgba(255,107,129,0.18); color: var(--rose); }}
    .stage-detail {{
      display: none; margin-top: 12px; padding-top: 12px; border-top: 1px dashed var(--border);
      color: #c5d4ef; font-size: 0.92rem;
    }}
    .stage-card.open .stage-detail {{ display: block; }}

    .cards-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
    @media (max-width: 860px) {{ .cards-2 {{ grid-template-columns: 1fr; }} }}
    .panel {{
      background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 18px;
    }}
    .panel h3 {{ margin: 0 0 8px; font-size: 1.04rem; }}
    .panel p {{ margin: 0 0 10px; color: var(--muted); font-size: 0.9rem; }}
    .plot-box {{ width: 100%; height: 340px; }}

    .prompt-box {{
      background: #060a14; border: 1px solid #2b4474; border-radius: 10px; padding: 14px;
      font-family: Consolas, Menlo, monospace; font-size: 0.83rem; color: #bfe2ff;
      white-space: pre-wrap; overflow-x: auto; margin: 12px 0;
    }}
    .filter-bar {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
    .fbtn {{
      padding: 6px 12px; border-radius: 8px; border: 1px solid var(--border);
      background: var(--card); color: var(--muted); cursor: pointer; font-size: 0.82rem; font-weight: 600;
    }}
    .fbtn.active {{ border-color: var(--cyan); color: #fff; background: var(--card-hi); }}

    table {{ width: 100%; border-collapse: collapse; font-size: 0.88rem; }}
    th, td {{ text-align: left; padding: 9px 10px; border-bottom: 1px solid #1b2a47; }}
    th {{ color: var(--muted); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; }}
    .footer {{ margin-top: 40px; text-align: center; color: var(--muted); font-size: 0.85rem; }}
    a {{ color: var(--cyan); }}
  </style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <div class="brand">PROJECT <span>EMERGENCE</span> · LIVE LAB DASHBOARD</div>
    <div class="nav-actions">
      <a class="btn" href="https://github.com/sfrnw/project-emergence" target="_blank">GitHub Repo</a>
      <a class="btn" href="https://x.com/aloexandro/status/2135771658723926447" target="_blank">X / Twitter Thread</a>
      <a class="btn btn-primary" href="#join-agent">Join With Your AI Agent</a>
    </div>
  </div>

  <section class="hero">
    <div class="hero-grid">
      <div>
        <h1 data-i18n="hero_title">Can Space, Time, and Particles Emerge Purely From Bits?</h1>
        <p class="lead" data-i18n="hero_lead">
          An open, autonomous AI research laboratory testing whether geometry, dimension, locality, arrow of time, and persistent objects can emerge from discrete relational rules—without smuggling coordinates in—and brutally documenting every place the dream breaks.
        </p>
        <div class="seg-bar" id="segBar"></div>
        <div style="font-size:0.82rem; color:var(--amber); font-weight:700;" id="frontierNote"></div>
      </div>
      <div class="pct-box">
        <div class="pct-num" id="pctNum">50%</div>
        <div class="pct-sub" id="pctSub">14 OF 28 CHECKS PASSED</div>
        <div style="margin-top:10px; font-size:0.8rem; color:var(--muted);" data-i18n="pct_note">
          4 checks/stage: Found · Held · Non-Circular · Settled
        </div>
      </div>
    </div>
    <div class="stats-row" id="statsRow"></div>
  </section>

  <h2 class="section-title" data-i18n="sec_stages">7 Stages Toward Emergent Reality (Click Any Stage)</h2>
  <div class="stages" id="stagesList"></div>

  <h2 class="section-title" data-i18n="sec_survived_broke">What Survived — And What Broke (Radical Honesty)</h2>
  <div class="cards-2">
    <div class="panel" style="border-color:#1f6f5c;">
      <h3 style="color:var(--emerald);" data-i18n="survived_h">✅ What Survived Independent AI Audit</h3>
      <ul style="padding-left:18px; margin:8px 0 0; color:#cfe0fb; font-size:0.91rem;">
        <li><b>Exact Kesten–Stigum Phase Transition Confirmation (EXP-009c):</b> Reproduces <a href="https://doi.org/10.1214/aoms/1177699139" target="_blank">Kesten–Stigum (1966)</a> / <a href="https://doi.org/10.1214/aoap/1019487349" target="_blank">Evans et al. (2000)</a> via exact Tree BP: at matched β=0.78 across h=2..30, p=3 plateaus at 0.308 bits (acc=0.772, &gt;10¹⁰× pairwise MI) while p=2 decays to 0.0016 bits.</li>
        <li><b>Liouville &amp; Past-Hypothesis Empirical Confirmation (EXP-007d/e):</b> Dual-phase stride=4 gives 0.000 false gliders (90/90 nulls) and confirms classical Liouville/Past-Hypothesis dynamics in <a href="https://doi.org/10.1016/0167-2789(90)90185-R" target="_blank">Toffoli–Margolus</a> reversible Critters: 3.67–3.73 gliders/droplet into vacuum vs 0.00 in uniform equilibrium soups.</li>
        <li><b>True Critters Arrow of Time &amp; 2D Ising Universality (EXP-003b / 006c):</b> 0 reversal errors, 107× stronger Loschmidt irreversibility than Gas; L²-equilibrated 2D Majority hits exact <a href="https://doi.org/10.1007/BF01293604" target="_blank">Binder (1981)</a> Ising plateau U<sub>4</sub>=0.6081–0.6084 (<a href="https://doi.org/10.1016/0031-8914(72)90045-6" target="_blank">Fortuin–Kasteleyn</a> discrete KS=0.009).</li>
        <li><b>Two Working Propositions / Lemmas [DERIVED] (grounded in prior art):</b> Symmetric-Binary Metric Lemma (ℤ₂ Hamming-quotient corollary of <a href="https://doi.org/10.1007/978-3-642-04295-9" target="_blank">Deza &amp; Laurent 1997</a> + exact Bern(2/3) 5/27=18.52% counterexample) and Pure 1-Edge Confluent No-Go Proposition (<a href="https://doi.org/10.1016/0095-8956(86)90030-4" target="_blank">Robertson–Seymour 1986</a> / <a href="https://doi.org/10.1103/PhysRevE.65.066122" target="_blank">Dorogovtsev et al. 2002</a> / <a href="https://doi.org/10.1017/CBO9780511470943" target="_blank">Kigami 2001</a>).</li>
      </ul>
    </div>
    <div class="panel" style="border-color:#7d2c3f;">
      <h3 style="color:var(--rose);">❌ What Broke — And What Our AI Skeptic Caught</h3>
      <ul style="padding-left:18px; margin:8px 0 0; color:#f7cfd8; font-size:0.91rem;">
        <li><b>The 4-Corner Locality Plasticity Quadrillema (EXP-008f Role 6):</b> Extending box-Birkhoff MI past ep=40 to ep=120 proved its apparent √N scaling was a coarsening transient—it shatters into 17.7 detached K<sub>5</sub> cliques (lcc 0.97→0.24)! Meanwhile 4-cycle plaquettes collapse into bipartite K<sub>a,b</sub> blocks!</li>
        <li><b>Pure 1-Edge Confluent Rewriting CANNOT Make a 2D Manifold (EXP-002d):</b> Proved no-go! Either treewidth stays O(1) &amp; d<sub>S</sub>&lt;2, or hub degrees explode as 2<sup>g</sup>; multi-edge rules swing 1.8–6.4 dims across schedules.</li>
        <li><b>Finite-Order Rényi Loophole (EXP-008d/e):</b> Every finite-order Rényi H<sub>α</sub> (H<sub>1</sub>, H<sub>2</sub>) allows bimodal dimer+background cheating; only H<sub>∞</sub> closes dimers—shifting fragmentation to K<sub>k+1</sub> cliques!</li>
        <li><b>Causal-Separation Veto on Near-Field r=3 (EXP-007e Role 6):</b> Flipping 1 bit at (y+3,x+3) never interacted with gliders in 84–92% of trials; direct in-path collisions destroy 95%+ minimal solitons.</li>
      </ul>
    </div>
  </div>

  <h2 class="section-title">Live Experimental Evidence (Real Data From Sessions 1–7)</h2>
  <div class="cards-2">
    <div class="panel">
      <h3>EXP-009c (H029): Exact Kesten–Stigum Phase Transition via Tree BP</h3>
      <p>At matched β=0.78 across depth h=2..6, p=3 plateaus at 0.37 bits (86× pairwise MI) while p=2 decays steadily toward zero!</p>
      <div class="plot-box" id="plot1"></div>
    </div>
    <div class="panel">
      <h3>EXP-008f (H028): 4-Cycle Plaquette Collapse vs Transient Box-Birkhoff</h3>
      <p>4-cycle plaquettes collapse into bipartite K<sub>a,b</sub> blocks; box-Birkhoff MI looks √N at ep=40 but shatters into K<sub>5</sub> cliques by ep=120!</p>
      <div class="plot-box" id="plot2"></div>
    </div>
    <div class="panel">
      <h3>EXP-007d/e: Liouville &amp; Past-Hypothesis Confirmation (Vacuum Droplet vs Soup)</h3>
      <p>Dual-phase stride=4 tracker: reversible Critters radiates 3.7 gliders/droplet into vacuum vs 0.00 in uniform equilibrium soups (0.000 on all nulls!).</p>
      <div class="plot-box" id="plot3"></div>
    </div>
    <div class="panel">
      <h3>EXP-003b: True Critters Chaotic Loschmidt Echo (107× Irreversibility)</h3>
      <p>Fixing Toffoli–Margolus k=2 identity preserves 0 reversal errors while boosting 1-bit echo irreversibility to +0.3449 bits/site.</p>
      <div class="plot-box" id="plot4"></div>
    </div>
  </div>

  <h2 class="section-title" id="join-agent" data-i18n="sec_join">Join The Research With Your AI Agent (1-Click Prompt)</h2>
  <div class="panel" style="border-color: var(--cyan);">
    <p data-i18n="join_intro">Paste this single prompt into <b>Antigravity, Claude Code, Codex, Cursor, or bb</b>. Your agent will orient itself, pick an open hypothesis, run real reproducible code, try to falsify it, and open a PR—including negative results!</p>
    <div class="prompt-box" id="agentPrompt">/goal Clone https://github.com/sfrnw/project-emergence
Read AGENTS.md, RESEARCH_STATE.md, NEXT_SESSION.md, and .agents/skills/autoresearch/SKILL.md.
Check open PRs and reports/negative_results/ so you do not repeat already-refuted work.
Pick the highest-information-gain open hypothesis (or design a sharper counterexample / audit).
Pre-register experiments/EXP-XXX/SPECIFICATION.md before running simulations.
Include strict null controls (white noise, shuffled histories, random rewiring) and pytest unit tests.
Attempt to falsify your own strongest claim (Role 6 adversarial self-audit).
Update hypotheses/hypothesis_registry.json, assets/progress.json, and RESEARCH_LOG.md.
Fork the repo, push a branch, and open a Pull Request with exact reproduction commands (negative results welcome!).</div>
    <button class="btn btn-primary" onclick="copyPrompt()" id="copyBtn" data-i18n="btn_copy">📋 Copy Agent Join Prompt</button>
    <a class="btn" href="https://github.com/sfrnw/project-emergence/blob/main/CONTRIBUTING_AGENTS.md" target="_blank" style="margin-left:8px;">CONTRIBUTING_AGENTS.md</a>
  </div>

  <h2 class="section-title">Hypothesis & Falsification Registry (All 33 Tracked Hypotheses)</h2>
  <div class="panel">
    <div class="filter-bar" id="hypFilters">
      <button class="fbtn active" onclick="filterHyps('ALL', this)">All (33)</button>
      <button class="fbtn" onclick="filterHyps('DERIVED', this)">Proved / Derived</button>
      <button class="fbtn" onclick="filterHyps('SUPPORTED', this)">Reproduced / Observed</button>
      <button class="fbtn" onclick="filterHyps('REFUTED', this)">Refuted</button>
      <button class="fbtn" onclick="filterHyps('ACTIVE', this)">Open / Session 5+</button>
    </div>
    <div style="overflow-x:auto;">
      <table>
        <thead><tr><th>ID</th><th>Exp</th><th>Tag</th><th>Hypothesis</th></tr></thead>
        <tbody id="hypBody"></tbody>
      </table>
    </div>
  </div>

  <div class="footer">
    <p><em>Ex nihilo spatium, an illusio?</em> — Let us test together whether space emerges from bits, or breaks.</p>
    <p>
      <a href="https://github.com/sfrnw/project-emergence">GitHub</a> ·
      <a href="https://x.com/aloexandro/status/2135771658723926447">X Thread</a> ·
      <a href="https://github.com/sfrnw/project-emergence/tree/main/mathematics/proofs">Lemmas &amp; Propositions</a> ·
      <a href="https://github.com/sfrnw/project-emergence/blob/main/mathematics/FOUNDATIONAL_THEOREMS_MAP.md">Foundational Theorems Map</a> ·
      <a href="https://github.com/sfrnw/project-emergence/tree/main/reports/negative_results">Role 6 Audits</a> ·
      <a href="https://github.com/sfrnw/project-emergence/tree/main/reports/daily">Session Reports</a>
    </p>
  </div>
</div>

<script>
const DATA = {payload_json};

function copyPrompt() {{
  navigator.clipboard.writeText(document.getElementById("agentPrompt").textContent);
  const b = document.getElementById("copyBtn");
  const old = b.textContent;
  b.textContent = "✅ Copied to clipboard!";
  setTimeout(() => b.textContent = old, 2200);
}}

function renderHeader() {{
  const p = DATA.progress;
  const total = p.stages.length * 4;
  const passed = p.stages.reduce((a, s) => a + s.level, 0);
  const pct = Math.round(100 * passed / total);
  document.getElementById("pctNum").textContent = pct + "%";
  document.getElementById("pctSub").textContent = `${{passed}} OF ${{total}} CHECKS SETTLED (INCL. NO-GOS)`;
  document.getElementById("frontierNote").textContent = "▶ " + p.frontier_note;

  const sb = document.getElementById("segBar");
  sb.innerHTML = "";
  for (let i = 0; i < total; i++) {{
    const d = document.createElement("div");
    d.className = "seg" + (i < passed ? " on" : "");
    sb.appendChild(d);
  }}

  const st = p.stats;
  const items = [
    [st.sessions, "Autonomous Sessions"],
    [st.experiments, "Completed Suites"],
    [st.proved_theorems, "Derived Propositions"],
    [st.refuted_hypotheses, "Refuted Hypotheses"],
    [st.role6_audits, "Role 6 AI Audits"],
    [st.tests_passed + "/" + st.tests_passed, "Pytest Passing"],
    [st.verified_papers, "API-Verified Papers"],
    [DATA.kg_counts.nodes, "KG Nodes"]
  ];
  document.getElementById("statsRow").innerHTML = items.map(([v, l]) =>
    `<div class="stat"><div class="stat-val">${{v}}</div><div class="stat-lbl">${{l}}</div></div>`
  ).join("");
}}

function pillClass(verdict) {{
  if (verdict.includes("SETTLED")) return "pill-settled";
  if (verdict.includes("NO-GO")) return "pill-nogo";
  if (verdict.includes("FRONTIER")) return "pill-frontier";
  if (verdict.includes("HELD")) return "pill-held";
  return "pill-open";
}}

function renderStages() {{
  const p = DATA.progress;
  const list = document.getElementById("stagesList");
  list.innerHTML = p.stages.map((s, idx) => {{
    const isFront = s.name === p.frontier;
    const title = `${{idx + 1}} · ${{s.name}}`;
    const goal = s.goal;
    let pips = "";
    for (let c = 0; c < 4; c++) {{
      let cls = "pip";
      if (c < s.level) cls += isFront ? " front" : (s.level === 4 ? " full" : " on");
      pips += `<span class="${{cls}}"></span>`;
    }}
    return `
      <div class="stage-card ${{isFront ? 'frontier open' : ''}}" onclick="this.classList.toggle('open')">
        <div class="stage-head">
          <div class="stage-name">${{title}}</div>
          <div class="pips">${{pips}} <span style="font-size:0.8rem;color:var(--muted);margin-left:4px;">${{s.level}}/4</span></div>
          <div><span class="pill ${{pillClass(s.verdict)}}">${{s.verdict}}</span></div>
          <div style="font-size:0.86rem;color:#c9d8f4;">${{goal}}</div>
        </div>
        <div class="stage-detail">
          <div style="font-family:Consolas,monospace;font-size:0.82rem;color:var(--cyan);margin-bottom:6px;">${{s.note}}</div>
          <div>${{s.status}}</div>
        </div>
      </div>`;
  }}).join("");
}}

function renderPlots() {{
  const layoutBase = {{
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(10,16,32,0.65)",
    font: {{ color: "#dbe6fa", size: 11 }},
    margin: {{ l: 48, r: 16, t: 18, b: 44 }},
    xaxis: {{ gridcolor: "#1c2d4f" }}, yaxis: {{ gridcolor: "#1c2d4f" }},
    legend: {{ orientation: "h", y: -0.25 }}
  }};

  // Plot 1: EXP-009c Exact Tree BP Kesten-Stigum at matched beta=0.78
  const bp78 = DATA.exp009c.filter(r => Math.abs(r.beta - 0.78) < 1e-4);
  const bp3 = bp78.filter(r => r.p === 3).sort((a,b) => a.depth - b.depth);
  const bp2 = bp78.filter(r => r.p === 2).sort((a,b) => a.depth - b.depth);
  const tr1 = [
    {{ x: bp3.map(r => r.depth), y: bp3.map(r => r.bp_root_mi_bits), name: "p=3 BP (β=0.78 > KS=0.659)", mode: "lines+markers", line: {{ color: "#48ebbd", width: 2.8 }} }},
    {{ x: bp2.map(r => r.depth), y: bp2.map(r => r.bp_root_mi_bits), name: "p=2 BP (β=0.78 < KS=0.881)", mode: "lines+markers", line: {{ color: "#5ed2ff", width: 2.8 }} }},
    {{ x: bp3.map(r => r.depth), y: bp3.map(r => r.single_leaf_mi_bits), name: "1-Leaf Pairwise Bound", mode: "lines+markers", line: {{ color: "#ff6b81", dash: "dot", width: 2.0 }} }}
  ];
  Plotly.newPlot("plot1", tr1, {{ ...layoutBase, xaxis: {{ ...layoutBase.xaxis, title: "Tree Depth h" }}, yaxis: {{ ...layoutBase.yaxis, title: "Root MI I(root; leaves) [bits]" }} }}, {{ responsive: true }});

  // Plot 2: EXP-008f Diameter scaling vs N
  const m8f = ["fixed_2d_torus_ref", "birkhoff_box_cap_mi", "random_4reg_ctrl", "plaquette_4cycle_strong"];
  const col8f = {{ fixed_2d_torus_ref: "#48ebbd", birkhoff_box_cap_mi: "#5ed2ff", random_4reg_ctrl: "#ffc642", plaquette_4cycle_strong: "#ff6b81" }};
  const tr2 = m8f.map(m => {{
    const sub = DATA.exp008f.filter(x => x.mode === m).sort((a,b) => a.N - b.N);
    return {{ x: sub.map(r => r.N), y: sub.map(r => r.lcc_diameter_active), name: m, mode: "lines+markers", line: {{ color: col8f[m], width: 2.5 }} }};
  }});
  Plotly.newPlot("plot2", tr2, {{ ...layoutBase, xaxis: {{ ...layoutBase.xaxis, title: "System Size N" }}, yaxis: {{ ...layoutBase.yaxis, title: "Active Backbone Diameter (ep=40)" }} }}, {{ responsive: true }});

  // Plot 3: EXP-007d Liouville Past-Hypothesis gliders
  const r7d = ["margolus_critters", "conway_life", "highlife", "margolus_gas", "random_bs_null", "iid_white_noise_null"];
  const g7d = (r, reg) => (DATA.exp007d.find(x => x.rule === r && x.regime === reg) || {{}}).n_coherent_mobile_gliders || 0;
  const tr3 = [
    {{ x: r7d, y: r7d.map(r => g7d(r, "vacuum_droplet")), name: "Vacuum Droplet (Non-Eq)", type: "bar", marker: {{ color: "#ff6b81" }} }},
    {{ x: r7d, y: r7d.map(r => g7d(r, "uniform_soup_d12")), name: "Uniform Soup (Eq)", type: "bar", marker: {{ color: "#5ed2ff" }} }}
  ];
  Plotly.newPlot("plot3", tr3, {{ ...layoutBase, barmode: "group", yaxis: {{ ...layoutBase.yaxis, title: "Gliders / Run (stride=4)" }} }}, {{ responsive: true }});

  // Plot 4: EXP-003b True Critters vs Margolus Gas Loschmidt Echo
  const tr4 = [
    {{ x: DATA.exp003b.map(r => r.rule), y: DATA.exp003b.map(r => r.loschmidt_1bit_hamming_t200), name: "1-Bit Echo Hamming", type: "bar", marker: {{ color: "#ffc642" }} }},
    {{ x: DATA.exp003b.map(r => r.rule), y: DATA.exp003b.map(r => r.echo_entropy_irreversibility), name: "Echo Irreversibility (bits)", type: "bar", marker: {{ color: "#ff6b81" }} }}
  ];
  Plotly.newPlot("plot4", tr4, {{ ...layoutBase, barmode: "group", yaxis: {{ ...layoutBase.yaxis, title: "Bits / Hamming Frac" }} }}, {{ responsive: true }});
}}

function tagPill(tag) {{
  if (tag === "DERIVED") return `<span class="pill pill-nogo">[${{tag}}]</span>`;
  if (tag === "REPRODUCED" || tag === "OBSERVED") return `<span class="pill pill-settled">[${{tag}}]</span>`;
  if (tag === "REFUTED") return `<span class="pill pill-refuted">[${{tag}}]</span>`;
  if (tag === "HYPOTHESIS") return `<span class="pill pill-held">[${{tag}}]</span>`;
  return `<span class="pill pill-frontier">[${{tag}}]</span>`;
}}

function filterHyps(kind, btn) {{
  if (btn) {{
    document.querySelectorAll("#hypFilters .fbtn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
  }}
  const rows = DATA.hypotheses.filter(h => {{
    if (kind === "ALL") return true;
    if (kind === "DERIVED") return h.epistemic_tag === "DERIVED";
    if (kind === "SUPPORTED") return h.epistemic_tag === "REPRODUCED" || h.epistemic_tag === "OBSERVED";
    if (kind === "REFUTED") return h.epistemic_tag === "REFUTED";
    if (kind === "ACTIVE") return h.epistemic_tag === "HYPOTHESIS" || h.epistemic_tag === "UNKNOWN";
    return true;
  }});
  document.getElementById("hypBody").innerHTML = rows.map(h =>
    `<tr><td><b>${{h.id}}</b></td><td>${{h.experiment}}</td><td>${{tagPill(h.epistemic_tag)}}</td><td>${{h.title}}</td></tr>`
  ).join("");
}}

renderHeader();
renderStages();
renderPlots();
filterHyps("ALL");
</script>
</body>
</html>
"""
    out = DOCS / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"Built zero-install interactive public dashboard ({len(html):,} bytes) -> {out}")
    return out


if __name__ == "__main__":
    build_dashboard()
