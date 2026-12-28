# Adversarial Audit (Role 6) — Free-Topology Geometry Referee Report on EXP-050 (`H086a`, `H086b`, `H086c`), Exact Detailed-Balance Audit on Unconstrained Simple Graphs, Bit-Exact Replays, Pinched-Dumbbell Forensics (`s4`, `s6`), and Binding Ledger Ruling

**Reviewer**: Role 6 (Independent Hostile Skeptical Reviewer & Free-Topology Geometry Referee)  
**Date**: 2026-12-28  
**Branch / Audited HEAD**: `neon/exp050-free-topology-n64-crystallization` (`3fd6a46854a36b384f7296eee69f4bd2af2a453d`)  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration**: `experiments/EXP-050/SPECIFICATION.md` (commit `57dbeb2`, `2026-12-28 14:31:09 UTC`)
- **Runner, Pre-Data Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-050/run_exp050.py`, `tests/test_exp050.py`, `reports/verification/check_050.py`, `src/emergence/visualize_exp050.py`, `assets/render_exp050_movie.py` (commit `ff020fb`, `2026-12-28 18:03:44 UTC`)
- **Primary Data, Visuals & Verifier Fidelity Patch**: `results/EXP-050/runs.csv`, `results/EXP-050/summary.json`, `results/EXP-050/final_graphs.npz`, `results/EXP-050/free_movie_data.json`, `visualizations/figures/exp050_free_topology_n64.png`, `assets/exp050-free-topology-n64.gif`, `visualizations/interactive/exp050_free_topology_n64_live.html`, `reports/verification/check_050.py` (commit `3fd6a46`, `2026-12-28 18:19:57 UTC`)
- **Read-Only Reference Baselines**: `results/EXP-048/runs.csv`, `results/EXP-048/summary.json`, `research/astra/A01/surface.py`

---

## 1. Executive Summary & Binding Verdict

1. **BINDING SCIENTIFIC & LEDGER RULING — `H086a [REFUTED]`, `H086b [REFUTED]`, `H086c [OBSERVED]`; EVIDENCE LEDGER REMAINS AT `14/28` (STAGE 2 `SPACE` REMAINS AT `3/4`)**:
   - **`H086a` (`REFUTED`)**: Passes `26/27` atomic inequalities—including **`24/24` (`12/12` at `N = 48`, `12/12` at `N = 64`) spontaneous single-component self-connectivity** from unconstrained Erdős–Rényi initial graphs (`15/24` initially disconnected), **`12/12` exact 4-regularity** at both sizes (fully eliminating `EXP-048`'s `|E| = 129` interstitial trap), `9/12` (`75.0%`) exact flat 2D manifolds at `N = 48` (`7` compact + `2` intermediate, `0` thin), `2` compact (`L_sys = 8`, `0` thin) crystals at `N = 64`, all curvature/2-square purity bounds, and `0/24` crystallization in the matched `-3|E|` control—**but fails strictly on `n64_perfect_ge3`: `2/12` (`16.7%`) `< 3/12` (`25.0%`)**.
   - **`H086b` (`REFUTED`)**: Passes `11/12` atomic inequalities—including `12/12` 3-connectivity and full MILP certification at both sizes, `min_bal_cut_dual_lb_3c = 12 >= 8` at `N = 48`, non-overlapping `mean_dist` 95% CIs (`3.492 [3.444, 3.567] -> 4.028 [3.925, 4.136]`), `dist_ratio_bip_3c = 1.162 / 1.233`, `d_s_loc_15 = 1.856 >= 1.78` at `N = 64`, and the repaired exact `EXP-046` Reeb 1-width (`6.00 >= 5.50` at `N = 48` and `6.33 >= 6.00` at `N = 64`)—**but fails strictly on `n64_milp_lb_ge10`: `min_bal_cut_dual_lb_3c = 6 < 10`**, driven by two sub-threshold pinched `N = 64` runs (`s4` with `bal_cut = 8` and `s6` with `bal_cut = 6`, `diam = 10`, `reeb_1width = 4`).
   - **`H086c` (`OBSERVED`)**: Passes all `4/4` non-circular spin-blind comparisons against the unconstrained matched `-3|E|` control (`J = 0.0, mu = 3.0`): strictly positive paired advantage at `N = 48` (`9/12` vs `0/12`, `n10 = 9, n01 = 0`, exact one-sided sign-test `p = 1.953e-03 < 0.01`) and `N = 64` (`2/12` vs `0/12`, `n10 = 2, n01 = 0`, `p = 0.25`), and pooled `11/24` vs `0/24` (`n10 = 11, n01 = 0`, `p = 4.883e-04 < 0.001`).
   - **Evidence Ledger**: Unchanged at **`14/28`** (`METRIC 3, SPACE 3, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`), strictly honoring pre-registration discipline.

2. **Core Physical Discovery Behind the `N = 64` Refutation (Connected-Sum Dumbbell Fission Traps)**:
   - Structural dissection of `s4` and `s6` proves they are **NOT uniform 1D thin tubes**, but **genuine two-lobe 2D connected-sum dumbbells ($M_1 \# M_2$) acting as incipient fission traps** opened by removing the hard global connectivity guard.
   - In `s6`, exact Fiedler partitioning exposes a **`30 + 34` cut-4 umbilical neck** (`4` edges joining two compact, locally Ricci-flat 2D lobes of diameter `6` and `5` containing `28` and `30` flat squares), a `7.17x` spectral gap ($\lambda_3 / \lambda_2 = 0.7681 / 0.1071$), an hourglass BFS sphere profile (`1 -> 4 -> 8 -> 11 -> 8 -> [4 NECK] -> 6 -> 10 -> 9 -> 3`), and **`11/11` (`100%`) of all non-flat edges (`kappa != 0`) localized within distance `<= 1` of the cut** (zero curvature defects anywhere inside the two lobe interiors).
   - In `s4`, Fiedler partitioning exposes a **`28 + 36` cut-6 neck** (`32 + 32` MILP `bal_cut = 8`), a `3.84x` spectral gap ($\lambda_3 / \lambda_2 = 0.6103 / 0.1589$), two balanced `16 + 16` bipartite lobes (`27` and `28` squares), and **`19/21` (`90.5%`) of all curvature defects localized within distance `<= 1` of the cut**.
   - Crucially, both `s4` and `s6` started from supercritical giant-component ER graphs (`[63, 1]`) and became single-component within the very first stage (`p0_1`); their dumbbells formed **dynamically during annealing** because unconstrained topology makes disjoint multi-component flat surfaces ($M_{N_1} \sqcup M_{N_2}$, $N_1 + N_2 = 64$) strictly degenerate at $H = -384$ with single-component `N = 64` flat manifolds.

3. **Important Skeptical Caveat on "Spontaneous Self-Connectivity"**:
   - Although the MCMC dynamics genuinely operate with **zero global connectivity oracle** on all $2^{\binom{N}{2}}$ simple graphs, drawing initial ER graphs at $p = 4/(N-1)$ places all `48/48` seeds deep inside the supercritical giant-component regime (`init_lcc_size >= 46/48` at `N = 48`, `>= 60/64` at `N = 64`). The `30/48` initially disconnected runs therefore contain only 1–4 isolated singleton vertices (each penalized by $\lambda(0 - 4)^2 = +120$), which are absorbed into the giant component during `p0_1` (`10,000` steps at `T = 4.50`). Thus `EXP-050` proves **zero-oracle maintenance of single-component geometry and singleton absorption**, not macroscopic coalescence of two equal-sized $N/2 + N/2$ disconnected components.

---

## 2. Check 1 — Provenance, Shared-File Immutability, Code Audit & `check_050.py` Diff Audit

### 2.1 Chronological Git Ancestry & Shared-Library Immutability

Strict linear ancestry was verified directly with `git merge-base --is-ancestor`:
- `57dbeb2 < ff020fb`: exit code `0` (`PASS`)
- `ff020fb < 3fd6a46`: exit code `0` (`PASS`)

| Stage | Commit | Exact UTC Timestamp | Unix Epoch | Contents & Scope | Audit Status |
|---|---|---|---:|---|---|
| 1. Pre-Registration | `57dbeb2` | `2026-12-28 14:31:09 UTC` | `1798468269` | `experiments/EXP-050/SPECIFICATION.md` (`98` lines) | Frozen strictly before code & data |
| 2. Code, Tests & Verifier | `ff020fb` | `2026-12-28 18:03:44 UTC` | `1798481024` | `run_exp050.py` (`1,763` lines), `test_exp050.py` (`166`), `check_050.py` (`501`), `visualize_exp050.py` (`235`), `render_exp050_movie.py` (`245`) | Strictly after spec (`+3h 32m`) & before primary data |
| 3. Primary Data & Visuals | `3fd6a46` | `2026-12-28 18:19:57 UTC` | `1798481997` | `7` primary data/visual outputs + `check_050.py` fidelity fix (`+9/-3` lines) | Strictly after code (`+16m 13s`) |

- **Shared library & `A01` immutability**: `git diff --stat 57dbeb2..3fd6a46 -- src/emergence/compute.py src/emergence/layout3d.py research/astra/A01/surface.py` returned empty output (`0` files modified) — **PASS**.
- **Seed stream disjointness**: Full repository scan of `experiments/EXP-*/run_exp*.py` confirms `np.random.SeedSequence([50050, 107])` is strictly disjoint from all prior streams (`EXP-001e..048`, including `EXP-048 [48048, 101]` and `EXP-046 [46046, 97]`) — **PASS**.

### 2.2 Direct Code Audit of `experiments/EXP-050/run_exp050.py`

A line-by-line hostile audit of `experiments/EXP-050/run_exp050.py` confirms **zero hidden constraints, zero coordinate leaks, and exact detailed balance on all $2^{\binom{N}{2}}$ simple graphs**:

1. **Zero Hidden Connectivity Guard, Degree-4 Lock, Bipartition Filter, or Coordinate Leak**:
   - Exhaustive grep for `is_connected|tarjan|bridge|connected_comp` in `run_exp050.py` confirms **zero** occurrences inside `_run_stage_free_numba` (`lines 535–929`) or `make_unconstrained_er` (`lines 1261–1266`). Every connectivity call occurs strictly in post-run evaluation (`classify_flat_surface_strict` L998/L1044, `compute_reeb_1width` L1090, null-model `rewire_connected_degree_preserving` L1137/L1167, movie/summary telemetry L1281–1598).
   - `make_unconstrained_er` samples $G(N, p = 4/(N-1))$ directly via `np.triu((R < p), k=1)` with **zero rejection sampling**.
   - Neither hard degree-4 constraints, nor hard bipartition filters, nor square-counting terms, nor embedded coordinates appear anywhere in the Hamiltonian or move kernel.
2. **Exact Detailed Balance at All Graph Boundaries (`m == 0`, `m == 1`, `a == 1`, `a == 0`)**:
   - In `_run_stage_free_numba` (`lines 601–794`), edge addition/deletion sets forced boundary probabilities `p_add_cur = 1.0` at `m == 0`, `p_add_cur = 0.0` (`p_del_cur = 1.0`) at `a_cnt == 0`, and `0.5 / 0.5` in the interior.
   - Forward non-edge sampling (`lines 615–639`) is strictly uniform `1 / a_cnt` in both branches (the fast rejection loop draws an ordered distinct pair `(u, v)` uniformly from $n(n-1)$ pairs, giving probability $2 / [n(n-1)]$ per unordered non-edge before rejection, hence exactly $1 / a_{\mathrm{cnt}}$ conditionally).
   - Exact Hastings factors match $Q(G' \to G) / Q(G \to G')$ across all four boundary transitions (`m: 0 <-> 1` and `a: 1 <-> 0`, even down to `n = 2, m_max = 1`):
     - `m = 0 -> 1`: `log((0.5 * m_max) / (1.0 * 1))`; reverse `m = 1 -> 0`: `log((1.0 * 1) / (0.5 * m_max))`.
     - `a = 1 -> 0`: `log((1.0 * 1) / (0.5 * m_max))`; reverse `a = 0 -> 1`: `log((0.5 * m_max) / (1.0 * 1))`.
3. **Exact Symmetry of Unconstrained Local $z$-Switch & Global 2-Switch on Disconnected Graphs**:
   - **Local $z$-bridged 2-edge switch** (`lines 795–824`): Selects `z` uniformly ($1/n$), distinct neighbors `a, b in N(z)` uniformly ($1 / [d_z(d_z - 1)]$), and `c in N(a) \ {z}`, `d in N(b) \ {z}` uniformly ($1 / [(d_a - 1)(d_b - 1)]$), rejecting overlapping endpoints or pre-existing edges `(a, d)` / `(b, c)`. Deleting `(a, c), (b, d)` and adding `(a, d), (b, c)` preserves every vertex degree and leaves all edges incident to every bridging vertex `z` (and any common neighbor `z'` of `{c, d}`) untouched. Thus every valid forward tuple `(z, a, b, c, d)` is in exact probability-preserving bijection with its reverse tuple `(z, a, b, d, c)` in $G'$, ensuring $Q_{\mathrm{local}}(G \to G') \equiv Q_{\mathrm{local}}(G' \to G)$ identically on all connected and disconnected simple graphs.
   - **Global 2-edge switch** (`lines 825–851`): Draws two distinct edges uniformly ($1/[m(m-1)]$) with uniform orientation flip ($1/2$) and preserves $m$, giving exact symmetry $Q_{\mathrm{global}}(G \to G') \equiv Q_{\mathrm{global}}(G' \to G)$ on all simple graphs.
   - **Spin updates & Ollivier–Ricci curvature on disconnected graphs**: Both heat-bath and AF Wolff (`_wolff_fast`) satisfy exact detailed balance component-wise (isolated vertices flip with probability $1$ when picked as Wolff root). In `_exact_orc_edge_lazy_ultra`, an isolated $K_2$ edge (`du = dv = 1, kl = 0`) evaluates to `1.0 - 0/2 = 1.0` ($\mu_u \equiv \mu_v \implies W_1 = 0$), and every affected edge whose `A`, `A2`, or `deg` enters $\kappa_{\mathrm{OR}}$ is incident to `u_list = endpoints U N_old(endpoints)`, which is verified at the end of every job by `max(|kmat - kmat_ex|) < 1e-12`.
