# EXP-034 Technical Report — Parallel Tempering + Exact AF Wolff Cluster Flips on Single-Rule Spin–Ricci Flatness

**Date**: 2026-12-27  
**Pre-Registration Commit**: `debbe6e` (`experiments/EXP-034/SPECIFICATION.md`, `mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md`)  
**Code Commit Before Data**: `c027957` (`run_exp034.py`, `test_exp034.py`, `check_034.py`, `visualize_exp034.py`, `render_exp034_movie.py`)  
**Seed Stream**: `np.random.SeedSequence([34034, 67])` | **Runtime**: `141.64 s` (`<= 240 s`) | **Outputs**: `0.154 MB` (`<= 15 MB`)  
**Independent Role 6 Audit**: `reports/negative_results/adversarial_review_exp034.md`  
**Verdict**: **`0/2` gates passed -> `H077a [REFUTED]`, `H077b [REFUTED]`** | **Evidence Ledger**: **`13/28`** (`proved_theorems: 11` held pending Proposition 3 re-audit)

---

## 1. Experimental Protocol & Exact Detailed-Balance Samplers

On connected simple graphs $G = (V, E)$ ($N \in \{36, 48\}$, `6` seeds/arm/size, `48` total jobs) coupled to a single spin field $S \in \{-1, +1\}^N$ ($q = 1$), we test the exact same coordinate-free Hamiltonian (zero hard degree-4, zero hard bipartition, zero square counting, zero coordinates):
$$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2.$$

Four equal-compute (`180,000` MC steps/job) arms were run:
1. `pt_wolff_af_ricci` ($J = -2.40, \gamma = 24.0, \lambda = 6.0$): `R = 10` geometric PT replicas (`T_0 = 0.12..T_9 = 7.50`), `600` rounds `x 30` steps/replica, exact AF Wolff cluster flip every `10` steps, unbiased `r = 0` readout.
2. `pt_wolff_balanced` ($J = -3.00, \gamma = 12.0, \lambda = 7.5$, $\gamma / |J| = 4.0$): identical PT + AF Wolff sampler.
3. `pt_pure_ricci` ($J = 0.00, \gamma = 24.0, \lambda = 6.0$): pure curvature PT control.
4. `sa_af_ricci_ctrl` ($J = -2.40, \gamma = 24.0, \lambda = 6.0$): single-chain SA (`16` stages `x 11,250` steps, `T = 7.50 -> 0.12`, no PT, no Wolff).

---

## 2. Quantitative Results & Pre-Registered Gate Evaluation

| Arm | `N` | `sw` (`min`) | `zM` | `bip` | `3c` (`min_bal`) | `H` | `rms_kappa` | `flatE` | `gt2sq` | `r3c` | `r3c_bip` | `ds15` | `rw` |
|---|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `pt_wolff_af_ricci` | `36` | `0.14 (0.014)` | `6/6` | `1/6` | `6/6 (12)` | `-146.9` | `0.091` | `0.709` | `0.092` | `1.100` | `1.081` | `1.58` | `4.33` |
| `pt_wolff_af_ricci` | `48` | `0.11 (0.010)` | `5/6` | `0/6` | `6/6 (8)` | `-180.4` | `0.117` | `0.610` | `0.184` | `1.184` | `nan` | `1.69` | `5.33` |
| `pt_wolff_balanced` | `36` | `0.11 (0.020)` | **`6/6`** | **`6/6`** | `6/6 (10)` | `-206.0` | `0.107` | **`0.836`** | `0.192` | `1.136` | `1.099` | `1.56` | `4.00` |
| `pt_wolff_balanced` | `48` | `0.10 (0.012)` | **`6/6`** | **`5/6`** | `6/6 (10)` | `-263.6` | `0.136` | `0.690` | `0.230` | `1.167` | `1.129` | **`1.72`** | **`5.67`** |
| `pt_pure_ricci` | `36` | `0.15 (0.032)` | `0/6` | `0/6` | `6/6 (10)` | `+13.0` | `0.086` | `0.567` | `0.023` | `1.096` | `nan` | `1.52` | `4.17` |
| `pt_pure_ricci` | `48` | `0.12 (0.012)` | `0/6` | `0/6` | `6/6 (12)` | `+25.5` | `0.105` | `0.484` | `0.068` | `1.152` | `nan` | `1.71` | `5.00` |
| `sa_af_ricci_ctrl` | `36` | `n/a` | **`6/6`** | **`5/6`** | `6/6 (11)` | **`-156.4`** | **`0.086`** | **`0.822`** | `0.273` | `1.143` | `1.113` | `1.52` | `4.67` |
| `sa_af_ricci_ctrl` | `48` | `n/a` | `5/6` | `1/6` | `6/6 (7)` | **`-186.0`** | **`0.102`** | `0.632` | `0.251` | `1.189` | `1.238` | `1.67` | `5.67` |

