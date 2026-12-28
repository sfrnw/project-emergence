# EXP-036 Technical Report — Single-Rule 2-Hop Congestion + Exact LP Ricci-Flat Crystallization & 12th Certified Theorem

**Date**: 2026-12-27  
**Pre-Registration Commit**: `820d52f` (`experiments/EXP-036/SPECIFICATION.md`, `mathematics/proofs/cn2_ricci_flat_surface_theorem.md`)  
**Code Commit Before Data**: `a6b712a` (`run_exp036.py`, `test_exp036.py`, `check_036.py`, `visualize_exp036.py`, `render_exp036_movie.py`)  
**Seed Stream**: `np.random.SeedSequence([36036, 71])` | **Runtime**: `149.29 s` (`<= 240 s`) | **Outputs**: `0.175 MB` (`<= 15 MB`)  
**Independent Role 6 Audit**: `reports/negative_results/adversarial_review_exp036.md`  
**Verdict**: **`0/2` gates passed -> `H078a [REFUTED]`, `H078b [REFUTED]`** | **Proof #13 Certified `[DERIVED]` (`proved_theorems: 11 -> 12`)** | **Evidence Ledger**: **`13/28`** (unchanged)

---

## 1. Model, Exact Theorem & Experimental Arms

We evaluate the single coordinate-free, zero-square-counting Hamiltonian on connected simple graphs $G = (V, E)$ ($N \in \{36, 48\}$, `8` seeds/arm/size, `64` runs total) coupled to $S \in \{-1, +1\}^N$ ($q = 1$):
$$H(S, G) = -J \sum_{\{i,j\} \in E(G)} S_i S_j + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2 + \eta \sum_{u < v} \max\!\big(0,\; (A^2)_{uv} - 2\big)^2.$$

By **Theorem 1** (`mathematics/proofs/cn2_ricci_flat_surface_theorem.md`, formally certified **`[DERIVED]`** by Role 6 in `adversarial_review_exp036.md`, advancing **`proved_theorems: 11 -> 12`**), whenever $2\lambda > |J|$ and $\gamma, \eta > 0$, $H(S, G) \ge -2|J|N$ with equality **if and only if** the 4-cycle complex $\mathcal{K}(G)$ is a compact, connected, closed flat Euclidean $2$-manifold (flat torus $T^2$ or flat Klein bottle $K^2$).

Four arms were tested:
1. `cn2_af_ricci_sa_wolff`: $J = -3.0, \gamma = 16.0, \lambda = 7.5, \eta = 4.0$, SA + exact AF Wolff (`20` stages, `160,000` steps, `T = 7.50 -> 0.06`).
2. `no_cn2_af_ricci_sa_wolff`: $J = -3.0, \gamma = 16.0, \lambda = 7.5, \eta = 0.0$, identical `160,000`-step SA + AF Wolff (`eta = 0` ablation).
3. `cn2_pure_ricci_sa`: $J = 0.0, \gamma = 16.0, \lambda = 7.5, \eta = 4.0$, identical `160,000`-step SA (`J = 0` ablation).
4. `cn2_af_ricci_pt_wolff`: $J = -3.0, \gamma = 16.0, \lambda = 7.5, \eta = 4.0$, `R = 12` transition-concentrated PT (`T = 0.08..6.50`, `640` rounds `x 25` steps = `192,000` total MC steps/job) + AF Wolff.

---

## 2. Quantitative Results & Pre-Registered Gate Evaluation

| Arm | `N` | `bip` | `perf` (`T, K`) | `rms_kappa` | `flatE` | `2sq` | `gt2sq` | `r3c_bip` | `min_bal` | `ds15` | `rw` | `rt` |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `cn2_af_ricci_sa_wolff` | `36` | `6/8` | `0/8 (0, 0)` | `0.085` | `0.858` | **`0.865`** | **`0.023`** | `1.081` | `8` | `1.62` | `4.25` | `n/a` |
| `cn2_af_ricci_sa_wolff` | `48` | `6/8` | `0/8 (0, 0)` | `0.118` | `0.752` | **`0.769`** | **`0.044`** | `1.122` | **`13`** | **`1.81`** | `5.50` | `n/a` |
| `no_cn2_af_ricci_sa_wolff` | `36` | **`8/8`** | **`2/8 (1, 1)`** | **`0.069`** | **`0.896`** | `0.727` | `0.215` | **`1.132`** | `6` | `1.48` | `4.75` | `n/a` |
| `no_cn2_af_ricci_sa_wolff` | `48` | **`7/8`** | `0/8 (0, 0)` | **`0.102`** | **`0.791`** | `0.715` | `0.175` | **`1.153`** | `10` | `1.70` | `5.75` | `n/a` |
| `cn2_pure_ricci_sa` | `36` | `0/8` | `0/8 (0, 0)` | `0.090` | `0.547` | `0.354` | `0.000` | `nan` | `8` | `1.63` | `4.00` | `n/a` |
| `cn2_pure_ricci_sa` | `48` | `0/8` | `0/8 (0, 0)` | `0.095` | `0.547` | `0.409` | `0.000` | `nan` | `6` | `1.69` | `5.00` | `n/a` |
| `cn2_af_ricci_pt_wolff` | `36` | `6/8` | `0/8 (0, 0)` | `0.119` | `0.745` | `0.757` | `0.040` | `1.059` | `12` | `1.64` | `4.00` | **`1.1`** |
| `cn2_af_ricci_pt_wolff` | `48` | `1/8` | `0/8 (0, 0)` | `0.140` | `0.586` | `0.620` | `0.021` | `1.107` | `12` | **`1.82`** | `5.25` | **`1.1`** |

