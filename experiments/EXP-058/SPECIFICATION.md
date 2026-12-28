# EXP-058 Pre-Registered Specification: Unified Coordinate-Free Reality Probe (Space + Locality + Time + Particles) on Self-Grown Emergent Flat 2D Surfaces

**Status**: `PRE-REGISTERED (FROZEN BEFORE CODE & PRIMARY DATA)`  
**Date**: 2026-12-28  
**Companion Proposed Theorem**: [`mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md`](../../mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md)  
**Seed Stream**: `np.random.SeedSequence([58058, 121])` (strictly disjoint from all prior experiments and calibrations)  
**Hard Limits**: Total runtime target `<= 180 s` wall-clock (`ProcessPoolExecutor(max_workers=4)`); total archived results `<= 15 MB`; ZERO external $(x, y)$ coordinates, ZERO supplied face lists, ZERO vertex-index tie-breaking in any dynamical rule.

---

## 1. Scientific Question & Motivation

Project Audit #2 identified the central gap blocking Stage 6 (`REALITY: 0/4`): *"No single coordinate-free rule has demonstrated space, locality, time, and particles together."* Prior milestones established self-grown flat 2D surfaces (`EXP-046`, `EXP-048`, `EXP-050`, `EXP-054`), fixed-grid Loschmidt echo & line invariants (`EXP-020c`), and partial causal/gas probes (`EXP-047`, `A02`–`A05`), but no unified experiment has simultaneously tested **all four pillars** — (1) exact microscopic reversibility & permutation equivariance, (2) emergent Loschmidt echo time-asymmetry, (3) strict discrete Lieb–Robinson ballistic causal locality vs small-world flood, and (4) dispersionless localized coherent excitations / particles plus the orientable-torus vs non-orientable-Klein-bottle topological distinction — on the **full census of self-grown emergent flat 2D surfaces** (`N = 36, 48, 64`).

`EXP-058` executes this unified test using **two** strictly local, coordinate-free reversible laws defined exclusively from the unweighted adjacency matrix $A$:
1. **Law 1 (`ISPG`)**: Intrinsic Square-Link Port-Matched Elastic Gas ($T_+ = R \circ K$ on $\{0, 1\}^{\vec{E}(G)}$), where straight-through port pairing $\pi_v$ is selected intrinsically from the unique minimum common-neighbor cost $C_v(M) = \sum_{\{u, w\} \in M} ((A^2)_{uw} - 1)$ at degree-4 vertices (and reflects locally $\pi_v = \mathrm{id}$ on ties or non-degree-4 vertices).
2. **Law 2 (`CF-Q2R`)**: Coordinate-Free Energy-Conserving Bipartite Q2R ($U = F_{V_1} \circ F_{V_0}$ on $\{0, 1\}^V$), flipping $v \in V_c$ iff $\sum_{u \in N(v)} \sigma(u) = 2$, with starting sublattice $V_0 := [v_0]_{\mathrm{bip}}$ anchored intrinsically to the excitation seed $v_0$. Unlike `ISPG`, `CF-Q2R` is 100% active on EVERY bipartite 4-regular graph with zero reflection fallback, providing a completely fair apples-to-apples causal-cone comparison against degree-4 random webs.

---

## 2. Graph Corpus (100 Graphs Total — Zero Cherry-Picking)

1. **Self-Grown Emergent Flat 2D Surfaces (`emergent_surface`, `47` graphs)**: **100%** of all archived exact flat 2D surfaces (`surface.classify(G)` succeeds) across `EXP-046` (`15`), `EXP-048` (`14`), `EXP-050` (`11`), and `EXP-054` (`7`):
   - `N = 36`: `13` surfaces (`6` orientable tori, `4` axial Klein bottles, `3` diagonal Klein bottles)
   - `N = 48`: `29` surfaces (`8` orientable tori, `3` axial Klein bottles, `18` diagonal Klein bottles)
   - `N = 64`: `5` surfaces (`2` orientable tori, `1` axial Klein bottle, `2` diagonal Klein bottles)
   - Total breakdown by intrinsic topology: **`16` orientable tori** + **`8` axial Klein bottles** + **`23` diagonal Klein bottles** (`47/47` connected, simple, bipartite, 4-regular, Ricci-flat, zero congestion).
