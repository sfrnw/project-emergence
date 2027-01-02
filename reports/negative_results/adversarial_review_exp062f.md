# Independent Adversarial Review of EXP-062f and Theorem 29 (Paper XV)

**Date**: 2027-01-02  
**Target Package**: `EXP-062f` (`results/EXP-062f/`, `experiments/EXP-062f/`, `reports/daily/2027-01-02_exp062f_*.md`, `assets/exp062f-crossed-gravity-separation.png`) and Theorem 29 / Paper XV (`mathematics/lean/EmergenceProofs/ConnectedQ4Handle*.lean`, `challenges/ConnectedQ4HandleChallenge.lean.in`, `reports/verification/check_connected_q4_graphs.py`, `mathematics/proofs/connected_q4_handle_obstruction_theorem.md`, `mathematics/papers/manuscripts/paper_15_connected_q4_handle_and_crossed_stabilization.md`)  
**Audited Revision**: commit `ab04bc2` (preceded by `617a05c` → `e5133ae` → `ef5446f`)

---

## Executive Verdicts

1. **Pre-Registered Experimental Gates (`EXP-062f`)**:
   - **`H104a` (2×2 Factorial Separation): `OBSERVED` (`3/3` subchecks passed)** — independently confirmed from `runs.csv` with `0.000e+00` discrepancy, subject to mandatory reporting of the strong synergistic interaction $\mathrm{INT}_{\alpha_+ \times t}(S_+) = -2.164$ ($p = 7.63 \times 10^{-5}$) omitted from the daily reports.
   - **`H104b` (Control Dominance & Bulk Geometry): `OBSERVED` (`3/3` subchecks passed)** — independently confirmed across all 18 paired seeds, exact torus baselines, and independent bootstrap resamples.
   - **`H104c` (Mechanical Integrity, Literal Round-Trips, Coarsening, LOSO): `REFUTED` (`3/4` subchecks passed)** — **preserve `REFUTED` strictly with zero threshold relaxation.** Subcheck `s2_literal_same_walker_trips` failed (`107/108` active) because `interior_a3_t12_N36_s2` froze in an exact Ricci-flat torus (`eq_graph_acc = 0`).
2. **Theorem 29 / Paper XV Certification (`28 → 29` certified theorems; `102 → 112` Lean 4 statements)**:
   - **`APPROVE WITH REVISIONS`**. All 10 Lean 4.37.1 rational proofs, frozen challenge signatures, standard-axiom audits, and exact integer primal-dual Kantorovich graph realizations for $N \in \{36, 48, 64\}$ and archived $A, D, D^*$ are completely sound. Final certification to `29` theorems / `112` Lean statements is conditional on correcting four factual/precision prose defects identified in Section 4 (two in Paper XV + PDF rebuild, two in `connected_q4_handle_obstruction_theorem.md`).
3. **Stage 7 `REALITY` Ledger Recommendation**:
   - **`KEEP 1/4` (VETO `1/4 → 2/4`)**. `EXP-062f` delivers a real, independently reproduced mechanistic decomposition *within* the finite-model effect already credited to `REALITY 1/4`, but cannot earn a second `REALITY` check because: (i) primary gate `H104c` is `REFUTED`; (ii) literal same-walker round-trips prove incomplete equilibration in `cell_a3_t0` (`14/18` seeds with `0` trips) and kinetic trapping in `interior_a3_t12_N36_s2`; (iii) `cell_a3_t23` at $N = 48$ is `87.5%` (`7/8`) non-bipartite, placing most $N=48$ bound states outside Theorem 29's bipartite analytic domain; and (iv) the experiment remains a finite-size ($N \in \{36, 48\}$) short-range contact comparison without scaling laws, equilibrium proof, or a unified space-time-matter rule.

---

## 1. Git Provenance, Pre-Registration, and Seed-Hygiene Audit

The four-commit sequence (`617a05c` → `e5133ae` → `ef5446f` → `ab04bc2`) was audited directly via `git log`, `git diff`, and SHA-256 verification:

- **Pre-registration freeze (`617a05c`, `01:41:49Z`)**: Froze `experiments/EXP-062f/SPECIFICATION.md`, `ConnectedQ4HandleDefs.lean`, `challenges/ConnectedQ4HandleChallenge.lean.in`, `comparator_connected_q4.json`, `check_connected_q4_graphs.py`, `connected_q4_handle_obstruction_theorem.md`, and Paper XV's markdown source strictly prior to implementing the runner, Lean proofs, or unit tests.
- **Zero post-freeze tampering**: `git diff 617a05c..ab04bc2` across all seven frozen protocol/challenge/specification files is strictly empty.
- **Cryptographic hash verification**:
  - `ConnectedQ4HandleChallenge.lean.in`: `6527036d03fbc200acad4cdc06476f8187626af57209869498ee494cba31ad5b` (exact match to `SPECIFICATION.md` and `tests/test_lean_proofs.py`).
  - `ConnectedQ4HandleDefs.lean`: `46e2f25a8701c3f8bcb07772496b337ea9d19c72f69f671c747dbac73b60ce00` (exact match).
