# EXP-054 Technical Report: Zero-Target-Degree Dimensional Staircase (1D / 2D / 3D), Curvature-Forced Valence Jump ($d = 3 \to d = 4$) & Certified Theorem #19

**Date**: 2026-12-28  
**Pre-Registered Specification**: [experiments/EXP-054/SPECIFICATION.md](../../experiments/EXP-054/SPECIFICATION.md) (frozen at `83c3bbb`, strictly before code `e846df6` and primary data `dc340a2`)  
**Companion Certified Theorem (#19)**: [Theorem 19: Mixed-Degree Ollivier–Ricci Quantization & Zero-Target-Degree Dimensional Staircase](../../mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md) (`[DERIVED]`, certified by independent skeptical audit)  
**Seed Stream**: `np.random.SeedSequence([54054, 113])` (strictly disjoint from all prior streams)  
**Primary Runner / Verifier / Audit**: [run_exp054.py](../../experiments/EXP-054/run_exp054.py) · [check_054.py](../../reports/verification/check_054.py) · [Independent Skeptical Review](../negative_results/adversarial_review_exp054.md)  
**Evidence Ledger Impact**: **`14/28` (unchanged)** — Stage 2 `SPACE` remains **`3/4`**; certified `[DERIVED]` theorems advance **`18 -> 19`**.

---

## 1. Executive Summary

`EXP-054` removed the explicit target-degree integer **`4`** completely from the single-rule Hamiltonian, replacing $\lambda\sum_i (d_i - 4)^2$ with the target-degree-free 1-hop vertex wedge count $\alpha\sum_i \binom{d_i}{2}$ while retaining zero hard connectivity, zero square counting, and zero coordinates:

$$H(S, G) = -J\sum_{\{i,j\}\in E} S_i S_j - \mu|E| + \alpha\sum_{i=1}^N \binom{d_i}{2} + \gamma\sum_{e\in E}\kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \eta\sum_{u<v}\max\!\big(0, (A^2)_{uv} - 2\big)^2$$

across `6` arms (`60` unconstrained runs, `0.120 MB <= 15 MB` results; `60/60` standalone HiGHS LP + MILP + `A01` + octahedral-link verified with `max_raw_diff = 6.217e-15`, `0` mismatches; `2/2` bit-exact from-scratch replays verified; `4/4` pre-data unit tests passed including exact all-1,024-graph `N = 5` Boltzmann checks).

- **Theorem #19 Certified (`proved_theorems: 18 -> 19`)**: Independent skeptical review stress-tested Part 1's exact mixed-degree curvature formula $\kappa_{\mathrm{OR}}^{(1/2)}(u, v) = \frac{1}{d_u} + \frac{1+M(e)}{d_v} - 1$ against SciPy HiGHS LP across **4,495 edges in 143 bipartite $(0, 2)$-graphs** (`max|err| = 4.441e-16`, zero counterexamples), verified Part 2's complete classification into even-regular cross-polytopal complexes ($d = 2D$, strictly forbidding all odd degrees) and $\{2, 4\}$-mixed diagonal-boundary strips/necklaces, verified Part 3's exact dimensional staircase $r \in (4D - 2, 4D)$, and verified Part 4(b)'s sharp discharging bound $\gamma > 72(6 - r)\alpha$ forcing $d = 3 \to d = 4$ across all mixed-degree bipartite $(0, 2)$-graphs.
- **Pre-Registered Gates (`0/3` passed — strict non-retroactive `REFUTED` rulings, zero goalpost moving):**
  - **`H089a` (`REFUTED`, `10/14` sub-checks passed)**: Passed `8/8` (`100%`) exact 1D Ricci-flat cycle unions at `r = 3.0` (`<d> = 2.00`, `rms_kappa = 0.0000`, `d_s_loc_15 = 0.976`), `16/16` single-component & bipartite at `r = 7.0`, `N = 48` `d_s_loc_15 = 1.678 >= 1.65` & exact Reeb `rw = 6.00`, and `4/4` `dim3_r11` `<d> = 5.737`, `frac_d6 = 70.4%`, `rms_kappa = 0.0938`, and positive octahedral $K_{2,2,2}$ links (`4/4` runs, up to `6/38` on `s3`). Missed by `1` crystal on `dim2_r7 N=36` (`5/8` vs `>= 6/8`), `1` crystal on `dim2_r7 N=48` (`2/8` vs `>= 3/8`), `1` cut edge on `N=48 s4` (true exact MILP bisection `9 < 10`), and `sum_cong = 1` on `dim3_r11 s2`.
  - **`H089b` (`REFUTED`, `1/3` sub-checks passed)**: Matched spinless edge-reward control (`-56|E|`) produced `0/16` flat 2D surfaces (`0/16` bipartite), while `dim2_r7` yielded `5/8` (`N = 36`, paired one-sided `p = 0.03125 >= 0.02`) and `7/16` pooled (`p = 0.0078125 >= 0.001`).
  - **`H089c` (`REFUTED`, `3/5` coded + `1/1` test passed)**: All `3` substantive curvature-jump checks passed (`8/8` pairs up on `<d>` [`3.111 -> 3.632`, `+0.521`] and `frac_d4` [`11.1% -> 60.8%`, `5.5x` jump, `p = 0.0078125 < 0.01`, up to `75%` on `s7`], `4.06x` `rms_kappa` flattening `0.2763 -> 0.0681`), while `5/8` `odd_r575_g0` runs stalled at `{3: 30, 4: 6}` (`mean_deg = 3.167 > 3.15`, `frac_d3 = 0.833 < 0.85` via independent-set degree-4 metastability) and `odd_r575_g60 s0` kept `sum_cong = 1`.

---

## 2. Quantitative Results (`60/60` Verified to `max_raw_diff = 6.217e-15`)

| Arm | `N` | Runs | `r = |J|/alpha` | `gamma` | Single Comp. | Bipartite | `<d>` | `d=2` | `d=3` | `d=4` | `d=6` | `rms_kappa` | Exact Target Crystals | Oct. $K_{2,2,2}$ Runs | `d_s_loc(15)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| `dim1_r3` | 36 | 8 | 3.00 | 10 | 1/8 | 8/8 | **2.000** | **100.0%** | 0.0% | 0.0% | 0.0% | **0.0000** | **8/8 exact 1D cycles** | 0/8 | 0.976 |
| `odd_r575_g0` | 36 | 8 | 5.75 | 0 | 8/8 | 8/8 | **3.111** | 0.0% | **88.9%** | 11.1% | 0.0% | 0.2763 | 0/8 | 0/8 | 1.751 |
| `odd_r575_g60` | 36 | 8 | 5.75 | 60 | 8/8 | 8/8 | **3.632** | 5.2% | 30.2% | **60.8%** | 0.0% | **0.0681** | 0/8 (curvature jump) | 0/8 | 1.517 |
| `dim2_r7` | 36 | 8 | 7.00 | 10 | **8/8** | **8/8** | **3.993** | 0.0% | 4.5% | **91.7%** | 0.0% | 0.0356 | **5/8 exact 2D (0 thin)** | 0/8 | 1.608 |
| `dim2_r7_edge_ctrl` | 36 | 8 | ctrl | 10 | 8/8 | 0/8 | 4.000 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0945 | **0/8** | 0/8 | 1.539 |
| `dim2_r7` | 48 | 8 | 7.00 | 10 | **8/8** | **8/8** | **3.990** | 0.0% | 3.6% | **93.8%** | 0.0% | 0.0660 | **2/8 exact 2D (0 thin)** | 0/8 | 1.678 |
| `dim2_r7_edge_ctrl` | 48 | 8 | ctrl | 10 | 8/8 | 0/8 | 4.000 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0937 | **0/8** | 0/8 | 1.423 |
| `dim3_r11` | 38 | 4 | 11.00 | 15 | 4/4 | 4/4 | **5.737** | 0.0% | 0.0% | 0.7% | **70.4%** | 0.0938 | 0/4 (6/38 oct on `s3`) | **4/4** | 0.695 |

**Zero-Target-4 Crystallized 2D Flat-Surface Classes (`7` total, `0` thin):**
- `N = 36` (`5/8`, `4` compact classes): `torus-12-5-3`, `diagonal-6-6-0`, `axial-6-6-0` (2), `torus-6-2-6`.
- `N = 48` (`2/8`, `2` classes): `diagonal-6-8-0` (`intermediate`), `torus-16-5-3` (`compact`, `L = 8`, exact `bal_cut = 16`).

![EXP-054 4-panel dimensional staircase summary](../../visualizations/figures/exp054_dimensional_staircase.png)

### Real-Data 3D Animation & Interactive Viewer

[![EXP-054 Zero-Target-Degree 1D/2D/3D Staircase](../../assets/exp054-1d-2d-3d-staircase.gif)](../../visualizations/interactive/exp054_1d_2d_3d_staircase_live.html)

---

## 3. Forensic Dissection & Honest Limitations

Independent skeptical review ([adversarial_review_exp054.md](../negative_results/adversarial_review_exp054.md)) surfaced four concrete engineering and physical findings:

1. **Octahedral links $K_{2,2,2}$ do NOT automatically close 3-cubes ($Q_3$)**: On `dim3_r11 N = 38 s3` (`6/38` exact octahedral $K_{2,2,2}$ vertices), `4/6` octahedral vertices lie in **zero** 3-cubes and `2/6` lie in only `1` 3-cube (`1` total $Q_3$ in the graph vs `38` cubes / `8` per vertex in ideal $\mathrm{Cay}(\mathbb{Z}_{38}, \{\pm 1, \pm 7, \pm 11\})$). Thus local 2-hop curvature flatness + $(A^2) \le 2$ alone is strictly weaker in 3D than in 2D (where $C_4$ links immediately force flat 2-manifolds by Theorem 1).
2. **Completing-the-square scope**: At `r = 7.0` (`dim2_r7`), the continuous vertex parabola $d^*(r) = (r + 1)/2$ still centers at `4.0`; the strongest non-trivial empirical demonstration of curvature-emergent degree `4` is `odd_r575_g60` vs `odd_r575_g0` ($d^*(5.75) = 3.375$, where the vertex term strictly favors `d = 3`, yet turning on Ricci flatness jumps degree-4 share `5.5x` from `11.1%` to `60.8%` on `8/8` pairs, `p = 0.0078125`).
3. **MILP unpack-swap bug (`run_exp054.py:632`)**: `exact_min_bisection_milp` returns `(primal_ub, dual_lb, is_cert)` but was unpacked backwards as `(bal_lb, bal_ub, bal_opt)` with default `threshold=8`. Independent exact HiGHS MILP (`threshold=10, 30s`) solved all `8/8` `dim2_r7 N=48` graphs to exact optimality (`14, 12, 10, 12, 9, 12, 12, 16`), confirming `s4 = 9 < 10` genuinely fails `H089a`.
4. **Runtime overrun (`1350.23 s` vs `240 s`, `5.63x`)**: Passing boolean `full_speed()` into `max(4, full_speed())` capped worker count at `4` instead of `12`, compounded by general MCF fallback on `dim3_r11` (`415–448 s`/run) and `(3, 5)` defect pairs in `dim2_r7` (`118–199 s`/run).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
