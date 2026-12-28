# EXP-060 & Theorem 22: Continuous-to-Discrete All-to-All Self-Wiring and Expander vs. 2D Spatial Locality Separation

**Date**: 2026-12-28  
**Topic**: Emergent Spatial Locality from Dense All-to-All Couplings (`LOCALITY` Held Strictly at `2/4`)  
**Pre-Registration**: [experiments/EXP-060/SPECIFICATION.md](../../experiments/EXP-060/SPECIFICATION.md) (frozen commit `a5a4af7`, strictly prior to code `62bdffa` and primary data `ab77f7e`)  
**Certified Theorem #22**: [mathematics/proofs/all_to_all_emergent_locality_theorem.md](../../mathematics/proofs/all_to_all_emergent_locality_theorem.md) (`[DERIVED]`, certified theorems `21 -> 22`)  
**Independent Role 6 Audit**: [reports/negative_results/adversarial_review_exp060.md](../negative_results/adversarial_review_exp060.md)  
**Standalone Verifier**: [reports/verification/check_060.py](../verification/check_060.py) (`48/48` graphs + `2/2` bit-exact replays, `max_raw_diff = 0.000e+00`)  
**Evidence Ledger**: Held strictly at **`14/28`** (**`LOCALITY: 2/4`** by binding Role 6 veto).

---

## Executive Summary

Starting from **100% dense noisy all-to-all continuous weights** $W_{ij}(0) \sim \mathrm{Uniform}(0.4, 0.6)$ (zero initial sparsity, zero coordinates, zero target degree `4`, zero connectivity guard), **`EXP-060`** tested a two-phase antiferromagnetic information-cost + Ricci/congestion self-wiring law against matched Hebbian-positive controls ($J > 0$) and degree-matched shuffled random webs.

**Theorem 22 (`[DERIVED]`)** proves exact $S_N$ equivariance and continuous-to-discrete hypercube collapse in Phase 1, exact Hebbian-positive vs. antiferromagnetic ground-state asymmetry, and a universal exact **Expander vs. 2D Spatial Locality Separation** ($b(G_N) \le 2\sqrt{2N} + 2$ and $\bar{d}(G_N) = \Omega(\sqrt{N})$ on every flat 2D manifold vs. $\Theta(N)$ bisection and $O(\log N)$ diameter on 4-regular expanders — independently verified across all `526/526` bipartite `A01` surfaces, `189/189` even-$N \in [18, 64]$ surfaces, and `8/8` odd-$q$ axial Klein bottles with `0` counterexamples; sharpest ratio `0.9380` on `diagonal-30-16-0`).

![EXP-060 Emergent Locality Summary](../../assets/exp060-emergent-locality.png)

![EXP-060 Real-Data All-to-All Self-Wiring](../../assets/exp060-all-to-all-self-wiring.gif)

---

## Pre-Registered Gate Verdicts & Critical Role 6 Forensics

- **`H092a` (`[OBSERVED]`, `9/9` checks)**: All `16/16` `af_info_ricci` runs collapsed cleanly to exact binary $\{0, 1\}$, `16/16` single-component, `16/16` bipartite, `16/16` 4-regular, yielding **`6/8` (`75%`) exact `A01` flat 2D manifolds at `N = 36`** and **`2/8` (`25%`) at `N = 48`**.
- **`H092c` (`[OBSERVED]`, `5/5` checks)**: `hebb_pos_ricci` ($J = +98, \gamma = 10$) produced `0/16` flat 2D surfaces (`p = 0.00391`), `0/16` bipartite, `16/16` triangles (`4/8` pinched necks at `N = 48`), while `hebb_pos_pure` ($\gamma = 0$) reproduced `EXP-008v`'s expander collapse (`dist_ratio = 0.998 / 0.993`).
- **`H092b` (`[REFUTED]`, `6/9` checks)** & **Binding Role 6 `LOCALITY: 2/4` Veto**:
  1. **Exact MILP forensic catch**: Solving all `48/48` AF + paired shuffled graphs to certified optimality confirmed `16/16` AF runs truly satisfy `bal_cut >= 12` (`13.25 / 14.25`), yet exposed upward inflation in the `6s`-timeout shuffled upper bounds (`23.31 -> 16.75` at `N = 48`), shifting the exact paired cut comparison to `11/16` wins (`p = 0.0592 >= 0.05`), alongside `af_info_ricci_N48_s6` (`diam = 5` vs `5.1`, exact cut `18 > 16`).
  2. **Phase 1 vs. Phase 2 erasure**: Continuous Phase 1 alone produced random bipartite expanders (`dist_ratio = 0.995`), and discrete global-move Phase 2 erased Phase 1's edges (`14.2%–19.6%` retention, below random bipartite chance), preserving only the 1-bit balanced bipartition.
  3. **Operational note**: Runtime was `830.79s` vs `<= 210s` due to concurrent host load and non-bipartite MCF fallback; archived size was `1.171 MB <= 15 MB`. True `LOCALITY: 3/4` requires continuous/differentiable spatial locality in Phase 1 or strictly local Phase 2 rewiring with non-trivial edge retention and exact symmetric-budget MILPs.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
