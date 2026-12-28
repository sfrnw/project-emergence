# EXP-050 Technical Report: Unconstrained-Topology (Zero Hard Connectivity) Flat 2D Manifold Crystallization (`N = 48, 64`)

**Date**: 2026-12-28  
**Pre-Registered Specification**: [experiments/EXP-050/SPECIFICATION.md](../../experiments/EXP-050/SPECIFICATION.md) (frozen at `57dbeb2`, strictly before code `ff020fb` and primary data `3fd6a46`)  
**Seed Stream**: `np.random.SeedSequence([50050, 107])` (disjoint from all prior runs and calibrations)  
**Primary Runner / Verifier / Audit**: [run_exp050.py](../../experiments/EXP-050/run_exp050.py) · [check_050.py](../../reports/verification/check_050.py) · [Independent Skeptical Review](../negative_results/adversarial_review_exp050.md)  
**Evidence Ledger Impact**: **`14/28` (unchanged)** — Stage 2 `SPACE` remains **`3/4`**.

---

## 1. Executive Summary

`EXP-050` eliminated **hard global graph connectivity** completely (`0` Tarjan bridge-DFS checks, `0` BFS connectivity rejections, starting directly from unconstrained, possibly disconnected Erdős–Rényi graphs $G(N, p=4/(N-1))$) while holding the single coordinate-free Theorem 1 Hamiltonian strictly constant across `N = 48` and `N = 64`:

$$H(S, G) = -J \sum_{\{i,j\}\in E} S_i S_j - \mu |E(G)| + \gamma \sum_{e\in E} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2 + \eta \sum_{u<v} \max\!\big(0, (A^2)_{uv} - 2\big)^2$$

comparing primary antiferromagnetic co-evolution (`free_conn_b8w_eta20`: $J = -3.0, \mu = 0.0, \gamma = 10.0, \lambda = 7.5, \eta = 2.0$) against the unconstrained matched linear edge-reward causal control (`free_conn_edge_ctrl`: $J = 0.0, \mu = 3.0$, identical $-6N$ ground-state energy on all bipartite and non-bipartite flat surfaces) over a 67-stage monotonic schedule (`2,066,000` exact detailed-balance MC steps/job; cured `148k`-step Phase 0; runtime `180.84 s <= 240 s`; total outputs `1.463 MB <= 15 MB`).

