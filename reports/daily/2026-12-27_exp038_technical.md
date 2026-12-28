# EXP-038 Technical Report — Gentle 2-Hop Congestion (`eta = 0.5`) SA-Wolff Crystallization, 13th Certified Theorem & Kinetic Saddle-Window Diagnosis

**Date**: 2026-12-27  
**Pre-Registration Commit**: `73a9fce` (`experiments/EXP-038/SPECIFICATION.md`)  
**Code Commit Before Data**: `2092510` (`run_exp038.py`, `test_exp038.py`, `check_038.py`, `visualize_exp038.py`, `render_exp038_movie.py`)  
**Seed Stream**: `np.random.SeedSequence([38038, 73])` | **Runtime**: `152.25 s` (`<= 240 s`) | **Outputs**: `0.141 MB` (`<= 15 MB`)  
**Independent Role 6 Audit**: `reports/negative_results/adversarial_review_exp038.md`  
**Verdict**: **`0/2` gates passed -> `H079a [REFUTED]`, `H079b [REFUTED]`** | **Proof #12 Certified `[DERIVED]` (`proved_theorems: 12 -> 13`)** | **Evidence Ledger**: **`13/28`** (unchanged)

---

## 1. Model, Schedule & Experimental Arms

We prospectively tested the exact Theorem 1 (`cn2_ricci_flat_surface_theorem.md`) coordinate-free Hamiltonian on connected simple graphs $G = (V, E)$ ($N \in \{36, 48\}$, `8` fresh seeds/arm/size, `48` runs total) coupled to $S \in \{-1, +1\}^N$ ($q = 1$):
$$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2 + \eta \sum_{u < v} \max\!\big(0,\; (A^2)_{uv} - 2\big)^2.$$