4. **Independent Hostile `N = 4` Boundary Boltzmann Stress Test (All 64 Simple Graphs, `m = 0, 1, 5, 6`)**:
   - In addition to `tests/test_exp050.py`'s `N = 5` all-1,024-graph test, we ran an independent `N = 4` exact-enumeration stress test (`J = 0, mu = 0, gamma = 0.5, lam = 0, eta = 0.2, T = 2.0`, `p_add_del = 0.5, p_local_sw = 0.3, p_global_sw = 0.2`, `100,000` samples starting from empty `m = 0`) specifically designed so both extreme boundaries (`m = 0` empty and `m = 6` complete $K_4$) carry non-negligible Boltzmann mass:
     - `P(m = 0)`: empirical `0.0203` vs exact `0.0195` (`|diff| = 0.0008`)
     - `P(m = 1)`: empirical `0.0911` vs exact `0.0911` (`|diff| = 0.0000`)
     - `P(m = 5, a = 1)`: empirical `0.0808` vs exact `0.0815` (`|diff| = 0.0007`)
     - `P(m = 6, a = 0)`: empirical `0.0100` vs exact `0.0100` (`|diff| = 0.0000`)
     - Exact zero drift on `A2`, `deg`, `m_edges`, `sum_cong`, and `sum_k2` — **PASS**.