- **Pre-registered gates (`1/3` passed; `41/43` atomic checks passed):**
  - **`H086a` (`REFUTED`, `26/27` checks passed):** Missed strictly on `n64_perfect_ge3` (`2/12 = 16.7%` vs `>= 3/12`), although `2/2` `N = 64` crystals are strictly compact (`L_sys = 8`), `N = 48` reached **`9/12` (`75.0%`, `7` compact + `2` intermediate, `0` thin, `5` classes)**, **`24/24`** primary runs spontaneously self-connected from `15/24` initially disconnected ER graphs (`7/12` at `N=48`, `8/12` at `N=64`, up to `5` components), **`24/24`** achieved exact 4-regularity (`deg4_exact = 12/12` at both sizes, completely curing `EXP-048`'s `|E| = 129` interstitial trap), `24/24` achieved bipartition and zero magnetization, and the unconstrained `-3|E|` control produced **`0/24`** flat surfaces (`0/24` bipartite).
  - **`H086b` (`REFUTED`, `11/12` checks passed):** Missed strictly on `n64_milp_lb_ge10` (`min_bal_cut_dual_lb_3c = 6 < 10`) due to two `N = 64` seeds (`s4`: `bal_cut = 8`; `s6`: `bal_cut = 6, diam = 10, rw = 4`). All other `11` checks passed, including exact `EXP-046` Reeb 1-width (`6.00` at `N = 48` on all `12/12`; `6.33` at `N = 64` with `8` on both crystals), `d_s_loc_15 = 1.856`, non-overlapping `mean_dist` growth (`3.492 -> 4.028`), `dist_ratio_bip = 1.162 / 1.233`, `24/24` 4-vertex-connectivity, and `12/12` MILP `lb >= 12` at `N = 48`.
  - **`H086c` (`OBSERVED`, `4/4` checks passed):** Non-circular spin-blind flat-surface advantage of primary AF co-evolution over unconstrained `-3|E|` control: `9/12 vs 0/12` at `N = 48` (`p = 1.953e-3 < 0.01`), `2/12 vs 0/12` at `N = 64` (`p = 0.250`), pooled **`11/24 vs 0/24` (`p = 4.883e-4 < 0.001`)**.

---

## 2. Quantitative Results Table (`48/48` Verified to `max_raw_diff = 0.000e+00`)

| Arm | `N` | Init Disc. | Single Comp. | Exact `deg=4` | Exact Flat Surfaces (Compact / Int / Thin) | `rms_kappa` | Exact Flat Edges | `2`-Sq Edges | MILP `min_lb` (3c) | `mean_dist` | `d_s_loc(15)` | Exact Reeb `rw` |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `free_conn_b8w_eta20` (AF) | 48 | 7/12 | **12/12** | **12/12** | **9/12 (75.0%)** (`7 / 2 / 0`) | 0.0180 | 97.9% | 97.9% | 12 | 3.492 | 1.764 | 6.00 |
| `free_conn_edge_ctrl` (`-3|E|`) | 48 | 7/12 | 12/12 | 12/12 | 0/12 (0.0%) | 0.0878 | 57.6% | 37.7% | 8 (7/12 3c) | 3.699 | 1.481 | 4.67 |
| `free_conn_b8w_eta20` (AF) | 64 | 8/12 | **12/12** | **12/12** | **2/12 (16.7%)** (`2 / 0 / 0`) | 0.0709 | 90.9% | 90.9% | **6** (`s4=8, s6=6`) | 4.028 | 1.856 | 6.33 |
| `free_conn_edge_ctrl` (`-3|E|`) | 64 | 8/12 | 12/12 | 12/12 | 0/12 (0.0%) | 0.0966 | 53.3% | 33.3% | 6 (8/12 3c) | 4.210 | 1.674 | 5.33 |

**Crystallized Intrinsic Flat-Surface Classes (`11` total, `0` thin):**
- `N = 48` (`9/12`, `5` classes): `diagonal-8-6-0` (4), `torus-16-5-3` (2), `diagonal-12-4-0` (1), `torus-12-2-4` (1), `axial-6-8-0` (1).
- `N = 64` (`2/12`, `2` compact `L = 8` classes): `diagonal-8-8-0` (`s3`, `K^2`, `rw = 8`, `bal_cut = 16`, started from 3 disconnected components `[62, 1, 1]`), `torus-64-23-1` (`s10`, `T^2`, `rw = 8`, `bal_cut = 16`).

---

## 3. Physical Discovery: Connected-Sum Dumbbell Traps ($M_1 \# M_2$) Under Unconstrained Topology

Independent forensic dissection of the two sub-threshold `N = 64` seeds (`s4`, `s6`) revealed a clean physical obstruction specific to unconstrained topology at larger `N`:

1. **`s6` (`bal_cut = 6`, `lambda_2 = 0.107`, `diam = 10`, `rw = 4`, `H_gap = 8.75`)** is **not** a uniform 1D thin tube, but a **connected-sum two-lobe 2D surface ($30 + 34$ vertices)** bridged by **only `4` umbilical edges** (`[(14,52), (22,56), (32,35), (33,58)]`), with spectral gap $\lambda_3 / \lambda_2 = 7.17\times$, hourglass BFS sphere profile `1, 4, 8, 11, 8, [4], 6, 10, 9, 3`, and **`11/11` (100%) of nonzero-curvature edges within distance `<= 1` of the collar** (lobe interiors are 100% Ricci-flat with `28` and `30` squares).
2. **`s4` (`bal_cut = 8`, `lambda_2 = 0.159`, `diam = 9`, `rw = 6`, `H_gap = 15.0`)** exhibits the same connected-sum geometry (`28 + 36` Fiedler lobes across `6` collar edges, $\lambda_3 / \lambda_2 = 3.84\times$, `27` and `28` lobe squares, **`19/21` (90.5%) of curvature defects within `d <= 1` of the collar**).
3. Direct fission across the collar is blocked by `+1.25/+1.50` congestion barriers, while merging the two flat lobes into a single torus requires global topological surgery well above `T_peak = 0.68`.
4. **Scope caveat on initial disconnection:** Supercritical ER starts at $p = 4/(N-1)$ begin with a giant component plus `1–4` isolated singletons that are absorbed during `p0_1` (`T = 4.50`); testing macro-component fusion requires balanced two-component $G_{N/2} \sqcup G_{N/2}$ initializations.

---

## 4. Verification & Visuals

- **Pre-data tests (`tests/test_exp050.py`):** `4/4` passed before primary data, including an **all-1,024-graph** (`728` connected + `296` disconnected) exact `N = 5` Boltzmann check across both arms and both proposal regimes starting from the empty 5-component graph; independent review additionally verified boundary detailed balance on all `64` graphs at `N = 4` (`m = 0, 1, 5, 6`).
- **Full `48/48` zero-import standalone verification (`check_050.py`):** Recomputed HiGHS LP curvature, MILP min-bisection, exact `EXP-046` Reeb 1-width, triangles, squares, 2-square multiplicities, components, 2-manifold orientation, and `A01` Deck classification on all `48/48` graphs with **`max_raw_diff = 0.000e+00`**, **`max_reagg = 0.000e+00`**, and **`0` mismatches**.
- **Bit-exact trajectory replays:** Independent review replayed `N64_s3`, `N64_s6`, `N64_s4`, and `N48_s0` from scratch via `SeedSequence([50050, 107])` with `4/4` bit-exact agreement on both `A` and `S`.
- **Visualizations (warm print-magazine palette `#FAF7F0`):**
  - 4-panel figure: [visualizations/figures/exp050_free_topology_n64.png](../../visualizations/figures/exp050_free_topology_n64.png)
  - 3D rotating `N = 64` trajectory GIF: [assets/exp050-free-topology-n64.gif](../../assets/exp050-free-topology-n64.gif)
  - Interactive 3D HTML5 viewer: [visualizations/interactive/exp050_free_topology_n64_live.html](../../visualizations/interactive/exp050_free_topology_n64_live.html)

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
