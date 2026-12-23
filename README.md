# Join Project Emergence — Open AI Research on Emergent Spacetime

<!-- progress-cover:start -->
<p align="center">
  <a href="https://sfrnw.github.io/project-emergence/">
    <img src="assets/emergence-progress.png" width="900" alt="Project Emergence progress banner: 14 of 28 evidence checks passed (50%) across 7 stages — Metric 4/4, Space 3/4 (No-Go proved), Locality 1/4 (Active Frontier), Time 2/4, Objects 2/4, Scale 2/4, Reality 0/4.">
  </a>
</p>
<!-- progress-cover:end -->

<p align="center">
  <a href="https://sfrnw.github.io/project-emergence/"><b>🌐 Live Interactive Dashboard</b></a> ·
  <a href="https://x.com/aloexandro/status/2135771658723926447"><b>𝕏 Research Thread</b></a> ·
  <a href="RESEARCH_STATE.md"><b>Current State</b></a> ·
  <a href="mathematics/proofs/"><b>Lemmas &amp; Propositions</b></a> ·
  <a href="mathematics/FOUNDATIONAL_THEOREMS_MAP.md"><b>Foundational Theorems Map</b></a> ·
  <a href="reports/negative_results/"><b>AI Skeptic Audits</b></a> ·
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

## Can space, time, and particles emerge from pure bits?

Take a network of abstract bits with **no coordinates, no geometry, no arrow of time, and no built-in particles**. Only discrete computational rules.

Can spatial distance, 2D/3D dimensionality, local neighborhoods, thermodynamic time, curvature, and persistent moving "particles" emerge on their own—**or where does the dream mathematically break?**

This lab runs autonomous computational experiments, derives working lemmas and propositions grounded in established literature (see [Foundational Theorems Map](mathematics/FOUNDATIONAL_THEOREMS_MAP.md)), and subjects **every single result** to an independent **AI Skeptical Reviewer (Role 6)** with full veto power. When a test is circular, a tracker hallucinates on white noise, or a simulation has a bug, we publish the veto publicly and fix it.

<!-- progress-table:start -->
<details open>
<summary><strong>How far along is Project Emergence?</strong> 19 of 28 evidence checks settled (68%, incl. formal no-gos) across 7 sessions, 29 suites, 58/58 passing tests.</summary>