- **Pre-data bugfix (`ef5446f`, `02:11:06Z`)**: Replaced an invalid kernel call (`_run_frozen_matter_stage_numba`) in `run_frozen_flat_062f` with `run_ghremd_round_062f(..., do_graph=0)`, added per-task checkpointing, and added a frozen-flat smoke test (`test_07_frozen_flat_smoke_disjoint_seed`) at `seed_idx = 999`. No primary data existed before `ef5446f`, and `seed_idx = 999` is strictly disjoint from the evaluation indices `0..9` (though using the dedicated test stream `[620669, 77]` rather than `[62066, 409]` with `seed_idx = 999` would have been cleaner practice).
- **Data archive (`ab04bc2`, `02:24:09Z`)**: Added `runs.csv`, `summary.json`, `final_graphs.npz`, figure, daily reports, and minor visual-axis edits in `visualize_exp062f.py` without touching the runner or verification scripts.
- **Seed separation**: Evaluation stream `[62066, 409]` is strictly disjoint from development `[620660, 101]`, unit tests `[620669, 77]`, and earlier studies (`[62064, 317]`, `[62065, 353]`).

---

## 2. Independent Statistical & Numerical Verification (`runs.csv` + HiGHS LP)

A fresh zero-import Python script recomputed every arm mean, 2×2 factorial contrast, exact two-sided binomial sign test, exact two-sided Wilcoxon signed-rank test, 18-fold leave-one-seed-out (LOSO) worst-case Wilcoxon $p$-value, bootstrap 95% confidence interval, exact canonical torus baseline, coarsening drift, and all 10 pre-registered gate subchecks directly from `results/EXP-062f/runs.csv`.

### 2.1 Agreement with Archived Data & Independent LP / Replay Verification
- **Exact match to `summary.json`**: Across all factorial contrasts, simple effects, LOSO worst-case $p$-values, and control tests, the maximum numerical discrepancy between our independent recomputation and `summary.json` is **`0.000e+00`**.
- **Exact terminal LP & replay verification**: Running the zero-import HiGHS LP verifier (`reports/verification/check_062f.py`) confirmed all `126/126` terminal records (`max_R_err = 8.88e-16`, `max_Rbar_err = 8.88e-16`, `max_skp_err = 8.88e-16`, `max_H_err = 0.0`, `0` mismatches) and `2/2` bit-exact subprocess trajectory replays (`cell_a3_t23_N36_s0`, `cell_a0_t23_N48_s0`).
- **Automated test suite**: `pytest -v tests/test_lean_proofs.py tests/test_exp062f.py tests/test_theorem_pdfs.py` passed **`14/14`** in `28.03s`.

### 2.2 Complete Independently Recomputed 2×2 Factorial Table ($M = 18$ Paired Seeds)

