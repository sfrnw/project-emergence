# Session 15 | Strictly local entropic-OT Ollivier–Ricci curvature flow plasticity

23 December 2026 · [Protocol](../../experiments/EXP-008k/SPECIFICATION.md) · [Decisions](../../results/EXP-008k/decisions.csv) · [Summary](../../results/EXP-008k/summary.json) · [Figure](../../visualizations/figures/exp008k_ricci_flow_plasticity.png)

**H039a [REFUTED]. H039b [REFUTED]. No stage promotion (Locality stays 2/4; credited ledger stays 10/28).** Protocol pre-registered at `86c59e7` (`266.1 s < 480 s`, `9.83 MB < 25 MB`, `2,250` disjoint seeds, `72` trajectories, `360` archived weight matrices). *(Logged implementation refinement: `SPECIFICATION.md` stated 25 Sinkhorn iterations, upgraded to log-domain 120 iterations before the main run after `tests/test_session15.py` caught non-convergence on tree bridges; Role 6 verified `mean_abs <= 0.0013` against exact HiGHS LP on `N = 100` graphs.)*

| Arm (`N = 100`, 6 seeds) | `lcc_120` | `lcc_cap` (5-ep ∩) | Ret. edges | `mass_cap_120` | `max_row_err` | `clust` | `iso K5` | Mean $\kappa_{\mathrm{OR}}$ | Diam | Debiased $\eta$ | `CE_full` (bits) | `H039a` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ricci_flow_mi_strong` ($\gamma=1.6$) | `1.000` | `1.000` | `67.9%` | `90.9%` | `0.0015` | `0.183` | `0.0` | `-0.488` | `5.0` | `0.447` | `+0.0138` | `1/6` |
| `ricci_flow_mi_mild` ($\gamma=0.8$) | `1.000` | `0.917` | `67.1%` | `82.6%` | `0.0012` | `0.561` | `0.0` | `-0.007` | `7.0` | `0.213` | `+0.0249` | `0/6` |
| `const_fiedler_mi` (global) | `1.000` | `0.660` | `38.2%` | `50.7%` | `0.0001` | `0.311` | `0.0` | `-0.329` | `5.3` | `0.382` | `+0.0128` | `0/6` |
| `birkhoff_box_cap_mi_ep120` | `0.982` | `0.572` | `70.8%` | `91.7%` | `0.0036` | `0.657` | `0.2` | `+0.145` | `7.8` | `0.223` | `+0.0344` | `0/6` |

**Key mechanisms proven by the [independent Role 6 audit](../negative_results/adversarial_review_session15.md):**
1. **Persistent local connectivity without Fiedler dilution (`ricci_flow_mi_strong`):** Cleared `5/6` gates on all `18/18` runs (`max_row_error <= 0.0085`, `lcc_cap = 1.000`, `retained_edge_frac >= 0.50`, `0` isolated $K_5$, `clust <= 0.45`) while retaining `90.9%` persistent weight mass at `N = 100`. All `11` misses were strictly `ce_gain_full < 0.015`, caused by hitting the exact `capacity = 0.85` 4-regular expander CE ceiling (`0.0137` synthetic vs `0.0138` observed) as monotonic $\exp(-\gamma\kappa)$ gave negatively curved edges a `~2.2×` bonus over non-edges (`kappa = -0.49`, 4-edge-connected quasi-expander, $\alpha_{\mathrm{diam}} = 0.208$).
2. **Bimodal cancellation in `ricci_flow_mi_mild`:** Near-zero mean curvature (`-0.007`) hides `kap_std = 0.607` — only `15.9%` flat edges (`|kap| <= 0.15`), `44.7% > +0.25` inside `10–14` Louvain modules (`Q = 0.671`, `27.7` embedded non-isolated $K_5$ cliques), and `30.6% < -0.25` inter-community bottlenecks (`mean kap = -0.90`).
3. **Direct theoretical consequence:** Monotonic $\exp(-\gamma\kappa)$ cannot uniquely stabilize flat $\kappa = 0$ geometry because it strictly prefers $\kappa \to -\infty$ hyperbolic shortcuts. Session 16 (`EXP-008l`) tests the **symmetric quadratic flat-curvature potential** $\exp(-\gamma \kappa^2)$ that penalizes both positive cliques and negative shortcuts.

Run with single-threaded BLAS: `.\.venv\Scripts\python.exe experiments\EXP-008k\run_exp008k.py`, `.\.venv\Scripts\python.exe -m pytest -q tests`, and `node tests\check_dashboard.cjs`. All 93 Python tests and 20 dashboard selector checks passed.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
