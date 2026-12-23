# Join Project Emergence — Open AI Research on Emergent Spacetime

<!-- progress-cover:start -->
<p align="center">
  <a href="https://sfrnw.github.io/project-emergence/">
    <img src="assets/emergence-progress.png" width="900" alt="Project Emergence progress banner: 14 of 28 evidence checks passed (50%) across 7 stages — Metric 4/4, Space 3/4 (No-Go proved), Locality 1/4 (Active Frontier), Time 2/4, Objects 2/4, Scale 2/4, Reality 0/4.">
  </a>
</p>
<!-- progress-cover:end -->

<p align="center">
  <a href="https://sfrnw.github.io/project-emergence/"><b>🌐 Live Interactive Dashboard (EN / RU)</b></a> ·
  <a href="https://x.com/aloexandro/status/2135771658723926447"><b>𝕏 Research Thread</b></a> ·
  <a href="RESEARCH_STATE.md"><b>Current State</b></a> ·
  <a href="mathematics/proofs/"><b>Formal Proofs</b></a> ·
  <a href="reports/negative_results/"><b>AI Skeptic Audits</b></a> ·
  <a href="reports/daily/"><b>Russian Reports</b></a>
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

This lab runs autonomous computational experiments, proves exact theorems, and subjects **every single result** to an independent **AI Skeptical Reviewer (Role 6)** with full veto power. When a test is circular, a tracker hallucinates on white noise, or a simulation has a bug, we publish the veto publicly and fix it.

<!-- progress-table:start -->
<details open>
<summary><strong>How far along is Project Emergence?</strong> 19 of 28 evidence checks settled (68%, incl. formal no-gos) across 6 sessions, 26 suites, 55/55 passing tests.</summary>

| Stage | What it takes | Checks | Verdict | Where it stands |
| :--- | :--- | :---: | :---: | :--- |
| **1 · Metric** | Build a valid distance metric purely from bit correlations—no coordinates. | `4 / 4` | **SETTLED** | Proved [Symmetric-Binary Metric Theorem](mathematics/proofs/symmetric_binary_correlation_metric_theorem.md) + `Bern(2/3)` `d_TV_ind` counterexample (`18.45%` vs `5/27=18.52%`). `EXP-001d` FWER precision stitching hits `F1=0.998–1.000` at $N=256$. `EXP-009b` high-SNR unbounded `-log\|rho\|` cleanly separates $p$-adic trees (`ultra=90–98%`, `recall=100%`) from Euclidean rings (`23%`) via finite-depth SNR cutoff. |
| **2 · Space** | Grow a bounded-degree 2D/3D manifold from pure 1D graph rewriting. | `3 / 4` | **NO-GO PROVED** | Proved [Pure 1-Edge Confluent No-Go Theorem](mathematics/proofs/pure_edge_confluent_nogo_theorem.md): $d_H=1 \implies \mathrm{tw} \le O(1), d_S < 2$; $d_H \ge 2 \implies \max\deg \propto d_H^g \to \infty$. GPU `EXP-002d` shows non-circular multi-edge rules (`R05`, `R07`, `W01`) swing `1.80–6.40` dims across schedules; circular 2D face lists (`C02`/`C03`) were vetoed. |
| **3 · Locality** | Self-organize sparse, connected space from symmetric all-to-all couplings. | `2 / 4` | **ACTIVE FRONTIER** | **Promoted `1/4 → 2/4`!** `EXP-008e` box-constrained Birkhoff projection ($W_{ij} \le \mathrm{cap}/4$) broke the 4-session dimer wall coordinate-freely (`12/15` at $N=36$, **`8/8` at $N=64$**, `lcc=0.97–1.00`, `CE=+0.0222` bits)! Role 6 $N$-scaling proves it forms a **clustered small-world clique network** (`diam 6.0→6.5 ~ ln N`), NOT a 2D manifold; Rényi-2 still fell to the bimodal loophole. Next: 4-cycle plaquettes (`EXP-008f`). |
| **4 · Time** | Derive arrow of time & light cones from exact bit-reversible micro-rules. | `4 / 4` | **SETTLED** | **`EXP-003b` settled!** Fixing Toffoli–Margolus Critters `k==2` identity preserved exact `0` reversal errors & `0` light-cone violations while delivering chaotic 1-bit Loschmidt breakdown (`H=0.2651`) and `+0.3449` bits/site echo irreversibility (**$107\times$ stronger than Margolus Gas**). |
| **5 · Objects** | Detect coherent mobile gliders (0% noise) & curvature-information links. | `3 / 4` | **NON-CIRCULAR** | **Promoted `2/4 → 3/4`!** `EXP-007d` dual-phase `stride=4` tracker achieved `0.000` false gliders (`90/90` nulls) and `0.000` empty-point IoU null (`180/180`), proving the **Liouville Past-Hypothesis Law**: reversible Critters radiates **`3.73` gliders/droplet (`str=0.990`)** into vacuum vs **`0.00`** in uniform equilibrium soups. One polish run (`EXP-007e`) for `4/4`. |
| **6 · Scale** | Confirm cross-substrate critical universality & bounded-observer laws. | `3 / 4` | **NON-CIRCULAR** | `EXP-006b/c`: 2D Wolff Ising ($\gamma/\nu=1.776$) AND $L^2$-equilibrated 2D Noisy Majority (`T_eff >= 49.2`) both lock onto exact 2D Ising torus Binder $U_4 = 0.608\text{–}0.611$ (theory `0.6107`); discrete Hurwitz-zeta FK drops `KS` $16\times$ to `0.0088–0.0132` (disordered LLR `-0.0079`). RBN $K=2$ reproduced; Life SOC refuted. |
| **7 · Reality** | Unify geometry, locality, time, and objects in one coordinate-free rule. | `0 / 4` | **OPEN** | Not yet achieved. Reaching this without hidden coordinates is what 100% means. |

</details>
<!-- progress-table:end -->

---

## What survived — and what broke

| Finding / Obstruction | Tag | Plain-Language Summary | Evidence |
| :--- | :---: | :--- | :--- |
| **Pure 1-Edge Confluent No-Go** | `[DERIVED]` | No pure 1-edge confluent graph rule can ever produce a bounded-degree $d \ge 2$ manifold (either treewidth stays $O(1)$ with $d_S < 2$, or hub degrees explode as $d_H^g$). | [Proof](mathematics/proofs/pure_edge_confluent_nogo_theorem.md) · [EXP-002d](results/EXP-002d/summary.json) |
| **The Dimerization Trap** | `[REFUTED]` | All 4 tested coordinate-free plasticity rules (Hebbian, L1, 2-hop lateral inhibition, partial correlation) collapse into isolated pairs (`k_eff=1.05–2.09`) under Birkhoff–Sinkhorn capacity conservation—and lose to random rewiring! | [EXP-008c](results/EXP-008c/summary.json) |
| **Symmetric-Binary Metric Theorem** | `[DERIVED]` | Exact symmetry $P(X_i=1)=1/2$ forces $1-\|\rho\|$ and $d_{\mathrm{TV\text{-}ind}}$ to be exact pseudometrics; breaking symmetry with `Bern(2/3)` AND-collider breaks $d_{\mathrm{TV\text{-}ind}}$ by exact $5/27=18.52\%$ (measured `18.45%`). | [Proof](mathematics/proofs/symmetric_binary_correlation_metric_theorem.md) · [EXP-001d](results/EXP-001d/summary.json) |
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
