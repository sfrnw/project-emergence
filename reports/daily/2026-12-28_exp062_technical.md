# EXP-062 & Theorem 23: Strictly Local Discrete Einstein–Hilbert Matter–Curvature Back-Reaction and Curvature-Mediated Gravity

**Date**: 2026-12-28  
**Topic**: Bidirectional Matter–Geometry Back-Reaction (`REALITY` Held Strictly at `0/4` Pending Follow-Up `EXP-062b`)  
**Pre-Registration**: [experiments/EXP-062/SPECIFICATION.md](../../experiments/EXP-062/SPECIFICATION.md) (frozen commit `f29576e`, strictly prior to code `2220a07` and primary data `9f55f87`)  
**Certified Theorem #23**: [mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md](../../mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md) (`[DERIVED]`, core identities `[FORMALLY VERIFIED]` in Lean 4 `DiscreteEinsteinHilbert.lean`; certified theorems `22 -> 23`)  
**Independent Role 6 Audit**: [reports/negative_results/adversarial_review_exp062.md](../negative_results/adversarial_review_exp062.md)  
**Standalone Verifier**: [reports/verification/check_062.py](../verification/check_062.py) (`78/78` graphs + `2/2` bit-exact replays, `max_R_err = 8.882e-16`, `max_H_err = 0.0`)  
**Evidence Ledger**: Held strictly at **`14/28`** (**`REALITY: 0/4`** by binding Role 6 ruling on `0/3` strict pre-registered gates).

---

## Executive Summary

Can **one single 100% strictly local, coordinate-free law** — with **zero Tarjan/BFS, zero Wolff clusters, zero global moves, zero global $|E|$ counter, and zero direct $\phi_u \phi_v$ particle–particle interaction term in the Hamiltonian** — simultaneously grow near-flat 2D vacuum space, curve space positively around conserved matter excitations ($M \to G$), capture probe particles in curved wells ($G \to M$), and mediate two-body gravitational binding purely through dynamic Ollivier–Ricci curvature?

**Theorem 23 (`[DERIVED]` + Lean 4 core `[FORMALLY VERIFIED]`)** introduces the discrete Einstein–Hilbert Hamiltonian
$$H_{\mathrm{EH}}(S, \phi, G) = -J \sum_{\{u, v\} \in E(G)} S_u S_v + \lambda \sum_{v \in V} (d_v - 4)^2 + \gamma \sum_{e \in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2 + \eta \sum_{\{u, v\} \notin E(G)} \max(0, c(u, v) - 2)^2 - g \sum_{v \in V} \phi_v R_v(G)$$
under joint strictly local radius-$\le 3$ dynamics (`L2 + L3 + LS` + radius-1 single-spin heat-bath + 1-hop Kawasaki matter swap $\phi_u \leftrightarrow \phi_v$), proving exact Kawasaki proposal symmetry, joint ergodicity on $\Omega_{N, M}$ ($N \ge 3$), exact quadratic-completion curvature-mediated binding, exact frozen-flat zero-force identity ($R_v \equiv 0 \implies$ zero attraction for all $g$), curved-well cumulant capture, sharp universal Ollivier–Ricci upper bounds ($\kappa \le \frac{1}{2} + \frac{1}{2\max(d_u,d_v)}$ general; $\kappa \le \frac{1}{2d_u} + \frac{1}{2d_v}$ triangle-free $\implies R_v \le +1$ on 4-regular triangle-free graphs; independently stress-tested via SciPy HiGHS LP across `1,772` graphs / `22,845` edges with `0` violations), and sharp non-collapse stability.

![EXP-062 Discrete Einstein-Hilbert Back-Reaction Summary](../../assets/exp062-emergent-gravity.png)

![EXP-062 Real-Data Matter-Curvature Back-Reaction](../../assets/exp062-matter-curvature-backreaction.gif)

---

## Pre-Registered Gate Verdicts (`0/3` Strict Gates Passed, `5/9` Sub-Checks Passed)

- **Direction 1 ($M \to G$, Matter Curves Space)**: **`16/16` paired wins (`p = 3.05e-5`)** vs `null_g0_2p` (`R_matter = +0.631 / +0.644` at exact `deg_matter = 4.000` vs `-0.080 / -0.150`), while bulk stays 4-regular near-flat (`d4 = 96.7% / 95.8%`, `tri_ratio <= 0.0087`). **`H093a` (`[REFUTED]`, `3/4`)** missed ONLY `R_r0 = +0.498` vs `>= 0.55` on `coupled_1p_halo` because at `g/gamma = 0.65` an isolated $+1.0$ cap lies `+2.25` above the flat torus (Gauss–Bonnet negative collar), allowing `2–3/10` single-particle seeds to relax flat.
- **Direction 2 ($G \to M$, Space Captures Matter) & Frozen-Flat Zero-Force Control**: `frozen_flat_g65_2p` (`g = 6.5` ON, $R_v \equiv 0$) produced **exact zero force** (`d12 = 3.003 vs 3.086`, `3.567 vs 3.574`), proving 100% of attraction is curvature-mediated. On `fixed_curved_well_probe`, **`7/7` (`100%`) genuinely curved wells captured the probe (`d_well = 0.33, R_probe = +0.651`)**, while `3/10` flat-relaxed graphs gave `0/3` (`H093b [REFUTED]`, `1/2`).
- **Two-Body Curvature-Mediated Gravity (`H093c [REFUTED]`, `1/3`)**: At **`N = 48`**, **all `6/6` paired wins beat BOTH controls**: `mean_d12 = 1.45` vs `3.32` (`null_g0`) and `3.57` (`frozen_flat`), **`P(contact) = 80.6%` (`9.1x` vs `null_g0`, `11.2x` vs `frozen_flat`)**, `P(d<=2) = 91.7%`; pooled 10k-bootstrap 95% CIs are strictly disjoint (`[1.42, 2.69]` vs `[2.90, 3.16]` and `[3.03, 3.41]`). Strict miss occurred at `N = 36` where `4/10` cold-equilibrium (`T_eq = 0.42`) runs exhibited **gravitational polaron self-trapping** (two particles dug separate $R = +0.50..+1.00$ private pockets at $d_{12} = 4$).

Role 6's forensic blueprint (`g/gamma ~ 1.05..1.10` + warm/PT equilibrium) directly guides prospective follow-up `EXP-062b` toward `REALITY: 0/4 -> 1/4`.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
