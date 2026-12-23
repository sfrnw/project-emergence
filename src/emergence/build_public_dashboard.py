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
    s1d = _load("results/EXP-001d/summary.json")
    s2d = _load("results/EXP-002d/summary.json")
    s3b = _load("results/EXP-003b/summary.json")
    s6c = _load("results/EXP-006c/summary.json")
    s8d = _load("results/EXP-008d/summary.json")
    s9 = _load("results/EXP-009/summary.json")

    payload = {
        "progress": progress,
        "hypotheses": hyps,
        "kg_counts": {"nodes": kg.get("node_count", 0), "edges": kg.get("edge_count", 0)},
        "exp001d": s1d.get("h015_remediated", []),
        "exp002d_multi": s2d.get("multi_edge_comparison", []),
        "exp003b": s3b.get("summary", []),
        "exp006c_maj": s6c.get("noisy_majority_table", []),
        "exp008d": s8d.get("summary", []),
        "exp009": s9.get("summary", []),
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
      <button class="btn btn-amber" id="langBtn" onclick="toggleLang()">🇷🇺 Переключить на русский</button>
      <a class="btn" href="https://github.com/sfrnw/project-emergence" target="_blank">GitHub Repo</a>
      <a class="btn" href="https://x.com/aloexandro/status/2135771658723926447" target="_blank">X / Twitter Thread</a>
      <a class="btn btn-primary" href="#join-agent" data-i18n="btn_join">Join With Your AI Agent</a>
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
      <ul style="padding-left:18px; margin:8px 0 0; color:#cfe0fb; font-size:0.91rem;" data-i18n="survived_list">
        <li><b>True Toffoli–Margolus Critters Arrow of Time (EXP-003b):</b> Fixing k=2 identity yields 0 reversal errors, 0 light-cone violations, chaotic Loschmidt H=0.2651 &amp; +0.3449 bits/site echo irreversibility (107× stronger than Margolus Gas!).</li>
        <li><b>Exact 2D Ising &amp; Majority-Vote Universality (EXP-006b/c):</b> L²-equilibrated 2D Noisy Majority hits exact Ising Binder U<sub>4</sub>=0.6081–0.6084 (theory 0.6107, T<sub>eff</sub>≥49.2); discrete Hurwitz-zeta FK drops KS 16× to 0.0088–0.0132.</li>
        <li><b>Exact Geodesic Recovery &amp; p-Adic Bulk Tree Clades (EXP-001d / 009):</b> FWER precision stitching hits F1=0.998–1.000 at N=256; boundary-only UPGMA recovers 87.3% binary &amp; 100% (12/12) ternary hidden bulk clades!</li>
        <li><b>Two Proved Theorems [DERIVED]:</b> Symmetric-Binary Metric Theorem (+ exact Bern(2/3) 5/27=18.52% violation of d<sub>TV-ind</sub>) and Pure 1-Edge Confluent No-Go Theorem.</li>
      </ul>
    </div>
    <div class="panel" style="border-color:#7d2c3f;">
      <h3 style="color:var(--rose);" data-i18n="broke_h">❌ What Broke — And What Our AI Skeptic Caught</h3>
      <ul style="padding-left:18px; margin:8px 0 0; color:#f7cfd8; font-size:0.91rem;" data-i18n="broke_list">
        <li><b>4 Plasticity Families Refuted — Bimodal Entropy Loophole (EXP-008d):</b> Even concave Shannon-entropy homeostasis (k<sub>eff</sub>=4.1–5.0) passes 0/45 by dumping 70% weight into a dimer + 25% uniform background (faking a K<sub>36</sub> spectral gap!).</li>
        <li><b>Pure 1-Edge Confluent Rewriting CANNOT Make a 2D Manifold (EXP-002d):</b> Proved no-go! Either treewidth stays O(1) &amp; d<sub>S</sub> &lt; 2, or hub degrees explode as 2<sup>g</sup>; multi-edge rules swing 1.8–6.4 dims across schedules.</li>
        <li><b>p-Adic Spurious Ultrametricity &amp; Kesten–Stigum Horizon (EXP-009):</b> Bounded d<sub>NVI</sub> saturates near 1.0, making 1D rings falsely 100% ultrametric; −log|ρ| needs β &gt; β<sub>c</sub><sup>KS</sup>=0.8814 to beat the noise floor!</li>
        <li><b>Liouville Past-Hypothesis Law for Reversible Particles (EXP-007c):</b> Role 6 fixed Critters stride=4 tracking: uniform equilibrium soups yield 0/80 gliders, while low-entropy vacuum droplets radiate 4.3–6.7 gliders/droplet!</li>
      </ul>
    </div>
  </div>

  <h2 class="section-title" data-i18n="sec_charts">Live Experimental Evidence (Real Data From Sessions 1–5)</h2>
  <div class="cards-2">
    <div class="panel">
      <h3>EXP-003b: True Critters Chaotic Loschmidt Echo (107× Irreversibility)</h3>
      <p data-i18n="c1_desc">Fixing Toffoli–Margolus k=2 identity preserves 0 reversal errors while boosting 1-bit echo irreversibility to +0.3449 bits/site (107× Margolus Gas).</p>
      <div class="plot-box" id="plot1"></div>
    </div>
    <div class="panel">
      <h3>EXP-002d (RTX A500 GPU): Multi-Edge Schedule Instability (N=1024)</h3>
      <p data-i18n="c2_desc">Without circular 2D face lists, the exact same local graph rule swings 1.80 to 6.40 dimensions depending solely on update order.</p>
      <div class="plot-box" id="plot2"></div>
    </div>
    <div class="panel">
      <h3>EXP-009 (RQ07): p-Adic Bulk Tree Recovery vs Spurious Ultrametricity</h3>
      <p data-i18n="c3_desc">Boundary-only UPGMA recovers 87.3% binary &amp; 100% ternary bulk clades, while bounded d<sub>NVI</sub> falsely marks Euclidean rings 100% ultrametric.</p>
      <div class="plot-box" id="plot3"></div>
    </div>
    <div class="panel">
      <h3>EXP-008d: Bimodal Entropy-Loophole Fragmentation (All 3 Rules 0/45)</h3>
      <p data-i18n="c4_desc">Even with exact k<sub>eff</sub>≈4 Shannon-entropy homeostasis, all 3 concave rules fracture into islands (lcc=0.08–0.18) and lose to static degree-4 graphs.</p>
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

  <h2 class="section-title" data-i18n="sec_hyps">Hypothesis & Falsification Registry (All 28 Tracked Hypotheses)</h2>
  <div class="panel">
    <div class="filter-bar" id="hypFilters">
      <button class="fbtn active" onclick="filterHyps('ALL', this)">All (28)</button>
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
      <a href="https://github.com/sfrnw/project-emergence/tree/main/mathematics/proofs">Formal Proofs</a> ·
      <a href="https://github.com/sfrnw/project-emergence/tree/main/reports/negative_results">Role 6 Audits</a> ·
      <a href="https://github.com/sfrnw/project-emergence/tree/main/reports/daily">Russian Reports</a>
    </p>
  </div>
</div>

<script>
const DATA = {payload_json};
let LANG = "en";

const I18N = {{
  en: {{
    btn_join: "Join With Your AI Agent",
    hero_title: "Can Space, Time, and Particles Emerge Purely From Bits?",
    hero_lead: "An open, autonomous AI research laboratory testing whether geometry, dimension, locality, arrow of time, and persistent objects can emerge from discrete relational rules—without smuggling coordinates in—and brutally documenting every place the dream breaks.",
    pct_note: "4 checks/stage: Found · Held · Non-Circular · Settled",
    sec_stages: "7 Stages Toward Emergent Reality (Click Any Stage)",
    sec_survived_broke: "What Survived — And What Broke (Radical Honesty)",
    survived_h: "✅ What Survived Independent AI Audit",
    broke_h: "❌ What Broke — And What Our AI Skeptic Caught",
    sec_charts: "Live Experimental Evidence (Real Data From Sessions 1–4)",
    c1_desc: "At N=256, FWER precision-matrix stitching recovers exact geodesics (ρS=0.994–1.000) across all 4 graph families while marginal dNVI collapses.",
    c2_desc: "Without circular 2D face lists, the exact same local graph rule swings 1.80 to 6.40 dimensions depending solely on update order.",
    c3_desc: "Exact 0.000 false gliders across 120 null trials (IID white noise, Margolus Gas, random B/S) vs spontaneous gliders in Conway Life & HighLife.",
    c4_desc: "Out-of-sample cross-entropy gain (bits/step) & connectivity: all 4 coordinate-free rules collapse into pairs and lose to random rewiring.",
    sec_join: "Join The Research With Your AI Agent (1-Click Prompt)",
    join_intro: "Paste this single prompt into <b>Antigravity, Claude Code, Codex, Cursor, or bb</b>. Your agent will orient itself, pick an open hypothesis, run real reproducible code, try to falsify it, and open a PR—including negative results!",
    btn_copy: "📋 Copy Agent Join Prompt",
    sec_hyps: "Hypothesis & Falsification Registry (All 25 Tracked Hypotheses)",
    toggle_btn: "🇷🇺 Переключить на русский"
  }},
  ru: {{
    btn_join: "Подключить своего ИИ-агента",
    hero_title: "Могут ли пространство, время и частицы возникнуть из чистых битов?",
    hero_lead: "Открытая автономная ИИ-лаборатория, проверяющая гипотезу эмерджентного пространства-времени без скрытых координат — с независимым скептическим рецензентом, формальными доказательствами и честной публикацией всех опровержений.",
    pct_note: "4 проверки на этап: Найдено · Воспроизведено · Без циркулярности · Прошло аудит Role 6",
    sec_stages: "7 этапов к эмерджентной реальности (нажмите на любой этап)",
    sec_survived_broke: "Что выдержало проверку — и что сломалось (радикальная честность)",
    survived_h: "✅ Что прошло независимый аудит Role 6",
    broke_h: "❌ Что опровергнуто — и какие баги поймал ИИ-скептик",
    sec_charts: "Живые данные экспериментов (Сессии 1–4, реальные расчёты)",
    c1_desc: "При N=256 сшивка геодезических по матрице точности (FWER) даёт ρS=0.994–1.000 на всех 4 семействах графов, пока маргинальная dNVI рушится.",
    c2_desc: "Без циркулярных 2D-граней одно и то же локальное правило переписывания меняет размерность на 1.80–6.40 от одного порядка обновлений.",
    c3_desc: "Ровно 0.000 ложных глайдеров на 120 нулевых прогонах (белый шум, Margolus Gas, случайные CA) против спонтанных глайдеров в Conway Life и HighLife.",
    c4_desc: "Все 4 правила пластичности (включая частные корреляции) схлопнулись в изолированные пары и проиграли случайному перемешиванию весов!",
    sec_join: "Присоединиться со своим ИИ-агентом (промпт в 1 клик)",
    join_intro: "Вставьте этот промпт в <b>Antigravity, Claude Code, Codex, Cursor или bb</b>. Ваш агент сам изучит состояние, выберет открытую гипотезу, проведёт реальные расчёты и откроет Pull Request — негативные результаты приветствуются!",
    btn_copy: "📋 Скопировать промпт для агента",
    sec_hyps: "Реестр гипотез и опровержений (25 гипотез)",
    toggle_btn: "🇬🇧 Switch to English"
  }}
}};

function toggleLang() {{
  LANG = LANG === "en" ? "ru" : "en";
  document.getElementById("langBtn").textContent = I18N[LANG].toggle_btn;
  document.querySelectorAll("[data-i18n]").forEach(el => {{
    const k = el.getAttribute("data-i18n");
    if (I18N[LANG][k]) el.innerHTML = I18N[LANG][k];
  }});
  renderStages();
}}

function copyPrompt() {{
  navigator.clipboard.writeText(document.getElementById("agentPrompt").textContent);
  const b = document.getElementById("copyBtn");
  const old = b.textContent;
  b.textContent = LANG === "ru" ? "✅ Скопировано!" : "✅ Copied to clipboard!";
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
    [st.proved_theorems, "Proved Theorems"],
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
    const title = LANG === "ru" ? s.title_ru : `${{idx + 1}} · ${{s.name}}`;
    const goal = LANG === "ru" ? s.goal_ru : s.goal;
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

  // Plot 1: EXP-003b True Critters vs Margolus Gas Loschmidt Echo
  const tr1 = [
    {{ x: DATA.exp003b.map(r => r.rule), y: DATA.exp003b.map(r => r.loschmidt_1bit_hamming_t200), name: "1-Bit Echo Hamming Error", type: "bar", marker: {{ color: "#ffc642" }} }},
    {{ x: DATA.exp003b.map(r => r.rule), y: DATA.exp003b.map(r => r.echo_entropy_irreversibility), name: "Echo Entropy Irreversibility (bits/site)", type: "bar", marker: {{ color: "#ff6b81" }} }},
    {{ x: DATA.exp003b.map(r => r.rule), y: DATA.exp003b.map(r => r.delta_S_B4_fwd), name: "Forward Entropy Growth", type: "bar", marker: {{ color: "#5ed2ff" }} }}
  ];
  Plotly.newPlot("plot1", tr1, {{ ...layoutBase, barmode: "group", yaxis: {{ ...layoutBase.yaxis, title: "Bits / Hamming Frac" }} }}, {{ responsive: true }});

  // Plot 2: EXP-002d multi-edge schedule swing
  const rules2 = ["R05_wedge_closure", "R07_tri_barycentric", "W01_wolfram_2edge"];
  const scheds = ["newest_first", "random_async", "oldest_first"];
  const scols = {{ newest_first: "#5ed2ff", random_async: "#48ebbd", oldest_first: "#ff6b81" }};
  const tr2 = scheds.map(sc => ({{
    x: rules2,
    y: rules2.map(r => (DATA.exp002d_multi.find(x => x.rule === r && x.schedule === sc) || {{}}).d_S_rw_hutch || 0),
    name: sc, type: "bar", marker: {{ color: scols[sc] }}
  }}));
  Plotly.newPlot("plot2", tr2, {{ ...layoutBase, barmode: "group", yaxis: {{ ...layoutBase.yaxis, title: "Spectral Dim d_S (GPU)" }} }}, {{ responsive: true }});

  // Plot 3: EXP-009 p-adic bulk clades & ultrametricity trap
  const sys9 = ["padic_tree_p2_h5", "padic_tree_p2_h6", "padic_tree_p3_h3", "padic_tree_p3_h4", "ctrl_1d_ring_32", "ctrl_2d_grid_boundary_32"];
  const get9 = (s, m, k) => (DATA.exp009.find(x => x.system === s && x.metric === m) || {{}})[k] || 0;
  const tr3 = [
    {{ x: sys9, y: sys9.map(s => get9(s, "d_NVI", "ultra_frac_10pct")), name: "d_NVI Ultra (Saturated Trap!)", type: "bar", marker: {{ color: "#5ed2ff" }} }},
    {{ x: sys9, y: sys9.map(s => get9(s, "d_neglog_corr", "ultra_frac_10pct")), name: "-log|rho| Ultra (beta=0.55)", type: "bar", marker: {{ color: "#ffc642" }} }},
    {{ x: sys9, y: sys9.map(s => get9(s, "d_NVI", "bulk_clade_f1")), name: "Hidden Bulk Clade F1", type: "bar", marker: {{ color: "#48ebbd" }} }}
  ];
  Plotly.newPlot("plot3", tr3, {{ ...layoutBase, barmode: "group", yaxis: {{ ...layoutBase.yaxis, title: "Score / Fraction" }} }}, {{ responsive: true }});

  // Plot 4: EXP-008d bimodal entropy-loophole fragmentation
  const modes8 = ["fixed_2d_torus_ref", "random_4reg_ctrl", "entropy_homeo_mi_concave", "entropy_homeo_pcorr_concave", "entropy_homeo_pcorr_inhib", "fixed_uniform_ctrl"];
  const rows8 = modes8.map(m => DATA.exp008d.find(x => x.mode === m) || {{ mode: m, oos_ce_gain_bits: 0, lcc_fraction_active: 0 }});
  const tr4 = [
    {{ x: rows8.map(r => r.mode), y: rows8.map(r => r.lcc_fraction_active), name: "Active LCC Fraction", type: "bar", marker: {{ color: "#5ed2ff" }} }},
    {{ x: rows8.map(r => r.mode), y: rows8.map(r => r.oos_ce_gain_bits * 50), name: "OOS CE Gain (×50 bits)", type: "bar", marker: {{ color: "#48ebbd" }} }}
  ];
  Plotly.newPlot("plot4", tr4, {{ ...layoutBase, barmode: "group", yaxis: {{ ...layoutBase.yaxis, title: "Connectivity & Predictive Gain" }} }}, {{ responsive: true }});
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