| Observable | Contrast | Mean | Median | W / L / T | Exact Sign $p$ | Exact Wilcoxon $p$ | 18-fold LOSO Max $p$ |
|---|---|---:|---:|---:|---:|---:|---:|
| `mean_d12` | $\mathrm{ME}_t$ | `-1.9910` | `-2.0750` | `17 / 0 / 1` | `1.53e-5` | `1.53e-5` | `3.05e-5` |
| `mean_d12` | $\mathrm{ME}_{\alpha_+}$ | `-0.2382` | `-0.2500` | `10 / 7 / 1` | `0.629` | `0.353` | `0.528` (NS) |
| `mean_d12` | $\mathrm{INT}_{\alpha_+ \times t}$ | `+0.4708` | `+0.3250` | `9 / 8 / 1` | `1.000` | `0.378` | — (NS) |
| `mean_d12` | Simple $t$ at $\alpha_+ = 3$ | `-1.7556` | `-1.6750` | `16 / 0 / 2` | `3.05e-5` | `3.05e-5` | — |
| `mean_d12` | Simple $t$ at $\alpha_+ = 0$ | `-2.2264` | `-2.4875` | `16 / 1 / 1` | `2.75e-4` | `3.05e-5` | — |
| `mean_d12` | Simple $\alpha_+$ at $t = 2/3$ | `-0.0028` | `0.0000` | `8 / 4 / 6` | `0.388` | `0.677` | — (NS) |
| `mean_d12` | Simple $\alpha_+$ at $t = 0$ | `-0.4736` | `-0.7125` | `11 / 6 / 1` | `0.332` | `0.329` | — (NS) |
| `mean_P1` | $\mathrm{ME}_t$ | `+0.4611` | `+0.4625` | `17 / 0 / 1` | `1.53e-5` | `1.53e-5` | `3.05e-5` |
| `mean_P1` | $\mathrm{ME}_{\alpha_+}$ | `+0.0431` | `+0.0563` | `10 / 7 / 1` | `0.629` | `0.404` | `0.632` (NS) |
| `mean_P1` | $\mathrm{INT}_{\alpha_+ \times t}$ | `-0.0806` | `-0.0125` | `9 / 8 / 1` | `1.000` | `0.431` | — (NS) |
| `sum_kappa_pos` | $\mathrm{ME}_{\alpha_+}$ | `-1.9413` | `-2.0219` | `18 / 0 / 0` | `7.63e-6` | `7.63e-6` | `1.53e-5` |
| `sum_kappa_pos` | $\mathrm{ME}_t$ | `+1.0047` | `+1.0330` | `17 / 1 / 0` | `1.45e-4` | `3.81e-5` | `7.63e-5` |
| `sum_kappa_pos` | **$\mathrm{INT}_{\alpha_+ \times t}$** | **`-2.1636`** | **`-2.2644`** | **`16 / 2 / 0`** | **`0.00131`** | **`7.63e-5`** | — (**sig.**) |
| `sum_kappa_pos` | Simple $\alpha_+$ at $t = 2/3$ | `-3.0231` | `-2.9547` | `18 / 0 / 0` | `7.63e-6` | `7.63e-6` | — |
| `sum_kappa_pos` | Simple $\alpha_+$ at $t = 0$ | `-0.8595` | `-0.8313` | `17 / 1 / 0` | `1.45e-4` | `5.34e-5` | — |
| `sum_kappa_pos` | Simple $t$ at $\alpha_+ = 0$ | `+2.0866` | `+2.1350` | `18 / 0 / 0` | `7.63e-6` | `7.63e-6` | — |
| `sum_kappa_pos` | Simple $t$ at $\alpha_+ = 3$ | `-0.0771` | `-0.1781` | `7 / 11 / 0` | `0.481` | `0.551` | — (NS) |

**Critical finding on "orthogonality"**: Calling the two terms "orthogonal" without qualification is misleading. On `mean_d12` and `mean_P1`, the two factors do separate cleanly (`ME_t` strongly significant; `ME_alpha` and `INT` non-significant). On `sum_kappa_pos`, however, there is a **large, highly significant negative interaction** ($\mathrm{INT}_{\alpha_+ \times t}(S_+) = -2.164$, `16/18`, exact Wilcoxon $p = 7.63 \times 10^{-5}$): switching on neighbor averaging $t = 2/3$ inflates positive curvature by `+2.087` (`18/18`, $p = 7.63 \times 10^{-6}$) when $\alpha_+ = 0$, but exerts **zero** positive-curvature inflation when $\alpha_+ = 3$ (`-0.077`, $p = 0.551$). Both effects hold independently within each size ($N=36$: `ME_t(d12) = -2.026`, `10/10`, $p = 0.00195$; `ME_alpha(S_+) = -1.955`, `10/10`, $p = 0.00195$; $N=48$: `ME_t(d12) = -1.947`, `7/8`, $p = 0.0156$; `ME_alpha(S_+) = -1.924`, `8/8`, $p = 0.00781$).

### 2.3 Pre-Registered Gate Audit (`9/10` Subchecks Passed)
- **`H104a` (`3/3` PASS)**:
  - `s1`: All main and simple effect thresholds met; `P1` gain `cell_a3_t23 - cell_a3_t0` is `+0.4425` ($N=36$) and `+0.3937` ($N=48$, both $\ge +0.20$).
  - `s2`: `ME_alpha(S_+)` and both simple effects pass; mean `sum_kappa_pos` drop at $t=2/3$ is `3.1744` ($N=36$) and `2.8340` ($N=48$, both $\ge 1.50$).
  - `s3`: Only `cell_a3_t23` simultaneously meets tight binding (`d12 = 1.045 / 1.316`, `P1 = 0.965 / 0.931`) and low curvature (`S_+ = 2.311 / 2.351 <= 3.50`).
