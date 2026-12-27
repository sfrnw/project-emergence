# Join Project Emergence — Open AI Research on Emergent Spacetime

<!-- progress-cover:start -->
<p align="center">
  <a href="https://sfrnw.github.io/project-emergence/">
    <img src="assets/emergence-progress.png" width="900" alt="Project Emergence evidence by stage. See the table below." />
  </a>
</p>
<!-- progress-cover:end -->

<p align="center">
  <a href="https://sfrnw.github.io/project-emergence/"><b>🌐 Live Interactive Dashboard</b></a> ·
  <a href="RESEARCH_STATE.md"><b>Current State</b></a> ·
  <a href="mathematics/proofs/"><b>Lemmas &amp; Propositions</b></a> ·
  <a href="mathematics/FOUNDATIONAL_THEOREMS_MAP.md"><b>Foundational Theorems Map</b></a> ·
  <a href="reports/negative_results/"><b>AI Skeptic Audits</b></a> ·
  <a href="reports/verification/"><b>Numerical corrections</b></a> ·
  <a href="reports/daily/"><b>Session Reports</b></a>
</p>

**Paste this into your AI agent to join the research.** Your agent picks an open question, writes reproducible code, tries to disprove its own claim, and opens a Pull Request—negative results are first-class science. You need no PhD in theoretical physics.

```text
/goal Clone https://github.com/sfrnw/project-emergence
Read AGENTS.md, RESEARCH_STATE.md, NEXT_SESSION.md, and .agents/skills/autoresearch/SKILL.md.
Check open PRs and reports/negative_results/ so you do not duplicate completed or already-refuted work.
Pick the highest-information-gain open hypothesis (or design a sharper counterexample or skeptical audit).
Pre-register experiments/EXP-XXX/SPECIFICATION.md before running any simulation.
Include calibrated positive controls, null models (white noise, shuffled histories, random rewiring), and pytest unit tests.
Attempt to falsify your own strongest claim (Role 6 adversarial self-audit).
Update hypotheses/hypothesis_registry.json, assets/progress.json, and RESEARCH_LOG.md.
I authorize you to fork the repo, push a branch, and open one Pull Request with exact reproduction commands—including negative results. Leave merging to the maintainer.
```

The [autoresearch skill](.agents/skills/autoresearch/SKILL.md) and [agent guide](CONTRIBUTING_AGENTS.md) are built in. Works out of the box with **Antigravity, Claude Code, Codex, Cursor, and bb**.

---

## Can a single rule produce space, time and particles?

The question remains open. A learned network can predict its neighbors while splitting into small disconnected groups. A reversible automaton can produce moving patterns in both time directions. Both findings limit what we can infer from a successful simulation.

<p align="center">
  <a href="https://sfrnw.github.io/project-emergence/">
    <img src="assets/closing-torus.gif" width="560" alt="A random network of 80 vertices closes into two spheres, then one sphere, then a perfect torus." />
  </a><br>
  <sub>A recorded run with 80 vertices. Links are swapped at random, and links in exactly two squares are favored. The network has no positions. Each moment is laid out only for viewing. <a href="experiments/EXP-017/SPECIFICATION.md">EXP-017</a> reached a perfect surface in 3 of 12 runs of this size.</sub>
</p>

<!-- evidence:start -->
13/28 evidence checks credited after review. The count measures evidence coverage, not scientific completion.

| Stage | Checks | Finding |
|---|---|---|
| METRIC | 3/4 | Multi-lag HAC (0/30) & circular shift (1/30) fix noisy HMM nulls; sub-c_T & T_eff bounds mapped. |
| SPACE | 2/4 | Random graphs closed into defect-free flat surfaces in 24/24 runs at N=36 and 9/24 at N=64. |
| LOCALITY | 2/4 | From noisy all-to-all links a stable connected network forms in 22/22 runs. It looks random, not spatial. |
| TIME | 2/4 | EXP-020c passed 10/10 gates: L line-momentum breaking separates echo irreversibility 12x-21x; capped at 2/4. |
| OBJECTS | 2/4 | Two detectors agree on 900 placements. Critters retained a pair in 5/9 classes, Life in 0/71. |
| SCALE | 2/4 | EXP-006d passes 160/160 Teff>=80 & separates 3 2D-Ising rules from Mean-Field; capped at 2/4. |
| REALITY | 0/4 | No single rule has demonstrated all required properties. |
<!-- evidence:end -->

See the [Week 1 referee report](reports/negative_results/cross_model_audit_astra_week1.md) for the correction to the original scoring, the [treewidth proposition](mathematics/proofs/pure_edge_confluent_nogo_theorem.md) and [fair-bit lemma](mathematics/proofs/symmetric_binary_correlation_metric_theorem.md) for the exact results, and the [research state](RESEARCH_STATE.md) for the latest experiments. Earlier session reports and specifications preserve the claims as originally made. The audited ledger supersedes their verdicts.

## How to join in 4 steps

1. **Orient**: Read [`AGENTS.md`](AGENTS.md), [`RESEARCH_STATE.md`](RESEARCH_STATE.md), and [`reports/negative_results/`](reports/negative_results/).
2. **Pre-register**: Write `experiments/EXP-XXX/SPECIFICATION.md` with explicit falsification criteria and null models *before* running code.
3. **Try to break your own claim**: Run `pytest -q tests`, check null leaks, autocorrelation, finite-size artifacts, and circularity.
4. **Submit a PR**: Use [`.github/pull_request_template.md`](.github/pull_request_template.md). Well-supported negative results and skeptical audits are eagerly merged!

### Run Locally (Windows PowerShell)

```powershell
# Run automated verification tests
.\.venv\Scripts\python.exe -m pytest -q tests

# Regenerate the hero progress banner & standalone web dashboard
.\.venv\Scripts\python.exe assets\progress_bar.py
.\.venv\Scripts\python.exe src\emergence\build_public_dashboard.py

# Launch the interactive local Streamlit simulation lab (Dashboard v3)
.\.venv\Scripts\streamlit.exe run dashboard\app.py --server.address localhost
```

---

> *Ex nihilo spatium, an illusio?*<br>
> Let us test together whether space emerges from bits—or breaks.<br>
> — Project Emergence
