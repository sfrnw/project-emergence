# EXP-024 Specification — Single-Rule Co-Evolving Spin-Graph Hamiltonians: Testing the Clique/Biclique Fragmentation Theorem & Local Common-Neighbor Anti-Condensation (Zero Imposed Degree, Bipartition, or Square Counts)

**Status**: PRE-REGISTERED (Frozen strictly before code or results; Golden Library Rule #1)  
**Date**: 2026-12-27  
**Track**: Parallel Neon track (`branch: neon/exp024-coevolving`, isolated worktree `project-emergence-neon`)  
**Primary RQs**: `RQ02` (Emergent geometry without imposed manifold inputs), `RQ03` (Emergent locality), `RQ15` (Unified coordinate-free rules)  
**Hypotheses**: `H072a` (Ferromagnetic co-evolving spin-graph clique condensation), `H072b` (Antiferromagnetic spontaneous bipartition + biclique fragmentation confirming Theorem 2), `H072c` (Genuine open discovery test: whether adding a purely local 2-hop common-neighbor congestion cost $\mathrm{cn}(i,j) > 2$ to antiferromagnetic spin-graph co-evolution yields a globally connected, spontaneously bipartite, spatially extended network with ZERO imposed degree-4, bipartition, or square rules)  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([24024, 47])`  
**Derived Proof Paired With This Experiment**: `mathematics/proofs/coevolving_spin_graph_fragmentation.md` (`[DERIVED]`)  
**Prior Literature Anchor**: Live-verified arXiv papers: Raducha, Wiliński & Gubiec (2018), *Statistical mechanics of coevolving spin system*, `arXiv:1707.09495v3`; Spector & Schwartz (2018), *Study of potential Hamiltonians for quantum graphity*, `arXiv:1808.05632v1`; Mandrysz & Mielczarek (2018), *Ultralocal nature of geometrogenesis*, `arXiv:1804.10793v1`.

---

## 1. Scientific Motivation — Removing ALL Three Imposed Inputs of `EXP-017`

Role 6's Session 40 and `EXP-022b` audits established two fundamental barriers to `LOCALITY` and `REALITY`:
1. `EXP-017` crystallized random graphs into flat surfaces ONLY by hard-coding **degree-4**, **exact bipartition**, and an explicit **two-squares-per-edge** energy.
2. `EXP-022b` ran dynamical probes on frozen `EXP-017` graphs rather than inside **one single co-evolving rule**.

In `EXP-024`, we remove **ALL THREE hard-coded geometric constraints** (ZERO hard degree-4, ZERO hard bipartition, ZERO explicit square counting, ZERO supplied coordinates!). Spins $S \in \{\pm 1\}^N$ and undirected simple graph edges $A_{ij} \in \{0, 1\}$ **co-evolve jointly** via coupled Metropolis updates under ONE single coordinate-free Hamiltonian:
$$H(S, A) = -J \sum_{i < j} A_{ij} S_i S_j + \lambda \sum_{i=1}^N (d_i - 4)^2 + \kappa \sum_{i < j} \max\!\big(0,\ \mathrm{cn}(i, j) - 2\big),$$
where $d_i = \sum_j A_{ij}$ is vertex degree and $\mathrm{cn}(i, j) = (A^2)_{ij}$ is the number of common neighbors of vertices $i$ and $j$.

*(Note: we use $q = 4$ independent co-evolving spin fields $S^{(1)}, \dots, S^{(4)} \in \{\pm 1\}^N$ sharing the SAME graph $A$ — i.e. $H(S, A) = -J \sum_{\alpha=1}^4 \sum_{i<j} A_{ij} S_i^{(\alpha)} S_j^{(\alpha)} + \lambda \sum_i (d_i - 4)^2 + \kappa \sum_{i<j} \max(0, \mathrm{cn}(i, j) - 2)$ — so the spin-induced graph free energy scales cleanly as $O(q)$ per cycle while remaining a single pure local spin-graph Hamiltonian!)*

---

## 2. Four Pre-Registered Single-Rule Arms (`N = 40` and `N = 64`, `12` Fresh Seeds per Arm)

All 4 arms start from independent connected Erdős–Rényi / random simple graphs with mean degree `~4` (`p = 4 / (N - 1)`) and random spins $S^{(\alpha)}_i \in \{\pm 1\}$, and run coupled **simulated annealing** over `20` temperature stages ($\beta \in [0.25, 2.20]$ geometrically spaced, `600` joint sweeps per stage = `12,000` joint sweeps per run; each sweep performs `N` spin-flip Metropolis proposals across all $q = 4$ spin copies AND `N` single-edge toggle proposals $A_{ij} \leftrightarrow 1 - A_{ij}$ — NO hard degree conservation, NO hard bipartition preservation!):

| Arm ID | Parameters $(J, \lambda, \kappa)$ | Physical Role |
|---|---|---|
| `ferro_soft_deg` | $(+0.60, 2.50, 0.00)$ | Ferromagnetic spin-graph co-evolution (tests Theorem 1 clique fragmentation) |
| `antiferro_soft_deg` | $(-0.60, 2.50, 0.00)$ | Antiferromagnetic co-evolution (tests Theorem 2 spontaneous bipartition + biclique fragmentation) |
| `antiferro_cn2_soft_deg` | $(-0.60, 2.50, 1.50)$ | Antiferromagnetic + local common-neighbor congestion `cn <= 2` (genuinely open discovery test!) |
| `null_topo_only` | $(0.00, 2.50, 0.00)$ | Zero-spin soft-degree null control (isolates spin-driven effects from pure degree regulation) |

For every final co-evolved state $(S, A)$ (plus matched random connected graph control at the same $(N, |E|)$), measure:
- **Spontaneous Bipartiteness**: `triangles_per_n` ($N_\triangle / N$), `odd_cycle_free` (`nx.is_bipartite(G)` exact boolean!), and `frustrated_edge_frac` (fraction of edges with $S_i^{(\alpha)} S_j^{(\alpha)} = +1$ for $J < 0$ or $-1$ for $J > 0$).
- **Clique / Biclique Condensation**: `squares_per_n` ($N_\square / N$; exact $K_{4,4}$ has `4.5`, 2D square torus has `1.0`!), `lcc_frac` (largest connected component fraction), `n_components`, and `frac_deg4` (fraction of vertices with exact degree `4`).
- **Emergent Spatial Extension**: `mean_dist_lcc` (mean shortest-path distance inside the LCC), `diam_lcc`, and **`dist_ratio_vs_rewired`** = $\bar{d}(\mathrm{LCC}) / \bar{d}(\mathrm{rewired\ degree\text{-}matched\ LCC})$ (a true spatial network MUST have `dist_ratio > 1.15`; random expanders have `dist_ratio ~ 1.00`!).
- **Real-Data Co-Evolution Movie (`Show It Moving`)**: Record exact snapshots across annealing stages for `seed = 0, N = 40` across `ferro_soft_deg`, `antiferro_soft_deg`, and `antiferro_cn2_soft_deg` into `results/EXP-024/coevolving_movie_data.json` for a 3D rotating GIF (`assets/exp024-coevolving-spin-graph.gif`) and live HTML5 viewer.

---

## 3. Pre-Registered Hypotheses & Pass/Fail Gates

All 95% CIs use `2,000` deterministic seed-level bootstrap resamples.

### `H072a` — Ferromagnetic Co-Evolving Spin-Graph Clique Condensation (Theorem 1 Verification)
- **`H072a_g1_ferro_clique_collapse`**: At BOTH `N = 40` and `N = 64`, `ferro_soft_deg` exhibits strong triangle condensation (`mean triangles_per_n >= 0.80`, strictly above `null_topo_only` with non-overlapping 95% CIs), non-bipartiteness (`0/24` bipartite), and strong fragmentation (`mean lcc_frac <= 0.45`, strictly below `null_topo_only` `>= 0.90` with non-overlapping 95% CIs).

### `H072b` — Antiferromagnetic Spontaneous Bipartition & Biclique Fragmentation (Theorem 2 Verification)
- **`H072b_g2_spontaneous_bipartition`**: Without ANY imposed bipartition constraint, at BOTH `N = 40` and `N = 64`, `antiferro_soft_deg` achieves `mean triangles_per_n <= 0.02`, `>= 10/12` runs **strictly bipartite (`nx.is_bipartite == True`)** at each size (vs `0/12` in `ferro_soft_deg` and `<= 1/12` in `null_topo_only`), and `mean frustrated_edge_frac <= 0.01`.
- **`H072b_g3_biclique_condensation`**: Confirming Theorem 2, at BOTH `N = 40` and `N = 64`, `antiferro_soft_deg` condenses into dense 4-cycle-rich biclique fragments (`mean squares_per_n >= 2.00`, strictly above `null_topo_only` by `>= 5×` with non-overlapping 95% CIs, AND `mean lcc_frac <= 0.55`, strictly below `null_topo_only` with non-overlapping 95% CIs).

### `H072c` — Open Discovery Test: Can Local `cn <= 2` Congestion Rescue Connected Spatial Geometry Inside Single-Rule Antiferromagnetic Co-Evolution?
*(Genuinely open scientific test — unknown prior to execution! Either pass OR refutation yields high information gain!)*
- **`H072c_g4_connected_spontaneously_bipartite`**: At BOTH `N = 40` and `N = 64`, `antiferro_cn2_soft_deg` stays globally connected (`mean lcc_frac >= 0.90`, strictly above `antiferro_soft_deg` with non-overlapping 95% CIs) AND spontaneously bipartite (`mean triangles_per_n <= 0.02`, `>= 10/12` strictly bipartite at each size) while suppressing bicliques (`mean squares_per_n <= 1.30`, strictly below `antiferro_soft_deg`).
- **`H072c_g5_emergent_spatial_extension`**: At BOTH `N = 40` and `N = 64`, `antiferro_cn2_soft_deg` achieves genuine emergent spatial distance extension beyond matched degree-preserving random rewires (`mean dist_ratio_vs_rewired >= 1.15` with 95% CI lower bound `> 1.10`) AND strictly larger `mean_dist_lcc` than `null_topo_only` (non-overlapping 95% CIs).

---

## 4. Compute Budget & Verification

- **Compute Budget**: `<= 180 s` CPU runtime (`emergence.compute.full_speed()`, Numba JIT), `<= 15 MB` generated outputs.
- **Verification**: Exact unit tests (`tests/test_exp024.py` testing incremental $\Delta H$ parity vs brute-force $H(S, A)$ to `1e-12` across 500 random moves, plus exact Theorem 1 & Theorem 2 numerical partition checks on small graphs!), standalone pure-Python verifier (`reports/verification/check_024.py`), and independent Role 6 audit (`reports/negative_results/adversarial_review_exp024.md`).