- **`H104b` (`3/3` PASS)**:
  - `s1`: `cell_a3_t23` beats both `null_B0_2p` and `frozen_flat_2p` in `18/18` seeds ($p = 7.63 \times 10^{-6}$) on `mean_d12`, `mean_P1`, and `mean_Ple2`. Non-overlapping 10,000-resample bootstrap 95% CIs confirmed under both registered seeds (`[1.0194, 1.3861]` vs `[2.9389, 3.1764]` and `[3.1681, 3.4130]`) and fresh independent referee seeds (`[1.0194, 1.3792]` vs `[2.9375, 3.1806]` and `[3.1694, 3.4130]`).
  - `s2`: Independent canonical torus computation gives exact $C_6 \square C_6$ `d_unif = 3.085714`, `P1 = 0.114286` (observed errors `0.0174 <= 0.25`, `0.0126 <= 0.05`) and $C_6 \square C_8$ `d_unif = 3.574468`, `P1 = 0.085106` (observed errors `0.0141 <= 0.25`, `0.0014 <= 0.05`).
  - `s3`: All six bulk-geometry criteria pass cleanly at both sizes (`frac_d4 = 1.000 / 1.000`, `deg_matter = 4.000 / 4.000`, `bulk_rms_kappa = 0.123 / 0.135`, `tri_ratio = 0.0168 / 0.0167`, `R_matter = 0.948 / 0.998`, `R_matter - R_bulk = 1.149 / 1.246`).
- **`H104c` (`3/4`, `REFUTED`)**:
  - `s1` (`PASS`): `108/108` dynamic runs connected, `n_part_final == 2`, `max_inc_err = 2.274e-13 < 1e-10` across all `4,320` snapshots.
  - `s2` (`FAIL`): `107/108` active (`interior_a3_t12_N36_s2` has `eq_graph_acc = 0`). Meanwhile `cell_a3_t23` logged `3.60 / 3.25` mean literal round-trips (median `2.5 / 2.0`, `1/10` and `1/8` seeds at `0`), whereas `cell_a3_t0` suffered severe barrier trapping: **`14/18` seeds (`9/10` at $N=36$, `5/8` at $N=48$) completed `0` literal round-trips** (mean `0.20 / 0.38`, median `0.0 / 0.0`).
  - `s3` (`PASS`): `cell_a3_t23` arm-mean drifts are small (`d12_drift = -0.020 / +0.006`, `max|.| = 0.25 / 0.40`; `skp_drift = +0.028 / -0.003`). Note that other arms show substantial per-seed non-stationarity (`max|d12_drift| = 3.10` in `cell_a0_t0` $N=48$, `1.50` in `interior_a3_t12` $N=36$, `1.35` in `cell_a3_t0` $N=36$).
  - `s4` (`PASS`): Worst-case 18-fold LOSO Wilcoxon $p$ is `3.05e-5` (`ME_t(d12)`) and `1.53e-5` (`ME_alpha(S_+)`), both well below `0.005`.

**Factual error caught in `2027-01-02_exp062f_technical.md` footnote (line 32)**: The footnote states that for `interior_a3_t12` at $N=36$ excluding seed 2, *"median across the other 9 seeds is 0.56."* The 9 integer round-trip counts are `[2, 1, 1, 1, 0, 0, 0, 0, 0]`: **`0.56` (`5/9`) is the mean, while the actual median is `0.0`** (five of the nine active trajectories completed zero round-trips).

---

## 3. Forensic Inspection of Terminal Graphs (`final_graphs.npz`)

### 3.1 What Actually Produces `sum_kappa_pos ≈ 5.49 / 5.18` in `cell_a0_t23`?
Direct topological and exact-LP inspection of all `18` terminal graphs in `cell_a0_t23` ($\alpha_+ = 0, t = 2/3$) reveals a **three-part structural mixture**, not a uniform ensemble of $C_{\mathrm{conn}}(N)$:

