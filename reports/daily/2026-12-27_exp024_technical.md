# EXP-024 Technical Report — Single-Rule Co-Evolving Spin-Graph Hamiltonians (2026-12-27)

- **Specification (Frozen Before Code)**: `experiments/EXP-024/SPECIFICATION.md` (commit `3f62ab0`)
- **Derived Proof (Role 6 Certified `[DERIVED]`)**: `mathematics/proofs/coevolving_spin_graph_fragmentation.md`
- **Code & Tests (Committed Before Data)**: `experiments/EXP-024/run_exp024.py`, `tests/test_exp024.py` (`4/4` PASS, commits `092a294`, `894f744`, `8fa4916`)
- **Independent Verification**: `reports/verification/check_024.py` (`96/96` graphs verified, `max_raw_diff = 0.000e+00`, `max_reagg = 0.000e+00`, `0` mismatches)
- **Independent Role 6 Audit**: `reports/negative_results/adversarial_review_exp024.md`
- **Fresh Seed Stream**: `np.random.SeedSequence([24024, 47])` | **Runtime**: `33.98 s` (`emergence.compute.full_speed()`, Numba `@njit`)

---

## 1. Hamiltonian & Protocol

Four independent Ising spin fields $S^{(1)}, \dots, S^{(4)} \in \{\pm 1\}^N$ ($q = 4$) and a simple undirected graph $A \in \{0, 1\}^{N \times N}$ co-evolve jointly via coupled Metropolis annealing (`20` geometric stages $\beta \in [0.25, 2.20]$, `600` joint sweeps/stage = `12,000` sweeps/run; `12` fresh seeds per `(arm, N)` cell at `N = 40, 64`; `96` total runs) under ONE coordinate-free Hamiltonian with ZERO hard degree-4, bipartition, or square-count constraints:
$$H(S, A) = -J \sum_{\alpha=1}^4 \sum_{i < j} A_{ij} S_i^{(\alpha)} S_j^{(\alpha)} + \lambda \sum_{i=1}^N (d_i - 4)^2 + \kappa \sum_{i < j} \max\big(0,\ \mathrm{cn}(i, j) - 2\big).$$

---

## 2. Quantitative Results (`96` Runs, `2,000`-Replicate Seed Bootstrap 95% CIs)

