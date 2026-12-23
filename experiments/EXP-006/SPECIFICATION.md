# EXP-006 Specification — Cross-Substrate Universality & Scaling Comparisons

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running EXP-006)
**Linked Hypothesis & RQs**: H017 | RQ09, RQ10, RQ15

---

## 1. Research Question

When we compare **four completely independent discrete computational substrates**—(1) 2D Ising spin systems (Glauber/Wolff), (2) Kauffman Random Boolean Networks (RBN, $K \in \{1, 2, 3\}$), (3) 2D Cellular Automata (Conway's Game of Life & Noisy Majority CA), and (4) Local Graph Rewriting (`R05`, `C03`)—do macroscopic observables (order-parameter susceptibility, cluster/avalanche size power-law exponent $\tau$, and temporal/spatial correlation decay) exhibit **universal scaling independent of microscopic rules**, OR do scaling exponents separate sharply by underlying symmetry, conservation, and spatial dimensionality?

---

## 2. Hypotheses & Falsification Criteria (H017)

- **H17a (Same-Symmetry / Same-Dimension Universality — 2D Ising vs 2D Noisy Majority CA)**: Both 2D Wolff Ising (near $\beta_c \approx 0.4407$) and non-equilibrium 2D Noisy Majority CA (near critical noise $p_c \approx 0.075$–$0.085$, belonging to the 2D Ising $\mathbb{Z}_2$ universality class!) will exhibit matching critical susceptibility peaks, diverging spatial correlation length, and power-law geometric cluster-size distributions ($\tau \approx 2.05$ for 2D Ising geometric clusters) robust to small rule perturbations.
- **H17b (Cross-Class Separation — RBN $K=2$ Criticality & Conway Life)**: Kauffman RBN at critical connectivity $K=2$ (mean-field branching process / directed percolation-like Derrida sensitivity $\lambda_D = 1$, damage avalanche exponent $\tau \approx 1.5$) and Conway's Game of Life (irreversible non-$\mathbb{Z}_2$ CA) will exhibit **distinct** scaling exponents and perturbation-spreading signatures from the 2D $\mathbb{Z}_2$ spin class—demonstrating that universality reflects *known symmetry/dimensionality classes*, NOT arbitrary rule-independence!
- **H0 (Null)**: All four substrates share identical macroscopic scaling exponents regardless of dimensionality/symmetry, OR no substrate exhibits statistically distinguishable critical scaling vs subcritical/supercritical controls.
