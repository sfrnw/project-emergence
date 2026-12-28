# EXP-048 Technical Report — Burgers-Sector-Resetting Multi-Size Crystallization Scaling to `N = 64` & Matched `J = 0` Linear Edge-Reward (`-3|E|`) Causal Control

**Date**: 2026-12-28  
**Branch / Worktree**: `neon/exp048-n64-scaling-and-edge-reward-ablation` (`project-emergence-neon`)  
**Provenance (Strict Golden Library Chronological Order)**:
- **Pre-Registration**: `experiments/EXP-048/SPECIFICATION.md` (`36795d1`, frozen strictly before code & data)
- **Code, Unit Tests, Verifier & Visualizers**: `experiments/EXP-048/run_exp048.py`, `tests/test_exp048.py` (`4/4 passed`), `reports/verification/check_048.py`, `src/emergence/visualize_exp048.py`, `assets/render_exp048_movie.py` (`c49b9e3`, strictly before data)
- **Primary Data & Visuals**: `results/EXP-048/*`, `visualizations/figures/exp048_n64_burgers_scaling.png`, `assets/exp048-n64-burgers-scaling.gif`, `visualizations/interactive/exp048_n64_burgers_scaling_live.html` (`25ae671`, runtime **`169.67 s <= 240 s`**, total size **`1.486 MB <= 15 MB`**)
- **Independent Hostile Audit**: [Role 6 Adversarial Review](reports/negative_results/adversarial_review_exp048.md)
- **Seed Stream**: `np.random.SeedSequence([48048, 101])` (strictly disjoint from all prior experiments and calibrations)

---

## 1. Executive Summary & Binding Gate Verdicts (`2/3` Gates PASSED; `1/3` REFUTED Due to Metric Implementation Bug)

1. **`H084a` (`H084a_g1_n64_single_rule_crystallization_and_edge_reward_null`) — `OBSERVED` (`23/23` atomic checks passed)**:
   - Under the **exact same constant coordinate-free Theorem 1 Hamiltonian** as `EXP-044`/`EXP-046` (`J = -3.00, gamma = 10.0, lam = 7.5, eta = 2.00`; zero hard degree-4, zero hard bipartition, zero square counting, zero coordinates, zero parameter ramping) and the 66-stage Burgers-sector-resetting glide schedule (`2,016,000` MC steps/job, accelerated by an exact equal-degree Birkhoff–von Neumann ORC solver verified to `0.0` error vs MCF and `4.44e-16` vs HiGHS LP across `97` graphs / `2,240` edges):
     - **`N = 48` Replication (New Lab Record)**: **`11 / 12` (`91.7%`, 95% CI `[61.5%, 99.8%]`)** exact defect-free closed flat Euclidean 2-manifolds (`2` tori + `9` Klein bottles across **`7` distinct `A01` classes**: **`7` compact `L_sys = 8`** + `4` intermediate `L_sys = 6`, **`0` thin**; `rms_kappa = 0.0052`, `frac_flat = 99.5%`, `2sq = 99.5%`, `MILP min_bal >= 12`).
     - **`N = 64` Scaling (First-Ever Prospective Single-Rule `N = 64` Crystals)**: **`3 / 12` (`25.0%`, 95% CI `[5.5%, 57.2%]`)** exact flat 2-manifolds — **ALL `3/3` strictly compact (`L_sys = 8`, `0` thin)** where `A01`'s thin bipartite bin is non-empty:
       - `s3`: **`diagonal-8-8-0`** (compact flat Klein bottle, `L_sys = 8`, MILP `bal = 16`, bit-exact replayed by Role 6)
       - `s4`: **`axial-8-8-0`** (compact flat Klein bottle, `L_sys = 8`, MILP `bal = 16`)
       - `s11`: **`torus-64-23-1`** (compact flat torus, `L_sys = 8`, MILP `bal = 16`, bit-exact replayed by Role 6)
       - Ensemble means at `N = 64`: `12/12` bipartite, `12/12` zero-magnetization, `12/12` `sum_cong = 0`, `12/12` 4-connected, `12/12` certified HiGHS MILP `bal_cut_dual_lb >= 10` (`10..18`), `rms_kappa = 0.0630 <= 0.080`, `frac_flat = 91.4% >= 88%`, `2sq = 92.5% >= 86%`, `d_s_loc_15 = 1.915 >= 1.78`.
   - **Matched Linear Edge-Reward Causal Control (`edge_reward_j0_ctrl`: `J = 0.00, mu = 3.00`, exact `-3|E|` ground-state energy `-6N` across all bipartite AND non-bipartite flat surfaces, zero spins)**:
     - **`0 / 12` at `N = 48` AND `0 / 12` at `N = 64`** (`0/24` crystals, `0/24` bipartite, `57.4%` / `52.3%` flat edges, `5.2–8.8` triangles and `46.8–47.3` pentagons per graph, `11/24` failing 3-connectivity).
     - **Decisive causal conclusion**: Antiferromagnetic spin coupling is NOT reducible to a linear edge-density reward `-3|E|`; spin-mediated odd-cycle frustration suppression is causally necessary for flat 2D manifold crystallization.
