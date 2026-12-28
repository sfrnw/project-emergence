# Session 16 | Symmetric and asymmetric quadratic flat-curvature Ollivier–Ricci potentials

23 December 2026 · [Protocol](../../experiments/EXP-008l/SPECIFICATION.md) · [Decisions](../../results/EXP-008l/decisions.csv) · [Summary](../../results/EXP-008l/summary.json) · [Figure](../../visualizations/figures/exp008l_quadratic_flat_ricci.png)

**H040a [REFUTED]. H040b [REFUTED]. No stage promotion (Locality stays 2/4; credited ledger stays 10/28).** Protocol pre-registered at `31ba467` with zero spec-vs-code drift (`373.3 s < 480 s`, `9.87 MB < 25 MB`, `2,250` disjoint seeds, `72` trajectories, `360` archived weight matrices).

| Arm (`N = 100`, 6 seeds) | `lcc_cap` | Ret. edges | `mass_120` | `flat` (`|κ|<=.15`) | `kap_std` | Mean $\kappa_{\mathrm{OR}}$ | `embK5` | `clust` | `Q` | Debiased $\eta$ | `CE_full` (bits) | `H040a` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ricci_quad_flat_sym` | `0.022` | `0.6%` | `34.3%` | `7.7%` | `0.26` | `-0.523` | `0.0` | `0.086` | `0.38` | `0.737` | `+0.0023` | `0/6` |
| `ricci_quad_flat_asym` | `0.198` | `35.1%` | `80.5%` | `16.2%` | `0.56` | `-0.117` | `8.8` | `0.465` | `0.62` | `0.291` | `+0.0161` | `0/6` |
| `ricci_mono_mid` ($\gamma=1.15$) | `0.992` | `67.2%` | `93.2%` | `18.6%` | `0.50` | `-0.290` | `5.0` | `0.347` | `0.56` | `0.343` | `+0.0165` | `0/6` |
| `birkhoff_box_cap_mi_ep120` | `0.470` | `72.4%` | `99.3%` | `11.6%` | `0.61` | `+0.161` | `23.2` | `0.666` | `0.72` | `0.191` | `+0.0349` | `0/6` |

**Mechanisms verified by the [independent Role 6 audit](../negative_results/adversarial_review_session16.md):**
1. **Non-edge bias + intrinsic bridge-killing (`ricci_quad_flat_sym/asym`):** Because `K_mat = 0` on non-edges evaluates to the strict global maximum (`1.000`) of $\exp(-2.5\kappa^2)$, active edges with nonzero curvature were penalized below `4,650` inactive background pairs at `N = 100`, preventing localization (`mass_120 = 34.3%`, `k_eff = 29.3`). At `N = 36, 64`, stronger initial coupling localized into cliques while penalizing negative bridges severed inter-cluster links (`lcc_cap = 0.236, 0.159`; `embK5 = 11.5, 21.7`; `flat = 1.4%–1.5%`). Crucially, Role 6's counterfactual at `N = 100` (removing non-edge bias via floor `0.35` or active bonus `1 + 2 exp(-2.5 κ²)`) restored `mass_120 = 0.992–1.000` yet **still collapsed into fragmented cliques** (`lcc_cap = 0.090 / 0.410`, `flat = 0.0% / 7.3%`, `embK5 = 17 / 23`).
2. **Negative-curvature quasi-expander lock-in (`ricci_mono_mid`):** Cleared `lcc_cap >= 0.90` (`0.954, 1.000, 0.992`) and `CE >= 0.015` (`0.0233, 0.0177, 0.0165`) across sizes, yet stayed far from a flat 2D manifold (`flat = 18.6%`, `kap_std = 0.498`, `52.8%` edges `< -0.25`, `5.0` embedded $K_5$ cliques, `Q = 0.558`, $\alpha_{\mathrm{diam}} = 0.292$, normalized $d_{\mathrm{eff}}(t) = [2.47, 2.73, 2.52, 1.61]$).

Run with single-threaded BLAS: `.\.venv\Scripts\python.exe experiments\EXP-008l\run_exp008l.py`, `.\.venv\Scripts\python.exe -m pytest -q tests`, and `node tests\check_dashboard.cjs`. All 96 Python tests and 20 dashboard selector checks passed.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
