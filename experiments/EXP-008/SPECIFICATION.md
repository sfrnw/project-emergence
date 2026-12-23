# EXP-008 Specification — Spontaneous Emergence of Locality (Anti-Circularity Test)

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running EXP-008)
**Linked Research Questions**: RQ03, RQ04, RQ15
**Trigger**: Direct test of Role 6's core circularity critique (Test F6): abolishing fixed hidden graphs completely.

---

## 1. Research Question

Beginning from a **completely permutation-symmetric all-to-all weighted interaction network** ($N=36$, ZERO predefined coordinates, ZERO fixed sparse topology, ZERO explicit low-dimensional or loop penalties), can purely local/relational information-driven coupling plasticity spontaneously break symmetry into **stable, connected, extended local neighborhoods**—or does it either remain uniform mean-field or collapse into trivial disconnected cliques / stars?

---

## 2. Hypotheses & Null Hypotheses

- **H14a (Symmetry Breaking & Neighborhood Persistence)**: Under superlinear information-driven Hebbian plasticity ($\phi(I) = I^\gamma, \gamma \in \{1.5, 2.0\}$) with per-node total coupling capacity conservation ($\sum_j W_{ij} = C$, symmetric Sinkhorn scaling), the all-to-all network spontaneously reduces effective degree $k_{\mathrm{eff}}(t)$ and achieves high epoch-to-epoch neighborhood stability (top-4 Jaccard $> 0.70$) significantly above `random_rewiring` and `fixed_uniform` controls ($p < 10^{-5}$ across 15 seeds).
- **H14b (Critical Anti-Circularity Falsification — Extended Space vs. Clique Fragmentation)**: We explicitly test whether the emergent sparse backbone (top $2N$ edges) forms a **connected extended geometric graph** (giant component fraction $> 0.90$, diameter $\ge 5$, finite spectral dimension $d_S \in [1.5, 3.5]$) OR **fragments into disconnected cliques / dense clusters** (which constitutes trivial clustering rather than emergent spatial locality!).
- **H0 (Null)**: Information-driven plasticity fails to produce stable neighborhoods above random-rewiring controls, OR every symmetry-breaking regime collapses into disconnected cliques/stars rather than an extended connected locality structure.

---

## 3. Experimental Conditions & Controls ($N = 36$, $E = 35$ epochs, $R = 15$ seeds)

1. `hebbian_linear` ($\gamma = 1.0$, capacity $C = 1.6$)
2. `hebbian_comp_1_5` ($\gamma = 1.5$, capacity $C = 1.6$)
3. `hebbian_comp_2_0` ($\gamma = 2.0$, capacity $C = 1.6$)
4. `random_rewiring_ctrl` (identical weight distribution, off-diagonal entries randomly permuted each epoch)
5. `fixed_uniform_ctrl` (all-to-all mean-field $W_{ij} = C / (N-1)$)
6. `fixed_2d_lattice_ref` (positive spatial-locality reference: $6 \times 6$ grid with $W_{ij} = C / \deg$)

**Explicit Audit of Injected Locality**: The plasticity rule uses ONLY pairwise mutual information $I(X_i; X_j)$ and uniform symmetric row-sum capacity normalization; it injects ZERO spatial metric, ZERO degree cap, and ZERO triangle/cycle bonus.