| Arm | $N$ | `tri/N` | `sq/N` | Strictly Bipartite | `frust` | `LCC` | `frac_deg4` | `mean_dist` | `dist_ratio` (rewired) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ferro_soft_deg` $(+0.6, 2.5, 0)$ | 40 | `0.144 [0.108, 0.181]` | `0.321 [0.285, 0.350]` | `0/12` | `0.0000` | `1.000` | `0.879` | `2.689` | `1.001 [0.990, 1.013]` |
| `ferro_soft_deg` $(+0.6, 2.5, 0)$ | 64 | `0.102 [0.076, 0.132]` | `0.211 [0.180, 0.242]` | `0/12` | `0.0000` | `1.000` | `0.841` | `3.072` | `1.002 [0.996, 1.007]` |
| `antiferro_soft_deg` $(-0.6, 2.5, 0)$ | 40 | **`0.000 [0.000, 0.000]`** | `0.648 [0.602, 0.700]` | **`12/12`** | **`0.0000`** | `1.000` | `0.917` | `2.819` | `1.042 [1.035, 1.049]` |
| `antiferro_soft_deg` $(-0.6, 2.5, 0)$ | 64 | **`0.000 [0.000, 0.000]`** | `0.379 [0.333, 0.421]` | **`12/12`** | **`0.0000`** | `1.000` | `0.898` | `3.202` | `1.035 [1.028, 1.042]` |
| `antiferro_cn2_soft_deg` $(-0.6, 2.5, 1.5)$ | 40 | **`0.000 [0.000, 0.000]`** | `0.488 [0.452, 0.525]` | **`12/12`** | **`0.0000`** | `1.000` | `0.929` | `2.776` | `1.024 [1.017, 1.033]` |
| `antiferro_cn2_soft_deg` $(-0.6, 2.5, 1.5)$ | 64 | **`0.000 [0.000, 0.000]`** | `0.353 [0.333, 0.371]` | **`12/12`** | **`0.0000`** | `1.000` | `0.893` | `3.194` | `1.030 [1.027, 1.033]` |
| `null_topo_only` $(0.0, 2.5, 0)$ | 40 | `0.106 [0.085, 0.129]` | `0.231 [0.194, 0.271]` | `0/12` | `0.4953` | `1.000` | `0.992` | `2.723` | `0.990 [0.982, 0.999]` |
| `null_topo_only` $(0.0, 2.5, 0)$ | 64 | `0.076 [0.053, 0.098]` | `0.182 [0.155, 0.215]` | `0/12` | `0.4922` | `1.000` | `0.992` | `3.166` | `1.002 [0.996, 1.007]` |

---

## 3. Pre-Registered Gate Evaluation (`1/5` Passed)

- **`H072a_g1_ferro_clique_collapse`**: **FAIL** (`ferro_soft_deg` kept `lcc = 1.000` and `tri/N = 0.144 / 0.102`, failing `tri/N >= 0.80` and `lcc <= 0.45`) -> **`H072a [REFUTED]`**.
- **`H072b_g2_spontaneous_bipartition`**: **PASS** (`antiferro_soft_deg` achieved `tri/N = 0.000`, `12/12` strictly bipartite at both `N = 40` and `N = 64` vs `0/12` ferro and `0/12` null, and `frust = 0.0000`).
- **`H072b_g3_biclique_condensation`**: **FAIL** (`antiferro_soft_deg` kept `lcc = 1.000` and `sq/N = 0.648 / 0.379`, failing `sq/N >= 2.00`, `5x` ratio, and `lcc <= 0.55`) -> **`H072b [REFUTED]`**.
- **`H072c_g4_connected_spontaneously_bipartite`**: **FAIL** (while `antiferro_cn2_soft_deg` achieved `lcc = 1.000`, `12/12` bipartite at both sizes, `tri/N = 0.000`, and `sq/N <= 1.30`, it failed the strict separation `lcc_ci_lo > af_lcc_ci_hi` because `antiferro_soft_deg` also stayed `lcc = 1.000`, and `sq/N` CIs overlapped at `N = 64`).
- **`H072c_g5_emergent_spatial_extension`**: **FAIL** (`dist_ratio_vs_rewired = 1.024 / 1.030 < 1.15`; relative to degree-matched **bipartite** rewires, Role 6 measured `0.989` at `N = 40` and `0.994` at `N = 64`) -> **`H072c [REFUTED]`**.

---

## 4. Mechanistic Synthesis & Role 6 Forensic Findings

1. **Exact Theorem Certified (`proved_theorems: 8 -> 9`)**: Role 6 verified every step of Propositions 1 & 2 and confirmed them by exhaustive exact $2^N$ partition-function enumeration across all simple regular graphs up to `(8, 4)` plus `(10, 4)` and `(12, 3)` stress tests.
2. **Double Obstruction of Pure Pairwise Spin-Graph Co-Evolution**:
   - *Equilibrium MAP / large-$q$ regime ($q = \Omega(\ln N)$)*: Maximizes $W^{(q)}(G; \beta J)$ on disjoint $K_{d_0+1}$ cliques ($J > 0$) or disjoint $K_{d_0, d_0}$ bicliques ($J < 0$) in both temperature limits (`q* > 27.6 / 32.4` for $K_5$ and `q* > 34.9 / 39.5` for $K_{4,4}$ at `N = 40 / 64` to overcome `86–217` nats of combinatorial graph entropy).
   - *Fixed-$q$ dynamical regime ($q = 4$)*: Every one of the `72/72` spin-coupled runs froze into a single globally ordered domain (`min_order_param = 1.0000`, `frust = 0.0000`). Once global ferromagnetic or staggered Néel order locks in, all aligned (or opposite-sublattice) edges carry the exact same energy `-2.40`, making the spin Hamiltonian blind to spatial locality while creating a `+7.4` edge-deletion barrier (`edge_acc_rate_final = 0.0018–0.0048`) and shifting `mean_deg` slightly above `4` (`4.07–4.16`, `100%` of defects at `deg = 5`).
3. **Genuine Positive Gain & Next Direction (`EXP-026`)**: Antiferromagnetic coupling cleanly replaces the imposed bipartition rule of `EXP-017` (`48/48` strictly bipartite runs with zero hard constraints), while proving that **global $Z_2$ order collapses local addressability**. To generate genuine emergent spatial distance extension in one co-evolving rule, the matter field must maintain **local state diversity** across the graph (e.g., conserved-magnetization / $O(D)$ vector or $q$-state Potts fields with repulsion, or sustained finite-temperature criticality near $T_c$ rather than frozen $T \to 0$ single-domain order).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