### 2.3 Audit of `reports/verification/check_050.py` Modification in Commit `3fd6a46`

Inspecting `git show 3fd6a46 -- reports/verification/check_050.py` confirms the diff is strictly **9 insertions, 3 deletions** inside `_verify_one()`:
- **Removed**: `if (str(row["is_3connected"]) == "True") and arm == "free_conn_b8w_eta20" and lb_ind < thr: errs.append(f"MILP lb {lb_ind} < {thr}")` — a pre-data bug that hardcoded an assumption that `H086b` would pass inside the per-graph data-fidelity verifier, which falsely flagged the genuinely refuting `s4` (`lb = 8 < 10`) and `s6` (`lb = 6 < 10`) graphs as "verification mismatches".
- **Replaced with (stricter per-graph fidelity)**:
  1. Threshold-classification agreement across all 48 graphs: `if (lb_ind >= thr) != (rep_lb >= thr): errs.append(...)`.
  2. Exact sub-threshold primal equality: `if primal_ind >= 0 and int(row["bal_cut"]) >= 0 and lb_ind < thr and primal_ind != int(row["bal_cut"]): errs.append(...)`.
- **Gate check untouched**: `main()` continues to enforce `p64["min_bal_cut_dual_lb_3c"] >= 10` in `g2`, honestly outputting `gates_indep=(False, False, True)`.
- **Verdict on diff**: **CLEAN / LEGITIMATE** — removes a false gate-pass assertion and strengthens per-graph fidelity without weakening verification or altering any gate.

---

## 3. Check 2 — Independent Bit-Exact Replays & Sub-Threshold Forensics

