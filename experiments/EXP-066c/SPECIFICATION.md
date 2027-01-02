# EXP-066c Pre-Registered Specification — Beyond-`N=64` Self-Wiring Scaling (`N = 48, 64, 80`), Strictly-Local Exact Flat 2D Closure, and the Defect-Healing Memory-Erasure Wall

**Status**: FROZEN PRE-REGISTRATION (committed strictly before simulation code and primary data)  
**Stage**: Stage 3 (`LOCALITY`, currently `3/4`; explicit ledger ceiling for `EXP-066c` is `3/4` unless simultaneous exact closure + Phase-1 retention were unexpectedly achieved, which would refute `H100f`)  
**Companion Formal Theorem**: `mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean` (Lean 4.37.1, 7 kernel-verified theorems, zero `sorry`, zero custom axioms)  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([660663, 149])` (strictly disjoint from `EXP-066` `[66066, 131]`, `EXP-066b` `[660662, 137]`, and all development pilots `[990663, 7]`)

---

## 1. Research Questions

Directly resolving the open `LOCALITY 3/4 -> 4/4` conditions from `OPEN_QUESTIONS.md` (RQ03), `NEXT_SESSION.md` §3, and `reports/negative_results/adversarial_review_exp066b.md`:

1. **RQ1 (Beyond-`N=64` Scaling & Mesoscopic Metric Memory)**: Does `EXP-066b`'s continuous all-to-all $P_3(W)$ plaquette Phase 1 + cool strictly-local radius-$\le 3$ Phase 2 scale cleanly beyond `N = 64` to **`N = 80`** with strictly growing spatial extension (`dist_ratio_bip`), falling algebraic connectivity (`lambda2`), rising spectral dimension (`d_s_loc_15`), `> 4x`-chance Phase-1 edge retention, `100%` initial-$W_0$ memory, and strong mesoscopic metric correlation $\rho_S(D_{A_1}, D_A)$?
2. **RQ2 (Exact Defect-Free Closure Without Global Moves, Wolff, Tarjan, or Target-4)**: Starting from the identical Phase-1 binary sheets `(A1, S1)` grown from dense all-to-all $W_0 \in [0.4, 0.6]$, can 100% strictly-local radius-$\le 3$ Phase 2 (`L2 + L3 + LS` + single-spin heat-bath; zero global moves, zero Wolff, zero Tarjan/BFS, zero target-degree `4`) held at a single moderate constant temperature $T_{\text{hold}}$ close **exact defect-free (`rms_kappa == 0, sum_cong == 0`) closed flat 2D manifolds** at `N = 48` and `N = 64`?
3. **RQ3 (Simultaneous Closure + Memory vs. Defect-Healing Erasure Wall)**: On the exact same paired Phase-1 starts `(A1, S1)`, does waiting for exact flat-sheet closure under the memoryless strictly-local Phase-2 Hamiltonian preserve Phase-1 microscopic (`edge_retention`, `w0_on_A`) and mesoscopic geometric ($\rho_S(D_{A_1}, D_A)$) memory — or do the $O(10^3)$ accepted `LS` dislocation glides required to annihilate residual Phase-1 defects erase both microscopic and geometric memory down to near the random-bipartite floor?

---

## 2. Exact Protocol, Arms & Controls (Zero Hidden Coordinates, Zero Target-4, Zero Global Moves)

- **Paired Dense All-to-All Starts**: For each $N \in \{48, 64, 80\}$ and seed index $s \in \{0, \dots, 7\}$ (`24` paired starts), draw symmetric zero-diagonal $W_0$ with all $\binom{N}{2}$ entries i.i.d. $\mathrm{Uniform}(0.4, 0.6)$ and uniform random spins $S_0 \in \{-1, +1\}^N$.
- **Phase 1 (Continuous All-to-All $P_3(W)$ Plaquette Homotopy — identical to `EXP-066b`)**:
  - `af_plaq` (`J1 = -108.0, alpha1 = 14.0, eta1 = 4.0, beta1 = 45.0`)
  - `af_ablate_b0` (`J1 = -98.0, alpha1 = 14.0, eta1 = 4.0, beta1 = 0.0`)
  - `n_org = 140, n_ramp = 60, tau_org = 20.0, tau_hi = 350.0, lr0 = 0.012, polish_max = 250`.
  - Produces exact binary `(A1, S1)` shared identically between the paired `cool` and `heal` arms.
- **Phase 2 (100% Strictly-Local Radius-$\le 3$ Hamiltonian — zero global moves, zero Tarjan/BFS, zero Wolff, zero target-degree `4`)**:
  - Constant parameters across all arms: `J2 = -28.0, alpha = 4.0, gamma = 10.0, eta = 2.0` ($r = |J_2|/\alpha = 7.0$, uniquely maximizing the Lean-verified single-edge stability gap $\min(8\alpha - |J_2|, |J_2| - 6\alpha) = \alpha = 4.0$).
  - Exact early-abort local ORC evaluation (preserves exact Metropolis detailed balance; verified against brute-force all-728-graph $N = 5$ Boltzmann distribution and against `EXP-066`'s unaccelerated kernel).
  - **Four Experimental Arms (`80` Total Runs)**:
    1. `af_plaq_cool` (`N = 48, 64, 80`, `n = 8` each = `24` runs): `EXP-066b`'s 3-stage cool strictly-local polish scaled linearly with $N$: `(T=0.14, round(3500*N/48), p2=0.12, p3=0.28) -> (T=0.09, round(4000*N/48), p2=0.08, p3=0.22) -> (T=0.04, round(3500*N/48), p2=0.04, p3=0.12)`, `spin_picks = 4`.
    2. `af_ablate_b0_cool` (`N = 48, 64, 80`, `n = 8` each = `24` runs): Paired $\beta_1 = 0$ Phase-1 start + identical cool Phase-2 polish.
    3. `af_plaq_heal` (`N = 48, 64`, `n = 8` each = `16` runs): Starts from the identical `(A1, S1)` of `af_plaq`, runs constant-$T$ strictly-local Phase 2 (`spin_picks = 1, p_2hop = 0.002, p_3hop = 0.020`) at `T_hold = 0.32` up to `6,000,000` steps (`N = 48`) and `T_hold = 0.38` up to `10,000,000` steps (`N = 64`), stopping immediately upon verified exact flat 2D manifold closure (`sum_cong == 0`, exact from-scratch `sum_k2 < 1e-10`, and `classify_flat_surface_strict(A) == True`).
    4. `af_ablate_b0_heal` (`N = 48, 64`, `n = 8` each = `16` runs): Paired $\beta_1 = 0$ Phase-1 start under the identical constant-$T$ strictly-local healing schedule.

---

## 3. Dependent Variables & Null Comparators

For every run we record both Phase-1 (`A1`) and terminal (`A`) graphs and compute:
- **Exact topology & curvature**: `is_connected`, `is_bipartite`, `abs_mag`, `m_edges`, `frac_d4`, `triangles`, `squares`, `sum_cong`, exact from-scratch `rms_kappa`, `frac_flat_edges`, `node_connectivity`, `perfect_flat_surface` (`classify_flat_surface_strict` + `A01` surface class `a01_key` + orientability `T2`/`K2`), `closed_step`, `acc_add`, `acc_del`, `acc_ls`.
- **Spatial locality & 2D geometry vs. degree-matched nulls**: `mean_dist`, `diam`, `lambda2`, `spec_cut_lb`, `d_s_loc_15`, `reeb_1width`, compared against `SHUF_REPS = 10` bipartite-preserving degree-matched shuffled webs (`dist_ratio_bip`, `lambda2_bip_shuf`) and general degree-matched shuffled webs (`dist_ratio_gen`, `lambda2_gen_shuf`).
- **Microscopic & mesoscopic Phase-1 memory**:
  - `edge_retention = |E(A1) \cap E(A)| / |E(A)|` (random bipartite chance $= 8 / N$: `16.67%` at `N=48`, `12.50%` at `N=64`, `10.00%` at `N=80`), verified against Lean Theorem #26 step bound `inter_edges >= m1 - acc_del - 2 * acc_ls`;
  - `w0_on_A_mean` vs `w0_off_A_mean` + one-sided Welch $t$-test `w0_welch_p`;
  - **Mesoscopic metric correlation**: Spearman rank correlation `rho_S_D1_D2` across all $\binom{N}{2}$ unordered pairs between shortest-path distance matrices $D_{A_1}$ and $D_A$;
  - **Local-edge Phase-1 proximity**: `mean_dA1_of_A_edges` (mean graph distance in `A1` between endpoints of terminal edges `e in E(A)`) vs `odd_null_dA1` (mean graph distance in `A1` across all opposite-spin pairs).

---

## 4. Pre-Registered Hypotheses, Prospective Power & Falsification Criteria

### `H100d` — Beyond-`N=64` Sub-Expander Scaling & Mesoscopic Metric Memory (`N = 48, 64, 80`)
Prospective power on `n = 8`/size (`24` paired starts): `> 98%` for all paired sign tests (`>= 20/24`, exact one-sided `p = 0.00077 < 0.01`) given disjoint-pilot effect sizes (`p1_drB` gap `> 5 SD`, `edge_retention` gap `+15..18%`, `rho_S` gap `+0.17..0.26`). **PASS iff ALL 8 sub-checks hold**:
1. `af_plaq_cool` Phase 1 collapses `24/24` to exact binary (`max_nonbin <= 1e-9`), connected, bipartite, triangle-free, `|M(S1)| == 0` graphs, with `p1_dist_ratio_bip` strictly increasing `N=48 < N=64 < N=80` (`>= 1.12` at `N = 80`) and beating `af_ablate_b0_cool` `24/24` on `p1_dist_ratio_bip`, `p1_squares`, and `p1_rms_kappa`.
2. `af_plaq_cool` Phase 2 preserves `24/24` connectivity, bipartiteness, `triangles == 0`, and `node_connectivity >= 3` with zero Tarjan/BFS calls.
3. Strict 2D spatial scaling across `N = 48 -> 64 -> 80`: `dist_ratio_bip` strictly increasing `48 < 64 < 80` (`>= 1.16` at `N = 80`), `mean_dist` strictly increasing, `lambda2` strictly decreasing `48 > 64 > 80`, beating both `bip_shuf` and `gen_shuf` on `24/24` runs on `mean_dist`, `diam`, and `lambda2`.
4. Anti-tube / intrinsic 2D geometry at `N = 80`: `d_s_loc_15.mean >= 1.88` and `reeb_1width.mean >= 5.75`, with `frac_d4.mean >= 0.85` and `rms_kappa.mean <= 0.16`.
5. Microscopic Phase-1 edge retention at `N = 80`: `edge_retention.mean >= 0.42` (`>= 4.2x` random bipartite chance `0.10`), with `8/8` individual `N = 80` runs `>= 0.30`.
6. Initial $W_0$ weight memory survival: `24/24` `af_plaq_cool` runs have `w0_welch_p < 0.05` individually, and pooled `w0_on_A_mean >= 0.520` at each size `N = 48, 64, 80`.
7. Mesoscopic geometric memory survival: `af_plaq_cool` achieves `rho_S_D1_D2.mean >= 0.30` at each size `N = 48, 64, 80`, with `24/24` runs having `mean_dA1_of_A_edges < odd_null_dA1`.
8. Causal advantage of $P_3(W)$ plaquette Phase 1 over `af_ablate_b0_cool`: `af_plaq_cool` beats `af_ablate_b0_cool` on `edge_retention` in `>= 20/24` paired runs (`p < 0.01`) AND on `rho_S_D1_D2` in `>= 20/24` paired runs (`p < 0.01`).

### `H100e` — First All-to-All Strictly-Local Zero-Target-4 Exact Flat 2D Sheet Closure (`N = 48, 64`)
Prospective power: `97.3%` for `>= 4/8` closures at `N = 48` (at `p_48 >= 0.75`) and `96.8%` for `>= 1/8` closure at `N = 64` (at `p_64 >= 0.35`). **PASS iff ALL 4 sub-checks hold**:
1. `16/16` `af_plaq_heal` runs preserve connectivity, bipartiteness, and `triangles == 0` with zero global moves, zero Wolff, zero Tarjan/BFS, and zero target-degree `4`.
2. At `N = 48` (`T_hold = 0.32`, `<= 6M` steps): `>= 4/8` (`>= 50%`) `af_plaq_heal` runs close into exact verified flat 2D manifolds (`perfect_flat_surface == True`).
3. At `N = 64` (`T_hold = 0.38`, `<= 10M` steps): `>= 1/8` `af_plaq_heal` run closes into an exact verified flat 2D manifold (`perfect_flat_surface == True`).
4. Every closed flat manifold across both sizes satisfies exact `frac_d4 == 1.0`, `rms_kappa == 0.0`, `sum_cong == 0`, `triangles == 0`, `squares == N`, `node_connectivity == 4`, and a certified `A01` torus or Klein-bottle classification.
*(Secondary pre-registered diagnostic without pass/fail gate: paired comparison of `af_plaq_heal` vs `af_ablate_b0_heal` closure counts and closure times via exact sign/McNemar test.)*

### `H100f` — The Strictly-Local Defect-Healing Memory-Erasure Wall (`af_plaq_cool` vs `af_plaq_heal`)
Prospective power: `> 99%` on `n = 16` paired `(N = 48, 64)` starts (`>= 15/16` paired drops, exact one-sided sign test `p = 2.59e-4 < 0.001`). **PASS iff ALL 4 sub-checks hold** (falsified immediately if closed flat sheets retain high Phase-1 memory!):
1. Microscopic edge-retention collapse: `af_plaq_heal` has strictly lower `edge_retention` than paired `af_plaq_cool` on `>= 15/16` runs (`p < 0.001`), with mean drop `>= 20.0` percentage points at BOTH `N = 48` and `N = 64`.
2. Mesoscopic metric-memory collapse: `af_plaq_heal` has strictly lower `rho_S_D1_D2` than paired `af_plaq_cool` on `>= 15/16` runs (`p < 0.001`), with mean drop `>= 0.20` at BOTH `N = 48` and `N = 64`.
3. Initial $W_0$ memory erosion: `af_plaq_heal` has strictly lower `w0_on_A_mean` than paired `af_plaq_cool` on `>= 14/16` runs (`p < 0.003`).
4. Erasure floor on exact closed flat sheets: across all `af_plaq_heal` runs that achieve `perfect_flat_surface == True` (`N = 48` and `N = 64` evaluated separately wherever `count >= 1`), mean `edge_retention <= 1.5 * (8 / N)` (`<= 25.0%` at `N = 48`, `<= 18.75%` at `N = 64`) AND mean `rho_S_D1_D2 <= 0.15`.

---

## 5. Compute & Archive Budgets and Honest Scope

- **Wall-clock budget**: `<= 1500 s` (`25 min`) using `MAX_WORKERS = 4` (keeps CPU well below 75%).
- **Archive budget**: `<= 15 MB` total across `results/EXP-066c/` and figures.
- **Zero-drift & independent verification**: Every run verifies from-scratch `sum_k2` and `sum_cong` against incremental state (`tol = 1e-8`), verifies the Lean 4 retention step-bound algebraically, and is independently checked by a standalone comparator `reports/verification/check_066c.py` (exact HiGHS LP curvature spot-checks, independent `A01` + 2-manifold + `rho_S` recomputation on all `80/80` runs, and `2/2` bit-exact from-scratch trajectory replays).
- **Honest Stage-3 Governance**: Even if `H100d`, `H100e`, and `H100f` all pass, Stage 3 `LOCALITY` remains honestly at **`3/4`** (`18/28`), because `H100f` proves that memoryless strictly-local thermal healing erases Phase-1 memory upon exact closure — cleanly establishing the exact quantitative obstruction that must be overcome for `LOCALITY 4/4` (`settled`).
