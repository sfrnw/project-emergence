# EXP-054 Pre-Registered Specification: Zero-Target-Degree Dimensional Staircase (1D / 2D / 3D) & Curvature-Forced Valence Jump ($d = 3 \to d = 4$)

**Status**: `PRE-REGISTERED (FROZEN BEFORE CODE & PRIMARY DATA)`  
**Date**: 2026-12-28  
**Companion Proposed Theorem (#19)**: [`mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md`](../../mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md)  
**Seed Stream**: `np.random.SeedSequence([54054, 113])` (strictly disjoint from all prior experiments and calibrations)  
**Hard Limits**: Total runtime target `<= 240 s` wall-clock; total archived results `<= 15 MB`; zero hardcoded target degree (`2`, `4`, `6`) in the Hamiltonian kernel; zero hard global connectivity guards (`0` Tarjan/BFS checks); zero coordinates or square counting.

---

## 1. Scientific Question & Motivation

Having removed coordinates, 2D face lists, square counting, hard bipartition, hard 4-regularity (`EXP-046`), and hard global connectivity (`EXP-050`, with equilibrium fission characterized by Theorem 18 & `EXP-052`), the sole remaining 2D-hinting integer in the single-rule Hamiltonian is the target degree **`4`** inside $\lambda\sum_i (d_i - 4)^2$.

`EXP-054` deletes the target integer `4` completely, replacing $\lambda\sum_i (d_i - 4)^2$ with the **1-hop vertex wedge-congestion count** $\alpha\sum_{i=1}^N \binom{d_i}{2}$:
$$H(S, G) = -J\sum_{\{i,j\}\in E(G)} S_i S_j - \mu |E(G)| + \alpha\sum_{i=1}^N \binom{d_i}{2} + \gamma\sum_{e\in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \eta\sum_{u<v}\max\!\big(0, (A^2)_{uv} - 2\big)^2$$
on unconstrained simple graphs $G \in \mathcal{G}_N$ and spins $S \in \{-1, +1\}^N$ ($q = 1$). By Proposed **Theorem 19**:
1. Turning the single continuous spin-to-wedge ratio $r := |J|/\alpha$ sweeps an exact even-degree dimensional staircase across $r \in (4D - 2, 4D)$ ($D = 1$: 1D cycles; $D = 2$: closed flat 2D surfaces; $D = 3$: 6-regular octahedral-link flat $(0,2)$-graphs) for every $\gamma, \eta > 0$, while odd degrees are strictly forbidden by link-graph perfect-matching parity.
2. Even inside the odd-degree window $r \in (5.5, 6)$ where the vertex potential $f(d) = -\frac{|J|}{2}d + \alpha\binom{d}{2}$ **strictly prefers $d = 3$ over $d = 4$**, turning on Ollivier–Ricci flatness above the sharp axial-strip threshold $\gamma > 72(6 - r)\alpha$ forces a curvature-driven **valence jump $d = 3 \to d = 4$** onto closed flat 2D manifolds across all bipartite $(0, 2)$-graphs.

---

## 2. Experimental Protocol (6 Arms, 60 Unconstrained Runs)

All runs initialize from unconstrained possibly-disconnected Erdős–Rényi graphs $G(N, p = 4/(N-1))$ and uniform random spins $S \in \{-1, +1\}^N$ drawn from `SeedSequence([54054, 113])` (`dim2_r7` and `dim2_r7_edge_ctrl` share paired ER starts at each $(N, \text{seed})$; `odd_r575_g0` and `odd_r575_g60` share paired ER starts at each seed). Every move strictly obeys exact detailed balance on all $2^{N(N-1)/2}$ simple graphs (verified before primary data by an exact all-1,024-graph $N = 5$ Boltzmann test in `tests/test_exp054.py`).

| Arm | `N` | Seeds | $J$ | $\mu$ | $\alpha$ | $r = |J|/\alpha$ | $\gamma$ | $\eta$ | Schedule | Role |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `dim1_r3` | 36 | 8 | `-12.0` | `0.0` | `4.0` | `3.00` | `10.0` | `2.0` | `melt + 5 waves` | Emergent 1D flat circles ($D=1, d=2$) |
| `dim2_r7` | 36 | 8 | `-56.0` | `0.0` | `8.0` | `7.00` | `10.0` | `2.0` | `melt + 5 waves` | Emergent 2D flat surfaces ($D=2, d=4$, zero `4`) |
| `dim2_r7` | 48 | 8 | `-56.0` | `0.0` | `8.0` | `7.00` | `10.0` | `2.0` | `melt + 7 waves` | Emergent 2D flat surfaces at $N=48$ (zero `4`) |
| `dim2_r7_edge_ctrl` | 36, 48 | 8 + 8 | `0.0` | `56.0` | `8.0` | — | `10.0` | `2.0` | identical to `dim2_r7` | Matched spinless linear edge-reward control (`-112N`) |
| `odd_r575_g0` | 36 | 8 | `-11.5` | `0.0` | `2.0` | `5.75` | `0.0` | `2.0` | `melt + high-ad` | Odd-degree vertex prior baseline ($f(3) < f(4)$) |
| `odd_r575_g60` | 36 | 8 | `-11.5` | `0.0` | `2.0` | `5.75` | `60.0` | `2.0` | `melt + high-ad` | Curvature-forced jump $d=3 \to d=4$ ($\gamma=60 > 36$) |
| `dim3_r11` | 38 | 4 | `-22.0` | `0.0` | `2.0` | `11.00` | `15.0` | `2.0` | `melt + 3D waves` | 3rd rung ($D=3, d=6$) at smallest 3D torus size $N=38$ |

**Exact Pre-Registered Annealing Schedules** (melting starts at $T_0 = 1.20 \max(|J|, |\mu|)$ so spins and degrees equilibrate cleanly before cooling):
- `melt` (`69,000` steps): `(1.20 M, 5000, 0.55, 0.30)`, `(0.50 M, 6000, 0.55, 0.30)`, `(0.20 M, 8000, 0.55, 0.30)`, `(0.08 M, 10000, 0.55, 0.30)`, `(1.40, 12000, 0.55, 0.30)`, `(0.95, 14000, 0.55, 0.30)`, `(0.70, 14000, 0.45, 0.40)` where $M = \max(|J|, |\mu|)$.
- `5 waves` (`547,000` total steps): 5 peaks `[0.66, 0.62, 0.58, 0.54, 0.48]` (`12k` at `p_add_del=0.02, p_local=0.88`, then `[0.46, 0.38, 0.30, 0.24]` `20k` each at `0.005, 0.96`), quench `(0.12, 10k, 0.002, 0.968)`, `(0.04, 8k, 0.002, 0.968)`.
- `7 waves` (`731,000` total steps, `N = 48`): 7 peaks `[0.66, 0.64, 0.62, 0.59, 0.56, 0.53, 0.48]` with the same per-wave structure and quench.
- `high-ad` (`233,000` total steps, `odd_r575_*`): 4 peaks `[0.65, 0.55, 0.45, 0.35]` (`15k` at `0.30, 0.55`, then `0.65*hi` `18k` at `0.20, 0.68`), quench `(0.15, 20k, 0.15, 0.75)`, `(0.05, 12k, 0.08, 0.85)`.
- `3D waves` (`215,000` total steps, `dim3_r11`): 3 waves `[0.65, 0.52, 0.40]` (`12k` at `0.25, 0.60`, then `[0.38, 0.26]` `16k` each at `0.08, 0.84`), quench `(0.12, 10k, 0.03, 0.90)`, `(0.04, 6k, 0.02, 0.92)`.

---

## 3. Pre-Registered Falsifiable Gates (`H089a`, `H089b`, `H089c`)

### Gate `H089a`: Zero-Target-Degree Dimensional Staircase (`1D -> 2D -> 3D`)
All 14 sub-checks must pass:
1. **`1D` (`dim1_r3`, `N = 36`, `8` runs)**: `8/8` exact `deg = 2` (`frac_d2 == 1.0`), `8/8` bipartite, `8/8` exact Ricci-flat (`rms_k < 1e-9`) & `sum_cong == 0`, mean `d_s_loc_15 <= 1.15`.
2. **`2D` (`dim2_r7`, `N = 36`, `8` runs)**: `8/8` single-component & bipartite, `>= 6/8` exact flat Euclidean 2-manifolds (`A01`-classified, `rms_k < 1e-9`, `sum_cong == 0`, `0` thin).
3. **`2D` (`dim2_r7`, `N = 48`, `8` runs)**: `8/8` single-component & bipartite, `>= 3/8` exact flat Euclidean 2-manifolds (`0` thin), mean `d_s_loc_15 >= 1.65`, mean exact Reeb 1-width `>= 5.50`, `8/8` certified HiGHS MILP `bal_cut_dual_lb >= 10`.
4. **`3D` (`dim3_r11`, `N = 38`, `4` runs)**: `4/4` mean degree `<d> >= 5.20`, `4/4` bipartite & `sum_cong == 0`, mean `frac_d6 >= 0.45`, mean `rms_k <= 0.12`, and `>= 1/4` run with strictly positive exact octahedral $K_{2,2,2}$ vertex-link fraction (`oct_link_frac > 0`).

### Gate `H089b`: Causal Necessity of Antiferromagnetic Spins (Zero-Target-Degree Control)
All 3 sub-checks must pass:
1. `dim2_r7_edge_ctrl` (`N = 36, 48`, `16` runs): `0/16` exact flat 2D manifolds (`0/8` at `N = 36`, `0/8` at `N = 48`).
2. Paired exact sign test (`dim2_r7` vs `dim2_r7_edge_ctrl`) at `N = 36`: `p < 0.02`.
3. Pooled paired exact sign test across `N = 36, 48` (`16` pairs): `p < 0.001`.

### Gate `H089c`: Curvature-Forced Valence Jump ($d = 3 \to d = 4$) Against an Odd-Degree Vertex Prior (`r = 5.75`)
All 6 sub-checks must pass:
1. `odd_r575_g0` (`N = 36`, `8` runs, curvature OFF): `8/8` runs have `<d> <= 3.15` and `frac_d3 >= 0.85`.
2. `odd_r575_g60` (`N = 36`, `8` paired runs, curvature ON above sharp `36.0` threshold): `8/8` bipartite & `sum_cong == 0`.
3. Paired mean degree jump: `8/8` runs satisfy `<d>(g60) > <d>(g0)` with mean `<d>(g60) >= 3.50` and mean jump `>= +0.45`.
4. Paired degree-4 jump: `8/8` runs satisfy `frac_d4(g60) > frac_d4(g0)` (two-sided exact sign test `p = 0.0078125 < 0.01`) with mean `frac_d4(g60) >= 0.50`.
5. Curvature flattening: mean `rms_k(g60) <= 0.09` vs mean `rms_k(g0) >= 0.25` (`>= 3.0x` reduction).
6. Theorem 19 Part 4(b) sharp threshold verification: `tests/test_exp054.py` locks $H(C_6 \square P_3) < H(C_6 \square C_3)$ at $\gamma = 24 < 36$ and $H(C_6 \square P_3) > H(C_6 \square C_3)$ at $\gamma = 60 > 36$.

---

## 4. Pre-Data Unit Tests, Standalone Verifier & Visual Deliverables

- **Pre-data unit tests (`tests/test_exp054.py`)**:
  1. Exact all-1,024-graph $N = 5$ Boltzmann verification of the zero-target-degree wedge kernel (`0.5 * alpha * d * (d - 1)` directly, ZERO `4`) on BOTH primary AF and matched `J = 0` edge-reward arms (`E[|E|]`, `E[sum_cong]`, `P(connected)` within `3.5 SE`).
  2. Exact Theorem 19 Part 1–2 locks: mixed-degree curvature formula verified against SciPy HiGHS LP on `C6` ($d=2$), `C6xC6` ($d=4$), `Q3..Q6`, `(2,4)`-necklace, diagonal-boundary flat strip (`0/48` non-flat), `C6xP3`, `P4xP4`, and smallest 3D flat torus $\mathrm{Cay}(\mathbb{Z}_{38}, \{\pm 1, \pm 7, \pm 11\})$ (`max|kappa| < 1e-12`, `oct_link_frac = 1.0`).
  3. Exact Theorem 19 Part 4(b) sharp boundary-strip threshold lock (`C6 x P3` vs `C6 x C3` at `gamma = 24 < 36` vs `gamma = 60 > 36`).
  4. Zero-target-degree source-code lock: asserts `(d - 4)` / `du0 + 1 - 4` does not appear in `_run_stage_wedge_numba`.
- **Standalone verifier (`reports/verification/check_054.py`)**: Recomputes exact SciPy HiGHS LP curvature, `sum_cong`, bipartiteness, exact `A01` surface classification, octahedral $K_{2,2,2}$ links, `d_s_loc_15`, Reeb 1-width, HiGHS MILP bisection, and all `H089a/b/c` gates from archived `results/EXP-054/final_graphs.npz`, asserting `0` mismatches.
- **Visualizations**: Warm print-magazine (`#FAF7F0`) 4-panel summary PNG (`visualizations/figures/exp054_dimensional_staircase.png`) + real-data 3D rotating GIF (`assets/exp054-1d-2d-3d-staircase.gif`) showing 1D circle (`r=3`), 2D flat torus (`r=7`), curvature-forced `3 -> 4` jump (`r=5.75`), and 3D octahedral-link network (`r=11`) from the exact same zero-target-degree rule + interactive HTML5 viewer.
- **Evidence Ledger Policy**: `EXP-054` targets certifying **Theorem #19 (`proved_theorems: 18 -> 19`)** and removing the soft target-4 prior; Stage 2 `SPACE` stays conservatively at **`3/4`** (`14/28`).