### 3.1 From-Scratch Bit-Exact Trajectory Replays (`SeedSequence([50050, 107])`)

Four trajectories (`free_conn_b8w_eta20_N64_s3`, `free_conn_b8w_eta20_N64_s6`, `free_conn_b8w_eta20_N64_s4`, and `free_conn_b8w_eta20_N48_s0`) were replayed strictly from scratch using `SeedSequence([50050, 107])` without loading `final_graphs.npz` until the final equality assertion, while logging exact component counts at every single one of the `67` stage boundaries:

| Replayed Run | Initial ER Components (`|E|_0`) | Stage Reaching `n_comp = 1` (`|E|`) | Any Later Disconnection Across 67 Stages? | First `sum_k2 = 0` Hit | Terminal State (`q_3`, Step `2,066,000`) | Bit-Exact `A` | Bit-Exact `S` |
|---|---|---|---:|---|---|---:|---:|
| `free_conn_b8w_eta20_N48_s0` | `3` (`[46, 1, 1]`, `92`) | `p0_1` (`104`) | **No (`0/67`)** | `w3_h1` (`638,000`, `T = 0.62`) | Compact `diagonal-8-6-0` (`H = -288.0`) | **`True`** | **`True`** |
| `free_conn_b8w_eta20_N64_s3` | `3` (`[62, 1, 1]`, `130`) | `p0_1` (`140`) | **No (`0/67`)** | `w3_g3` (`776,000`, `T = 0.36`) | Compact `diagonal-8-8-0` (`H = -384.0`, `L = 8`) | **`True`** | **`True`** |
| `free_conn_b8w_eta20_N64_s4` | `2` (`[63, 1]`, `121`) | `p0_1` (`142`) | **No (`0/67`)** | Never (`H_gap = 15.00`) | Pinched dumbbell (`bal_cut = 8`, `diam = 9`, `rw = 6`) | **`True`** | **`True`** |
| `free_conn_b8w_eta20_N64_s6` | `2` (`[63, 1]`, `122`) | `p0_1` (`138`) | **No (`0/67`)** | Never (`H_gap = 8.75`) | Pinched dumbbell (`bal_cut = 6`, `diam = 10`, `rw = 4`) | **`True`** | **`True`** |

All `4/4` replays match `results/EXP-050/final_graphs.npz` bit-for-bit (`np.array_equal` `True` on both `A` and `S`). Furthermore, `results/EXP-050/free_movie_data.json` (`N = 64, seed = 0`, both arms, `11` snapshots from `init` through `q_3`) also shows `n_components == 1` across every single snapshot (`init` was already 1-component for `s0`), confirming zero post-`p0_1` disconnection across all traced trajectories. Note also that `N64_s4` exited Phase 0 (`p0_8`) at `|E| = 129`, and the cured monotonic schedule subsequently annihilated the excess edge down to `|E| = 128` (`frac_deg4 = 1.0`).

### 3.2 Exact Structural Dissection of the Two Pinched `N = 64` Seeds (`s4` and `s6`)

Solving the exact HiGHS MILP min-bisection (`32 + 32`, `mip_rel_gap = 0.0`, `status = 0`), Fiedler spectral sweep across all cut sizes `k in [10..32]`, curvature defect localization, and `reeb_1width` BFS sphere profiles resolves the exact geometry of both sub-threshold runs:

| Forensic Metric | `free_conn_b8w_eta20_N64_s4` | `free_conn_b8w_eta20_N64_s6` |
|---|---|---|
| Exact `32 + 32` MILP Min-Bisection (`cut / dual_lb`) | **`8 / 8`** (`status = 0`, certified optimal) | **`6 / 6`** (`status = 0`, certified optimal) |
| Exact `32 + 32` Cut Edges | `[(8,58), (10,33), (15,41), (26,40), (29,57), (29,59), (34,52), (34,53)]` | `[(8,33), (18,52), (19,52), (22,56), (32,35), (33,62)]` |
| Cut Boundary Vertices (`|V_cut_L|, |V_cut_R|`) | `6` (`{10,29,34,40,41,58}`), `8` (`{8,15,26,33,52,53,57,59}`) | `6` (`{8,18,19,22,32,62}`), `4` (`{33,35,52,56}`) |
| **Tightest Unbalanced Fiedler Neck (`k, 64-k`)** | **`(28, 36)` with ONLY `6` cut edges**: `[(3,40), (8,58), (10,33), (21,40), (22,29), (30,41)]` | **`(30, 34)` with ONLY `4` cut edges**: `[(14,52), (22,56), (32,35), (33,58)]` |
| Laplacian Spectral Gap ($\lambda_2$, $\lambda_3$, ratio $\lambda_3/\lambda_2$) | `0.1589`, `0.6103` (**`3.84x`**) | `0.1071`, `0.7681` (**`7.17x`**) |
| Induced `32 + 32` Lobes (`G_L`, `G_R`) | Both connected, `16+16` bipartite, `60` edges each, `diam = 6 / 6`, `<d> = 3.048 / 3.020` | Both connected, `16+16` bipartite, `61` edges each, `diam = 5 / 7`, `<d> = 2.895 / 3.069` |
| Induced Squares `(in G_L, in G_R, crossing)` | `(27, 28, 6)` (`61` total) | `(28, 30, 4)` (`62` total) |
| Non-Flat Defect Edges (`kappa != 0`) | `21` (`1x -0.5, 15x -0.25, 5x +0.25`) | `11` (`1x -0.5, 8x -0.25, 2x +0.25`) |
| **Defect Distance to `32 + 32` Cut (`d=0 / d=1 / d>=2`)** | **`12 / 7 / 2` (`90.5%` within `d <= 1` of neck!)** | **`9 / 2 / 0` (`100.0%` within `d <= 1` of neck!)** |
| Exact `reeb_1width` (witness root, root histogram) | `6` (root `0`, `{6: 30, 8: 34}`) | **`4`** (root `4`, `{4: 10, 6: 34, 8: 18, 10: 2}`) |
| BFS Sphere Sizes from `reeb` Witness Root | `1, 4, 8, 10, 9, 10, 12, 8, 2` (mild waist at `r = 4`) | **`1, 4, 8, 11, 8, [4], 6, 10, 9, 3` (sharp hourglass neck at `r = 5`!)** |
| **Geometric Classification** | **Genuine `28 + 36` two-lobe dumbbell (NOT a thin tube)** | **Genuine `30 + 34` umbilical dumbbell / incipient fission trap (NOT a thin tube)** |

