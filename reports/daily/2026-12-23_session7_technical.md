# Technical Research Report — Project Emergence (Session 7)

**Date**: 2026-12-23  
**Session**: 7 (`EXP-008f`, `EXP-009c`, `EXP-007e`, 58/58 tests, Role 6 + Role 7 audit, English-only GitHub cleanup, Weekly `GPT-6.3-Astra High` Cross-Model Audit protocol)  
**Repository**: `https://github.com/sfrnw/project-emergence` · **Live Dashboard**: `https://sfrnw.github.io/project-emergence/`

---

## 1. Executive Summary
Session 7 tested three high-information-gain hypotheses (`H028`, `H029`, `H030`), passed `58/58` automated pytest verification tests, and subjected every claim to independent Role 6 + Role 7 audit ([adversarial_review_session7.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/negative_results/adversarial_review_session7.md)). Simultaneously, the GitHub repository and public dashboard were standardized to clean English-only, and a weekly cross-model verification gate (`GPT-6.3-Astra High`, <= 1x per 7 days) was added to `AGENTS.md` and launched (`@thread:thr_d42gpg3u2w`).

## 2. Research Questions Addressed
- **RQ03 / RQ02 / RQ15 (`EXP-008f`, `H028`)**: Can coordinate-free 4-cycle plaquette reinforcement minus 3-cycle inhibition + scale-invariant box-Birkhoff yield polynomial $\mathrm{diam}(N) \propto \sqrt{N}$ 2D manifold scaling across $N \in \{36, 64, 100\}$?
- **RQ07 / RQ14 / RQ15 (`EXP-009c`, `H029`)**: Does exact global tree Belief Propagation exhibit the true asymptotic Kesten–Stigum phase transition ($\beta_c^{\mathrm{KS}}(p) = \mathrm{arctanh}(1/\sqrt{p})$) cleanly separated from single-leaf pairwise SNR?
- **RQ05 / RQ11 / RQ12 (`EXP-007e`, `H030`)**: Does explicit `(b_mask, s_mask)` replay + `fg <= 0.25` + near-field $r=3$ glider stability settle Stage 5 `OBJECTS` to `4/4`?

## 3. Verdicts & Detailed Numerical Results

| ID | Experiment | Audited Verdict | Key Metrics |
| :--- | :--- | :---: | :--- |
| **H028** | `EXP-008f` | **`[REFUTED]`** | `plaquette_4cycle_mild` de-localizes (`lcc 0.955->0.020`); `strong` forms bipartite $K_{a,b}$ cubes (`sq/e=30.8–69.2, lcc=0.08–0.30`). Scale-invariant `birkhoff_box_cap_mi` (`diam=5.88->8.88->9.75` at `ep=40`) shatters into `17.7` detached $K_5$ cliques by `ep=120` (`lcc 0.967->0.237`, `clust->0.934`, `lam2->0.0006`). |
| **H029** | `EXP-009c` | **`[REPRODUCED]` / `[DERIVED]`** | Exact tree BP at matched $\beta=0.78$: $p=3$ plateaus `0.371 (h=6) -> 0.308 (h=30)` bits (`acc=0.772`, $>10^{10}\times$ single-leaf MI); $p=2$ decays exponentially `0.108 (h=6) -> 0.0467 (h=10) -> 0.00160 (h=30)` bits (`acc->0.514`). |
| **H030** | `EXP-007e` | **VETOED (`[UNKNOWN]` for `4/4`)** | `0.000` gliders (`90/90` nulls), `0.000` empty-point IoU, Critters `3.67`/droplet vs `0.00`/soup confirmed; `near_field_r3` vetoed as `84–92%` non-interacting; birthless `random_bs_null` (`0.333`) beat Critters static survival (`0.312`). |

## 4. Structural Laws Established & Negative Results Preserved
1. **4-Corner Locality Plasticity Quadrillema**:
   - Unconstrained Hebbian / any finite-order Rényi $H_\alpha$ $\to$ disconnected **$K_2$ dimer gas**.
   - $\ell_\infty$ box-capped Hebbian MI ($W_{ij} \le \mathrm{cap}/k$) $\to$ transient beaded web at `ep=40` collapsing to disconnected **$K_{k+1}$-clique gas** by `ep=120`.
   - Triangle-free 4-cycle plaquettes $\to$ disconnected **bipartite $K_{a,b}$ cubes**.
   - Box-capped `pcorr` / 2-hop inhibition $\to$ connected **random 4-regular small-world expander** ($\mathrm{diam} \propto \ln N$).
2. **Causal-Cone Interaction Gate for Perturbation Tests**: Any perturbation-resilience test on localized mobile solitons must verify non-zero causal overlap (`max_diff_at_object > 0`) rather than fixed offset placement.

## 5. Artifacts, Knowledge Graph & Next Steps
- Figures: `visualizations\figures\exp008f_plaquette_vs_scaleinv_birkhoff.png`, `exp009c_true_kesten_stigum_bp.png`, `exp007e_objects_settled_survival.png` (+ interactive Plotly HTMLs).
- Knowledge Graph: `180` nodes, `61` edges (`knowledge\knowledge_graph.json`).
- Session 8 targets: `EXP-008g` (coordinate-free global Fiedler gradient $\nabla_W \lambda_2(L_W)$ vs $K_5$-clique detachment at `ep=120`), `EXP-007f` (deduplicated active `period >= 2` oscillators + causal-cone two-body scattering), and full ingestion of Week 1 `GPT-6.3-Astra High` cross-model audit (`@thread:thr_d42gpg3u2w`).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
