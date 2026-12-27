# Adversarial Audit (Role 6) — EXP-032 (`H076a`, `H076b`)

**Reviewer**: Role 6 (Independent Skeptical Reviewer / Adversarial Auditor)  
**Date**: 2026-12-27  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp032-q1-deep-ricci-flat`)  
**Audited Specification, Code, Tests & Verifier**:
- `experiments/EXP-032/SPECIFICATION.md` (pre-registered at commit `ed9026b`)
- `experiments/EXP-032/run_exp032.py`, `tests/test_exp032.py`, `reports/verification/check_032.py`, `src/emergence/visualize_exp032.py`, `assets/render_exp032_movie.py` (commit `dabfbc5`)

**Audited Outputs**:
- `results/EXP-032/runs.csv` (`64` runs), `results/EXP-032/final_graphs.npz` (`64` adjacency + spin arrays), `results/EXP-032/summary.json`, `results/EXP-032/q1_deep_movie_data.json`

---

## 1. Executive Summary & Binding Rulings

1. **Pre-Registration, Code Exactness & Zero-Import Verification — PASS**:
   - Strictly obeys Golden Library Rule #1 (`ed9026b -> dabfbc5 -> results/EXP-032/`), uses fresh disjoint seed stream `np.random.SeedSequence([32032, 61])`, stays well inside budgets (**`53.60 s <= 240 s`** runtime; **`0.162 MB = 169,888 bytes <= 15 MB`** outputs), and contains **`0` Cyrillic characters** across all audited files.
   - Exact coupled `q = 1` spin heat-bath + exact-Hastings connected add/del + symmetric connected 2-edge switch detailed balance and exact incremental local Ollivier–Ricci updates are verified with zero imposed degree-4, bipartition, square-counting, or coordinate terms in $H(S, G)$.
   - Passes `4/4` unit tests (`pytest -q -p no:cacheprovider tests/test_exp032.py`), `reports/verification/check_032.py` (`mismatches = 0`), full **100% zero-import SciPy HiGHS LP audit across all `64/64` saved final graphs (`7,180` edges, `0` integer/boolean mismatches, `max |diff| = 2.842e-14`)**, and bit-exact verification of all three `q1_deep_movie_data.json` final frames (`step = 72000, T = 0.08`) against `final_graphs.npz`.
2. **Pre-Registered Gate Outcomes — `0/2` PASS (`H076a [REFUTED]`, `H076b [REFUTED]`)**:
   - Independent `10,000`-resample bootstrap confirms `summary.json` verbatim: `H076a_g1_bipartition_and_flatness` **FAILS** (`1/8` bipartite at `N = 48`, `0/8` at `N = 64`; `rms_kappa = 0.1097 / 0.1260 > 0.090` and above `pure_deep_ricci_flat`'s `0.1025 / 0.1103`), and `H076b_g2_non_pinched_2d_extension` **FAILS** on three specific sub-conditions (`N = 48` `min_bal_cut_3c = 6 < 8` from one necked seed `s5`; `N = 64` `dist_ratio_bip_3c = null` due to `0/8` bipartite; `N = 64` `reeb_1width = 5.875 < 6.0` from one elongated seed `s4`, while `7/8` other seeds reach `6`).
3. **Key Forensic Discoveries Explaining Both Paradoxes**:
   - **Paradox #1 Solved by an Exact Curvature Quantization Theorem**: For every degree-4 edge $e = \{u, v\}$ participating in zero $3$-cycles and zero $5$-cycles, exact $\alpha = \frac{1}{2}$ Ollivier–Ricci curvature satisfies $\kappa_{\mathrm{OR}}(u, v) = (M(u, v) - 2)/4 \in \{-1/2, -1/4, 0, +1/4\}$ where $M(u, v) \in \{0, 1, 2, 3\}$ is the maximum matching of $4$-cycles across $(A_u, B_v)$ (verified **`3,508 / 3,508` with `0` exceptions** across `EXP-032`). Because AF spins purge $3$- and $5$-cycles (`67.9% / 59.5%` of degree-4 edges are odd-(3,5)-free vs only `14.1% / 14.0%` in `pure_deep_ricci_flat`), `af_q1_deep_ricci_flat` is **far closer to a 2D square lattice** (`63.5% / 53.3%` flat edges, `31.3% / 21.3%` all-flat vertices, `squares/N = 1.016 / 0.965`), YET every residual non-flat edge in its odd-(3,5)-free bulk is quantized at $|\kappa| \ge 1/4$ (**`4x` higher $\kappa^2$** than the $|\kappa| = 1/8$ half-quantum cushion that `pure_deep_ricci_flat` exploits via pentagons/triangles on `40.4% / 44.9%` of its edges!).
   - **Paradox #2 Solved by a $q = 1$ Magnetization Conservation Law + Curvature Freezing**: Although `6x` deeper $q = 1$ annealing cuts the energy gap to the ideal flat torus in half (`+46.34 / +81.16` vs `+97.32 / +147.11` in `EXP-030`) and drops frustrated edges to `3.4%–3.8%` (`1–6` isolated triangle/pentagon edges per graph), **`8/15` non-bipartite runs froze with sublattice magnetization $|M| = 2$**. On any $4$-regular graph, $|E_{++}| - |E_{--}| = 2M$, which **algebraically forces $\ge 4$ same-sign frustrated edges** with **ZERO** spin-improving 2-edge switches (`spin_imp_sw = 0` in `5/7` non-bipartite `N = 48` seeds and `1/8` `N = 64` seeds) until a spin flips over a `+9.60` barrier. Even when $M = 0$, distant `++`/`--` pairs occur with probability `2.1e-4`–`8.8e-4` and face median curvature barriers `+15.75`–`+24.94` against `-9.60` spin gain, while `6/8` `N = 64` seeds trap non-adjacent degree-5 pairs (`d5_adj = 0`) as the graph freezes completely by stage `s12` (`T = 0.273`).
   - **Cautionary Geometric Discovery in Bipartite `N = 48, s2`**: The single spontaneously bipartite `af_q1_deep_ricci_flat` graph (`E_spin = -230.40`, `85.4%` flat edges, `bal = 12, rw = 6, dm = 7`) still retains `14` quantized `±0.25` edges (`E_ricci = +21.00`) AND **`27` flat (`kappa = 0`) edges lying in `3` squares** via `8` $K_{2,3}$ motifs — proving that exact $\kappa_{\mathrm{OR}} = 0$ enforces $M(u, v) = 2$, not `2` squares per edge.

| Audit Target | Gate / Check Outcome | Binding Role 6 Ruling | Key Verified Evidence |
|---|---|---|---|
| **Pre-Registration, Code & Raw Data (`EXP-032`)** | `ed9026b -> dabfbc5 -> data`; `4/4` tests; `64/64` HiGHS LP (`7,180` edges) | **PASS** | `53.60 s <= 240 s`, `0.162 MB <= 15 MB`, `0` Cyrillic, `0` integer mismatches, `max |diff| = 2.842e-14`, `3/3` movie final frames bit-exact. |
| **`H076a`** ($q = 1$ AF + 6x deep Ricci-flatness bipartition & flatness) | `H076a_g1` **FAIL** (`N = 48` & `N = 64`) | **`[REFUTED]`** | `1/8` (`N = 48`) & `0/8` (`N = 64`) bipartite (< `6/8`); `rms_kappa = 0.1097 / 0.1260` (> `0.090` and > `pure` `0.1025 / 0.1103`), despite superior `frac_flat_edges = 0.635 / 0.533` & `squares/N = 1.016 / 0.965`. |
| **`H076b`** (Non-pinched, anti-tube, size-growing 2D extension) | `H076b_g2` **FAIL** (`N = 48` `min_bal`, `N = 64` `bip_3c` & `rw`) | **`[REFUTED]`** | Passes `8/8` 3-connected (15/16 4-connected), `r3c = 1.205 / 1.239`, growing `mean_dist` (`3.494 -> 3.898`), `d_s_loc_15 = 1.760`, `p6N = 6.95`, `rw/d = 0.752`. Fails `N = 48` `min_bal_cut_3c = 6 < 8` (`s5`), `N = 64` `bip_3c = null`, and `N = 64` `rw = 5.875 < 6.0` (`s4`). |
| **Evidence Ledger & Counters** | `0/2` gates passed | **UNCHANGED (`13/28`)** | `SPACE: 2/4`, `LOCALITY: 2/4`, `REALITY: 0/4`, `proved_theorems: 11` unchanged. |

---

## 2. Git Pre-Registration, Hygiene & Code Exactness Audit

1. **Git Pre-Registration Chronology (Golden Library Rule #1) — PASS**:
   - `ed9026b` (`2026-12-27 19:52:50 UTC`): Froze `experiments/EXP-032/SPECIFICATION.md` (`94` lines) strictly before any code. `git diff ed9026b..HEAD -- experiments/EXP-032/SPECIFICATION.md` is empty.
   - `dabfbc5` (`19:56:18 UTC`): Committed `experiments/EXP-032/run_exp032.py` (`1,421` lines), `tests/test_exp032.py`, `reports/verification/check_032.py`, `src/emergence/visualize_exp032.py`, and `assets/render_exp032_movie.py`. `git diff dabfbc5..HEAD -- experiments/EXP-032/` is empty.
   - `results/EXP-032/*`: All four primary output files carry UTC timestamp `2026-12-27 19:57:14 UTC`, strictly after `dabfbc5`.
   - *Working-tree note*: One harmless 2-line uncommitted visual tweak exists in `src/emergence/visualize_exp032.py` (`ylim_top=3.45`, `loc="upper left"` for legend placement), completely outside simulation, data, and gate evaluation.
2. **Budgets, Seed Disjointness & Language Hygiene — PASS**:
   - **Runtime**: `53.60 s <= 240 s` (`4.5x` below budget).
   - **Output footprint**: `169,888 bytes = 0.162 MB <= 15 MB` (`runs.csv` `27,139 B`, `summary.json` `36,345 B`, `final_graphs.npz` `49,469 B`, `q1_deep_movie_data.json` `56,935 B`).
   - **Seed stream**: `np.random.SeedSequence([32032, 61])` is strictly disjoint across all `58` unique `SeedSequence` streams in `experiments/`.
   - **Language hygiene**: `0` Cyrillic characters across all `9` EXP-032 source, test, verifier, visual, and data files.
3. **Hamiltonian, Detailed-Balance, Incremental ORC & Geometry Diagnostic Audit — PASS**:
   - **Zero imposed spatial priors**: Verified line-by-line in `run_exp032.py` that $H(S, G) = -J \sum_{\{i,j\}\in E} S_i S_j + \gamma \sum_{e \in E} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_i (d_i - 4)^2$ contains zero hard degree-4 constraint, zero hard bipartition constraint, zero explicit square counting, and zero coordinates (`emergence.layout3d` runs exclusively inside `_snap` for rendering).
   - **Exact Markov kernel**: `_run_stage_numba` combines `8` exact single-spin Gibbs heat-bath updates ($q = 1$, $P(S_i = +1) = (1 + e^{-2 J h_i / T})^{-1}$) with a 50/50 split of (a) exact-Hastings connected add/del using iterative Tarjan non-bridge counting (`_list_non_bridges_numba`) with exact tree (`b_cur == 0`) and clique (`a_cnt == 0`) boundary factors, and (b) strictly symmetric connected 2-edge switches preserving $m$ and degrees.
   - **Exact incremental local ORC**: Recomputes $\kappa_{\mathrm{OR}}(a, b)$ strictly for present edges touching $U = N_{\mathrm{old}}[u] \cup N_{\mathrm{old}}[v]$ (or union of 4 closed 1-neighborhoods for switches), which is mathematically exact and checked by full-recomputation assertions (`A2`, `deg`, `sum_k2 < 1e-10`, `kmat < 1e-12`, connectivity) at the end of every run.
   - **Exactness of `compute_reeb_1width` & `compute_balanced_cuts`**: `compute_reeb_1width` is strictly vertex-permutation-invariant (`min_s max_{layer, 2-step comp} diam_G(comp)`). `compute_balanced_cuts` deterministically evaluates both signs `±v2` of the Fiedler vector (`sweep_cut_min` over $k \in [\lfloor N/4 \rfloor, \lceil 3N/4 \rceil]$ and greedy Kernighan–Lin 1-for-1 swap refinement from the half-bisection). *Auditor caveat*: On symmetric tori with degenerate $\lambda_2 = \lambda_3$ (such as $C_8 \square C_8$), the Fiedler basis choice can yield a non-minimal bisection (`bal_cut = 24` vs true `16` on $C_8 \square C_8$), whereas on all `32/32` Ricci-flat graphs in `EXP-032` the Fiedler eigenvalue is simple (`l3/l2 >= 1.04`) and KL provides a certified upper bound on min-bisection (making any `bal_cut <= 6` a strict certificate of a narrow cut).
   - **Tests & Verifier**: `pytest -q -p no:cacheprovider tests/test_exp032.py` passes **`4/4` in `11.74 s`** (including exact Boltzmann detailed balance across all `38` connected graphs on `N = 4` with `q = 1`); `reports/verification/check_032.py` passes cleanly (`64 graphs verified (16 full SciPy HiGHS LP + Reeb 1-width) | max_raw_diff=2.842e-14 | max_reagg=0.000e+00 | mismatches=0`).

---

## 3. Full 100% Zero-Import Raw-Data, Movie & Bootstrap Audit

A standalone zero-import audit script independently recomputed exact SciPy HiGHS LP Ollivier–Ricci curvature across **all `64/64` saved final graphs (`7,180` edges — 100% coverage)** together with exact `reeb_1width`, `node_connectivity`, `bal_cut`, `sweep_cut_min`, `d_s_loc_4..15`, `p6_over_inv_n`, `triangles`, `squares`, `pentagons`, `odd_cycle_free`, `frustrated_edge_frac`, `lambda_2`, `mean_dist`, `diam`, and `final_energy`:

1. **All `64/64` Graphs (`7,180` Edges) — PASS**:
   - Symmetry, zero diagonal, binary adjacency, `S in {-1, +1}^(1 x N)`, and connectivity: **`64/64` PASS**.
   - Integer/boolean columns (`n_edges`, `triangles`, `squares`, `pentagons`, `odd_cycle_free`, `node_connectivity`, `is_3connected`, `bal_cut`, `sweep_cut_min`, `diam`, `reeb_1width`, `perfect_flat_surface`): **`0` mismatches**.
   - Floating-point columns: **`max |diff| = 2.842e-14`** on `final_energy`, **`1.388e-17`** on `rms_kappa`, **`1.041e-17`** on `mean_kappa`, and **`0.000e+00`** on all remaining 17 columns (`mean_deg`, `frac_deg4`, `frac_flat_edges`, `frac_all_flat_verts`, `triangles_per_n`, `squares_per_n`, `pentagons_per_n`, `frustrated_edge_frac`, `lambda_2`, `mean_dist`, `reeb_1width_over_diam`, `d_s_loc_4..15`, `p6_over_inv_n`).
2. **Movie Bit-Exact Audit (`q1_deep_movie_data.json` vs `final_graphs.npz`, `N = 48, s = 0`) — PASS**:
   - `af_q1_deep_ricci_flat` (`9` frames, `s16`, `step = 72000`, `T = 0.08`): `edges_exact = True`, `flat_exact = True`, `spin0_exact = True`, `rms_k = 0.126`, `frac_flat = 0.562`, `bip = False`, `md = 3.32`. (Note: **completely frozen from stage `s12` `T = 0.273` through `s16` `T = 0.08`** — identical `k = 0.126, fl = 0.562, d = 3.32` across the final `18,000` steps!)
   - `pure_deep_ricci_flat` (`9` frames, `s16`, `step = 72000`, `T = 0.08`): `edges_exact = True`, `flat_exact = True`, `spin0_exact = True`, `rms_k = 0.104`, `frac_flat = 0.604`, `bip = False`, `md = 3.47`. (Continues relaxing through `s12 -> s14 -> s16`: `k = 0.109 -> 0.106 -> 0.104`, `fl = 0.521 -> 0.562 -> 0.604`!)
   - `af_q1_only_null` (`9` frames, `s16`, `step = 72000`, `T = 0.08`): `edges_exact = True`, `flat_exact = True`, `spin0_exact = True`, `rms_k = 0.354`, `frac_flat = 0.125`, `bip = True`, `md = 2.99` (turns bipartite at stage `s10`, `T = 0.505`).
3. **Independent `10,000`-Resample Bootstrap Gate Audit (`0/2` PASS — Verbatim Match to `SPECIFICATION.md` & `summary.json`)**:

| Arm | `N` | `bip` | `3c` | `min_bal` | `rms_kappa` [95% CI] | `frac_flat` [95% CI] | `sq/N` | `r3c` [95% CI] | `ds15` | `rw (rw/d)` |
|---|---:|---:|---:|---:|---|---|---:|---|---:|---|
| `af_q1_deep_ricci_flat` | `48` | `1/8` | `8/8` | `6` | `0.1097 [0.1020, 0.1169]` | **`0.635 [0.585, 0.705]`** | **`1.016`** | **`1.2050 [1.1754, 1.2336]`** | `1.637` | `5.00 (0.733)` |
| `af_q1_deep_ricci_flat` | `64` | `0/8` | `8/8` | `10` | `0.1260 [0.1206, 0.1321]` | **`0.533 [0.493, 0.573]`** | **`0.965`** | **`1.2395 [1.2080, 1.2837]`** | **`1.760`** | `5.88 (0.752)` |
| `pure_deep_ricci_flat` | `48` | `0/8` | `8/8` | `6` | **`0.1025 [0.1002, 0.1045]`** | `0.521 [0.496, 0.551]` | `0.615` | `1.1720 [1.1393, 1.2036]` | `1.632` | `4.63 (0.723)` |
| `pure_deep_ricci_flat` | `64` | `0/8` | `8/8` | `9` | **`0.1103 [0.1075, 0.1132]`** | `0.455 [0.424, 0.486]` | `0.615` | `1.2227 [1.1978, 1.2520]` | `1.754` | `5.63 (0.784)` |
| `af_q1_only_null` | `48` | `8/8` | `8/8` | `14` | `0.3452 [0.3375, 0.3547]` | `0.161 [0.122, 0.193]` | `0.448` | `1.0381 [1.0333, 1.0446]` | `2.007` | `4.00 (0.733)` |
| `af_q1_only_null` | `64` | `7/8` | `8/8` | `22` | `0.3770 [0.3666, 0.3871]` | `0.102 [0.088, 0.115]` | `0.354` | `1.0343 [1.0301, 1.0386]` | `2.384` | `4.38 (0.729)` |
| `deg4_null` | `48` | `0/8` | `8/8` | `14` | `0.2918 [0.2768, 0.3049]` | `0.095 [0.076, 0.115]` | `0.216` | `1.0062 [0.9961, 1.0148]` | `2.020` | `4.38 (0.854)` |
| `deg4_null` | `64` | `0/8` | `8/8` | `18` | `0.3362 [0.3236, 0.3492]` | `0.056 [0.045, 0.067]` | `0.162` | `0.9992 [0.9928, 1.0061]` | `2.383` | `5.00 (0.979)` |

- **`H076a_g1_bipartition_and_flatness`: FAIL -> `H076a [REFUTED]`** — passes `tri_hi < pure_tri_lo`, `rms_hi < af_null_rms_lo`, `mean_deg in [3.85, 4.15]` at both sizes, and `N = 48` `frac_flat >= 0.55`; fails `bip >= 6`, `tri/N <= 0.02` (`0.026 / 0.025`), `pent/N <= 0.05` (`0.206 / 0.275`), `rms_kappa <= 0.090`, `rms_hi < pure_rms_lo`, and `N = 64` `frac_flat >= 0.55` (`0.533`).
- **`H076b_g2_non_pinched_2d_extension`: FAIL -> `H076b [REFUTED]`** — passes `n_3c >= 6` (`8/8` at both sizes), `r3c >= 1.18` & CI separation from both nulls at both sizes, `N = 48` `dist_ratio_bip_3c = 1.191`, `N = 64` `min_bal_cut_3c = 10 >= 8`, size-growing `mean_dist` (`3.494 [3.422, 3.571] -> 3.898 [3.792, 4.021]`), `d_s_loc_15 = 1.760 >= 1.60`, `p6_over_inv_n = 6.950 >= 2.0`, and `reeb_1width_over_diam = 0.752 >= 0.70`; fails strictly on `N = 48` `min_bal_cut_3c = 6 < 8`, `N = 64` `dist_ratio_bip_3c = null` (`0/8` bipartite), and `N = 64` `reeb_1width = 5.875 < 6.0`.

---

## 4. Forensic Diagnosis #1 — Paradox #1 (Higher `frac_flat_edges` & Exact 2D `squares/N = 1.0`, Yet Higher `rms_kappa`)

Paradox #1 is resolved completely by an **exact mathematical quantization theorem** on degree-4 edges:

> **Exact Odd-(3,5)-Free 4-Regular Curvature Quantization**: Let $e = \{u, v\}$ be an edge with $d_u = d_v = 4$ that lies in **zero $3$-cycles and zero $5$-cycles**. Let $A_u = N(u) \setminus \{v\}$ and $B_v = N(v) \setminus \{u\}$. Then $A_u \cap B_v = \emptyset$ and every $(x, y) \in A_u \times B_v$ satisfies $d_G(x, y) \in \{1, 3\}$ (never $2$, as any $2$-path $x - z - y$ closes a $3$- or $5$-cycle through $\{u, v\}$). In the $\alpha = \frac{1}{2}$ integer min-cost flow of mass $6/8$, each edge of a maximum bipartite matching of size $M(u, v) \in \{0, 1, 2, 3\}$ between $A_u$ and $B_v$ transports $1/8$ at cost $1$, while each remaining unmatched pair transports at exact cost $4/8$ (whether via $3 + 1$ directly or $2 + 2$ via $u \to y, x \to v$). Hence $8 W_1 = 6 + 2(3 - M(u, v)) = 12 - 2 M(u, v)$ is **strictly even**, giving the exact quarter-integer spectrum:
> $$\kappa_{\mathrm{OR}}(u, v) = \frac{M(u, v) - 2}{4} \in \left\{-\frac{1}{2},\; -\frac{1}{4},\; 0,\; +\frac{1}{4}\right\}.$$
> Consequently, a degree-4 edge can achieve the **half-quantum** curvature $|\kappa_{\mathrm{OR}}| = \frac{1}{8}$ (or $\frac{3}{8}$) **if and only if it participates in a $3$-cycle or a $5$-cycle** (whose $d(x, y) = 2$ or $0$ path cuts $W_1$ by $1/8$ and slashes $\kappa^2$ by **`4x`**, from $1/16$ down to $1/64$).

**Zero-Exception Verification Across All `7,180` Edges of `EXP-032`**:
- Across all `64` final graphs, **`3,508 / 3,508` (`100%`, `0` exceptions)** degree-4 edges free of $3$- and $5$-cycles obey $\kappa_{\mathrm{OR}}(u, v) = (M(u, v) - 2)/4$, with **`0`** edges at $|\kappa| \in \{1/8, 3/8\}$. Conversely, all **`2,106`** degree-4 edges with $|\kappa| \in \{1/8, 3/8\}$ lie in a triangle or pentagon.

| Arm (`N`) | Odd-(3,5)-Free Deg-4 Edges (`flat%`, `cond_rms_nf`) | `k = 0` (`%` edges) | `|k| = 1/8` (`%` edges, `% sum_k2`) | `|k| = 1/4` (`%` edges, `% sum_k2`) | Non-Deg4 Edges (`% sum_k2`) | Conditional `rms(|k|>0)` | Pooled `rms_kappa` |
|---|---|---|---|---|---|---:|---:|
| `af_q1_deep` (`48`) | **`67.9%`** (`82.5%` flat, `0.2500`) | **`63.5%`** | `21.1%` (`27.1%`) | **`13.2%` (`67.5%`)** | `18` (`2.7%`) | **`0.1824`** | `0.1102` |
| `pure_deep` (`48`) | `14.1%` (`81.3%` flat, `0.2500`) | `52.1%` | **`40.4%` (`60.2%`)** | `6.3%` (`37.2%`) | `10` (`1.4%`) | **`0.1482`** | `0.1025` |
| `af_q1_deep` (`64`) | **`59.5%`** (`77.4%` flat, `0.2529`) | **`53.2%`** | `24.1%` (`23.7%`) | **`15.5%` (`60.8%`)** | **`70` (`8.4%`)** | **`0.1847`** | `0.1263` |
| `pure_deep` (`64`) | `14.0%` (`68.6%` flat, `0.2500`) | `45.5%` | **`44.9%` (`57.6%`)** | `7.2%` (`36.9%`) | `30` (`3.0%`) | **`0.1495`** | `0.1104` |

**Mechanistic Explanation of Paradox #1**:
1. AF spin coupling succeeds dramatically in pushing the bulk graph into the locally bipartite square-lattice regime (`triangles/N`: `5x` lower; `pentagons/N`: `3–4x` lower; `odd-(3,5)-free` degree-4 edges: **`67.9% / 59.5%`** vs `14.1% / 14.0%` in `pure_deep_ricci_flat`; `frac_all_flat_verts`: **`31.3% / 21.3%`** vs `14.1% / 8.4%`; `squares/N = 1.016 / 0.965` right at the exact 2D torus value `1.00`).
2. However, purging pentagons eliminates the $|\kappa| = 1/8$ half-quantum cushion! Thus `pure_deep_ricci_flat` parks **`40.4% / 44.9%`** of its edges in cheap pentagon/triangle-cushioned $|\kappa| = 1/8$ defects (`cond_rms(|k|>0) = 0.148–0.150`), whereas `af_q1_deep_ricci_flat` pays the quantized $|\kappa| = 1/4$ (`4x` larger $\kappa^2$) penalty on every residual non-flat edge (`cond_rms(|k|>0) = 0.182–0.185`, with $|\kappa| = 1/4$ alone generating **`67.5% / 60.8%`** of $\sum \kappa^2$).
3. Frustrated edges themselves account for only **`5.2%` (`N = 48`) / `9.0%` (`N = 64`)** of total $\sum \kappa^2$ (`94.8% / 91.0%` resides on satisfied edges!). At `N = 64`, trapped degree-5 defect pairs add a secondary penalty (`70` non-deg4 edges, `0%` flat, contributing `8.4%` of $\sum \kappa^2$ vs `3.0%` in `pure_deep_ricci_flat`).

---

## 5. Forensic Diagnosis #2 — Paradox #2 (Why Only `1/8` Bipartite at `N = 48` & `0/8` at `N = 64`?)

The thermodynamic ground state (ideal flat $C_6 \square C_8$ / $C_8 \square C_8$ Néel torus: $H = -230.40$ at `N = 48`, $-307.20$ at `N = 64`) remains strictly uncontested: `q = 1` + `6x` deeper annealing cut the frozen energy gap roughly in half compared to `EXP-030` (`af_q1_deep_ricci_flat` mean $H = -184.06$ at `N = 48`, gap `+46.34` vs `+97.32`; $-226.04$ at `N = 64`, gap `+81.16` vs `+147.11`), and reduced frustration from `9.4%–9.9%` down to just **`3.4%–3.8%` (`1–6` isolated edges per graph)**. Removing those `1–6` frustrated edges makes **100% (`16/16`)** of the graphs bipartite (`bip_wo_f = True`), every single spin state is a strict 1-spin-flip local minimum (`unstab_S = 0`), and **100% of frustrated edges lie in a triangle (`3`-cycle) or pentagon (`5`-cycle)** (mostly isolated `2`-vertex disclinations, not domain walls).

Four concrete kinetic lock-in mechanisms explain why these last `1–6` frustrated edges did not clear (while `af_q1_only_null` reached `8/8` and `7/8` bipartite):

1. **Exact $q = 1$ Sublattice Magnetization Conservation Trap (`8/15` Non-Bipartite Seeds Frozen at $|M| = 2$)**:
   On any graph with spins $S \in \{-1, +1\}^N$ and magnetization $M = \sum_i S_i = N_+ - N_-$, summing degrees over $V_+$ and $V_-$ yields the exact algebraic identity:
   $$|E_{++}| - |E_{--}| = \frac{1}{2}\!\left(\sum_{i \in V_+} d_i - \sum_{i \in V_-} d_i\right) \;\stackrel{d_i \equiv 4}{=}\; 2 M.$$
   Whenever a $4$-regular graph freezes with even a **single excess spin ($|M| = 2$)**, it is **mathematically impossible for any sequence of degree-preserving 2-edge switches at fixed $S$ to eliminate the last $4$ same-sign frustrated edges**! In our data:
   - `N = 48`: `s4` (`0 ++, 4 --`, `|M|=2`), `s5` (`0 ++, 4 --`, `|M|=2`), `s6` (`4 ++, 0 --`, `|M|=2`), `s1` (`1 ++, 0 --`, two `+1` deg-5 vertices), and `s7` (`2 ++, 1 --`, adjacent/blocked) ALL have **`0` spin-improving 2-edge switches (`spin_imp_sw = 0 / 18,240`)**!
   - `N = 64`: `s1` (`0 ++, 3 --`, `|M|=2`, two `+1` deg-5 vertices) has **`0` spin-improving 2-edge switches**, and `s0, s2, s3, s4` all have `|M| = 2` (`|E++| - |E--| = ±3` or `±4`), locking at least `3–4` excess same-sign frustrated edges until a spin flips.
   - Because almost all frustrated edges are isolated (`f_comp_verts = 2`), every endpoint has `3` satisfied and `1` frustrated neighbor, so flipping a single spin to restore $M = 0$ faces an energy barrier $\Delta E_{\text{spin}} = 4|J| = +9.60$ ($e^{-9.60/0.273} = 5.3 \times 10^{-16}$ — completely frozen below $T \approx 0.5$!).
2. **Curvature-Barrier Lock-In on Rare Distant `++`/`--` Switches (`M = 0` Seeds)**:
   Even when opposite-sign `++` and `--` frustrated edges coexist (`N = 48 s0, s3`; `N = 64 s5, s6, s7`), spin-improving 2-edge switches (`d_spin = -9.60`) are needle-in-a-haystack rare (**`7–17` out of `18,240–33,540`** ordered draws, proposal probability `2.1e-4`–`8.8e-4`) AND connect **spatially separated** defects (`mean_d = 2.89–4.60`, `min_d = 3` in `s0, s2, s3, s5, s6`). Switching them introduces two long-range shortcuts that shatter local 4-cycles, paying median curvature barriers **`d_ric = +24.94` (`N = 48 s0`, `0/16` switches have `dH < 0`, min `dH = +7.65`)**, **`+21.00` (`N = 64 s5`, `2/16` `dH < 0`)**, and **`+15.75` (`N = 64 s6`, `2/16` `dH < 0`)** — swamping the `-9.60` spin gain.
3. **Single-Edge Deletion Degree Barrier**:
   Directly deleting a frustrated edge on degree-4 endpoints gains `d_spin = -2.40` but pays `d_deg = +12.0` (`2 * 6.0 * 1^2`) plus `d_ric = +2.1` to `+6.3`, giving mean barrier **`dH = +11.72` to `+15.91`** (`min = +8.22`).
4. **Separated Non-Adjacent Degree-5 Defect Pairs (`6/8` `N = 64` Seeds + `N = 48 s1, s7`)**:
   In `6/8` `N = 64` seeds (`s0, s1, s2, s3, s4, s7`), `n_edges = 129` or `130` (`E_deg = 12.0–24.0`), and in **100% of cases (`d5_adj = 0`)** the degree-5 vertices are separated by distance `2–6`. Once diffused apart above the freezing temperature, single-edge deletion cannot annihilate two non-adjacent degree-5 vertices, and the movie confirms `af_q1_deep_ricci_flat` freezes completely from stage `s12` (`T = 0.273`) onward (`25%` of the run spent with zero net relaxation).

---

## 6. Anti-Tube & Spatial Geometry Audit (Including Bipartite `N = 48, s2`)

### 6.1 Comparison Against 2D Torus & 1D Tube References

| Graph / Ensemble (`N`) | `bal_cut` | `sweep_min` | `lambda_2` | `l3 / l2` | `reeb_1w` | `diam` | `rw / d` | `mean_dist` | `d_s_loc(15)` | Volume Growth `V(1..5)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`C6 x C8` (`48`, 2D torus)** | `12` | `12` | `0.586` | `1.00` | `6` | `7` | `0.857` | `3.574` | `1.834` | `[5.0, 13.0, 24.0, 35.0, 43.0]` |
| **`C4 x C12` (`48`, 1D tube)** | `8` | `8` | `0.268` | `1.00` | `6` | `8` | `0.750` | `4.085` | `1.223` | `[5.0, 12.0, 20.0, 28.0, 36.0]` |
| `af_q1_deep` (`48`, mean) | `11.8` | `9.8` | `0.359` | `2.07` | `5.00` | `6.88` | `0.733` | `3.494` | `1.637` | `[5.0, 13.1, 24.5, 36.1, 44.4]` |
| `af_q1_deep N=48 s2` (bipartite) | `12` | `12` | `0.384` | `1.33` | `6` | `7` | `0.857` | `3.628` | `1.601` | `[5.0, 12.6, 22.8, 33.9, 43.0]` |
| `af_q1_deep N=48 s5` (necked!) | **`6`** | **`4`** | **`0.174`** | **`4.59`** | `4` | `7` | `0.571` | `3.647` | **`1.434`** | `[5.0, 13.4, 23.9, 32.8, 41.4]` |
| `pure_deep N=48 s0` (necked!) | **`6`** | **`6`** | **`0.209`** | **`3.55`** | `4` | `7` | `0.571` | `3.470` | **`1.484`** | `[5.0, 14.3, 25.9, 34.9, 43.9]` |
| **`C8 x C8` (`64`, 2D torus)** | `24`* | `20` | `0.586` | `1.00` | `8` | `8` | `1.000` | `4.063` | `1.993` | `[5.0, 13.0, 25.0, 39.0, 51.0]` |
| **`C4 x C16` (`64`, 1D tube)** | `8` | `8` | `0.152` | `1.00` | `6` | `10` | `0.600` | `5.079` | `1.223` | `[5.0, 12.0, 20.0, 28.0, 36.0]` |
| `af_q1_deep` (`64`, mean) | `15.1` | `11.0` | `0.282` | `1.76` | `5.88` | `7.88` | `0.752` | `3.898` | `1.760` | `[5.0, 13.5, 26.1, 41.3, 54.6]` |
| `af_q1_deep` (`64`, `7/8` non-s4) | `15.7` | `11.1` | `0.295` | `1.80` | **`6.00`** | `7.71` | **`0.781`** | `3.839` | **`1.793`** | `[5.0, 13.6, 26.4, 42.2, 55.9]` |
| `af_q1_deep N=64 s4` (tube-like!) | `11` | `10` | `0.197` | `1.44` | **`5`** | **`9`** | **`0.556`** | `4.308` | **`1.531`** | `[5.0, 13.2, 24.0, 34.9, 45.8]` |
| `pure_deep` (`64`, mean) | `14.1` | `10.1` | `0.284` | `1.58` | `5.63` | `7.25` | `0.784` | `3.856` | `1.754` | `[5.0, 13.9, 26.5, 41.1, 55.0]` |

*\*On degenerate $C_8 \square C_8$, Fiedler-KL returns `24` (true min-bisection is `16`).*

### 6.2 Key Geometric Audit Findings
1. **Verified Necked / Elongated Outliers (`N = 48 s5`, `pure N = 48 s0`, `N = 64 s4`)**:
   - `af_q1_deep_ricci_flat N = 48 s5` (`bal_cut = 6`, `sweep_cut_min = 4` at `k = 23`, `l3/l2 = 4.59`, `ds15 = 1.434`, `rw/d = 0.571`) is a **genuine 4-edge-necked dumbbell** splitting `23` vs `25` vertices, which caused `H076b` to fail `min_bal_cut_3c >= 8` at `N = 48`. `pure_deep_ricci_flat N = 48 s0` (`bal = 6, swp = 6, l3/l2 = 3.55, ds15 = 1.484`) shows the same mild necking.
   - `af_q1_deep_ricci_flat N = 64 s4` (`rw = 5, dm = 9, rw/d = 0.556 < C4xC16`, `ds15 = 1.531`, `V(5) = 45.8`, flat BFS cross-section `[1, 4, 8, 9, 10, 9, 8, 9, 5, 1]`) is an **elongated quasi-1D tube** that inflates `r3c` to `1.377` while pulling the `N = 64` mean `reeb_1width` from `6.00` down to `5.875`.
   - Crucially, the **other `7/8` `N = 64` `af_q1_deep_ricci_flat` seeds (`s0–s3, s5–s7`)** are genuinely non-tubular, 4-connected, 2D-like defect-rich surfaces (`bal_cut = 10–21`, `swp = 9–14`, `rw = 6`, `rw/d = 0.750–0.857`, `ds15 = 1.690–1.895`, `V(1..5) = [5.0, 13.6, 26.4, 42.2, 55.9]` cleanly above `C4xC16`'s `[5.0, 12.0, 20.0, 28.0, 36.0]`).
2. **Anatomical Audit of Bipartite `af_q1_deep_ricci_flat N = 48, s2` (A Crucial Cautionary Finding)**:
   - `s2` is `100%` degree-4, `4`-connected, strictly bipartite (`0` frustrated edges, exact spin ground state `E_spin = -230.40`), with macroscopic geometry matching `C6 x C8` almost identically (`bal = 12, swp = 12, rw = 6, dm = 7, rw/d = 0.857, md = 3.628, V(1..5) = [5.0, 12.6, 22.8, 33.9, 43.0]`).
   - Yet `s2` still has `E_ricci = +21.00` (`rms_kappa = 0.0955`: `82` edges at `0.0`, `7` at `-0.25`, `7` at `+0.25` — **zero `±0.125` edges**, confirming our quantization theorem!) and **`57` squares (`> 48` on a torus!)**.
   - Inspecting `(squares_through_edge, kappa)` on `s2` reveals `{(1, -0.25): 4, (2, -0.25): 3, (2, 0.0): 55, (3, 0.0): 27, (3, +0.25): 1, (4, +0.25): 6}`, with **`8` $K_{2,3}$ vertex pairs** (`>= 3` common neighbors) and only `17/48` ideal planar `[2,2,2,2]` 2D grid stars! Because $\kappa_{\mathrm{OR}} = 0 \iff M(u, v) = 2$, an edge can sit in **`3` squares** (two sharing a $K_{2,3}$ pair) and STILL have **exact zero Ollivier–Ricci curvature (`27/82` flat edges in `s2`)**!

---

## 7. Next-Step Mechanistic Guidance

To decisively test whether the **true Boltzmann equilibrium** of this exact coordinate-free Hamiltonian $H(S, G)$ at $N = 48, 64$ crystallizes to defect-free flat 2D surfaces (`rms_kappa = 0`) versus a $K_{2,3}$-branched flat manifold or a glass — without adding any coordinates, hard constraints, or explicit square counting:

1. **Test #1 (Zero Hamiltonian Change — Pure Exact Sampling Cure)**: Keep the **exact same $H(S, G)$**, and replace single-trajectory geometric annealing with **Parallel Tempering (Replica Exchange)** across `12–16` replicas spanning $T \in [0.15, 6.0]$ coupled with **exact Wolff / Swendsen–Wang AF cluster flips** (preserving exact detailed balance at fixed $G$). Replica exchange lets cold states escape the $T \approx 0.4$ curvature-freezing wall, while cluster flips break the $|M| = 2$ same-sign parity trap (`|E++| - |E--| = 2M`) and separated degree-5 pairs without needing a `+9.60` single-spin barrier jump.
2. **Test #2 (Coupling-Ratio Diagnostic inside the Same $H(S, G)$)**: Lower the curvature-to-spin barrier ratio from `gamma / |J| = 10` (`24 / 2.4`, where median switch `d_ric ~ 16–25` swamps `d_spin = -9.60`) to **`gamma / |J| ~ 2–4`** (e.g., `gamma = 12.0, J = -4.0, lam = 4.0`). This keeps bipartition kinetically faster than curvature freezing while retaining identical ground-state ranking (`E_ricci = 0, E_deg = 0, E_spin = -2|J|N`).
3. **Theoretical Check for Role 2 ($M(u, v) \equiv 2$ Classification)**: Motivated by `N = 48, s2`'s `27` flat `3`-square edges, formally classify whether connected bipartite $4$-regular graphs with **exact $\kappa_{\mathrm{OR}} \equiv 0$ ($M(u, v) = 2$ everywhere) and $K_{2,3}$ motifs** exist at $N \ge 32$ and, if so, whether they compete entropically with flat 2D tori/Klein bottles (`EXP-015` classified `2`-square-per-edge graphs, NOT `M = 2` $W_1$-flat graphs!).

---

## 8. Binding Verdict & Evidence Ledger Ruling

- **`H076a` (`H076a_g1_bipartition_and_flatness`)**: **FAIL -> `H076a [REFUTED]`**.
- **`H076b` (`H076b_g2_non_pinched_2d_extension`)**: **FAIL -> `H076b [REFUTED]`**.
- **Evidence Ledger**: **UNCHANGED at `13/28`** (`METRIC: 3/4`, `SPACE: 2/4`, `LOCALITY: 2/4`, `TIME: 2/4`, `OBJECTS: 2/4`, `SCALE: 2/4`, `REALITY: 0/4`; `proved_theorems: 11` unchanged), since `0/2` pre-registered gates passed.