2. **Canonical Fixed Flat Grids (`canonical_grid`, `6` graphs)**: `torus-6-0-6` (`N=36`), `torus-6-0-8` (`N=48`), `torus-8-0-8` (`N=64`), `axial-6-6-0` (`N=36`), `axial-8-6-0` (`N=48`), and `diagonal-8-8-0` (`N=64`).
3. **Paired Bipartite 4-Regular Shuffled Random Controls (`bip_rrg4_ctrl`, `47` graphs)**: One independent connected simple bipartite 4-regular configuration-model graph per self-grown surface (matched `N` in `{36, 48, 64}`), drawn deterministically from `SeedSequence([58058, 121])`. On every `bip_rrg4_ctrl` graph we run:
   - Literal coordinate-free `ISPG` (same rule, testing geometric activation),
   - Active Random-Matched Port Gas `R-PG` (assigning a random fixed-point-free port matching at every vertex so `active_frac == 1.0`, eliminating reflection-trapping confounds for causal flood & soliton coherence!),
   - Literal coordinate-free `CF-Q2R` (100% active on both surfaces and controls).

---

## 3. Experimental Probes (All Four Pillars)

Every stochastic trial stream is spawned deterministically from `SeedSequence([58058, 121])` (`16` trials per graph for each dynamical ensemble, `T_rev = 24`, `T_echo = 16`, `T_cone = 12`):