- **`H078a_g1_cn2_eliminates_k23_and_deepens_flatness`: FAIL -> `H078a [REFUTED]`** (passed `bip = 6/8 & 6/8`, `zmag = 8/8 & 8/8`, `mean_deg = 4.000 & 4.010`, `gt2sq` CI strictly below `no_cn2` at both sizes, and `N = 36` `flatE = 0.858`, `2sq = 0.865`; failed `rms <= 0.075` (`0.085 / 0.118`), `gt2sq <= 0.02` (`0.023 / 0.044`), and `N = 48` `flatE >= 0.85` (`0.752`)).
- **`H078b_g2_perfect_flat_2d_crystallization`: FAIL -> `H078b [REFUTED]`** (`cn2_af_ricci_sa_wolff` reached `0/8` perfect surfaces at both sizes, whereas the `eta = 0.0` ablation `no_cn2_af_ricci_sa_wolff` achieved **`2/8` (`1` torus + `1` Klein bottle)** at `N = 36`).

---

## 3. Forensic Discoveries & Dual Proof Audit (`adversarial_review_exp036.md`)

1. **Exact Topological Classification of Both Crystallized Perfect Flat 2D Manifolds (`no_cn2_af_ricci_sa_wolff`, `N = 36`, `eta = 0.0`)**:
   Independently reconstructed and verified by Role 6 (`V = 36, E = 72, F = 36, chi = 0`, every edge in `2` faces, every vertex link $C_4$, distinct opposite corners, exact HiGHS LP `max |kappa| = 0.000e+00` on `72/72` edges, `max_cn = 2`, `H = -216.0`):
   - **`s1` (Flat 2-Torus $T^2$)**: Isomorphic to the **twisted circulant torus** $\mathrm{Cay}(\mathbb{Z}_{36}, \{\pm 1, \pm 5\}) \cong \mathbb{Z}^2 / \langle(5, 1), (-1, 7)\rangle$ (`|Aut| = 72`, `4x` labelled entropy of $C_6 \square C_6$; `2` straight geodesics of length `36`).
   - **`s4` (Flat Klein Bottle $K^2$)**: Isomorphic to the **diagonal-glide Klein bottle** $\mathbb{Z}^2 / \langle g(x, y) = (-y - 3, -x + 3),\; t(x, y) = (x + 6, y + 6) \rangle$ (`|Aut| = 24`, `12x` labelled entropy of $C_6 \square C_6$; `6` straight geodesics of length `12`).
2. **Exact Kinetic Barrier Diagnosis (`eta = 4.0` vs `eta = 0.5` vs `eta = 0.0`)**:
   - `eta = 4.0` eliminated `100%` of $K_{2,3}$ pairs (`0/16` `cn > 2` pairs) and brought `cn2 N=36 s6` within **1 single `d_k2 = -0.5, d_cong = 0` switch** of a perfect `|Aut| = 48` flat 2D surface.
   - However, because `eta = 4.0` is `4x` the single-edge Ricci quantum (`1.0`), it flipped `5/7` downhill-in-$\kappa^2$ switches uphill and blocked `44.2%` (`46/104`) of iso-curvature defect-diffusion moves passing through `cn = 3` transition states, whereas **`eta = 0.5`** blocks **`0/7` (`0%`)** of downhill healing moves while still exponentially suppressing $K_{2,3}$ traps at low $T$.
3. **Dual Formal Proof Audit**:
   - **`cn2_ricci_flat_surface_theorem.md` (Theorem 1)**: **ACCEPTED `[DERIVED]`** (`proved_theorems: 11 -> 12`).
   - **`ricci_flat_quantization_and_k23_nonmanifolds.md`**: Two 2-line Proof item 3 errors caught by Role 6 (contiguous `c = 1` split-layer case in `bal_cut = 8` and $\frac{1}{2\sqrt{\pi t}}$ lazy-walk prefactor) have been patched in this commit for final Role 6 certification in `EXP-038`.

---

## 4. Verification & Next Step (`EXP-038`)

- **Tests & Verifier**: `tests/test_exp036.py` (`3/3` PASS), `reports/verification/check_036.py` (`max_raw_diff = 2.842e-14`, `mismatches = 0`), Role 6 100% HiGHS LP verification across all `64/64` graphs (`5,382` edges) and bit-exact movie check.
- **Visualizations**: `visualizations/figures/exp036_cn2_ricci_crystallization.png`, `assets/exp036-cn2-ricci-crystallization.gif`, `visualizations/interactive/exp036_cn2_ricci_live.html`.
- **Next Experiment (`EXP-038`)**: Prospectively test **gentle congestion `eta in {0.0, 0.5, 1.0}`** with deeper SA-Wolff (`320,000` steps + cold polish) across `N = 36, 48` to achieve high-rate single-rule crystallization of defect-free closed flat 2D surfaces at BOTH sizes (path toward **`SPACE: 2/4 -> 3/4`**) + final Role 6 certification of Proof #13 (`ricci_flat_quantization_and_k23_nonmanifolds.md`).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