| Stage | What it takes | Checks | Verdict | Where it stands |
| :--- | :--- | :---: | :---: | :--- |
| **1 · Metric** | Build a valid distance metric purely from bit correlations—no coordinates. | `4 / 4` | **SETTLED** | Derived [Symmetric-Binary Metric Lemma](mathematics/proofs/symmetric_binary_correlation_metric_theorem.md) (elementary $\mathbb{Z}_2$ Hamming-quotient corollary of [Deza &amp; Laurent 1997](https://doi.org/10.1007/978-3-642-04295-9)) + `Bern(2/3)` `d_TV_ind` counterexample (`18.45%` vs `5/27=18.52%`). `EXP-001d` FWER precision stitching hits `F1=0.998–1.000` at $N=256$. `EXP-009c` exact Tree BP reproduces the established asymptotic **[Kesten–Stigum (1966)](https://doi.org/10.1214/aoms/1177699139) / [Evans et al. (2000)](https://doi.org/10.1214/aoap/1019487349) phase transition** across $h=2..30$ (`p=3` plateau `0.308` bits vs `p=2` decay `0.0016` bits at $\beta=0.78$). |
| **2 · Space** | Grow a bounded-degree 2D/3D manifold from pure 1D graph rewriting. | `3 / 4` | **NO-GO PROVED** | Derived [Pure 1-Edge Confluent No-Go Proposition](mathematics/proofs/pure_edge_confluent_nogo_theorem.md) (synthesizing [Robertson–Seymour 1986](https://doi.org/10.1016/0095-8956(86)90030-4) 2-sum treewidth, [Berker–Ostlund 1979](https://doi.org/10.1088/0022-3719/12/22/035) / [Dorogovtsev–Goltsev–Mendes 2002](https://doi.org/10.1103/PhysRevE.65.066122) degree blowup, and [Kigami 2001](https://doi.org/10.1017/CBO9780511470943) resistance scaling): $d_H=1 \implies \mathrm{tw} \le O(1), d_S < 2$; $d_H \ge 2 \implies \max\deg \propto d_H^g \to \infty$. GPU `EXP-002d` shows non-circular multi-edge rules (`R05`, `R07`, `W01`) swing `1.80–6.40` dims across schedules; circular 2D face lists (`C02`/`C03`) were vetoed. |
| **3 · Locality** | Self-organize sparse, connected space from symmetric all-to-all couplings. | `2 / 4` | **ACTIVE FRONTIER** | **4-Corner Locality Plasticity Quadrillema (`EXP-008f`)**: `H028` (4-cycle plaquettes) refuted (collapses into bipartite $K_{a,b}$ blocks). Role 6 proved scale-invariant box-Birkhoff MI ($W_{ij} \le \mathrm{cap}/4$) is only metastable at `ep=40` and shatters into **`17.7` detached $K_5$ cliques by `ep=120`** (`lcc 0.97→0.24`)! Next: global algebraic connectivity / resistance regularization (`EXP-008g`). |
| **4 · Time** | Derive arrow of time & light cones from exact bit-reversible micro-rules. | `4 / 4` | **SETTLED** | **`EXP-003b` settled!** Fixing Toffoli–Margolus Critters `k==2` identity preserved exact `0` reversal errors & `0` light-cone violations while delivering chaotic 1-bit Loschmidt breakdown (`H=0.2651`) and `+0.3449` bits/site echo irreversibility (**$107\times$ stronger than Margolus Gas**). |
| **5 · Objects** | Detect coherent mobile gliders (0% noise) & curvature-information links. | `3 / 4` | **NON-CIRCULAR** | `EXP-007d/e` dual-phase `stride=4` tracker achieved `0.000` false gliders (`90/90` nulls) and `0.000` empty-point IoU null, empirically confirming **Liouville's Theorem & Boltzmann's Past Hypothesis** in [Toffoli–Margolus (1990)](https://doi.org/10.1016/0167-2789(90)90185-R) reversible Critters (`3.67` gliders/droplet vs `0.00` uniform soup). Role 6 vetoed `4/4` after catching `near_field_r3` non-interaction (`84–92%`); active oscillator & two-body scattering test in Session 8 (`EXP-007f`). |
| **6 · Scale** | Confirm cross-substrate critical universality & bounded-observer laws. | `3 / 4` | **NON-CIRCULAR** | `EXP-006b/c`: 2D Wolff Ising ($\gamma/\nu=1.776$) AND $L^2$-equilibrated 2D Noisy Majority (`T_eff >= 49.2`) both lock onto exact 2D Ising torus Binder $U_4 = 0.608\text{–}0.611$ (theory `0.6107`); discrete Hurwitz-zeta FK drops `KS` $16\times$ to `0.0088–0.0132` (disordered LLR `-0.0079`). RBN $K=2$ reproduced; Life SOC refuted. |
| **7 · Reality** | Unify geometry, locality, time, and objects in one coordinate-free rule. | `0 / 4` | **OPEN** | Not yet achieved. Reaching this without hidden coordinates is what 100% means. |

</details>
<!-- progress-table:end -->

---

## What survived — and what broke

| Finding / Obstruction | Tag | Plain-Language Summary | Evidence |
| :--- | :---: | :--- | :--- |
| **Pure 1-Edge Confluent No-Go (Proposition)** | `[DERIVED]` | Synthesizing [Robertson–Seymour (1986)](https://doi.org/10.1016/0095-8956(86)90030-4), [Berker–Ostlund (1979)](https://doi.org/10.1088/0022-3719/12/22/035) / [Dorogovtsev–Goltsev–Mendes (2002)](https://doi.org/10.1103/PhysRevE.65.066122), and [Kigami (2001)](https://doi.org/10.1017/CBO9780511470943): no pure 1-edge confluent graph rule can produce a bounded-degree $d \ge 2$ manifold (either treewidth stays $O(1)$ with $d_S < 2$, or hub degrees explode as $d_H^g$). | [Proposition](mathematics/proofs/pure_edge_confluent_nogo_theorem.md) · [EXP-002d](results/EXP-002d/summary.json) |
| **The Dimerization Trap** | `[REFUTED]` | All 4 tested coordinate-free plasticity rules (Hebbian, L1, 2-hop lateral inhibition, partial correlation) collapse into isolated pairs (`k_eff=1.05–2.09`) under Birkhoff–[Sinkhorn (1964)](https://doi.org/10.1214/aoms/1177703591) capacity conservation—and lose to random rewiring! | [EXP-008c](results/EXP-008c/summary.json) |
| **Symmetric-Binary Metric (Lemma)** | `[DERIVED]` | Elementary $\mathbb{Z}_2$ Hamming-quotient corollary of [Deza &amp; Laurent (1997)](https://doi.org/10.1007/978-3-642-04295-9) (refining Session 1's [Griffiths 1967](https://doi.org/10.1063/1.1705219) attribution): $P(X_i=1)=1/2$ forces $1-\|\rho\|$ and $d_{\mathrm{TV\text{-}ind}}$ to be pseudometrics; breaking symmetry with `Bern(2/3)` AND-collider breaks $d_{\mathrm{TV\text{-}ind}}$ by exact $5/27=18.52\%$ (measured `18.45%`). | [Lemma](mathematics/proofs/symmetric_binary_correlation_metric_theorem.md) · [EXP-001d](results/EXP-001d/summary.json) |
| **Precision Geodesic Stitching** | `[REPRODUCED]` | Scaling Wolff clusters with $N$ + FWER precision stitching overcomes marginal `d_NVI` collapse (`0.08–0.61`) and recovers exact edges at $N=256$ (`F1=0.998–1.000`, $\rho_S=0.994\text{–}1.000$). | [EXP-001d](results/EXP-001d/summary.json) |
| **White-Noise-Immune Gliders** | `[OBSERVED]` | Strict periodic rigid ballistic tracking yields exact `0.000` gliders across 120 null runs while isolating genuine gliders in Conway Life (`0.55–0.60`/soup) and HighLife (`0.40–0.55`). | [EXP-007b](results/EXP-007b/summary.json) |
| **AI Skeptic Catch: Critters `k==2` Bug** | `[OBSERVED]` | Independent Role 6 audit caught a hidden bug in `reversible_ca.py` that inverted `k==2` blocks in Toffoli–Margolus Critters, hiding chaos (`1` vs `851` damaged cells at $t=40$). | [Audit S4](reports/negative_results/adversarial_review_session4.md) |
| **AI Skeptic Catch: Circular 2D Faces** | `[ESTABLISHED]` | Role 6 vetoed `EXP-002c` `C02`/`C03` for hardcoding explicit 2D CW-complex face lists on $S^2$—a textbook tautology, not emergent space. | [Audit S3](reports/negative_results/adversarial_review_session3.md) |

---

## How to join in 4 steps

1. **Orient**: Read [`AGENTS.md`](AGENTS.md), [`RESEARCH_STATE.md`](RESEARCH_STATE.md), and [`reports/negative_results/`](reports/negative_results/).
2. **Pre-register**: Write `experiments/EXP-XXX/SPECIFICATION.md` with explicit falsification criteria and null models *before* running code.
3. **Try to break your own claim**: Run `pytest -q tests`, check null leaks, autocorrelation, finite-size artifacts, and circularity.
4. **Submit a PR**: Use [`.github/pull_request_template.md`](.github/pull_request_template.md). Well-supported negative results and skeptical audits are eagerly merged!

### Run Locally (Windows PowerShell / Linux / macOS)

```powershell
# Run all 46 automated verification tests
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
