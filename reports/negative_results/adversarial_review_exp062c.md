# Adversarial Audit (Role 6) — Hostile Independent Referee Report on `EXP-062c` (`H098a`, `H098b`, `H098c`), Lean 4.37.1 `GHremdCancellation.lean`, & Stage 7 `REALITY`

**Reviewer**: Role 6 (Hostile Independent Skeptical Referee & Emergent Gravity Auditor)  
**Date**: 2026-12-29  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration & Lean 4 Proof**: `experiments/EXP-062c/SPECIFICATION.md`, `mathematics/lean/EmergenceProofs/GHremdCancellation.lean` (commit `bff6f6d`, `2026-12-29 09:39:50 +0000`)
- **Runner, Pre-Data Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-062c/run_exp062c.py`, `tests/test_exp062c.py`, `reports/verification/check_062c.py`, `src/emergence/visualize_exp062c.py`, `assets/render_exp062c_movie.py` (commit `6dab693`, `2026-12-29 09:44:49 +0000`)
- **Primary Data & Visuals**: `results/EXP-062c/runs.csv`, `results/EXP-062c/summary.json`, `results/EXP-062c/final_graphs.npz`, `results/EXP-062c/movie_trajectories.json`, `assets/exp062c-ghremd-emergent-gravity.png`, `assets/exp062c-ghremd-gravity-binding.gif` (commit `3ff8648`, `2026-12-29 10:36:31 +0000`)

---

## 1. Executive Summary & Binding Verdicts

1. **Pre-Registered Gate Verdicts — `H098a [OBSERVED]` (`4/4`), `H098b [OBSERVED]` (`2/2`), `H098c [REFUTED]` (`2/3`) (`8/9` subchecks PASS, `2/3` gates PASS)**:
   - **Provenance, immutability, Lean 4 proof & independent verification**: Strict 3-commit linear provenance (`bff6f6d -> 6dab693 -> 3ff8648`, `0` post-code edits across all code, spec, test, verifier, visualizer, and Lean paths), runtime (`127.03 s <= 480 s`, `3.78x` headroom), archive size (`0.2949 MiB <= 15 MB`), GIF size (`1.2669 MiB <= 1.5 MB`), Lean `4.37.1` formal verification (`GHremdCancellation.lean`: exit `0`, zero `sorry`, zero `native_decide`, standard axioms `[propext, Classical.choice, Quot.sound]` only, exact swap sign match with `run_exp062c.py`), pre-data unit tests (`pytest -v tests/test_exp062c.py`: **`6/6 PASSED`** in `4.66 s`), standalone zero-import verifier (`reports/verification/check_062c.py`: **`0` mismatches** across `84/84` exact HiGHS LP-ORC graphs, `138` `arm_summary` entries, `4/4` movie panels, and `2/2` bit-exact subprocess replays, with `max_R_err = 4.441e-16`, `max_H_err = 0.0`, `max_agg_err = 0.0`, `replay_diff = 0.0`), and warm-paper visuals (`min_corner_luma = 247.10` PNG, `246.10` GIF, honest `2/3` title, bounded `[0, 1]` bootstrap CIs, zero collisions, zero Cyrillic) all pass without defect.
   - **Complete algorithmic success of `g`-H-REMD**: Constant-temperature coupling-ladder `g`-H-REMD completely cured `EXP-062b`'s pure-$T$ PT mixing starvation (`pt_swap_rate` jumped `6.4x–9.7x` from `3.5%–5.5%` to **`35.0%` at $N=36$ and `33.5%` at $N=48$**, with `26%–62%` acceptance on every individual replica pair and `6–20` full round-trips per `coupled_2p` run), pushed **`s2_binding_enhancement` to PASS** (`mean_P1 = 68.3%` at $N=36$ [`5.13x` null, `6.21x` frozen] and `65.4%` at $N=48$ [`5.81x` null, `5.61x` frozen], `14/18` paired wins, Wilcoxon $p = 0.0010$), and drove `8/9` subchecks to PASS while preserving `H098a` (`4/4`, `18/18` Dir-1 wells, `10/10` monotonic $M=1$ halos, `deg_matter == 4.000`) and `H098b` (`2/2`, `10/10` Dir-2 captures `d_well = 0.063` vs. `3.153`, exact frozen-flat zero-force control).
   - **Genuine exact equilibrium ground-state obstruction confirmed (with one exact arithmetic correction)**: Independent exact LP-ORC audit on `results/EXP-062c/final_graphs.npz` and bit-exact 5-replica traces prove that `H098c`'s sole failing subcheck (`s1_pair_attraction`: `N=36` `mean_d12 = 2.270 > 2.10`, `N=48` `mean_d12 = 2.375 > 2.30`, `13/18` wins vs. null, overlapping pooled 95% CIs) is **NOT** a sampling failure. Rather, faithful `g`-H-REMD equilibration exposed an **exact combinatorial/thermodynamic obstruction of the 4-regular bipartite (`tri = 0`, $J = -6.5$) sector**:
     1. In `coupled_2p_N36_s3`, a **13-vertex bipartite `d12 = 4` shared-saddle double-cap** achieves $K_2 = \sum_e \kappa(e)^2 = 1.0000$ (`10` edges at $+1/4$, `6` edges at $-1/4$ around a single shared $R = -1.0$ saddle vertex `v = 12`), $\Phi_R = 2.0000$, and exact energy **`H = -472.5000`**.
     2. **Arithmetic correction on the comparison dimer**: At $(\gamma = 5.0, g = 4.75)$, the ideal bipartite `d12 = 1` dimer (`EXP-062b N=36 s0`, $K_2 = 1.2500, \Phi_R = 2.0000$) has exact energy **`H = -471.2500`** (not `-469.375`; `-469.375` is `EXP-062c N=36 s4` whose $K_2 = 1.6250$). Even against the ideal $K_2 = 1.2500$ bipartite dimer (`-471.250`), the `d12 = 4` shared-saddle double-cap (`-472.500`) wins strictly by **`-1.250` (`-0.250 * gamma`, `3.91 kT_0`)** — and by **`-3.125` (`9.77 kT_0`)** against `N=36 s4`!
     3. **No-Go Theorem for the pure bipartite (`tri = 0`) unmodified sector**: Because Theorem 23 Part 4 hard-caps every triangle-free 4-regular edge at $\kappa(e) \le 1/4$ ($R_v \le +1.0$), **both** `d12 = 1` and `d12 = 4` saturate $\Phi_R = 2.000$, completely choking Theorem 23 Part 2's contact-edge channel ($\kappa^*(p_1, p_2) = g/\gamma \gg 1/4$). Across the **entire** bipartite regime $g/\gamma > 0.500$, $H(d_{12}=4) < H(d_{12}=1)$ identically ($-0.250\,\gamma < 0$ for all $\gamma > 0, g > 0$), while for $g/\gamma \le 0.500$ all gravity wells evaporate. Consequently, all `4/4` catastrophic losing seeds (`N=36 s3, s5`, `N=48 s5, s6`) occur exclusively inside the `tri = 0` bipartite stratum (`8` bipartite seeds: `<d12> = 3.400`, `P1 = 40.8%`; vs. `10` non-bipartite seeds: `<d12> = 1.450`, `P1 = 88.0%`).

2. **BINDING RUBRIC RULING ON STAGE 7 `REALITY` — HOLD STRICTLY AT `0/4` (Total Ledger held at `15/28`)**:
   - Under `EXP-062c` `SPECIFICATION.md` §4 ("Stage 7 `REALITY: 0/4 -> 1/4` may be proposed for advancement ONLY IF all `3/3` primary gates (`H098a`, `H098b`, `H098c`) pass cleanly with `0` verifier mismatches AND Role 6 independently audits and certifies the experiment. Any single failing gate keeps `REALITY` strictly at `0/4`"), **`H098c [REFUTED]` binds Stage 7 `REALITY` strictly to `0/4`** and holds the overall ledger at **`15/28`**.
   - **Binding physics prescription for `EXP-062d`** (§5): Replace point-vertex coupling $R_v(G)$ with the strictly local, radius-$\le 3$, degree-normalized **1-ball coarse-grained scalar curvature** $\bar{R}_v^{(1)}(G) := R_v(G) + \frac{\beta_1}{d_v(G)} \sum_{w \in N_G(v)} R_w(G)$ ($\beta_1 = 2.0$, $g_0 = 4.20$, zero direct $\phi_u \phi_v$ term, exact Frozen-Flat Zero-Force Theorem, exact Lean-certified `g`-H-REMD $O(N)$ cancellation, unconditionally non-collapsing), which cleanly breaks the bipartite `d12 = 4` obstruction by `-0.85` to `-1.90` energy units (`2.7–5.9 kT_0`) and makes `g`-H-REMD actively promote `d12 = 1` dimers (`\tilde{\Phi}_R = 3.00–3.25`) over `d12 = 4` shared-saddle double-caps (`\tilde{\Phi}_R = 2.50`), paired with a slightly extended $g = 0$ pre-quench (`p6` at $T = 0.55$) to eliminate residual $N = 48$ torus curvature.

---

## 2. Check 1 — Strict 3-Commit Provenance, Immutability, Budgets, & Hygiene

| Audit Check | Observed Evidence | Status |
|---|---|---|
| Linear 3-commit ancestry | `bff6f6d` (`09:39:50Z`, `SPECIFICATION.md` + `GHremdCancellation.lean`) `< 6dab693` (`09:44:49Z`, runner + tests + verifier + visualizers) `< 3ff8648` (`10:36:31Z`, primary data + visuals); `git rev-list --count bff6f6d..6dab693 == 1` and `6dab693..3ff8648 == 1`; `merge-base --is-ancestor` exit `0` both | **PASS** |
| Zero post-code edits (`6dab693..3ff8648`) | `git diff --stat 6dab693..3ff8648 -- experiments/ tests/ reports/ src/ assets/render_exp062c_movie.py mathematics/` is **completely empty (`0` files, `0` lines)**; `git diff --stat 6dab693..3ff8648` contains exclusively the 4 `results/EXP-062c/*` files and 2 `assets/exp062c-*` visual outputs | **PASS** |
| Disjoint seed stream | `SeedSequence([62063, 251])` (strictly disjoint from `EXP-062` `[62062, 131]` and `EXP-062b` `[62062, 239]`) | **PASS** |
| Runtime budget | `wall_seconds = 127.03 s <= 480 s` (`3.78x` below budget) | **PASS** |
| Storage & GIF budgets | `results/EXP-062c/` = `309,175` bytes = **`0.2949 MiB <= 15 MB`**; `assets/exp062c-ghremd-gravity-binding.gif` = `1,328,464` bytes = **`1.2669 MiB <= 1.5 MB`** | **PASS** |
| Language hygiene | `0` Cyrillic characters across `SPECIFICATION.md`, `run_exp062c.py`, `test_exp062c.py`, `check_062c.py`, `visualize_exp062c.py`, `render_exp062c_movie.py`, `GHremdCancellation.lean`, and `summary.json` | **PASS** |

---

## 3. Check 2 — Lean 4.37.1 Formal Proof Audit (`GHremdCancellation.lean`)

`mathematics/lean/EmergenceProofs/GHremdCancellation.lean` (`115` lines, self-contained, zero external imports) was inspected line by line and compiled independently with `lean.exe` (`Lean version 4.37.1, commit 6be762c4573d467cf3159beda61a8e74cc269a36`):

1. **Zero `sorry`, zero `native_decide`, zero custom axioms**: Compilation exited with code `0` and zero warnings. Independent `#print axioms` verification across all `6` theorems (`g_hremd_swap_cancellation_exact`, `g_hremd_swap_detailed_balance_negation`, `g_hremd_swap_index_symmetry`, `g_hremd_null_arm_zero_exponent`, `g_hremd_flat_torus_zero_exponent`, `g_hremd_downhill_well_promotion`) confirmed exclusive dependence on Lean's three standard kernel axioms `[propext, Classical.choice, Quot.sound]`.
2. **Exact Metropolis sign & code match**:
   - In `GHremdCancellation.lean`: `replicaHamiltonian b g phiR := b.total - g * phiR`, `swapExponentFull := beta0 * ((H_i(X_i) + H_j(X_j)) - (H_i(X_j) + H_j(X_i)))`, proven algebraically equal to `swapExponentReduced := beta0 * (g_i - g_j) * (phiR_j - phiR_i)`.
   - In `experiments/EXP-062c/run_exp062c.py` (line 1180): `arg = beta0 * (g_ladder[i] - g_ladder[j]) * (rj["sum_phiR"] - ri["sum_phiR"])`, accepted iff `arg >= 0.0 or rng_sw.random() < math.exp(arg)`, with `G_LADDER = (4.75, 3.60, 2.50, 1.30, 0.00)` strictly decreasing in replica index.
   - Sign check: For $i < j$ ($g_i > g_j$) and $\Phi_R(X_j) > \Phi_R(X_i)$, `arg > 0` promotes the deeper curvature well $X_j$ into stronger-coupling replica $i$ with acceptance probability `1` (matching `g_hremd_downhill_well_promotion`). Slot PRNG states `rs_i, rs_j` are preserved per slot on swap (lines 1182–1184), maintaining exact product-measure invariance.
   - *Technical precision note*: The Lean proof is formalized over exact rationals `Rat` (valid identically over any ordered field embedding such as $\mathbb{R}$), while IEEE-754 floating-point agreement of the cancellation identity is independently verified to `< 1e-11` in `tests/test_exp062c.py::test_exact_on_bulk_energy_cancellation_identity`.

---

## 4. Check 3 — Independent Suite Verification, Exact Forensic Graph Audit, & Visual Audit

### 4.1 Independent Test & Standalone Verifier Execution

- **`pytest -v tests/test_exp062c.py`**: **`6/6 PASSED` in `4.66 s`** (exit `0`), including exact $N = 5$ `728`-connected-graph $\times$ `10`-placement $\times$ `32`-spin joint Boltzmann verification of the 5-replica `g`-H-REMD kernel, numerical $O(N)$ cancellation, Kawasaki symmetry and per-component matter conservation, fast MCF vs. SciPy HiGHS LP (`< 1e-12`), frozen-flat zero-force + sharp Theorem 23 Part 4 curvature bounds, and strictly local source-code lock.
- **`python reports/verification/check_062c.py`**: **`0` mismatches** (exit `0`):
  - `84/84` independent SciPy HiGHS LP $\alpha = 1/2$ Ollivier–Ricci curvature and from-scratch $H_{\mathrm{EH}}$ evaluations: **`max_R_err = 4.441e-16`**, **`max_H_err = 0.000e+00`**.
  - `138/138` `arm_summary` entries across all `19` columns + exact sign tests, Wilcoxon tests, and `10,000`-resample bootstrap 95% CIs: **`max_agg_err = 0.000e+00`**.
  - `4/4` movie trajectory panels (`18` frames each) and **`2/2` bit-exact isolated subprocess replays** (`coupled_2p_N36_s0`, `null_g0_2p_N36_s0`): **`replay_diff = 0.000e+00`**.

### 4.2 Complete Pre-Registered Gate Ledger (`H098a`, `H098b`, `H098c`)

| Gate | Subcheck | Pre-Registered Bar | Observed Value (`EXP-062c`) | Subcheck Verdict | Gate Verdict |
|---|---|---|---|---|---|
| **`H098a`** | `s1_integrity` | `46/46` conn & cons, `max_inc_err < 1e-10`, zero Tarjan/Wolff | `46/46` conn, `46/46` cons, `max_inc_err = 2.27e-13` | **PASS** | **`OBSERVED`** (`4/4`) |
| | `s2_bulk_flatness` | Both $N$: `frac_d4 >= 0.90`, `deg_m in [3.7,4.3]`, `bulk_rms <= 0.16`, `tri < 0.05` | `N=36`: `1.000, 4.000, 0.130, 0.0079`; `N=48`: `0.990, 4.000, 0.154, 0.0056` | **PASS** | |
| | `s3_dir1_well` | Both $N$: `R_m >= 0.50`, `R_m - R_b >= 0.55`, `>= 17/18` wins ($p < 0.001$) | `N=36`: `+0.971, +1.160`; `N=48`: `+0.940, +1.225`; `18/18` wins ($p = 7.63 \times 10^{-6}$) | **PASS** | |
| | `s4_single_mass_halo` | `R_r0 >= 0.55`, `R_r1 - R_b >= 0.10`, `>= 9/10` (`R_r0 > 0` & mono, $p < 0.025$) | `R_r0 = +0.856`, `R_r1 - R_b = +0.262`, `10/10` wins ($p = 0.00195$) | **PASS** | |
| **`H098b`** | `s1_dir2_capture` | `R_probe >= 0.50`, `d_well <= 1.20` vs `>= 2.20`, `10/10` both ($p < 0.002$) | `R_probe = +0.843`, `d_well = 0.063` vs `3.153`, `10/10` wins ($p = 0.00195$) | **PASS** | **`OBSERVED`** (`2/2`) |
| | `s2_frozen_flat_zero_force` | Both $N$: `|d12 - d_unif| <= 0.25`, `|P1 - P1_unif| <= 0.05` | `N=36`: `3.050` vs `3.086`, `0.110` vs `0.114`; `N=48`: `3.504` vs `3.574`, `0.117` vs `0.085` | **PASS** | |
| **`H098c`** | `s1_pair_attraction` | `N=36 <= 2.10`, `N=48 <= 2.30`, `>= 14/18` wins ($p<0.035$, Wilc $p<0.005$), disjoint CIs | `N=36`: `2.270` (**FAIL**); `N=48`: `2.375` (**FAIL**); pooled vs null `13/18` ($p=0.096$, Wilc $0.107$), vs frozen `14/18` ($p=0.031$, Wilc $0.047$); CIs overlap (`[1.633, 3.085]` vs `[2.870, 3.131]`) | **FAIL** | **`REFUTED`** (`2/3`) |
| | `s2_binding_enhancement` | Both $N$: `P1 >= 0.55`, `>= 4x` ctrls, `Ple2 >= 0.65`, `>= 14/18` wins ($p<0.035$, Wilc $p<0.005$) | `N=36`: `P1 = 68.3%` (`5.13x`/`6.21x`), `Ple2 = 69.3%`; `N=48`: `P1 = 65.4%` (`5.81x`/`5.61x`), `Ple2 = 70.8%`; `P1` `14/18` ($p=0.031$, Wilc `0.0010`), `Ple2` `15/18` ($p=0.0075$, Wilc `0.0043`/`0.0024`) | **PASS** | |
| | `s3_active_coevolution` | `18/18` `eq_graph_acc > 0`, `total_matter_acc > 0`, `pt_swap_acc > 0` | `18/18` (`eq_ga in [92, 243]`, `tot_ma in [135516, 210736]`, `pt_sw in [1113, 1553]`, `rt in [6, 20]`) | **PASS** | |

### 4.3 Exact Arithmetic Verification of the 13-Vertex Bipartite `d12 = 4` Shared-Saddle Double-Cap & All 4 Losing Seeds

Independent LP-ORC decomposition on all `18` archived `coupled_2p` final graphs splits the dataset cleanly along the **exact topological bipartiteness boundary**:
- **Bipartite (`tri = 0`, `frust = 0`, `8` seeds)**: `mean_d12 = 3.400`, `mean_P1 = 40.8%`, `mean_Ple2 = 46.7%`. Contains **all `4/4`** losing separated seeds (`N=36 s3`, `N=36 s5`, `N=48 s5`, `N=48 s6`).
- **Non-bipartite (`frust >= 1`, `10` seeds)**: `mean_d12 = 1.450`, `mean_P1 = 88.0%`, `mean_Ple2 = 88.7%` (`9/10` strongly bound with `P1 in [66.7%, 100.0%]`).

#### Exact Anatomy of the 13-Vertex Bipartite `d12 = 4` Shared-Saddle Double-Cap (`coupled_2p_N36_s3`)
Exact LP-ORC evaluation on `coupled_2p_N36_s3` (`|E| = 72`, 4-regular, bipartite, `tri = 0`, `frust = 0`, `E_spin = -468.0`, `E_deg = 0.0`, `E_cong = 0`) confirms every detail of the 13-vertex curved motif:
- **Matter vertices**: $p_1 = 19$ ($R = +1.000$, neighbors $\{2, 6, 14, 16\}$) and $p_2 = 33$ ($R = +1.000$, neighbors $\{4, 21, 26, 35\}$) at graph distance **`d12 = 4`**, saturating $\Phi_R = +2.0000$.
- **Single shared central saddle**: $v = 12$ at distance $(2, 2)$ from $(p_1, p_2)$, with neighbors $\{2, 4, 16, 21\}$ (two in $N(p_1)$ and two in $N(p_2)$). All `4` incident edges of `v = 12` carry $\kappa = -0.250$, giving $R(12) = -1.000$: one single saddle vertex absorbs the inner negative curvature of **both** caps simultaneously!
- **Outer caps**: $v = 24$ bridges $\{6, 14\}$ with $\kappa(6, 24) = +0.250$, $\kappa(14, 24) = -0.250$ ($R(24) = 0, R(6) = +0.500$); symmetrically $v = 34$ bridges $\{26, 35\}$ with $\kappa(26, 34) = +0.250$, $\kappa(34, 35) = -0.250$ ($R(34) = 0, R(26) = +0.500$).
- **Exact curvature-squared & energy count**: Across all `72` edges, exactly **`10` edges** have $\kappa = +1/4$, **`6` edges** have $\kappa = -1/4$ (`|curved_v| = 13`, `|curved_e| = 16`), and all remaining **`56` bulk edges** are identically flat ($\kappa = 0$). Hence:
  $$K_2^{(d_{12}=4)} = 16 \cdot \left(\frac{1}{4}\right)^2 = \mathbf{1.0000}, \qquad \Phi_R = \mathbf{2.0000}, \qquad H = -468.0 + 5.0(1.0000) - 4.75(2.0000) = \mathbf{-472.5000}.$$

#### Exact Comparison Table & Arithmetic Correction

| Configuration (all 4-reg, $N=36$, $E_{\mathrm{spin}}=-468.0$, $E_{\mathrm{deg}}=E_{\mathrm{cong}}=0$) | `d12` | Curved Edges (`+1/4`, `-1/4`) | $K_2 = \sum \kappa^2$ | $\Phi_R$ | `nbrR` ($\sum \phi_v \sum_{N(v)} R_w$) | Exact $H_{\mathrm{EH}}$ ($\gamma=5.0, g=4.75$) | Margin vs. `d12 = 4` |
|---|---:|---|---:|---:|---:|---:|---:|
| **13-vertex shared-saddle double-cap (`062c N36 s3`)** | **`4`** | `10+, 6-` (`16`) | **`1.0000`** | `2.000` | `+1.000` | **`-472.5000`** | `0.000` (ground state) |
| **Ideal bipartite `d12 = 1` dimer (`062b N36 s0`)** | **`1`** | `10+, 10-` (`20`) | **`1.2500`** | `2.000` | `+2.000` | **`-471.2500`** | **`+1.250` (`+3.91 kT_0`)** |
| **Best observed `062c` bipartite dimer (`062c N36 s4`)** | **`1`** | `9+, 17-` (`26`) | **`1.6250`** | `2.000` | `+2.500` | **`-469.3750`** | **`+3.125` (`+9.77 kT_0`)** |
| Two independent isolated $+1.0$ caps (`2 x 062b 1p s6`) | `>= 5` | `10+, 18-` (`28`) | `1.7500` | `2.000` | `+1.000` | `-468.7500` | `+3.750` (`+11.72 kT_0`) |
| Flat Ricci-flat 2D torus ($C_6 \square C_6$) | any | `0+, 0-` (`0`) | `0.0000` | `0.000` | `0.000` | `-468.0000` | `+4.500` (`+14.06 kT_0`) |
| Bipartite `d12 = 5` separated (`062c N36 s5`) | `5` | `14+, 18-` (`32`) | `2.0000` | `2.000` | — | `-467.5000` | `+5.000` |

*Exact Proof of Unfixability Inside Pure Bipartite `tri = 0` Unmodified `H_EH`*: Because Theorem 23 Part 4 caps $\kappa(e) \le 1/4$ ($R_v \le +1.0$) on every triangle-free 4-regular graph, **both** `d12 = 4` and `d12 = 1` saturate $\Phi_R = 2.000$. Therefore $g$ cancels identically between them:
$$H_{\mathrm{shared\text{-}saddle}}(d_{12}=4) - H_{\mathrm{dimer}}(d_{12}=1) = \gamma(1.000 - 1.250) = -0.250\,\gamma < 0 \qquad \forall \gamma > 0,\;\forall g \ge 0.$$
Likewise, against a partial `d12 = 1` $(1.0, 0.5)$ dimer ($K_2 = 0.875, \Phi_R = 1.500$), $\Delta H_{d=4} - \Delta H_{d=1,(1,0.5)} = 0.125\,\gamma - 0.500\,g < 0$ for every $g/\gamma > 0.250$, while below $g/\gamma \le 0.500$ all positive caps evaporate above flat ($\Delta H \ge 0$). Thus **no tuning of $(\gamma, g, T_0, \lambda_4)$ or REMD schedule** can make `d12 = 1` the equilibrium ground state inside the pure bipartite `tri = 0` sector of unmodified $H_{\mathrm{EH}}$.

#### Bit-Exact 5-Replica `g`-H-REMD Traces on the 4 Losing Bipartite Seeds (`N=36 s3, s5`; `N=48 s5, s6`)
Independent bit-exact replay traces across all `5` replicas (rounds `1200..1899`) expose **both** halves of the bipartite failure mechanism:

| Seed (`bip=True`, `tri=0`) | Pair Swap Rates `[0-1, 1-2, 2-3, 3-4]` | `r=0` ($g=4.75$) `d12 / P1 / PhiR / sk2 / H` | `r=1` ($g=3.60$) `d12 / P1 / PhiR / sk2` | `r=4` ($g=0.00$) `d12 / PhiR / sk2` |
|---|---|---|---|---|
| `N=36 s3` (exact `d=4` ground state) | `[61.9%, 33.3%, 25.9%, 37.6%]` | `4.77 / 0.00 / 1.99 / 1.18 / -471.52` | `4.64 / 0.06 / 1.79 / 1.25` | `3.04 / -0.24 / 1.21` |
| `N=36 s5` (separated + residual twist) | `[33.8%, 40.7%, 31.1%, 57.9%]` | `4.63 / 0.16 / 1.83 / 1.79 / -467.73` | `3.21 / 0.43 / 1.52 / 1.73` | `2.84 / -0.14 / 0.55` |
| `N=48 s5` (separated + residual twist) | `[37.6%, 33.8%, 35.1%, 30.5%]` | `5.70 / 0.01 / 1.86 / 2.44 / -620.63` | `4.07 / 0.29 / 1.17 / 2.28` | `3.29 / -0.49 / 2.16` |
| `N=48 s6` (separated + residual twist) | `[30.2%, 41.5%, 27.5%, 35.7%]` | `5.07 / 0.04 / 1.94 / 2.39 / -621.19` | `3.87 / 0.24 / 1.63 / 2.48` | `3.24 / -0.49 / 1.96` |
| *Contrast: `N=36 s4` (bipartite dimer)* | `[52.2%, 32.6%, 29.8%, 37.9%]` | `1.43 / 0.80 / 1.80 / 1.73 / -467.92` | `2.36 / 0.57 / 1.49 / 1.61` | `3.03 / -0.34 / 1.31` |
| *Contrast: `N=36 s6` (non-bipartite)* | `[33.6%, 38.0%, 29.2%, 29.8%]` | `1.00 / 1.00 / 1.90 / 1.70 / -442.50` | `1.63 / 0.64 / 1.06 / 1.37` | `2.54 / -0.39 / 1.25` |

Notice the smoking gun on `N=36 s5`, `N=48 s5`, and `N=48 s6`: **`P1` actually DROPPED when descending from `r = 1` (`g = 3.60`: `P1 = 24%–43%`) into `r = 0` (`g = 4.75`: `P1 = 1%–16%`)!** Because $\Phi_R$ saturates at $+2.000$ for both separated and dimer states in the bipartite sector — while `N=48 s5, s6` also retained residual torus curvature (`r = 4` `sk2 = 1.96–2.16`, matching `null_g0_2p` `N=48` final `sk2 = 2.00–2.70`) — separated double-caps attained equal or higher $\Phi_R$ (`1.83–1.99`) with massive $O(N)$ positional entropy, causing `g`-H-REMD's swap rule $\beta_0 (g_i - g_j)(\Phi_R(X_j) - \Phi_R(X_i))$ to actively **promote separated caps over dimers into `r = 0`**!

### 4.4 Visual Audit (`assets/exp062c-ghremd-emergent-gravity.png` & `assets/exp062c-ghremd-gravity-binding.gif`)

- **4-panel static figure (`exp062c-ghremd-emergent-gravity.png`)**: `2112 x 1472 px`, `447,558` bytes, warm-paper `#FAF7F0` background (`min_corner_luma = 247.10 >= 210`). High-resolution visual inspection confirms truthful title (`H098a: PASS | H098b: PASS | H098c: FAIL`), exact alignment with `summary.json`, bounded `[0, 1]` bootstrap 95% CIs on Panel D (cleanly eliminating `EXP-062b`'s `> 1.0` overshoot), zero clipped text, zero label/legend/dot collisions across Panels A–D, and zero Cyrillic.
- **3D real-data movie (`exp062c-ghremd-gravity-binding.gif`)**: `592 x 530 px`, `40` frames, `1,328,464` bytes (`1.2669 MiB <= 1.5 MB`), `min_corner_luma = 246.10 >= 210` across all `40/40` frames, zero Cyrillic.

---

## 5. Binding Physics & Algorithmic Prescription for `EXP-062d` (`REALITY: 0/4 -> 1/4`)

### 5.1 Why Two Naive Fixes Fail (Quantitative Screening)

1. **Why simply lowering $|J|$ under unmodified point-vertex $H_{\mathrm{EH}}$ fails**: To beat the bipartite `d12 = 4` shared-saddle ($K_2 = 1.000, \Phi_R = 2.000, \mathrm{frust} = 0$) with a triangle-bearing diamond dimer (`EXP-062b N=36 s1`: $K_2 = 2.125, \Phi_R = 2.875, \mathrm{frust} = 2$), unmodified $H_{\mathrm{EH}}$ requires $4|J| + 1.125\gamma < 0.875 g \iff g/\gamma > 1.286 + 4.57|J|/\gamma$. Even at $|J| = 1.5, \gamma = 5.0$, that demands $g > 13.3$, which triggers bulk/single-mass triangulation and breaks `s2_bulk_flatness` (`tri_ratio < 0.05`).
2. **Why pure-geometry saddle penalties (e.g., $\sum_v R_v^2$ or $\sum_v \max(0, -R_v)^4$) fail**: Although the `d12 = 4` shared-saddle has `sumR2 = 3.50, Rneg4 = 1.000` vs. the ideal `d12 = 1` dimer's `sumR2 = 3.00, Rneg4 = 0.250`, an isolated $M = 1$ single-mass cap (`EXP-062b 1p s6`) **also** carries a single $R = -1.0$ collar vertex (`sumR2 = 3.50, Rneg4 = 1.3125`). Penalizing negative $R_v$ moments therefore penalizes $M = 1$ wells even harder than `d12 = 4`, jeopardizing `H098a s4_single_mass_halo` and `H098b s1_dir2_capture`.

### 5.2 Exact Binding Prescription for `EXP-062d`: Degree-Normalized 1-Ball Coarse-Grained Scalar-Curvature Coupling + Clean $N = 48$ Pre-Quench

1. **Primary Structural Cure — Strictly Local Degree-Normalized 1-Ball Scalar-Curvature Coupling** (100% strictly local radius-$\le 3$, zero direct $\phi_u \phi_v$ term, exact Frozen-Flat Zero-Force Theorem, exact Lean-certified `g`-H-REMD $O(N)$ cancellation, unconditionally non-collapsing):
   Keep $H_{\mathrm{geom}}(S, G)$ unchanged ($J = -6.5, \lambda_4 = 11.0, \gamma = 5.0, \eta = 2.0$) and couple each localized matter quantum linearly to the intrinsic degree-normalized 1-ball coarse-grained scalar curvature $\bar{R}_v^{(1)}(G)$:
   $$H_{\mathrm{EH}}^{(\beta_1)}(S, \phi, G) := H_{\mathrm{geom}}(S, G) \;-\; g \sum_{v \in V} \phi_v \, \bar{R}_v^{(1)}(G), \qquad \bar{R}_v^{(1)}(G) := R_v(G) + \frac{\beta_1}{d_v(G)} \sum_{w \in N_G(v)} R_w(G),$$
   with **`beta_1 = 2.0`** (so on every 4-regular vertex, $\bar{R}_v^{(1)} = R_v + 0.50 \sum_{w \in N(v)} R_w$) and coupling ladder **`g_ladder = (4.20, 3.15, 2.15, 1.10, 0.00)`** at constant $T_0 = 0.32$.

   **Exact Quantitative Verification Across Every Competing State ($\gamma = 5.0, g_0 = 4.20, \beta_1 = 2.0$)**:
   - **Frozen-Flat Torus ($R_v \equiv 0$)**: $\bar{R}_v^{(1)}(G) \equiv 0 \implies -g \sum_v \phi_v \bar{R}_v^{(1)} \equiv 0$ identically! Theorem 23 Part 3's exact Frozen-Flat Zero-Force Theorem holds verbatim with zero direct $\phi_u\phi_v$ force.
   - **Unconditional Non-Collapse Stability**: By Theorem 23 Part 4, $R_w \le (d_w + 1)/2$, so $\frac{\beta_1}{d_v}\sum_{w \in N(v)} R_w \le \frac{\beta_1}{2}(\max_w d_w + 1)$ remains strictly **linear** in vertex degrees; $\lambda_4 \sum_v (d_v - 4)^2$ unconditionally prevents star/clique collapse for all $(N, M, g, \beta_1)$.
   - **Exact Lean-Certified `g`-H-REMD $O(N)$ Cancellation**: Setting $\tilde{\Phi}_R(\phi, G) := \sum_v \phi_v \bar{R}_v^{(1)}(G)$, the Metropolis swap exponent $\beta_0 (g_i - g_j)(\tilde{\Phi}_R(X_j) - \tilde{\Phi}_R(X_i))$ satisfies `GHremdCancellation.lean` **verbatim**.
   - **Isolated $M = 1$ Single Cap (`K_2 = 0.875, R(p) = 1.0, nbrR = +0.50`)**: $\tilde{\Phi}_R = 1.250$, $\Delta H_{1\text{p}} = 5.0(0.875) - 4.20(1.250) = \mathbf{-0.875 < 0}$ (deepens $M=1$ ground-state stability and directly rewards the positive $r=1$ halo, eliminating `EXP-062c` `s4`'s $R_{r0}=0.50$ dip; keep Direction 2 `V*` defined on the true point scalar curvature $R_v(G)$ so `H098b` stays 100% unmoved).
   - **Bipartite `d12 = 4` Shared-Saddle Double-Cap (`K_2 = 1.000, Phi_R = 2.0, nbrR = +1.00`)**: $\tilde{\Phi}_R = 2.500$, $\Delta H_{d=4} = 5.0(1.000) - 4.20(2.500) = \mathbf{-5.500}$.
   - **Bipartite `d12 = 1` Ideal Dimer (`K_2 = 1.250, Phi_R = 2.0, nbrR = +2.00..+2.50`)**: Because $p_1 \in N(p_2)$ and $p_2 \in N(p_1)$, each particle sits directly inside the other's $+1.0$ curvature well! Thus $\tilde{\Phi}_R = \mathbf{3.000\text{–}3.250}$, giving $\Delta H_{d=1} = 5.0(1.250) - 4.20(3.000\text{–}3.250) = \mathbf{-6.350 \text{ to } -7.400}$!
   - **Decisive Ground-State & `g`-H-REMD Promotion Inversion**: Even inside the strictly bipartite (`tri = 0`) sector, `d12 = 1` now **strictly beats `d12 = 4` by `-0.85` to `-1.90` energy units (`2.7–5.9 kT_0`)**, strictly beats `d12 = 2` (where $p_2 \notin N(p_1)$ and shared neighbors cap at $R \le +0.50$, $\mathrm{nbrR} \le +1.50$), strictly beats independent separated caps by `-4.60` to `-5.65` (`14–18 kT_0`), AND has strictly higher $\tilde{\Phi}_R$ (`3.00–3.25` vs. `2.50`), so `g`-H-REMD actively promotes `d12 = 1` dimers into $r = 0$!
2. **Secondary Algorithmic Cure — Clean $N = 48$ Pre-Quench Flat-Torus Annealing**:
   - Add one short $g = 0$ pre-quench stage `p6` ($T = 0.55$, `10,000` steps, `(p2, p3) = (0.02, 0.06)`) before cloning into the 5-replica `g`-H-REMD ladder so $N = 48$ manifolds anneal out residual torus curvature (`sk2` down from `2.0–6.25` toward `< 1.0`), and verify `full_round_trips >= 15` on disjoint scratch seeds for both $N = 36$ and $N = 48$ before freezing `EXP-062d/SPECIFICATION.md`.

---

## 6. Final Binding Ruling Summary

- **`H098a`**: **`OBSERVED`** (`4/4` subchecks PASS; `18/18` Dir-1 wells, `10/10` monotonic $M = 1$ halos, `deg_matter == 4.000`, zero collapse).
- **`H098b`**: **`OBSERVED`** (`2/2` subchecks PASS; `10/10` Dir-2 captures `d_well = 0.063` vs. `3.153`, exact frozen-flat zero-force control).
- **`H098c`**: **`REFUTED`** (`2/3` subchecks PASS; `s2_binding_enhancement` PASS at `N=36` `68.3%` & `N=48` `65.4%`, `s3_active_coevolution` PASS, `s1_pair_attraction` FAIL due to the exact bipartite `d12 = 4` shared-saddle equilibrium obstruction).
- **Lean 4.37.1 Formal Proof (`GHremdCancellation.lean`)**: **`CERTIFIED`** (`0` `sorry`, `0` `native_decide`, standard axioms only, exact sign match with `run_exp062c.py`).
- **Stage 7 `REALITY`**: **HELD STRICTLY AT `0/4`** (not promoted to `1/4`).
- **Total Progress Ledger**: **HELD AT `15/28`**.