1. **Literal connected $Q_4 - e$ handles (`6/18` trajectories: `4/4` bipartite $N=36$ runs `s1, s3, s6, s7` and `2/4` bipartite $N=48$ runs `s1, s6`)**:
   - Every one of these `6` graphs is strictly bipartite, 4-regular, zero-congestion, zero-triangle, and has edge-connectivity **`2`**. Removing the unique 2-edge cut splits the graph into components of exact sizes `[16, N-16]`, where the 16-vertex component is **exact graph-isomorphic to $Q_4 - e$** and **both particles sit on the antipodal edge at distance `3` from the bridge**, realizing exact $(X, Y) = (2, 2)$!
   - By contrast, **`0/90`** trajectories across all five other dynamic arms (`cell_a0_t0`, `cell_a3_t23`, `cell_a3_t0`, `interior_a3_t12`, `null_B0_2p`) exhibited a 2-edge cut or a $Q_4 - e$ handle. This is striking direct empirical confirmation that $t = 2/3, \alpha_+ = 0$ genuinely nucleates the exact connected $Q_4$-handle mechanism of Theorem 29, and $\alpha_+ = 3$ completely suppresses it (`6/18 → 0/18`, exact Fisher $p = 0.019$).
   - **Important analytical nuance**: None of the `6` handles has a flat torus tail. In `N36_s1, s3, s6`, the 20-vertex tail retains positive curvature, giving `25` edges with $\kappa = +1/4$, only `1` edge with $\kappa = -1/4$, and `2` bridge edges with $\kappa = -1/2$, so $(K, P, X, Y) = (17/8, 25/4, 2, 2) = (2.125, 6.25, 2, 2)$. At $\alpha_+ = 0$, this has energy **`-21.375`**, strictly *below* $C_{\mathrm{conn}}(36)$'s `-20.750` (while at $\alpha_+ = 3$ its extra $+0.75$ positive curvature raises it to `-2.625`, above $C_{\mathrm{conn}}$'s `-4.250`). At $N=48$, the curved tails yield $P = 6.50$ (`s6`) and $7.25$ (`s1`).
2. **4-edge-connected bipartite high-square clusters (`2/18`: `N48_s0`, `N48_s2`)**:
   - Strictly bipartite, 4-regular, zero-congestion, edge-connectivity `4`, with `22` and `19` edges of $\kappa = +1/4$ ($P = 5.50, 4.75$), $(X, Y) = (2, 1.75)$ and $(2, 1.50)$ — high-curvature bipartite cores without pinching off a 2-edge bridge.
3. **Non-bipartite triangle/odd-cycle blobs (`10/18`: `6/10` at $N=36$, `4/8` at $N=48$)**:
   - Eight of these contain `1–5` triangles (`tri_final`), creating edges with $\kappa \in \{+3/8, +1/2, +5/8\}$ and occupied-site curvatures up to $X = 4.000, Y = 2.625$ (impossible in bipartite zero-congestion 4-regular graphs, where $X, Y \le 2$), plus degree-5 defects (`degs = {4: 34, 5: 2}`) in `N36_s4` and non-zero congestion (`cong = 2–3`) in `N36_s2, s4, s5`, `N48_s4, s7`. Two (`N36_s8`, `N48_s5`) are triangle-free odd-cycle non-bipartite graphs (`frust = 2`, $P = 5.625, 5.250$).

Consequently, attributing `cell_a0_t23`'s mean `5.49 / 5.18` purely to $C_{\mathrm{conn}}$ ($P = 5.50$) is an over-simplification: the numerical near-coincidence averages over `6/18` literal $Q_4 - e$ handles with curved tails ($P \in [6.00, 7.25]$), `2/18` 4-connected bipartite clusters ($P \in [4.75, 5.50]$), and `10/18` non-bipartite curvature blobs ($P \in [4.125, 6.25]$).

### 3.2 Forensic Autopsy of Frozen Trajectory `interior_a3_t12_N36_s2`
Direct inspection of `interior_a3_t12_N36_s2` confirms:
- **Exact flat crystal**: Strictly 4-regular (`{4: 36}`), bipartite, `0` frustrated edges, `0` triangles, `0` congestion, vertex-transitive (diameter `5`, girth `4`), **graph-isomorphic to the shifted flat torus $T(12, 0; 5, 3)$**, with all `72/72` edges at exact curvature $\kappa = 0.0$ and exact Hamiltonian $H_0 = -6.5 \times 72 = -468.0$.
- **Exact kinetic freezing mechanism**: During the $B = 0$ pre-quench (`PRE_SCHEDULE`), the graph annealed into the exact Ricci-flat ground state (`total_graph_acc = 9350`). Once all `16` replicas are cloned from this flat crystal at fixed cold $T_0 = 0.32$:
  - Any `L2` edge deletion or 2-path chord addition incurs $\Delta H_{\mathrm{deg}} = +22.0$ and $\Delta H_{\mathrm{spin}} = +6.5$, yielding $\Delta H \approx +34.9$ to $+35.3$ ($e^{-\Delta H / T_0} \approx 10^{-48}$).
  - Exhaustive evaluation of all `192` nearby bipartition-preserving local 2-switches around the occupied vertices (`[2, 32]`, $d_{12} = 3$) yields $\min \Delta H = +8.50$ ($e^{-\Delta H / T_0} = 2.91 \times 10^{-12}$); even when the two particles are placed adjacently ($d_{12} = 1$), $\min \Delta H = +9.50$ ($e^{-\Delta H / T_0} = 1.28 \times 10^{-13}$), because breaking flat squares creates negative curvature at the occupied sites ($\sum \phi \bar R < 0$) before any positive-curvature dimple can form.
  - Because $\sum \phi \bar R \equiv 0$ identically on all `16` replicas, `g`-H-REMD swaps accept at `98.6%` (`780` literal round-trips!) while executing zero temperature heating and zero graph remodeling (`eq_graph_acc = 0`). This demonstrates directly that constant-$T$ `g`-H-REMD cannot escape a pre-quenched flat vacuum and that raw round-trip counts are non-diagnostic on frozen substrates.

