# EXP-056 & Theorem 20: Strictly Local Radius-3 Topological Conservation and Single-Universe 2D Manifold Crystallization

**Date**: 2026-12-28  
**Topic**: Emergent 2D Space & Strictly Local Dynamics  
**Pre-Registration**: [experiments/EXP-056/SPECIFICATION.md](../../experiments/EXP-056/SPECIFICATION.md) (frozen commit `cb303bf`, strictly prior to code `56854ff` / `08d621e` and primary data `c20701d`)  
**Certified Theorem #20**: [mathematics/proofs/strictly_local_topological_conservation_theorem.md](../../mathematics/proofs/strictly_local_topological_conservation_theorem.md) (`[DERIVED]`, certified theorems `19 -> 20`)  
**Independent Role 6 Audit**: [reports/negative_results/adversarial_review_exp056.md](../negative_results/adversarial_review_exp056.md)  
**Standalone Verifier**: [reports/verification/check_056.py](../verification/check_056.py) (`50/50` graphs + `2/2` bit-exact replays, `max_raw_diff = 6.661e-16`)  
**Evidence Ledger**: Held at **`14/28`** (`SPACE 3/4`, `LOCALITY 2/4`); certified theorems **`19 -> 20`**.

---

## Executive Summary

Previous emergent-space experiments removed coordinates, 2D face lists, hard connectivity guards (`EXP-050`/`EXP-052`), and the hardcoded target degree `4` (`EXP-054`), yet still relied on four non-local algorithmic moves: global pair sampling with a global edge-count $|E|$ Hastings factor, global random 2-switches, global Tarjan/BFS connectivity checks (or equilibrium fission above $N = 96$ proved in Theorem 18), and global Wolff spin-cluster flips.

