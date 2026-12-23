# EXP-004 Specification — Observer-Dependent Reality & Effective Macroscopic Laws

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running EXP-004)
**Linked Research Questions**: RQ06, RQ13, RQ14, RQ15

---

## 1. Research Question

When multiple bounded observers with distinct spatial resolution, temporal sampling frequency, memory/computational budgets, and sensor noise observe the **exact same underlying microscopic dynamical system**, do they infer systematically different effective geometries, entropies, and predictive laws—and under what conditions do coarse-grained / bounded-budget models achieve higher predictability per bit (simpler effective laws, RQ13)?

---

## 2. Hypotheses & Null Hypotheses

- **H12a (Observer-Dependent Effective Geometry, RQ06)**: On the same 2D Ising lattice ($N=144$, $\beta=0.38$), observers differing in temporal subsampling ($\Delta t = 1$ vs $5$), spatial coarse-graining ($b=1$ vs $b=3$ block majority), and sensor noise ($\epsilon = 0$ vs $0.15$) infer quantitatively distinct effective correlation lengths $\hat{\xi}_{\mathrm{obs}}$, pairwise distance distributions, and geodesic recovery scores ($p < 10^{-5}$ across 20 seeds).
- **H12b (Coarse-Graining Creates Apparent Stochasticity on Deterministic Reversible Dynamics, RQ05/RQ06)**: Observing the exact same deterministic bijective `margolus_gas` trajectory ($L=24$), a full-resolution local-block observer (`Obs_Micro_Exact`) achieves **100% out-of-sample predictive accuracy** (0.00 bits conditional entropy), whereas a spatially coarse-grained observer ($b=2$ or $b=4$ block density) and a temporally subsampled observer ($\Delta t=4$) observe strictly positive irreducible unpredictability (apparent stochastic laws and entropy production)!
- **H12c (Bounded-Budget Law Simplification & Failure Boundary, RQ13/RQ15)**: Across coupling $\beta \in \{0.15, 0.35, 0.44, 0.65\}$ on the 2D Ising lattice, a 1-parameter global mean-field observer (`Obs_MeanField`) fails dramatically in the paramagnetic regime ($\beta \le 0.35$, losing to the local-neighborhood observer) yet approaches local-observer predictive accuracy in the ordered ferromagnetic regime ($\beta = 0.65$)—demonstrating precisely when simple macroscopic laws suffice and when they fail!
- **H0 (Null)**: All observers derive statistically indistinguishable effective geometries, entropies, and out-of-sample predictive accuracies.

---

## 3. Experimental Design & Compute Budget

- **Substrates**: (A) 2D periodic Ising lattice ($12 \times 12 = 144$, Glauber dynamics across $\beta \in \{0.15, 0.35, 0.44, 0.65\}$, $T_{\mathrm{train}} = 1000$, $T_{\mathrm{test}} = 500$, $R = 20$ seeds); (B) 2D reversible `margolus_gas` ($24 \times 24$, $T = 400$, $R = 20$ seeds).
- **5 Observer Archetypes**: `Obs_Micro_Local`, `Obs_Coarse_Block3`, `Obs_Subsampled_dt5`, `Obs_Noisy_Sensor`, `Obs_MeanField_Budget`.
- **Compute Budget**: CPU only, Numba/NumPy vectorized; < 40 seconds total.