2. **`H084c` (`H084c_spin_blind_advantage_over_matched_edge_reward`) — `OBSERVED` (`4/4` checks passed)**:
   - Evaluated strictly on `spin_blind_flat_surface` (zero spin/energy/bipartition filter):
     - `N = 48`: `11/12 vs 0/12` (`+0.9167`, exact one-sided paired sign-test **`p = 2^-11 = 4.883e-4 < 0.05`**).
     - `N = 64`: `3/12 vs 0/12` (`+0.2500`, exact one-sided paired sign-test `p = 2^-3 = 0.125`).
     - Pooled (`N = 48 + 64`): **`14/24 vs 0/24`** (`+0.5833`, exact one-sided paired sign-test **`p = 2^-14 = 6.104e-5 < 0.005`**).
3. **`H084b` (`H084b_g2_non_pinched_n64_2d_geometry_and_milp_cut`) — `REFUTED` (BINDING, `10/11` checks passed; `compute_reeb_1width` Implementation Defect)**:
   - All `10` physical checks passed cleanly (`24/24` 4-connected, `24/24` MILP certified with `min_lb = 12 >= 8` at `N=48` and `min_lb = 10 >= 10` at `N=64`, strict spatial growth `mean_dist CI(64) = [3.864, 4.041] > CI(48) = [3.431, 3.694]`, `r3b = 1.176 >= 1.12` at `N=48` and `1.208 >= 1.18` at `N=64`, `d_s_loc_15 = 1.915 >= 1.78` at `N=64`).
   - **Honest Bug Report**: Frozen `run_exp048.py:compute_reeb_1width` mistakenly used distance-1 `G.subgraph(vs)` inside single BFS layers (which has zero edges on every bipartite graph!) and `len(comp)` instead of `EXP-046`'s exact distance-`<= 2` layer-component diameter, forcing `reeb_1width = 1` on all `24/24` bipartite primary runs and `10..18` on non-bipartite controls (also clipping Panel D of `exp048_n64_burgers_scaling.png` outside `[3.2, 8.8]`).
   - **Golden Library Policy**: Per binding Role 6 ruling, `EXP-048` is NEVER retroactively altered — **`H084b` stays officially `REFUTED`**.
   - **Post-Hoc Diagnostic (Exact `EXP-046` `compute_reeb_1width` on Frozen `final_graphs.npz`)**: `Primary N=48 = 5.833` (`[6]*11 + [4]`), **`Primary N=64 = 6.500`** (`[6]*9 + [8]*3` — all 3 `N=64` crystals hit `rw = 8`, all 9 non-crystals hit `rw = 6`), vs `Ctrl N=48 = 4.167` and `Ctrl N=64 = 5.250`, confirming zero 1D-tube collapse.