### 3.3 Bipartiteness Breakdown and Sub-`D` Connected Bipartite Dimers
Checking terminal bipartiteness across `cell_a3_t23` and `interior_a3_t12` exposes a major scope gap at $N = 48$:

| Arm | Subset | $k / 18$ ($N=36$, $N=48$) | Mean $d_{12}$ | Mean $P_1$ | Mean $S_+$ | Mean $R_{\mathrm{matter}}$ |
|---|---|---:|---:|---:|---:|---:|
| `cell_a3_t23` | Bipartite terminal | `6/18` (`5/10`, **`1/8`**) | `1.342` (`1.090`, **`2.600`**) | `0.879` (`0.930`, **`0.625`**) | `1.379` | `0.604 / 0.500` |
| `cell_a3_t23` | Non-bipartite terminal | `12/18` (`5/10`, **`7/8`**) | `1.077` (`1.000`, `1.132`) | `0.985` (`1.000`, `0.975`) | `2.804` | `1.292 / 1.069` |
| `interior_a3_t12` | Bipartite terminal | `9/18` (`5/10`, **`4/8`**) | `1.378` (`1.345`, `1.419`) | `0.867` (`0.830`, `0.913`) | `2.040` | `0.780 / 0.866` |
| `interior_a3_t12` | Non-bipartite terminal | `9/18` (`5/10`, `4/8`) | `1.383` (`1.250`, `1.550`) | `0.922` (`0.950`, `0.888`) | `2.476` | `1.115 / 1.192` |

- **Does attraction hold strictly inside the bipartite subset of `cell_a3_t23`?** **Yes**: all `6/6` bipartite `cell_a3_t23` trajectories (`100%` of snapshots bipartite) beat `null_B0_2p` (`mean_diff = -1.625`, `6/6` wins) and beat `cell_a3_t0` (`mean_diff = -2.342`, `6/6` wins).
- **Critical weakness at $N = 48$**: Only **`1/8` (`12.5%`)** of `cell_a3_t23` trajectories at $N = 48$ remained bipartite (`N48_s6`), and that lone bipartite run was the weakest bound run in the arm (`mean_d12 = 2.600`, `mean_P1 = 0.625`, `d12_final = 6`). The headline `93.1%` contact at $N = 48$ is driven overwhelmingly by `7/8` non-bipartite triangle-containing defects (`tri_final = 1..4`, `frust = 2`, `97.5%` contact, `S_+ = 2.51` vs `1.21` bipartite), which lie outside Theorem 29's bipartite class. By contrast, `interior_a3_t12` retained `50%` (`4/8`) bipartiteness at $N = 48$ with `91.3%` contact inside the bipartite subset.
- **Even lower-energy bipartite dimers exist in the archive**: In `interior_a3_t12`, `N36_s4` (`4`-regular, bipartite, zero-congestion, zero-frustration) achieves `(K, P, X, Y) = (11/8, 9/4, 2, 3/4)` with relative energy **`-8.375`**, beating Theorem 29's witness $D$ (`-6.250`) by `2.125`; in `cell_a3_t23`, `N36_s7` achieves `(7/8, 5/4, 3/2, 3/8)` with energy `-3.875` (beating $D = -2.250$ and $D^* = -2.458$, though still above $C_{\mathrm{conn}} = -4.250$). This underscores why Theorem 29's non-global-minimality caveat is mathematically essential.
- **Degree-5 defects**: `cell_a3_t23` had `0/18` non-degree-4 terminal runs (`max_deg = 4`), while `cell_a0_t0` (`2/18`), `cell_a0_t23` (`1/18`), `cell_a3_t0` (`2/18`), `interior_a3_t12` (`1/18`), and `null_B0_2p` (`2/18`) each had `1–2` runs with `max_deg = 5`.

