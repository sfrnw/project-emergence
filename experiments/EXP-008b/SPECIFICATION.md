# EXP-008b Specification — Coordinate-Free Sparsification & Lateral Inhibition for Spontaneous Locality

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running EXP-008b)
**Linked Hypothesis & RQs**: H016 | RQ03, RQ04, RQ15
**Trigger**: EXP-008 falsified H14b (pure Hebbian MI reinforcement + Sinkhorn failed to sparsify: `k_eff = 30.4`, `diam = 5.07`, fragmenting into `1.87` components) and Role 6 flagged in-sample `mi_locality_ratio` circularity.

---

## 1. Research Question

Starting from a **100% permutation-symmetric all-to-all weighted network** ($N=36$, ZERO coordinates, ZERO fixed backbone), can purely algebraic, coordinate-free sparsification or lateral-inhibition plasticity rules overcome both (a) diffuse mean-field retention (`k_eff ~ 30`) and (b) trivial clique fragmentation, spontaneously condensing into a **connected (`lcc_frac >= 0.90`), sparse (`k_eff <= 8.0`), extended (`lcc_diameter >= 6`), persistent (`Jaccard >= 0.70`)** local interaction geometry—verified **strictly out-of-sample** on fresh held-out trajectories?

---

## 2. Candidate Coordinate-Free Plasticity Rules (All Start From All-to-All Uniform + $10^{-3}$ Noise)

1. `hebbian_l1_sparse`: Reinforce by $\mathrm{MI}^{1.5}$, then apply L1 soft-threshold shrinkage $\max(0, W_{ij} - \lambda)$ with $\lambda = 0.015$ before Sinkhorn capacity normalization ($C = 1.6$).
2. `hebbian_softmax_anneal`: Replace linear drive with sharp competitive softmax $D_{ij} = \exp(\tau(e) \cdot \mathrm{MI}_{ij} / \sigma_{\mathrm{MI}})$ with annealed inverse temperature $\tau(e) \in [1.0, 5.0]$ before Sinkhorn.
3. `lateral_inhib_2hop` (**Purely Relational Lateral Inhibition**): Reinforce direct MI while subtracting redundant 2-hop transitive drive $\gamma_2 (W_{\mathrm{norm}}^2)_{ij}$ ($\gamma_2 = 0.45$) + mild L1 shrinkage ($\lambda = 0.010$). *Rationale*: Inhibiting 2-hop paths prevents dense cliques from collapsing into disconnected clusters while favoring locally sparse extended chains/meshes—using ZERO coordinates or explicit spatial metrics!
4. `lateral_inhib_strong`: Stronger 2-hop inhibition ($\gamma_2 = 0.85$) + L1 shrinkage ($\lambda = 0.015$).
5. **Controls**: `fixed_2d_lattice_ref` (positive spatial reference), `fixed_uniform_ctrl` (mean-field null), `random_rewiring_ctrl` (memoryless null).

---

## 3. Out-of-Sample Protocol & Falsification Criteria

- Freeze final $W_{\mathrm{final}}$ after $E = 35$ plasticity epochs, then run a **completely fresh independent Glauber trajectory** ($T_{\mathrm{eval}} = 1000$ sweeps, new seed) to measure **held-out `oos_mi_locality_ratio`** and **held-out 1-step local predictive accuracy** (using only each node's top-4 neighbors in $W_{\mathrm{final}}$ vs 4 random nodes!).
- Also compute the **weighted Laplacian spectral dimension $\hat{d}_{S,\mathrm{rw}}$** and **Gromov/clustering/diameter** of the emergent sparse backbone (edges with $W_{ij} > 0.05 C / 4$ or top-$2N$ edges).
- **Falsify H016** if NO tested coordinate-free plasticity rule achieves simultaneously: `k_eff <= 8.0`, `lcc_fraction >= 0.90`, `lcc_diameter >= 6.0`, `edge_jaccard_stability >= 0.70`, AND `oos_mi_locality_ratio >= 3.0` (across 15 seeds).
- **Explicit Audit of Injected Locality**: Document quantitatively how much low-degree / triangle-suppression structure is introduced by L1 shrinkage and 2-hop lateral inhibition.