**Why `s6` Neither Heals Into a Single `L = 8` Torus Nor Completes Fission Into `30 + 34`**:
- In `s6`'s `(30, 34)` Fiedler partition, `G1` (`30` vertices, `58` edges, `diam = 6`, `<d> = 2.913`) has `26` interior degree-4 vertices and `4` boundary degree-3 vertices `{14, 35, 56, 58}` sitting on two existing collar edges `(14, 58)` and `(35, 56)`. Symmetrically, `G2` (`34` vertices, `66` edges, `diam = 5`, `<d> = 2.939`) has `30` interior degree-4 vertices and `4` boundary degree-3 vertices `{22, 32, 33, 52}` sitting on two collar edges `(22, 32)` and `(33, 52)`. All interior regions of both lobes are **100% Ricci-flat (`kappa = 0`)**.
- **Fission barrier**: Directly severing the `4` umbilical edges `[(14,52), (22,56), (32,35), (33,58)]` via two bipartite-preserving 2-edge switches to close the collars with `(14,56), (35,58)` and `(22,52), (32,33)` yields a 2-component bipartite 4-regular graph (`30 + 34`) with `sum_cong = 2` (`+4.0`) and `sum_k2 = 0.625` (`+6.25`), giving $H_{\mathrm{fiss}} = -373.75 > H_{s6} = -375.25$ ($\Delta H = +1.50$), with both single-switch intermediates costing $\Delta H = +1.25$.
- **Healing barrier**: Conversely, widening a 4-edge umbilical neck between two already-crystallized `30`- and `34`-vertex flat lobes into a single `L = 8` (`bal_cut = 16`) manifold requires tearing open a macroscopic seam of flat squares across both lobes—a multi-step topological surgery barrier $\Delta H \gg T_{\mathrm{peak}} = 0.68$. The graph is therefore kinetically locked in a deep connected-sum local minimum.

### 3.3 Full Defect Structure of All `10` Non-Crystal `N = 64` Runs (and `3` Non-Crystal `N = 48` Runs)

| Run Key | `init_c` | `H_gap` | `bal_cut / lb` | `diam` | `rw` | `lambda_2` | `d_s_loc_15` | Non-Flat Edges | Defect Comp Sizes | Exact `kappa` Histogram | `sq_e` Multiplicity | Chordless `C_6` Defect Edges | Structural Diagnosis |
|---|---:|---:|---|---:|---:|---:|---:|---:|---|---|---|---:|---|
| `N48_s2` | `1` | `5.00` | `12 / 12` | `6` | `6` | `0.4178` | `1.6982` | `8` | `[8]` | `-0.25: 8` | `1: 8, 2: 88` | `4` | Single localized 6-cycle Burgers dislocation loop |
| `N48_s3` | `2` | `5.00` | `12 / 12` | `7` | `6` | `0.4094` | `1.6843` | `8` | `[8]` | `-0.25: 4, +0.25: 4` | `1: 4, 2: 88, 3: 4` | `4` | Single 1-sq / 3-sq dipole dislocation |
| `N48_s7` | `2` | `5.00` | `14 / 14` | `6` | `6` | `0.5885` | `1.8385` | `8` | `[4, 4]` | `-0.25: 4, +0.25: 4` | `1: 4, 2: 88, 3: 4` | `0` | Pair of separated 4-vertex curvature dipoles |
| `N64_s2` | `5` | `5.00` | `16 / 16` | `8` | `8` | `0.3045` | `1.8824` | `8` | `[8]` | `-0.25: 8` | `1: 8, 2: 120` | `8` | Near-crystal (`93.8%` flat, `rw = 8`) single 6-cycle Burgers loop |
| `N64_s5` | `3` | `5.00` | `18 / 18` | `7` | `6` | `0.5233` | `1.9903` | `8` | `[8]` | `-0.25: 6, +0.25: 2` | `1: 6, 2: 120, 3: 2` | `4` | Single compact Burgers dipole (`93.8%` flat, `d_s = 1.990`) |
| `N64_s0` | `1` | `8.75` | `18 / 18` | `7` | `6` | `0.4375` | `1.9735` | `14` | `[14]` | `-0.25: 13, +0.25: 1` | `1: 13, 2: 114, 3: 1` | `9` | Clustered double dislocation (`d_s = 1.974`, non-pinched) |
| **`N64_s6`** | `2` | `8.75` | **`6 / 6`** | **`10`** | **`4`** | **`0.1071`** | `1.6611` | `11` | `[10, 2]` | `-0.5: 1, -0.25: 8, +0.25: 2` | `0: 1, 1: 8, 2: 117, 3: 2` | `5` | **Pinched `30+34` umbilical dumbbell (`cut = 4`, `11/11` defects on neck)** |
| `N64_s7` | `2` | `8.75` | `16 / 10` | `8` | `6` | `0.3658` | `1.8968` | `14` | `[14]` | `-0.25: 11, +0.25: 3` | `1: 11, 2: 114, 3: 3` | `4` | Double dislocation (`bal_cut = 16`, non-pinched) |
| `N64_s8` | `2` | `10.00` | `18 / 10` | `7` | `6` | `0.4796` | `1.9899` | `16` | `[16]` | `-0.25: 16` | `1: 16, 2: 112` | `12` | Pure 6-cycle Burgers dislocation cluster (`d_s = 1.990`) |
| `N64_s9` | `1` | `10.00` | `18 / 11` | `7` | `6` | `0.5014` | `1.9998` | `16` | `[16]` | `-0.25: 14, +0.25: 2` | `1: 14, 2: 112, 3: 2` | `10` | Pure 6-cycle Burgers dislocation cluster (`d_s = 2.000`) |
| `N64_s1` | `2` | `11.25` | `12 / 12` | `9` | `6` | `0.1974` | `1.6076` | `18` | `[17]` | `-0.25: 17, +0.25: 1` | `1: 17, 2: 110, 3: 1` | `13` | Elongated multi-dislocation (`lam2 = 0.197`, mild waist, `cut = 12`) |
| `N64_s11` | `1` | `12.50` | `16 / 16` | `7` | `6` | `0.3893` | `1.8578` | `14` | `[8, 4, 2, 2]` | `-0.5: 2, -0.25: 8, +0.25: 4` | `0: 2, 1: 8, 2: 114, 3: 4` | `7` | Distributed multi-dislocation (`bal_cut = 16`, non-pinched) |
| **`N64_s4`** | `2` | `15.00` | **`8 / 8`** | `9` | `6` | **`0.1589`** | `1.7216` | `21` | `[16, 4, 2]` | `-0.5: 1, -0.25: 15, +0.25: 5` | `0: 1, 1: 15, 2: 107, 3: 5` | `12` | **Pinched `28+36` dumbbell (`cut = 6`, `19/21` defects within `d <= 1`)** |