---

## 4. Independent Mathematical & Formal Audit of Theorem 29 / Paper XV

### 4.1 What Passed Cleanly
- **Lean 4.37.1 (`ConnectedQ4Handle.lean` + `ConnectedQ4HandleDefs.lean`)**: All `10` rational theorems compile cleanly under `lake build`, match the frozen challenge `ConnectedQ4HandleChallenge.lean.in` signature-for-signature, depend solely on standard kernel axioms (`propext`, `Classical.choice`, `Quot.sound`), and contain zero `sorry`, `admit`, `axiom`, `unsafe`, `implemented_by`, or `native_decide`. Every algebraic identity, strict inequality, window equivalence, and rational witness evaluation was re-verified by hand and in exact rational arithmetic.
- **Exact primal-dual graph realization (`check_connected_q4_graphs.py`)**: Independently verified for $N \in \{36, 48, 64\}$ (shortest nonzero lattice vector of Manhattan length $\ge 6$ guarantees every 4-cycle lifts to a unit square and the 2-ball is isometric to $\mathbb{Z}^2$, hence zero congestion and exact $\kappa = 0$ on $T_{N-16}$) and for archived $A, D, D^*$.
- **Scope boundaries**: Both Paper XV and `connected_q4_handle_obstruction_theorem.md` appropriately disclaim global optimality over all connected graphs and finite-temperature Boltzmann weights.

### 4.2 Mathematical/Prose Defects Requiring Revision Before Final Certification
1. **Paper XV (`paper_15_connected_q4_handle_and_crossed_stabilization.md`, Section 2, Proof of Proposition 1 — literal falsehood)**:
   - *Current text*: *"hence both bridge edges lie in $m = 0$ squares ($\kappa = -1/2$) and introduce no new common-neighbor pairs across the cut."*
   - *Defect*: Literally false. Every vertex $x \in N_{Q_4}(u_0) \setminus \{v_0\}$ and $b_0 \in T_{N-16}$ had `0` common neighbors prior to bridging and acquires `1` common neighbor ($u_0$) afterward; in total, `12` cross-cut non-adjacent pairs acquire `1` common neighbor.
   - *Required fix*: Replace with *"hence both bridge edges lie in $m = 0$ squares ($\kappa = -1/2$), every cross-cut non-adjacent pair has at most one common neighbor (since the four bridge-mediated adjacencies involve disjoint vertex-side pairs), and no same-side pair gains a common neighbor, preserving zero congestion ($c_4 \le 2$)."* Rebuild `paper_15_connected_q4_handle_and_crossed_stabilization.pdf` and `project_emergence_theorems.pdf`.
2. **Paper XV (Section 4 — overstatement at $t = 0$)**:
   - *Current text*: *"the stiffness penalty $+\alpha P$ generates an attraction $+\alpha \Delta P$ **even at pure point coupling $t = 0$**"*
   - *Defect*: At $t = 0$, $E(A) - E(D^*) = -\frac{5}{8}\gamma + \frac{1}{4}\alpha$, which remains negative ($A$ beats $D^*$, e.g. $-19/8$ at $\gamma=5, \alpha=3$) unless $\alpha > \frac{5}{2}\gamma$.
   - *Required fix*: Replace *"generates an attraction $+\alpha \Delta P$"* with *"generates an attractive energy shift $+\alpha \Delta P$ (favoring $D^*$ over $A$ at $t = 0$ once $\alpha > \frac{5}{2}\gamma$)"*.
3. **`mathematics/proofs/connected_q4_handle_obstruction_theorem.md` (Section 2, Proposition 1, bullet 2 — factual error)**:
   - *Current text*: *"6 edges with $\kappa = -1/4$ (1 square: the 6 edges in $Q_4$ and $T_{N-16}$ that lost a single 4-cycle at the bridge)"*
   - *Defect*: Wrong. All `6` edges with $\kappa = -1/4$ lie exclusively in $T_{N-16}$; the `9` edges in $Q_4$ that lost one 4-cycle dropped from `3` squares to `2` squares ($\kappa = 0$).
   - *Required fix*: Replace *"in $Q_4$ and $T_{N-16}$"* with *"in $T_{N-16}$ (the 9 affected edges in $Q_4$ drop from 3 to 2 squares, $\kappa = 0$)"*.