1. **Pillar 1 — Exact Reversibility, Momentum-Inversion Time Reversal, Conservation, & Permutation Equivariance**:
   - `ISPG`: verify $T_-^{24}(T_+^{24}(x_0)) = x_0$, $R(T_+^{24}(R(x_0))) = T_-^{24}(x_0)$, exact particle-count conservation $N_p$, exact conservation of ALL signed geodesic circuit currents $J_\gamma$ (on all fully active flat surfaces), and exact equivariance $T_+^{G'}(\tilde{\Pi} x_0) = \tilde{\Pi}(T_+^G x_0)$ under a fresh random vertex permutation $\Pi \in S_N$ (`4` trials/graph).
   - `CF-Q2R`: verify exact 24-half-step forward + 24-half-step backward recovery, exact Ising bond-energy conservation $E(\sigma_t) = E(\sigma_0)$ at every half-step, and exact equivariance under fresh random vertex permutation $\Pi \in S_N$.
2. **Pillar 2 — Emergent Time-Asymmetry & Loschmidt Echo Amplification**:
   - `ISPG` (and `R-PG` on controls): prepare a low-entropy localized disk $B_G(v_0, r_{\mathrm{disk}} = 2)$ with independent Bernoulli($0.75$) port occupancy inside the disk and $0$ outside (`16` trials/graph). Evolve forward $T_{\mathrm{echo}} = 16$ ticks, measure coarse-grained local-occupation entropy increase $\Delta S_{\mathrm{fwd}} = S(x_{16}) - S(x_0)$ (using exact local occupancy entropy $S(x) = \frac{1}{4N}\sum_v \log_2 \binom{4}{k_v}$), verify exact unperturbed rewind ($0$ bit error), flip **1 single bit** at port $0$ of $v_0$ at $t = 16$, rewind $16$ ticks, and record echo bit amplification $A_{\mathrm{echo}} := \|x_{\mathrm{echo}} - x_0\|_1$ (exact `1.0` for free non-interacting transport) and echo entropy gap $\Delta S_{\mathrm{echo}} := S(x_{\mathrm{echo}}) - S(x_0)$.
   - `CF-Q2R`: prepare uniform Bernoulli($0.5$) spins (`16` trials/graph), evolve $16$ half-steps forward, verify exact unperturbed rewind ($0$ bit error), flip **1 single spin** at $v_0$ at $t = 16$, rewind $16$ half-steps, and record Loschmidt echo Hamming distance $d_{\mathrm{echo,Q2R}} := \frac{1}{N}\| \sigma_{\mathrm{echo}} - \sigma_0 \|_1$.
3. **Pillar 3 — Ballistic Causal Locality (Lieb–Robinson Cone vs Small-World Flood)**:
   - On density-$0.50$ backgrounds (`16` trials/graph, `1` flipped bit at $v_0$), evolve $t = 1, \dots, 12$ steps under BOTH `CF-Q2R` and `ISPG`/`R-PG`.
   - At every step $t$, assert ZERO damage outside $B_G(v_0, t)$ (`lc_violations == 0`), and record vertex damage fraction $f_{\mathrm{dmg}}(t)$, maximum damage radius $r_{\max}(t)$, and threshold crossing time $t_{25} := \min\{t \le 12 : f_{\mathrm{dmg}}(t) \ge 0.25\}$ (or $13$ if uncrossed).
4. **Pillar 4 — Localized Coherent Excitations / Particles & Orientable vs Non-Orientable Holonomy**:
   - **Single-particle ballistic efficiency (`ISPG` & `R-PG`)**: exhaustively evolve all $4N$ single-particle ports for $t = 1, 2, 3$ and measure mean graph displacement $r_1(t)$ and 3-step ballistic efficiency $E_3 := r_1(3) / 3$.
   - **Coherent 2-particle parallel plaquette solitons (`ISPG` & `R-PG`)**: on every flat surface, exhaustively evolve all $8N$ ordered parallel plaquette pairs $(p_1, p_2)$ for $t = 1..12$ (and up to $2N$ ticks for exact return periods) to measure separation coherence $C_{\mathrm{pair}}(t) := P(d_G(u_t, v_t) = 1)$ and collision count (`0`). On `bip_rrg4_ctrl` under `R-PG`, launch 2-particle adjacent non-collinear port pairs across all $2N$ edges (up to $8N$ pairs) and measure $C_{\mathrm{pair,RPG}}(t)$ at $t = 4, 12$.
   - **Exact `CF-Q2R` localized square breathers**: enumerate ALL distinct 4-cycles $Q$ of every graph (up to a cap of `200` on pathological dense controls; flat surfaces have exact count `N`) and evolve $\sigma_0 = \mathbf{1}_Q$ for `24` half-steps (`4` full 6-half-step breather periods), measuring the exact fraction `breather_4cycle_survival` of 4-cycles that remain strictly inside $Q$ with zero leakage and return to $\mathbf{1}_Q$ at $t = 6, 12, 18, 24$.
   - **Intrinsic Topological Holonomy Trichotomy**: compute `orientable_intrinsic` (BFS propagation of local $C_4$-link cyclic orientation), geodesic-intersection graph bipartiteness `F_bip` & `self_cross`, and Möbius anomaly fraction `mobius_frac` (`period_2x` + `swapped`) on all `47` self-grown surfaces + `6` canonical grids, testing 100% agreement with `surface.classify(G)` AND reporting full side-by-side dynamical comparisons of `16` orientable tori vs `8` axial Klein bottles vs `23` diagonal Klein bottles.

---

## 4. Pre-Registered Falsifiable Gates (`H091a`, `H091b`, `H091c`)

### Gate `H091a`: Coordinate-Free Reversibility, Equivariance, Conservation, & Emergent Loschmidt Echo Amplification
All 6 sub-checks must pass:
1. `0` total reversibility errors AND `0` momentum-inversion ($R T_+^{24} R = T_-^{24}$) errors across all `100` graphs for BOTH `ISPG` and `CF-Q2R`.
2. `0` total permutation-equivariance errors under random vertex relabeling across all `100` graphs for BOTH `ISPG` and `CF-Q2R`.
3. `0` total conservation errors: exact $N_p$ and all geodesic signed currents $J_\gamma$ on `47/47` self-grown surfaces (`ISPG`), and exact Ising bond energy $E(\sigma)$ on `100/100` graphs (`CF-Q2R`).
4. `ISPG` disk forward entropy growth & Loschmidt echo on self-grown surfaces (`N = 36, 48, 64`): at every size $N \in \{36, 48, 64\}$, mean $\Delta S_{\mathrm{fwd}} \ge 0.06$, mean echo amplification $A_{\mathrm{echo}} \ge 8.0$ bits (vs exact `1.0` free gas), and mean $\Delta S_{\mathrm{echo}} \ge 0.025$ bits/port.
5. `ISPG` geometric activation of echo amplification: self-grown surfaces exceed paired `bip_rrg4_ctrl` (under identical coordinate-free `ISPG`) in $A_{\mathrm{echo}}$ with paired sign test `p < 1e-6` (`>= 45/47` pairs).
6. `CF-Q2R` Loschmidt echo amplification: `0` unperturbed recovery errors and mean $d_{\mathrm{echo,Q2R}} \ge 0.35$ at every size $N \in \{36, 48, 64\}$ on self-grown surfaces.

### Gate `H091b`: Strict Lieb–Robinson Causal Cone & 2D Ballistic Locality vs Small-World Random-Web Flood
All 5 sub-checks must pass:
1. `0` total Lieb–Robinson lightcone violations ($d_G(v, v_0) > t \implies 0$ damage) across all `100` graphs, all trials, and BOTH `CF-Q2R` and `ISPG`/`R-PG`.
2. Fair 100%-active `CF-Q2R` early-time flood suppression: self-grown surfaces have strictly smaller mean `f_dmg_q2r(t=4)` than paired `bip_rrg4_ctrl` at **every** size $N \in \{36, 48, 64\}$, with pooled paired sign test across all `47` pairs `p < 1e-4` and non-overlapping pooled 95% bootstrap CIs (`surface_hi < ctrl_lo`).
3. Fair 100%-active `CF-Q2R` causal-horizon delay: self-grown surfaces have strictly larger mean `t_25_q2r` than paired `bip_rrg4_ctrl` at every size $N \in \{36, 48, 64\}$, with pooled paired sign test `p < 1e-4`.
4. 2D finite-size polynomial cone scaling: across self-grown surfaces, mean `f_dmg_q2r(t=4)` decreases strictly monotonically with size (`mean(N=36) > mean(N=48) > mean(N=64)`).
5. Unit-speed ballistic front on `47/47` self-grown surfaces: exact single-particle displacement $r_1(t) = t$ for $t = 1, 2, 3$ (`E_3 == 1.0000` on `47/47` surfaces).

### Gate `H091c`: Localized Coherent Excitations (Solitons & Breathers) & Exact Orientable vs Non-Orientable Holonomy Trichotomy
All 5 sub-checks must pass:
1. **Dispersionless 2-particle parallel plaquette solitons (`ISPG`)**: `47/47` self-grown surfaces achieve `active_frac == 1.0`, `C_pair(t=12) == 1.0000`, and `0` self-collisions across all `8N` ordered parallel pairs.
2. **Collapse of coherent packets on random webs (`ISPG` AND 100%-active `R-PG`)**: paired `bip_rrg4_ctrl` controls fail under BOTH literal `ISPG` (mean `active_frac < 0.35`, mean `E_3 < 0.55`) AND 100%-active `R-PG` (mean `E_3 < 0.96`, mean `C_pair_rpg(t=4) < 0.35`, mean `C_pair_rpg(t=12) < 0.30`; `47/47` paired sign test `p = 2^{-47} < 1e-13`).
3. **Localized `CF-Q2R` square breathers**: `47/47` self-grown surfaces achieve `breather_4cycle_survival == 1.0000` (exact 6-half-step period, `0` leakage across all `N` intrinsic 4-cycles per surface), strictly exceeding paired `bip_rrg4_ctrl` (paired sign test `p < 1e-6`).
4. **Exact 3-way topological holonomy trichotomy (`53/53` flat surfaces: `47` self-grown + `6` canonical)**:
   - `100%` of orientable tori (`16/16` self-grown + `3/3` canonical): `orientable_intrinsic == True`, `F_bip == True`, `self_cross == 0`, `mobius_frac == 0.0`.
   - `100%` of axial Klein bottles (`8/8` self-grown + `2/2` canonical): `orientable_intrinsic == False`, `F_bip == True`, `self_cross == 0`, and `|mobius_frac - 1/q| < 1e-12` (`mobius_frac > 0`).
   - `100%` of diagonal Klein bottles (`23/23` self-grown + `1/1` canonical): `orientable_intrinsic == False`, `F_bip == False`, `self_cross >= 1`, `mobius_frac == 0.0`.
5. **Canonical benchmark fidelity**: self-grown emergent surfaces match canonical fixed flat grids on all exact structural invariants (`active_frac == 1.0`, `E_3 == 1.0`, `C_pair(12) == 1.0`, `breather_4cycle_survival == 1.0`, `0` reversibility/equivariance/lightcone/conservation errors).

---

## 5. Pre-Data Unit Tests, Standalone Verifier, & Warm-Paper Visuals

- **Pre-data unit tests (`tests/test_exp058.py`)**:
  1. Exact bijectivity, involution ($K^2 = \mathrm{Id}, R^2 = \mathrm{Id}, F_{V_c}^2 = \mathrm{Id}$), momentum-inversion ($R T_+^T R = T_-^T$), particle/geodesic-current conservation, and Ising bond-energy conservation on canonical tori, axial/diagonal Klein bottles, and bipartite 4-regular random graphs.
  2. Exact coordinate-free permutation equivariance under random vertex relabelings (`A' = P A P^T`) for BOTH `ISPG` and `CF-Q2R`.
  3. Strict discrete Lieb–Robinson causal lightcone bound ($d_G(v, v_0) > t \implies 0$ damage) for both forward and backward evolution.
  4. Exact Theorem Parts 4–5 locks: 2-particle dispersionless parallel solitons, 6-half-step `CF-Q2R` square breathers (plus $K_{2,3}$ leakage test!), chiral orientation obstruction on Klein bottles, and 3-way holonomy trichotomy (`torus-12-5-3`, `axial-6-6-0`, `axial-7-6-1`, `diagonal-16-3-0`).
  5. Source-code coordinate-free lock: asserts zero coordinate arrays (`(x, y)` grid indexing, `roll`, `reshape` lattice slicing) inside the dynamical kernels of `experiments/EXP-058/run_exp058.py`.
- **Standalone zero-import verifier (`reports/verification/check_058.py`)**: Re-reads raw archived graphs from `results/EXP-046/048/050/054/final_graphs.npz` and `results/EXP-058/ctrl_graphs.npz`, independently implements pure-Python/NumPy `ISPG`, `R-PG`, and `CF-Q2R` with zero imports from `experiments/EXP-058/`, verifies bit-exact replays of `results/EXP-058/wave_movie_data.json`, recomputes all exact invariants (reversibility, permutation equivariance, lightcone, parallel solitons, breathers, holonomy trichotomy), and re-aggregates all CSV-to-JSON means, paired sign tests, bootstrap CIs, and `H091a/b/c` gates (`0` mismatches required).
- **Warm-paper (`#FAF7F0`) visuals**:
  1. 4-panel publication PNG (`assets/exp058-unified-reality.png`, via `src/emergence/visualize_exp058.py`) showcasing all 4 pillars + orientable torus vs non-orientable Klein bottle trichotomy.
  2. Real-data animated GIF (`assets/exp058-unified-reality-wave.gif`, via `assets/render_exp058_movie.py`) showing side-by-side real trajectories on a self-grown `N=64` orientable torus, a self-grown `N=64` non-orientable Klein bottle, and a paired `N=64` shuffled random control (Lieb–Robinson causal wave vs small-world flood + dispersionless 2-particle parallel soliton vs shattered random-web pair!).
- **Evidence Ledger Policy**: `EXP-058` targets Stage 6 `REALITY: 0/4 -> 1/4` and certifying the companion theorem (central ledger updates deferred to coordinator & Role 6 audit).