**Key Structural Takeaways**:
1. **Zero interstitial traps (`12/12` exact 4-regularity at both `N = 48` and `N = 64`)**: Every single non-crystal run has `|E| = 2N`, `frac_deg4 = 1.0`, `sum_cong = 0`, `triangles = 0`, `pentagons = 0`, `odd_cycle_free = True`, and `zero_mag = True`. The cured 8-stage Phase 0 (`148,000` steps) + monotonic wave schedule completely cured `EXP-048`'s `|E| = 129` trap (`mean_gap` at `N = 64` actually **improved** from `8.454` in `EXP-048` to `7.917` in `EXP-050`).
2. **Two distinct kinetic failure modes at `N = 64`**: (i) `7/10` non-crystals (`s0, s2, s5, s7, s8, s9, s11`) are wide, non-pinched (`bal_cut = 16..18`, `d_s_loc_15 = 1.858..2.000`) 2D sheets holding localized chordless 6-cycle Burgers dislocation clusters (`H_gap = 5.00..12.50`); (ii) `2/10` (`s4, s6`, plus borderline elongated `s1` with `bal_cut = 12, lam2 = 0.197`) fell into two-lobe connected-sum dumbbell traps (`bal_cut = 8, 6`).

### 3.4 Side-by-Side Comparison: `EXP-050` (Unconstrained Topology) vs `EXP-048` (Hard-Connected Topology)

| Metric (Primary AF-Spin Arm, `n = 12` per size) | `EXP-048` `N = 48` (Hard Conn) | `EXP-050` `N = 48` (Free Conn) | `EXP-048` `N = 64` (Hard Conn) | `EXP-050` `N = 64` (Free Conn) |
|---|---:|---:|---:|---:|
| Initially Disconnected ER Starts | `0/12` (rejected) | `7/12` (kept) | `0/12` (rejected) | `8/12` (kept) |
| Terminal Single-Component (`is_connected`) | `12/12` (enforced) | **`12/12` (emergent)** | `12/12` (enforced) | **`12/12` (emergent)** |
| Exact 4-Regularity (`frac_deg4 == 1.0`) | `12/12` | **`12/12`** | `10/12` (`2x |E|=129`) | **`12/12` (cured)** |
| Exact Flat 2D Manifolds (`perfect_flat_surface`) | `11/12` (`91.7%`) | `9/12` (`75.0%`) | `3/12` (`25.0%`) | `2/12` (`16.7%`) |
| Compact Crystals (`L_sys >= sqrt(N)`, `0` thin) | `7/11` | `7/9` | `3/3` | `2/2` |
| Mean `energy_gap_to_min` | `0.312` | `1.250` | `8.454` | **`7.917`** |
| Mean `rms_kappa` / `frac_flat_edges` | `0.0052` / `99.48%` | `0.0180` / `97.92%` | `0.0604` / `91.43%` | `0.0709` / `90.89%` |
| Min Certified `bal_cut` (`min_bal_cut_dual_lb_3c`) | `12` (`12`) | `12` (`12`) | `12` (`10`) | **`6` (`6`)** |
| Min Algebraic Connectivity $\lambda_2$ | `0.3045` | `0.3361` | `0.2362` | **`0.1071`** |
| Mean `<d>` / `d_s_loc_15` | `3.543` / `1.765` | `3.492` / `1.764` | `3.948` / `1.913` | `4.028` / `1.856` |
| Exact `EXP-046` `reeb_1width` Mean | `5.833` *(post-hoc)* | **`6.000`** *(prospective)* | `6.500` *(post-hoc)* | **`6.333`** *(prospective)* |
| Matched `-3|E|` Control Flat Surfaces | `0/12` | `0/12` | `0/12` | `0/12` |

Note that initial ER disconnection (`init_n_components > 1`) does **not** explain crystallization loss by itself (`N = 48`: `5/7` crystals from disconnected starts vs `4/5` from connected starts; `N = 64`: `1/8` from disconnected vs `1/4` from connected, mean `H_gap` `7.97` vs `7.81`). The drop from `3/12` to `2/12` at `N = 64` is statistically within 1-seed binomial noise (Fisher exact `p = 1.0`), whereas the emergence of `bal_cut = 6, 8` dumbbells is a genuine **physical consequence of removing the hard connectivity barrier** in the presence of degenerate multi-component ground states.

