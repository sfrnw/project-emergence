# EXP-026 Specification — High-$q$ Paramagnetic Co-Evolving Spin-Graph Hamiltonians: Breaking the Fixed-$q$ Entropy Barrier & Testing Theorem 3 ($\mathrm{cn} \le 2$ $(0, 2)$-Graph Collapse vs Extended Spatial Geometry)

**Status**: PRE-REGISTERED (Frozen strictly before code or results; Golden Library Rule #1)  
**Date**: 2026-12-27  
**Track**: Parallel Neon track (`branch: neon/exp026-highq-paramagnetic`, isolated worktree `project-emergence-neon`)  
**Primary RQs**: `RQ02` (Emergent geometry without imposed manifold inputs), `RQ03` (Emergent locality), `RQ15` (Unified coordinate-free rules)  
**Hypotheses**: `H073a` (High-$q$ paramagnetic ferromagnetic $K_5$ clique collapse — dynamic verification of Proposition 1), `H073b` (High-$q$ paramagnetic antiferromagnetic triangle elimination + $K_{4,4}$ biclique collapse — dynamic verification of Proposition 2), `H073c` (High-$q$ paramagnetic antiferromagnetic + local $\mathrm{cn} \le 2$ congestion: testing Theorem 3 $(0, 2)$-graph island condensation vs extended connected spatial geometry)  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([26026, 51])`  
**Derived Proof Paired With This Experiment**: `mathematics/proofs/cn2_hypercube_fragmentation.md` (`[DERIVED]`, Proposition 3)  
**Prior Literature Anchor**: Live-verified arXiv papers: Raducha, Wiliński & Gubiec (2018), `arXiv:1707.09495v3`; Spector & Schwartz (2018), `arXiv:1808.05632v1`; Mandrysz & Mielczarek (2018), `arXiv:1804.10793v1`.

---

## 1. Scientific Motivation — Crossing Role 6's $q = \Omega(\ln N)$ Entropy Boundary Without Single-Domain Freezing

`EXP-024` (`4ee4182`) and its Role 6 audit diagnosed two interlocking reasons why $q = 4$ annealed spin-graph co-evolution remained trapped in random (bipartite) expanders:
1. **Combinatorial Graph Entropy Barrier**: At $q = 4$, graph entropy (`~86–217` nats) overwhelms the spin free-energy advantage of cliques/bicliques, requiring $q^* \gtrsim 28\text{--}40$ (and $q^* \gtrsim 104$ for $Q_4$ at paramagnetic $\beta |J| = 0.25$).
2. **Low-$T$ Single-Domain Freezing**: Annealing into the ordered phase ($\beta |J| > \beta_c^{\text{RRG-4}} = 0.3466$) locked all $72/72$ runs into a single global domain (`frust = 0.0000`), blinding the Hamiltonian to all further graph geometry.

In `EXP-026`, we directly cross the $q = \Omega(\ln N)$ boundary **while remaining strictly inside the paramagnetic phase** ($\beta = 1.0$, $|J| = 0.25 < \beta_c^{\text{RRG-4}} = 0.3466$, ZERO single-domain freezing!), with **$q = 384$** independent co-evolving binary Ising spin fields $S^{(1)}, \dots, S^{(384)} \in \{\pm 1\}^N$ under ONE single coordinate-free soft-degree Hamiltonian (ZERO hard degree-4 constraint, ZERO hard bipartition constraint, ZERO explicit square counting, ZERO coordinates!):
$$H(S, A) = -J \sum_{\alpha=1}^{384} \sum_{i < j} A_{ij} S_i^{(\alpha)} S_j^{(\alpha)} + \mu \sum_{i < j} A_{ij} + \lambda \sum_{i=1}^N (d_i - 4)^2 + \kappa \sum_{i < j} \max\!\big(0,\ \mathrm{cn}(i, j) - 2\big),$$
where $\mu = q \ln \cosh(|J|)$ is the exact paramagnetic 1-edge chemical potential (cancelling the trivial $+q \ln \cosh(|J|)$ per-edge Van der Waerden weight while keeping degrees strictly soft via $\lambda = 16.0 > q \cdot \max(\Delta F_{K_6-K_5}, \Delta F_{K_{5,5}-K_{4,4}}) \approx 13.87$).

### Exact Rao-Blackwellized Block-Gibbs Sampler (Zero Jensen Barrier, Exact Detailed Balance)
To eliminate the $\frac{1}{2} q J^2 \approx 12$-nat Gibbs freezing barrier of naive fixed-spin edge updates while sampling the **exact** joint Boltzmann distribution $\pi(S, A) \propto \exp(-H(S, A))$:
- Each sweep executes:
  1. **Exact Heat-Bath Spin Sweep** over all $q = 384$ copies $\times N$ vertices;
  2. **$N$ Single-Edge Rao-Blackwellized Block-Gibbs Toggles** ($A_{ij} \leftrightarrow 1 - A_{ij}$ integrating out $(S_i^{(\alpha)}, S_j^{(\alpha)})$ exactly via the 4-state conditional partition ratio $\ln[1 + t \tanh(J h_i^{(\alpha)}) \tanh(J h_j^{(\alpha)})]$, keeping vertex degrees 100% soft and ergodic over all simple graphs);
  3. **$2 N$ Symmetric 2-Edge Rao-Blackwellized Block-Gibbs Switches** ($(u, v), (x, y) \to (u, x), (v, y)$ integrating out the 4 endpoint spins $(S_u^{(\alpha)}, S_v^{(\alpha)}, S_x^{(\alpha)}, S_y^{(\alpha)})$ via the exact 16-state conditional partition ratio $z_{\mathrm{new}}^{(\alpha)} / z_{\mathrm{old}}^{(\alpha)}$, bypassing the $\lambda = 16.0$ transient degree-3/5 barrier with exact detailed balance!).
- Coupling ramps gently over `10` linear stages $|J| \in [0.10, 0.25]$ (`100` sweeps/stage = `1,000` ramp sweeps, updating $\mu(|J|) = q \ln \cosh(|J|)$ at each stage) followed by `1,400` equilibrium sweeps at $|J| = 0.25$ (`2,400` total sweeps per run).

---

## 2. Four Pre-Registered Single-Rule Arms (`N = 32` and `N = 48`, `8` Fresh Seeds per Cell = `64` Runs)

Both sizes (`N = 32 = 4 \times 8 = 2 \times 16` and `N = 48 = 6 \times 8 = 3 \times 16`) are exact multiples of both `8` ($K_{4,4}$) and `16` ($Q_4$). All runs start from independent connected Erdős–Rényi graphs (`p = 4 / (N - 1)`) and random spins $S^{(\alpha)}_i \in \{\pm 1\}$:

| Arm ID | Parameters $(J, \lambda, \kappa)$ | Physical Role |
|---|---|---|
| `ferro_q384` | $(+0.25, 16.0, 0.0)$ | Paramagnetic high-$q$ ferromagnetic co-evolution (tests Proposition 1 $K_5$ collapse) |
| `antiferro_q384` | $(-0.25, 16.0, 0.0)$ | Paramagnetic high-$q$ antiferromagnetic co-evolution (tests Proposition 2 $K_{4,4}$ collapse) |
| `antiferro_q384_cn2` | $(-0.25, 16.0, 6.0)$ | Paramagnetic high-$q$ antiferromagnetic + local `cn <= 2` (tests Theorem 3 $(0,2)$-graph collapse vs extended geometry!) |
| `null_q0_cn2` | $(0.00, 16.0, 6.0)$ | Zero-spin soft-degree + `cn <= 2` null control (isolates spin-induced effects) |

For every final state $(S, A)$ (saved verbatim in `results/EXP-026/final_graphs.npz`), measure:
- `triangles_per_n`, `squares_per_n`, `odd_cycle_free` (`nx.is_bipartite`), `lcc_frac`, `n_components`, `max_comp_size`, `frac_deg4`, `mean_deg`, `cn_excess_pairs`, `frac_cn_in_02` (fraction of unordered pairs with $\mathrm{cn} \in \{0, 2\}$ among pairs with $\mathrm{cn} > 0$, i.e. `P(cn == 2 | cn > 0)` — equals `1.000` on exact $(0, 2)$-graphs $Q_4$ / Heawood complement, vs `0.667` on a 2D torus!), `mean_dist_lcc`, `diam_lcc`, `dist_ratio_vs_rewired`, and `dist_ratio_vs_bipartite_rewired` (for bipartite LCCs).
- **Real-Data 3D Co-Evolution Movie (`Show It Moving`)**: Record exact snapshots across ramp & equilibrium stages for `seed = 0, N = 32` across `ferro_q384`, `antiferro_q384`, and `antiferro_q384_cn2` into `results/EXP-026/coevolving_movie_data.json` for `assets/exp026-highq-fragmentation.gif` and `visualizations/interactive/exp026_highq_live.html`.

---

## 3. Pre-Registered Hypotheses & Pass/Fail Gates

All 95% CIs use `2,000` deterministic seed-level bootstrap resamples.

### `H073a` — High-$q$ Paramagnetic Ferromagnetic Clique Collapse (Dynamic Verification of Proposition 1)
- **`H073a_g1_ferro_k5_collapse`**: At BOTH `N = 32` and `N = 48`, `ferro_q384` crosses the entropy barrier into triangle-saturated clique fragments: `mean triangles_per_n >= 1.20` (non-overlapping 95% CI above `null_q0_cn2`), `0/16` strictly bipartite, AND `mean lcc_frac <= 0.45` (non-overlapping 95% CI below `null_q0_cn2` `>= 0.95`), while keeping `mean_deg` regulated (`3.75 <= mean_deg <= 4.25`).

### `H073b` — High-$q$ Paramagnetic Antiferromagnetic Biclique Collapse (Dynamic Verification of Proposition 2)
- **`H073b_g2_antiferro_triangle_free`**: At BOTH `N = 32` and `N = 48`, `antiferro_q384` eliminates triangles (`mean triangles_per_n <= 0.02`, strictly below `null_q0_cn2` and `ferro_q384`) AND achieves spontaneous bipartiteness (`>= 6/8` strictly bipartite at each size vs `0/8` in `ferro_q384` and `<= 1/8` in `null_q0_cn2`).
- **`H073b_g3_antiferro_k44_collapse`**: At BOTH `N = 32` and `N = 48`, `antiferro_q384` condenses into dense 4-cycle biclique fragments: `mean squares_per_n >= 2.50` (`>= 5×` above `null_q0_cn2`, non-overlapping 95% CIs) AND `mean lcc_frac <= 0.45` (non-overlapping 95% CI below `null_q0_cn2`), while keeping `3.75 <= mean_deg <= 4.25`.

### `H073c` — Theorem 3 Test: Local $\mathrm{cn} \le 2$ Antiferromagnetic Co-Evolution Condensation into $(0, 2)$-Graph Islands (vs Extended Spatial Manifold)
- **`H073c_g4_spin_induced_square_condensation`**: At BOTH `N = 32` and `N = 48`, `antiferro_q384_cn2` achieves purely spin-induced 4-cycle crystallization WITHOUT explicit square counting: `mean triangles_per_n <= 0.02`, `mean cn_excess_pairs <= 0.50`, AND `mean squares_per_n >= 1.00` — strictly ABOVE `null_q0_cn2` (non-overlapping 95% CIs, `>= 3×` ratio) AND strictly BELOW `antiferro_q384` (non-overlapping 95% CIs).
- **`H073c_g5_theorem3_island_fragmentation`**: Testing Theorem 3's bounded-component ceiling (`|V(C)| <= 16`): at `N = 48` (where `16 / 48 = 0.333`), `antiferro_q384_cn2` exhibits **either** Theorem 3 island fragmentation (`mean lcc_frac <= 0.65`, non-overlapping 95% CI below `null_q0_cn2` `>= 0.95`) — confirming Theorem 3 dynamically! *(Note: if instead `antiferro_q384_cn2` stays globally connected `lcc_frac >= 0.90` with genuine spatial extension `dist_ratio_vs_bipartite_rewired >= 1.15`, `H073c_g5` is honestly marked `FAIL` / `H073c [REFUTED]` and reported as a high-value discovery of kinetic connected spatial crystallization!)*

---

## 4. Compute Budget & Verification

- **Compute Budget**: `<= 180 s` CPU runtime (`emergence.compute.full_speed()`, Numba `@njit`), `<= 20 MB` generated outputs.
- **Verification**:
  - `tests/test_exp026.py`: (1) Exact stationary-distribution test on $N = 4$ (all `64` simple graphs!) verifying that our 3-move Rao-Blackwellized Block-Gibbs sampler matches the **exact analytical $2^4$ Ising Boltzmann expectations** (mean edges, triangles, squares, degrees) within `3 sigma`! (2) Exact 4-state and 16-state partition ratio parity vs brute-force $2^N$ sums to `< 1e-12`! (3) Exact Theorem 3 check on $Q_4$ (`16` vertices, `24` squares), Heawood complement (`14` vertices, `21` squares), and $6 \times 6$ torus (`36` vertices, `36` squares).
  - Standalone zero-import verifier `reports/verification/check_026.py`.
  - Independent Role 6 adversarial audit `reports/negative_results/adversarial_review_exp026.md`.