**Theorem 20 (`[DERIVED]`)** proves that a **100% strictly local radius-$\le 3$ Markov kernel** $\mathcal{K}_{\mathrm{loc}}(p_2, p_3, p_s)$ — combining local 2-hop triadic edge toggles (`L2`), local 3-hop cycle edge toggles (`L3`), local $z$-bridged 2-edge switches (`LS`), and radius-1 single-spin heat-bath updates — satisfies:
1. **Exact proposal symmetry** $Q(G \to G') \equiv Q(G' \to G)$ with Hastings ratio $\equiv 1$ and zero global $|E|$ counter (brute-force verified in exact rational arithmetic across all `1,096` labeled simple graphs on $N \in \{3, 4, 5\}$ plus `194` diverse $N = 6$ graphs: `16,127` positive transitions, **`0` errors**);
2. **Exact connected-component partition conservation** $\Pi(G') = \Pi(G)$ with zero Tarjan/BFS connectivity checks;
3. **Global irreducibility, aperiodicity, and single-universe Boltzmann ergodicity** on $\{-1, +1\}^N \times \mathcal{C}_N$ for all $N \ge 3, T > 0, p_2 > 0$ — dynamically bypassing Theorem 18's equilibrium fission without any global component penalty; and
4. **Strict necessity of `L2`**: $K_{1, N-1}$ is an isolated fixed point of `L3 + LS` alone for all $N \ge 3$.

In **`EXP-056`** (`50` paired runs across `N = 36` and `N = 48`, `SeedSequence([56056, 117])`), all three strict pre-registered composite gates **`H090a`, `H090b`, and `H090c` are formally `[REFUTED]`** on narrow quantitative margins (zero goalpost moving), while cleanly demonstrating four core physical results:
- **`50/50` (`100%`) single-universe topological conservation** with zero Tarjan/BFS checks, zero global moves, and zero global $|E|$ Hastings factor.
- **First 100% strictly local zero-Wolff exact flat 2D manifold crystals**: **`6/10` (`60%`) at `N = 36`** (`10/10` exact bipartite, `10/10` exact `|M| = 0`; `diagonal-6-6-0` x3, `torus-36-5-1` x2, `torus-12-5-3` x1) and **`2/6` (`33.3%`) at `N = 48`** (`diagonal-8-6-0`, `axial-8-6-0`; `6/6` exact global MILP min-bisection optima `12..16`, `mean d4 = 0.972`, `rms_kappa = 0.0565`, `d_s_loc_15 = 1.845`, `reeb_1width = 5.833`).
- **Exact confirmation of the local triangle-annihilation barrier $2\lambda - 2|J|$**: lowering the barrier from `+9.0` (`J = -3.0`) to `+2.0` (`J = -6.5`, strictly inside Theorem 1's $2\lambda = 15 > 6.5$ domain) unlocked **`10/10` vs `0/10` exact bipartition (`p = 0.000977`)** and **`6/10` vs `0/10` crystals** (all `10/10` `J = -3.0` runs trapped at exact `frust = 2`).
- **Spinless control & Wolff comparison**: the matched spinless edge-reward control (`J = 0, mu = 6.5`) produced **`0/16` crystals and `0/16` bipartite graphs**; on paired `N = 36` seeds `s=0..7`, zero-Wolff achieved `5/8` (`62.5%`, `mean |M| = 0.0`) vs `7/8` (`87.5%`) with Wolff clusters (`wolff = 80`), showing Wolff is unnecessary for strictly local balanced crystallization yet improves finite-time yield.

![EXP-056 Summary](../../assets/exp056-strictly-local-dynamics.png)

![EXP-056 Real-Data Strictly Local Crystallization](../../assets/exp056-strictly-local-crystallization.gif)

---

## Quantitative Results Table

| Arm | $N$ | Runs | Connected (`0` Tarjan) | Exact Bip (`frust=0`) | Exact Flat 2D Crystals | Mean `frac_d4` | Mean `rms_kappa` | Mean `d_s_loc_15` | Mean `reeb_1width` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `strictly_local_j65` (`w=0`) | 36 | 10 | **10/10** | **10/10** | **6/10** | 0.9944 | 0.0325 | 1.724 | 5.20 |
| `local_plus_wolff_j65` (`w=80`) | 36 | 8 | **8/8** | **7/8** | **7/8** | 0.9792 | 0.0126 | 1.718 | 5.50 |
| `strictly_local_j3_barrier` (`w=0`) | 36 | 10 | **10/10** | 0/10 | 0/10 | 1.0000 | 0.0603 | 1.674 | 5.40 |
| `strictly_local_edge_ctrl` (`w=0`) | 36 | 10 | **10/10** | 0/10 | 0/10 | 1.0000 | 0.0916 | 1.662 | 4.80 |
| `strictly_local_j65` (`w=0`) | 48 | 6 | **6/6** | 4/6 | **2/6** | 0.9722 | 0.0565 | 1.845 | 5.83 |
| `strictly_local_edge_ctrl` (`w=0`) | 48 | 6 | **6/6** | 0/6 | 0/6 | 1.0000 | 0.0899 | 1.672 | 5.17 |

*Exact global HiGHS MILP min-bisection optima on all `6/6` `N = 48` `strictly_local_j65` graphs (independently solved to `mip_rel_gap = 0.0` by Role 6): `s0 = 14, s1 = 16, s2 = 16, s3 = 14, s4 = 16, s5 = 12` (all `>= 12 > 10`).*

---

## Pre-Registered Gate Audit (Zero Goalpost Moving)

- **`H090a` (`[REFUTED]`)**: `H090a.1` (`50/50` connected, `4/4` unit tests) and `H090a.2` (`N = 36`: `6/10` non-thin crystals, `10/10` bipartite, `10/10` `|M| = 0`) PASSED; `H090a.3` missed strictly by 1 run on `N = 48` `bip & frust==0 & |M|==0` (`4/6` vs `>= 5/6`; `s0` had `frust=1`, `s4` had `frust=2, |M|=2`), despite clearing all 6 geometry thresholds and producing `2/6` exact zero-Wolff `N = 48` flat crystals.
- **`H090b` (`[REFUTED]`)**: `H090b.1` PASSED (`0/16` spinless control crystals and `0/16` bipartite graphs); `H090b.2` missed strictly on `N = 36` paired crystal sign test `p = 0.015625` vs `< 0.01` (`6` vs `0` wins) and `N = 48` paired `rms_kappa` wins `5/6` (`p = 0.1094` vs `6/6`, losing only on `s4`).
- **`H090c` (`[REFUTED]`)**: `H090c.1` PASSED decisively (`10/10` vs `0/10` exact bipartition, `p = 0.000977`, crystal delta `+6 >= +4`); `H090c.2` FAILED because adding Wolff clusters raised paired-8 yield from `5/8` (`62.5%`, `mean |M| = 0.0`) to `7/8` (`87.5%`).

---

## Limitations and Open Operational Notes

1. **Residual global ingredients**: While all graph moves (`L2`, `L3`, `LS`) and spin updates inspect only bounded neighborhoods with zero connectivity checks and zero global edge counters, the simulation still uses a uniform vertex sampler $z \sim \mathrm{Unif}(V)$, a shared annealing schedule $T(t)$, and a connected initial graph $G_0$ (a consequence of Theorem 20 Part 2).
2. **Runtime note**: Primary execution took `692.47s` vs the `<= 240s` target due to concurrent CPU load and exact MCF fallback calls on degree-5 defect states (e.g., `N=48 s4 = 366.4s`). Archived disk usage was `111 KB` (far below the `15 MB` cap).
3. **Evidence ledger discipline**: `SPACE` remains `3/4`, `LOCALITY` remains `2/4`, and total audited score remains **`14/28`**, while certified theorems advance **`19 -> 20`**.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