---

## 4. Check 3 — Visual, Artifact, Budget & Test-Suite Hygiene Audit

### 4.1 Complete Artifact Inventory & Budgets

| Required Artifact | Exists | Exact Size (Bytes) | Size (MB) | Integrity Check |
|---|---:|---:|---:|---|
| `results/EXP-050/runs.csv` | Yes | `27,729` | `0.026` | `48` rows, `0` NaN mismatches |
| `results/EXP-050/summary.json` | Yes | `25,559` | `0.024` | `max_reagg = 0.000e+00`, gates `(False, False, True)` |
| `results/EXP-050/final_graphs.npz` | Yes | `37,600` | `0.036` | Exact `96` arrays (`48` `A` + `48` `S`), bit-exact replays `4/4` |
| `results/EXP-050/free_movie_data.json` | Yes | `410,057` | `0.391` | `11` frames/arm (`N=64, s0`); final `q_3` bit-exact with NPZ (`A_eq=S_eq=True`) |
| `visualizations/figures/exp050_free_topology_n64.png` | Yes | `263,683` | `0.251` | `2025x1425`, `#FAF7F0` bg, visually verified (zero Panel D clipping) |
| `assets/exp050-free-topology-n64.gif` | Yes | `693,186` | `0.661` | `840x440`, `55` frames, `#FAF7F0` bg (`sha256: 83b4dcf9...`) |
| `visualizations/interactive/exp050_free_topology_n64_live.html` | Yes | `76,469` | `0.073` | Embedded `DATA` payload (`70,941` bytes) bit-exact with `free_movie_data.json` |
| **Total Output Size** | **7/7** | **`1,534,283`** | **`1.463 MB`** | **`<= 15 MB` budget (`9.8%` used) — PASS** |

- **Compute budget**: `summary.json["runtime_seconds"] = 180.84 s <= 240 s` (`+59.16 s` margin) — **PASS**.
- **Pytest suite**: `pytest -q -p no:cacheprovider --capture=sys tests/test_exp050.py tests/test_dashboard.py` -> **`6 passed in 34.40s` (`exit = 0`)** — **PASS**.
- **Standalone 48/48 verifier**: `python reports/verification/check_050.py` -> **`48/48 graphs HiGHS-LP + MILP + Reeb + 2sq + comps + 2-manifold + A01 verified (perfect=11, spin_blind=11) | max_raw_diff=0.000e+00 | max_reagg=0.000e+00 | gates_indep=(False, False, True) | mismatches=0` (`111.9 s`)** — **PASS**.

### 4.2 Visual Inspection of `visualizations/figures/exp050_free_topology_n64.png`

Direct high-resolution visual inspection confirms:
- **Honest Suptitle Banner**: `EXP-050: Unconstrained-Topology (Zero Hard Connectivity) Crystallization at N=48, 64 (H086a: FAIL | H086b: FAIL | H086c: PASS)` — accurately reflects the refutation of `H086a` and `H086b`.
- **Zero Clipping on Panel D**: All `24/24` `N = 64` runs (`12` primary teal diamonds across `rw in {4, 6, 8}` and `12` control ochre triangles across `rw in {4, 5, 6}`) plus both dynamically computed reference stars (`C8xC8 Torus (L=8)` at `(8, 1.988)` and `C32[2K1] 1D Tube` at `(4, 0.987)`) are cleanly rendered inside the canvas, completely curing `EXP-048`'s Panel D defect. The pinched `s6` point is honestly visible at `(4, 1.661)`, well above the 1D tube reference.
- **Honest Panel C**: Both pinched `N = 64` runs (`s4` at `lb = 8` and `s6` at `lb = 6`) are clearly plotted below the `>= 10` horizontal threshold line.
- **Minor Cosmetic Nit Noted**: In Panel C's legend (`src/emergence/visualize_exp050.py`, line 154), the teal diamond legend text still reads `Primary N=64 (MILP lb >= 10)` (a static pre-data label) even though two teal diamonds lie below `10`. While the plotted data and suptitle banner are 100% honest, future figure scripts should label data series neutrally (e.g., `Primary N=64 (n=12)`) rather than encoding the target gate predicate in the series legend.

---

## 5. Binding Verdict & Actionable Physical Diagnosis for the Next Target

### 5.1 Official Rulings

| Hypothesis / Ledger Item | Official Binding Status | Quantitative Grounding |
|---|---|---|
| `H086a` (`free_topology_multi_size_crystallization`) | **`REFUTED`** | `26/27` checks pass; fails `n64_perfect_ge3` (`2/12 < 3/12`, though `2/2` compact `L = 8`, `9/12` at `N = 48`, `24/24` self-connected, `24/24` exact `deg = 4`, `0/24` `-3|E|` control) |
| `H086b` (`free_topology_non_pinched_2d_geometry_and_exact_reeb`) | **`REFUTED`** | `11/12` checks pass; fails `n64_milp_lb_ge10` (`min_bal_cut_dual_lb_3c = 6 < 10`: `s4 = 8`, `s6 = 6`); exact `reeb_1width` passes (`6.00`, `6.33`) |
| `H086c` (`spin_blind_advantage_under_free_topology`) | **`OBSERVED`** | `4/4` checks pass (`N = 48`: `9/12 vs 0/12`, `p = 1.953e-03 < 0.01`; `N = 64`: `2/12 vs 0/12`, `+0.167 > 0`; pooled `11/24 vs 0/24`, `p = 4.883e-04 < 0.001`) |
| **Evidence Ledger (`Stage 2 SPACE`)** | **Unchanged: `14/28` (`SPACE: 3/4`)** | Strictly preserves pre-registered governance |