All three arms used an identical `260,000`-step Metropolis + exact AF Wolff annealing protocol (`20` geometric stages `T = 6.50 -> 0.12` + `6`-stage cold polish `T = [0.22, 0.16, 0.12, 0.09, 0.06, 0.04]`, `10,000` steps/stage, 50/50 2-edge switch vs add/delete proposals):
1. `gentle_cn2_eta05`: $J = -3.0, \gamma = 16.0, \lambda = 7.5, \eta = 0.50$ (primary arm; sub-quantum $\eta < 1.0$ chosen from `EXP-036` Role 6 single-switch analysis).
2. `pure_3term_eta00`: $J = -3.0, \gamma = 16.0, \lambda = 7.5, \eta = 0.00$ (prospective replication control for `EXP-036`'s `2/8` `N = 36` crystallization).
3. `no_spin_eta05_null`: $J = 0.0, \gamma = 16.0, \lambda = 7.5, \eta = 0.50$ (zero-spin ablation).

---

## 2. Quantitative Results & Pre-Registered Gate Evaluation

| Arm | `N` | `bip` | `perf` (`T, K`) | `gap` | `e_cong` | `rms_kappa` | `flatE` | `2sq` | `gt2sq` | `r3c_bip` | `min_bal` | `ds15` | `rw` |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `gentle_cn2_eta05` | `36` | **`8/8`** | `0/8 (0, 0)` | `8.81` | `0.81` | `0.082` | `0.889` | **`0.826`** | `0.113` | `1.091` | **`12`** | `1.62` | `4.00` |
| `gentle_cn2_eta05` | `48` | **`8/8`** | `0/8 (0, 0)` | `16.81` | `0.81` | `0.102` | `0.845` | **`0.797`** | `0.092` | `1.131` | **`10`** | **`1.80`** | **`6.00`** |
| `pure_3term_eta00` | `36` | **`8/8`** | **`2/8 (1, 1)`** | **`7.00`** | `0.00` | **`0.067`** | **`0.908`** | `0.752` | `0.222` | `1.124` | `10` | `1.52` | `4.75` |
| `pure_3term_eta00` | `48` | `7/8` | `0/8 (0, 0)` | `19.78` | `0.00` | `0.091` | `0.818` | `0.726` | `0.179` | **`1.166`** | `10` | `1.70` | `5.62` |
| `no_spin_eta05_null` | `36` | `0/8` | `0/8 (0, 0)` | `7.69` | `0.06` | `0.081` | `0.623` | `0.467` | `0.003` | `nan` | `10` | `1.60` | `4.12` |
| `no_spin_eta05_null` | `48` | `0/8` | `0/8 (0, 0)` | `11.66` | `0.00` | `0.086` | `0.596` | `0.439` | `0.000` | `nan` | `10` | `1.65` | `5.00` |

- **`H079a_g1_multi_size_flat_manifold_crystallization`: FAIL -> `H079a [REFUTED]`** (`gentle_cn2_eta05` passed `16/16` spontaneous bipartition and `|M| = 0` at both sizes, plus `100%` `deg = 4` and `4`-connectivity, but yielded `0/8` perfect surfaces at `N = 36` and `N = 48`, `rms_kappa = 0.082 / 0.102 > 0.065`, `2sq = 0.826 / 0.797 < 0.88`, and `gt2sq = 0.113 / 0.092 > 0.05`).
- **`H079b_g2_non_pinched_2d_geometry_and_replication`: FAIL -> `H079b [REFUTED]`** (`gentle_cn2_eta05` passed `16/16` 4-connectivity with `min_bal_cut = 12 / 10`, strictly growing `mean_dist = 2.982 -> 3.399`, strong anti-1D 2D geometry at `N = 48` [`d_s_loc_15 = 1.801 >= 1.68` vs ideal $C_6 \square C_8$ `1.83`, and `8/8` runs at `reeb_1width = 6.00 >= 5.5`], AND `pure_3term_eta00` passed prospective `2/8` crystallization replication at `N = 36`; strictly failed `r3c_bip >= 1.11 / 1.14` [`1.091 / 1.131`]).

---

## 3. Certification of Proof #12 & Forensic Kinetic Discoveries (`adversarial_review_exp038.md`)

1. **13th Formal Theorem Certified (`proved_theorems: 12 -> 13`)**:
   - Role 6 formally certified `mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md` as **`[DERIVED]`** after independently verifying both `23cd279` patches in Proposition 3 Proof item 3: (i) exact `bal_cut(C_{2L}[2K_1]) = 8` with sharp `c = 1` contiguous split-layer cut `>= 2k + 6 >= 10` across all boundary cases (exhaustive `m = 4..10` and exact DP on `m = 12, 18, 24`, plus `m = 11, 13`), and (ii) exact lazy-walk return probability $P_{G_m}(t) = \frac{1}{2} P_{C_m}^{\mathrm{lazy}}(t) + \frac{1}{2}(1/2)^t \sim \frac{1}{2\sqrt{\pi t}}$ as $m \to \infty$ (verified to `<= 4.16e-17` against direct matrix powers and Stirling asymptotic ratio `0.999688` at `t = 400`).
2. **Prospective Replication & Classification of Exact Flat 2D Manifolds (`pure_3term_eta00`, `N = 36`)**:
   - Both `s0` and `s3` passed full zero-import 2-manifold certification (`V = 36, E = 72, F = 36, chi = 0`, every edge in `2` faces, every vertex link $C_4$, exact HiGHS LP `max |kappa| = 0`, `max_cn = 2`, `H = -216.0`):
     - **`s0`**: Flat Klein bottle $K^2$ (`|Aut| = 24`, `6x12` geodesics), isomorphic to `EXP-036 s4` (diagonal-glide $K^2$).
     - **`s3`**: Brand-new **non-cyclic twisted flat 2-torus** $\mathbb{Z}^2 / \langle(4, 2), (-2, 8)\rangle \cong \mathrm{Cay}(\mathbb{Z}_2 \times \mathbb{Z}_{18}, \{\pm(1, 4), \pm(0, 1)\})$ (`|Aut| = 72`, `4x18` geodesics, distinct from `EXP-036 s1`, `s4`, `EXP-038 s0`, and $C_6 \square C_6$).
3. **Forensic Kinetic Bottleneck & Direct `N = 48` Crystallization Discovery**:
   - **Premature Freezing**: `gentle_cn2_eta05 N = 48 s0` made `0` edge changes from stage `s15` (`T = 0.343`, step `150,000`) through `s26` (`T = 0.04`, step `260,000`) — `110,000` dead steps, including the entire `60,000`-step cold polish (`T = 0.22 -> 0.04`).
   - **Strict Local Minima & Reverse-Goldilocks `eta = 0.5`**: `28/30` (`93.3%`) non-perfect spin-active runs are strict 1-switch local minima (`25/27` also have `0` downhill local 3-edge cyclic switches). Because `0.5 < 1.0` (single-edge Ricci quantum), `10/16` `gentle` runs still retain `cn = 3` ($K_{2,3}$) pockets (`75%–80%` of `gt2sq` edges), while `0.5 > T_polish` simultaneously chokes `30.8%–38.6%` of zero-curvature defect-diffusion moves. Two `gentle N = 36` runs (`s5` gap `5.0`, `s0` gap `7.0`) sit literally **2 switches** from exact `H = -216.0` flat 2D manifolds across `dH1 = +3.0` (`exp(-3/0.22) = 1.2e-6`) and `dH1 = +1.0` saddle barriers, while `EXP-038` spent only `19%` of its budget inside the active saddle-crossing window $T \in [0.35, 0.90]$ and wasted `50%` of cold proposals on rejected add/delete moves.
   - **Direct `N = 48` Single-Rule Crystallization in Replay**: Running **2-cycle cyclic warm annealing (`T = 0.80 -> 0.55 -> 0.35 -> 0.08 x 2`, `160k` pure 2-switch steps) under the EXACT constant single-rule `eta = 0.5` Hamiltonian** on the archived `EXP-038` `gentle N = 48` defect graphs crystallized **`3/8` (`37.5%`) to exact `H = -288.0, rms_kappa = 0.000, max_cn = 2` closed flat 2D manifolds** (`mean_gap 16.81 -> 6.88`, `mean_cong = 0.25`), while warm plateau healing at `N = 36` crystallized `4/8` (`6/8` combined with cold `eta = 2.0`).

---

## 4. Verification & Next Step (`EXP-040`)

- **Tests & Verifier**: `tests/test_exp038.py` (`2/2` PASS), `reports/verification/check_038.py` (`48/48` graphs, `max_raw_diff = 1.388e-17`, `mismatches = 0`), Role 6 100% zero-import HiGHS LP verification across all `48/48` graphs (`4,035` edges, `max_diff = 2.776e-17`, `0/576` integer/boolean mismatches) + `45/45` pixel-exact GIF frame verification.
- **Visualizations**: `visualizations/figures/exp038_gentle_cn2_crystallization.png`, `assets/exp038-gentle-cn2-crystallization.gif`, `visualizations/interactive/exp038_gentle_cn2_live.html`.
- **Next Experiment (`EXP-040`)**: Prospectively test the **exact constant single-rule Theorem 1 Hamiltonian (`eta = 0.5`, zero parameter ramping, zero hard constraints)** with an **exact detailed-balance 80% 2-edge switch / 20% add-delete proposal kernel** and **3-cycle cyclic warm annealing concentrating >70% of a `320,000`-step budget in $T \in [0.32, 0.80]$** from scratch on fresh Erdős–Rényi graphs at `N = 36` and `N = 48` (plus `eta = 1.0` comparison & `J = 0` null), directly targeting prospective multi-size single-rule flat 2D manifold crystallization (**`SPACE: 2/4 -> 3/4`**).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