4. **Evidence Ledger**: Stage 2 `SPACE` remains conservatively at **`3/4` (`14/28`)**.

---

## 2. Quantitative Summary Table (`n = 12` Paired Fresh ER Seeds per Cell)

| Arm | `N` | Exact Flat (`A01`) | Shape (`Comp / Int / Thin`) | `Bip` | `deg=4` | `rms_kappa` | `frac_flat` | `r3b` (`3c`) | MILP `min_lb` | `d_s_loc_15` | Post-Hoc `EXP-046 rw` |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`local_zsw_b8w_eta20`** | `48` | **`11/12` (`91.7%`)** | `7 / 4 / 0` (`7` classes) | `12/12` | `1.000` | `0.0052` | `99.5%` | `1.176` | `12` (`12/12`) | `1.766` | `5.833` |
| **`edge_reward_j0_ctrl`** | `48` | `0/12` (`0.0%`) | `0 / 0 / 0` | `0/12` | `1.000` | `0.0891` | `57.4%` | — | `4` (`5/12` 3c) | `1.316` | `4.167` |
| **`local_zsw_b8w_eta20`** | `64` | **`3/12` (`25.0%`)** | **`3 / 0 / 0`** (`3` classes) | `12/12` | `0.995` | `0.0630` | `91.4%` | `1.208` | **`10`** (`12/12`) | **`1.915`** | **`6.500`** |
| **`edge_reward_j0_ctrl`** | `64` | `0/12` (`0.0%`) | `0 / 0 / 0` | `0/12` | `1.000` | `0.0941` | `52.3%` | — | `4` (`8/12` 3c) | `1.569` | `5.250` |

---

## 3. Standalone Verification, Visuals & Next-Step Diagnosis (`EXP-050`)

- **Standalone `48/48` Verifier (`reports/verification/check_048.py`)**: `48/48` graphs independently verified against SciPy HiGHS LP, status-aware HiGHS MILP min-bisection, opposite-pair 2-manifold check, and `A01` Deck classification (`perfect = 14, spin_blind = 14, max_raw_diff = 1.388e-17, max_reagg = 0.000e+00, mismatches = 0`).
- **Role 6 Bit-Exact Replay & Visual Audit**: From-scratch replays of `N64_s3` (`diagonal-8-8-0`, ground hit `w6_g2`) and `N64_s11` (`torus-64-23-1`, ground hit `w4_g4`) reproduced `final_graphs.npz` bit-for-bit (`eq_A = True, eq_S = True`). `assets/exp048-n64-burgers-scaling.gif` (`727,074` B, `55` frames) and `visualizations/interactive/exp048_n64_burgers_scaling_live.html` are bit-exact against archived `N = 64, seed = 0` runs; Panel D clipping in `visualizations/figures/exp048_n64_burgers_scaling.png` is documented honestly above.
- **Root-Cause Diagnosis for `EXP-050`**: Role 6 identified why `2/9` non-crystallized `N = 64` runs (`s8`, `s9`) froze at `|E| = 129` (`frac_deg4 = 0.96875`, two non-adjacent degree-5 interstitial vertices at distance `3` and `5`) while `7/9` froze in clean `|E| = 128` bipartite dislocation states (`s2` at `gap = 3.75`). In **`EXP-050`**, we will: (i) fix `compute_reeb_1width` with strict unit tests (`C8xC8 == 8, C32[2K1] == 4`), full verifier coverage, and a Panel D clipping guard; (ii) eliminate the `|E| = 129` interstitial trap (slightly longer Phase-0 + higher `p_add_del` on hot reset pulses) AND lift `N = 64` crystallization past `50%` while cleanly testing **removing hard connectivity & soft valence-prior ablation** toward `SPACE: 4/4` / `LOCALITY: 3/4`.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play A04](https://sfrnw.github.io/project-emergence/astra/a04.html) |
[A04 report](../../research/astra/A04/REPORT.md) |
[More animations](../../research/astra/README.md)