### 5.2 Physical Root-Cause Diagnosis: Why `N = 48` Succeeded (`9/12`, `min_cut = 12`) While Free-Topology `N = 64` Produced Pinched Dumbbells (`s4`, `s6`)

The contrast between `N = 48` (`9/12` crystals, `12/12` `bal_cut >= 12`, `min_lam2 = 0.336`) and `N = 64` (`2/12` crystals, `2/12` pinched dumbbells `s4/s6` with `bal_cut = 8, 6`, `min_lam2 = 0.107`) has a sharp, unified physical explanation:

1. **Threshold Area for Metastable Two-Lobe Connected Sums ($M_{N_1} \# M_{N_2}$)**: Under the constant Theorem 1 Hamiltonian on unconstrained $\mathcal{G}_N$, any disjoint union of closed flat 2D manifolds has exact energy $H = -6N$, strictly degenerate with a single connected flat manifold. A **connected sum** $M_{N_1} \# M_{N_2}$ joined by a 4-edge umbilical neck requires each lobe to hold enough vertices to form an intact flat 2D shell around its 4-vertex collar. At `N = 48`, a `24 + 24` split leaves only ~20 interior vertices per lobe—too small and high-curvature to trap the dynamics against local rewiring, so all `12/12` trajectories relax rapidly into a single wide bulk (`bal_cut >= 12`). At **`N = 64`**, a `30 + 34` or `28 + 36` split gives each lobe `26–30` interior vertices—above the threshold needed for each lobe to crystallize locally into `27–30` flat squares (`kappa = 0`), leaving only `11–21` neck defect edges whose global topological surgery barrier far exceeds the wave peak $T_{\mathrm{peak}} = 0.68$.
2. **Why `EXP-048`'s Hard Connectivity Guard Masked This Valley**: In `EXP-048`, rejecting disconnecting 2-switches and bridge deletions suppressed early thermal excursions through narrow necks (`cut = 2, 4`) during the fluid-to-sheet crossover (`T ~ 0.68–0.50`). Removing the guard in `EXP-050` did **not** cause graph fragmentation (`24/24` remained single-component), nor did it worsen edge-count trapping (`12/12` exact `deg = 4` vs `10/12` in `EXP-048`), but it **exposed the genuine free-topology connected-sum saddle** at `N = 64`.
3. **Why Finite-Time Single-Replica Annealing Cannot Escape Deep `N = 64` Topological Traps**: Both the `7/10` wide Burgers-dislocation traps (`H_gap = 5.00..12.50`) and the `2/10` dumbbell traps (`s4, s6`) freeze early because `8` fixed waves peaking at `T = 0.68 -> 0.50` never melt a crystallized `30`-vertex flat patch once formed (`T_melt` for a flat 2D square patch with $J = -3.0, \gamma = 10.0$ lies closer to `T ~ 0.85–1.05`, well above `w1_h1 = 0.68`).

### 5.3 Recommended Highest-Leverage Next Scientific Targets

Rather than blindly adding more low-temperature waves to `N = 64` under the same annealing schedule, the forensic evidence points to three clean, high-leverage scientific targets (ordered by impact on `SPACE: 3/4 -> 4/4` and fundamental physics):

1. **Target 1 (Highest Leverage for Free-Topology Equilibrium & `SPACE: 4/4`) — Parallel-Tempering / Replica-Exchange MCMC Under Unconstrained Topology (`N = 32, 48`, then `N = 64`) Spanning `T in [0.25, 1.35]`**:
   - Directly answers **both** the dumbbell/Burgers trapping bottleneck AND Cross-Model Audit #2's central thermodynamic question (**equilibrium vs. finite-time kinetic selection**).
   - With `12–16` replicas spanning across the true sheet-melting transition (`T ~ 0.85–1.10`) down to `T ~ 0.25`, any replica trapped in a `30 + 34` connected-sum dumbbell or a Burgers dislocation exchanges upward, melts its neck cleanly, and re-nucleates, while simultaneously allowing exact measurement (with Sokal $\tau_{\mathrm{int}}$ / effective sample size certificates) of the **true Boltzmann equilibrium weights** of: (a) single-component flat surfaces vs. disconnected $M_{N_1} \sqcup M_{N_2}$ multi-component manifolds, and (b) compact vs. thin flat surfaces against `A01`'s exact `1/|Aut|` multiplicity prediction.
   - Include a **macroscopic coalescence stress test** initializing half the replicas from a balanced two-component $G_{N/2} \sqcup G_{N/2}$ start (not merely supercritical singletons) to measure the true free-topology component-number equilibrium distribution.
2. **Target 2 (Removal of the Soft Valence Prior $\lambda \sum (d_i - 4)^2$)**:
   - With hard connectivity now eliminated and the exact unconstrained kernel mathematically verified, the **single largest remaining hand-coded geometric assumption** in the Theorem 1 Hamiltonian is the explicit target valence `4` in $\lambda \sum (d_i - 4)^2$. Testing whether a **valence-free** (or target-free variance/degree-agnostic) modification—e.g. sweeping $\lambda \to 0$ with curvature $\gamma$ and congestion $\eta$ alone—still selects 2D flat lattices or collapses to higher/lower valence is essential before any claim of `SPACE: 4/4`.
3. **Target 3 (Strict Locality — Removing Nonlocal `p_global_sw` and `Wolff` Moves)**:
   - Even without hard connectivity, `EXP-050` still uses nonlocal global 2-switches (`3.0–15%`) and nonlocal AF Wolff cluster flips (`wolff_every = 80`). Testing strictly local graph + spin dynamics (`p_global_sw = 0`, `wolff_every = 0`)—first for self-healing of pre-formed defects and then from scratch—directly connects Stage 2 (`SPACE`) to Stage 3 (`LOCALITY`).