4. **`mathematics/proofs/connected_q4_handle_obstruction_theorem.md` (Section 2, Proposition 1, paragraph 2 — geometric imprecision)**:
   - *Current text*: *"Because the entire 2-ball of the antipodal edge $(u^*, v^*)$ lies inside the undisturbed $+1/4$ core of $Q_4$"*
   - *Defect*: Verified programmatically on `C_conn(36)`: the induced subgraph on the 2-ball $B_2(\{u^*, v^*\})$ contains `22` edges of curvature $+1/4$ and **`3` edges of curvature `0`** (joining pairs of distance-2 vertices). Only the `22` edges *incident to the 1-ball* $B_1(\{u^*, v^*\})$ all have $\kappa = +1/4$ (which suffices to fix $R_{u^*}, R_{v^*}, \bar R_{u^*}^{\mathrm{nb}}, \bar R_{v^*}^{\mathrm{nb}}$).
   - *Required fix*: Replace with *"Because all 22 edges incident to the 1-ball of the antipodal edge $(u^*, v^*)$ lie in the undisturbed $+1/4$ core of $Q_4$ (the 3 induced edges joining distance-2 vertices have $\kappa = 0$ and do not enter $R$ or $\bar R^{\mathrm{nb}}$ at $u^*, v^*$)"*.

---

## 5. Required Revisions to Daily Reports and Figure

Before any archival merge or ledger update:

1. **`reports/daily/2027-01-02_exp062f_technical.md`**:
   - **Line 32 footnote**: Fix *"median across the other 9 seeds is 0.56"* → *"mean across the other 9 seeds is 0.56; median is 0.0 (5/9 active seeds had 0 trips)"*.
   - **Section 3 table & text**: Add $\mathrm{INT}_{\alpha_+ \times t}(S_+) = -2.164$ (`16/18`, sign $p = 0.00131$, Wilcoxon $p = 7.63 \times 10^{-5}$) and qualify "orthogonal": orthogonal on `d12`/`P1`, strongly interactive on `sum_kappa_pos`.
   - **Section 3 interpretation**: Replace the over-simplified match to $P(C_{\mathrm{conn}}) = 5.50$ with the actual forensic decomposition of `cell_a0_t23`: `6/18` literal 2-edge-cut $Q_4 - e$ handles with curved tails ($P \in [6.00, 7.25]$, vs `0/90` in all other arms), `2/18` 4-connected bipartite clusters ($P \in [4.75, 5.50]$), and `10/18` non-bipartite curvature blobs ($P \in [4.125, 6.25]$).
   - **Section 5**: Identify `interior_a3_t12_N36_s2` as exact flat torus $T(12, 0; 5, 3)$ with local 2-switch barrier $\ge +8.50$ at $T_0 = 0.32$; explicitly state the `cell_a3_t23` bipartite-vs-non-bipartite attraction breakdown (`6/6` bipartite wins, but `7/8` non-bipartite dominance at $N = 48$ with `N48_s6` at `d12 = 2.600, P1 = 0.625`); note that `14/18` `cell_a3_t0` seeds had `0` round-trips.
2. **`reports/daily/2027-01-02_exp062f_summary.md`**:
   - Nuance the headline and opening paragraph so they reflect the `6/18` literal $Q_4 - e$ handle + `12/18` non-handle curvature-bloat mixture in `cell_a0_t23`, and note that the Paper XV / Theorem 29 certification is conditional on the prose revisions above.
3. **`assets/exp062f-crossed-gravity-separation.png` (`src/emergence/visualize_exp062f.py`)**:
   - **Silent data clipping in Panel A**: `xlim=(0.4, 6.4)` and `ylim=(0.85, 4.2)` silently clip **`9/90`** plotted seed points: `7` high-distance `t = 0` seeds (`mean_d12` from `4.25` to `5.45`), the frozen flat run `interior_a3_t12_N36_s2` (`sum_kappa_pos = 0.0`), and `cell_a0_t23_N36_s9` (`sum_kappa_pos = 6.506`). Expand Panel A bounds to show all `90/90` points (e.g., `xlim=(-0.2, 6.8)`, `ylim=(0.85, 5.7)`) or annotate clipped outliers explicitly.
   - **Footer wording**: Change *"finite-model equilibrium comparison"* to *"finite-time H-REMD comparison"* (thermal equilibrium is not established given `cell_a3_t0`'s zero-trip majority and `interior_a3_t12_N36_s2`'s kinetic freeze).
4. **Theorem numbering hygiene**: When updating `mathematics/FOUNDATIONAL_THEOREMS_MAP.md` after applying the Paper XV revisions, also reconcile the previously flagged duplicate "Theorem 27" label noted in `NEXT_SESSION.md` so certified theorem indices remain unambiguous (`28 → 29`).