- **`H077a_g1_pt_wolff_vs_sa`: FAIL -> `H077a [REFUTED]`** (`pt_wolff_af_ricci` reached only `1/6` and `0/6` bipartite vs SA's `5/6` and `1/6`, and higher energy `-146.9 / -180.4` vs `-156.4 / -186.0`).
- **`H077b_g2_balanced_bipartite_2d_extension`: FAIL -> `H077b [REFUTED]`** (`pt_wolff_balanced` passed `bip = 6/6 & 5/6`, `3c = 6/6 & 6/6`, `min_bal = 10 & 10`, `flatE = 0.836 & 0.690`, `mean_dist` growth `3.015 -> 3.394`, `d_s_loc_15 = 1.72 >= 1.50`, `p6N = 5.22 >= 2.0`, and `reeb_1width = 5.67 >= 5.0`, but failed `rms_kappa <= 0.090` (`0.107 / 0.136`) and `dist_ratio_bip_3c >= 1.15` (`1.099 / 1.129`)).

---

## 3. Forensic Findings & Proof Audit (`adversarial_review_exp034.md`)

1. **Formal Proof Audit (`mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md`)**:
   - **Propositions 1 & 2**: **PASSED** with zero exceptions across all `32,768` local 8-vertex configurations (`114` with internal $A_u$/$B_v$ triangles), `191` external 14-vertex graphs, and `2,585/2,585` odd-(3,5)-free degree-4 edges in `EXP-034`.
   - **Proposition 3**: Vetoed on two concrete defects — omitting the even-side condition ($a, b \ge 6$ both even; counterexample $C_7 \square C_8$ at $N = 56$ is non-bipartite) and a loose 5-cycle walk claim — plus completeness gaps on `bal_cut = 8`, `reeb_1width = 4`, `d_s -> 1`, and $|\mathrm{Aut}(C_a \square C_b)| \le 8N$. **All fixes have been applied in this commit**, with `proved_theorems` held at `11` pending formal Role 6 re-audit in `EXP-036`.
2. **PT Ladder Bottleneck**: Role 6 instrumented the `R = 10` geometric ladder and found **`0` Hot-to-Cold round trips** (`r = 0..4` wasted in frozen solid phase, while `T in [1.19, 7.50]` had wide gaps `dBeta * d<H> = -10.8..-22.3` collapsing upper swap rates to `1.0%–3.7%`), leaving PT with `10x` fewer steps per replica (`18,000` vs SA's `180,000`).
3. **$K_{2,3}$ Local Minima & Gate Calibration Discovery**: The `94.4%`-flat bipartite run (`sa_af_ricci_ctrl N=36 s3`, ONLY `4` `+0.25` edges, `12` flat `3`-square edges, `4` $K_{2,3}$ pairs) and `88.9%`-flat `pt_wolff_balanced N=36 s0` (`20` flat `3`-square edges, `6` $K_{2,3}$ pairs) are **strict 1-switch local minima (`0` downhill bipartite 2-edge switches)**, and $K_{2,3}$ branching strongly suppresses `d_s_loc_15` (`r = -0.840` at `N = 48`). Role 6 also showed that even ideal $C_6 \square C_6$ at `N = 36` achieves only `dist_ratio_vs_bipartite_rewired = 1.1198 < 1.15` (whereas $C_6 \square C_8$ at `N = 48` reaches `1.1892`), informing exact benchmark calibration for `EXP-036`.

---

## 4. Verification & Next Step (`EXP-036`)

- **Unit Tests & Verifier**: `tests/test_exp034.py` (`4/4` PASS), `reports/verification/check_034.py` (`max_raw_diff = 2.842e-14`, `mismatches = 0`), Role 6 100% HiGHS LP verification across all `48/48` graphs (`4,041` edges) and bit-exact movie check.
- **Visualizations**: `visualizations/figures/exp034_pt_wolff_ricci_flat.png`, `assets/exp034-pt-wolff-ricci-flat.gif`, `visualizations/interactive/exp034_pt_wolff_live.html`.
- **Next Experiment (`EXP-036`)**: Prove the **Exact Local 2-Hop Congestion Equivalence Theorem** ($\mathrm{cn}(i, j) \le 2$ + $\kappa_{\mathrm{OR}}(e) = 0 \iff$ strictly `2` squares per edge, zero $K_{2,3}$ branches, zero $C_m[2K_1]$ blow-ups!) and add the purely 2-hop local penalty $\eta \sum_{u<v, A_{uv}=0} \max(0, (A^2)_{uv} - 2)^2$ (zero square counting, reuses incremental `A2`) + Role 6 re-audit of patched `ricci_flat_quantization_and_k23_nonmanifolds.md`.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
