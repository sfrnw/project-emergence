# EXP-064 & Theorem 24 (Lean 4 Verified): Unified Zero-Target-4 + 100% Strictly Local Radius-3 Crystallization and Exact Magnetization-Defect Ceiling

**Date**: 2026-12-28  
**Topic**: Minimal Unified Strictly Local & Target-4-Free Emergent Space + Lean 4 Formal Verification  
**Pre-Registration**: [experiments/EXP-064/SPECIFICATION.md](../../experiments/EXP-064/SPECIFICATION.md) (frozen commit `df066af`, strictly prior to code `3773088` and primary data `7c2653c`)  
**Certified & Lean-4-Verified Theorem #24**: [mathematics/proofs/barrier_free_wedge_local_dynamics_theorem.md](../../mathematics/proofs/barrier_free_wedge_local_dynamics_theorem.md) + [BipartiteMagnetizationBound.lean](../../mathematics/lean/EmergenceProofs/BipartiteMagnetizationBound.lean) (`[FORMALLY VERIFIED]` Parts 1–2 in Lean 4.37.1, zero `sorry`, zero custom axioms; certified theorems `23 -> 24`)  
**Independent Role 6 Audit**: [reports/negative_results/adversarial_review_exp064.md](../negative_results/adversarial_review_exp064.md)  
**Standalone Verifier**: [reports/verification/check_064.py](../verification/check_064.py) (`40/40` graphs + `2/2` bit-exact replays, `max_raw_diff = 4.441e-16`)  
**Evidence Ledger**: Held strictly at **`14/28`** (`SPACE: 3/4`, `LOCALITY: 2/4`); certified theorems **`23 -> 24`** (`24` Lean 4 kernel-verified core theorems across `6` modules).

---

## Executive Summary

`EXP-064` unifies Theorem 19 (deleting the hardcoded target degree `4` via pure 1-hop wedge cost $\alpha\sum_v \binom{d_v}{2}$) and Theorem 20 (deleting Tarjan/BFS, global pair picks, global 2-switches, global $|E|$ Hastings factors, and Wolff clusters via strictly local radius-$\le 3$ dynamics) into a single minimal local law.

**Theorem 24 (`[DERIVED]` + Lean 4 `[FORMALLY VERIFIED]` Parts 1–2)** proves:
1. **Local Frustrated-Edge Barrier Elimination**: Replacing $\lambda(d - 4)^2$ (barrier $2\lambda - |J| > 0$ for $|J| < 2\lambda$) with pure wedge cost $\alpha\binom{d}{2}$ makes the spin-plus-wedge channel of deleting any frustrated edge ($d_u, d_v \ge 2$) strictly negative: $\Delta(H_{\mathrm{spin}} + H_{\mathrm{wedge}}) = -|J| - \alpha(d_u + d_v - 2) < 0$ (and $\Delta\mathrm{sc} \le 0$; curvature-channel scope explicitly noted).
2. **Exact Bipartite Magnetization-Defect Lower Bound**: On **every** finite bipartite graph $G = (V_+ \sqcup V_-, E)$ and every integer $k \ge 1$, $\sum_{v \in V} |d_v - k| \ge k|M|$, forcing $\mathrm{frac}_{d=4}(G) \le 1 - 4|M|/N$ whenever $d_v \in \{3, 4, 5\}$ (exact ceiling `28/36 = 0.7778` at `N = 36, |M| = 2`, `40/48 = 0.8333` at `N = 48, |M| = 2`, and `32/48 = 0.6667` at `N = 48, |M| = 4`).
3. **Single-Universe Ground States**: Connected $C_N$ on even $N \ge 6$ for $r \in (2, 4)$ and connected bipartite flat 2D surfaces on even $N \ge 18$ for $r \in (6, 8)$ under strictly local conservation.

![EXP-064 Unified Wedge-Local Summary](../../assets/exp064-unified-wedge-local.png)

![EXP-064 Real-Data Unified Wedge-Local Crystallization](../../assets/exp064-wedge-local-crystallization.gif)

---

## Pre-Registered Gate Verdicts (`1/3` Passed, Zero Goalpost Moving)

- **`H094c` (`[OBSERVED]`, PASS)**: Head-to-head paired barrier test at `N = 36`: **`8/8` (`100%`) `bip=1, frust=0.00`** under zero-target-4 wedge cost vs **`1/8` (`mean frust = 1.75`, `7/8` trapped at exact `frust = 2`)** under target-4 `(d - 4)^2` (`7` vs `0` paired wins, **`p = 0.0078125 < 0.01`**; honestly noting `|J| = 28` vs `3` also scales $|J|$ alongside the functional form, complementing `EXP-056`'s fixed-target-4 `J = -6.5 vs -3` comparison).
- **`H094a` (`[REFUTED]`)**: Passed `H094a.1` (`40/40` zero-Tarjan single-component conservation) and **all 6 `N = 48` criteria in `H094a.3`** (`6/6` `bip=1, frust=0`, `d4 = 0.854`, `rms = 0.0937`, `d_s = 1.726`, `Reeb = 6.000`, `6/6` exact full-optimality HiGHS MILP cuts **`12, 15, 12, 13, 14, 14`**). Missed ONLY `N = 36` crystal yield (`3/10` vs `>= 5/10`: `torus-36-5-1`, `torus-18-4-2`, `diagonal-6-6-0`) because `4/10` zero-Wolff runs froze at `|M| = 2`, where **all `8/8` imbalanced runs across `N = 36, 48` saturated our Lean-4-proved bound $\sum |d_v - 4| = 4|M|$ with exact equality**!
- **`H094b` (`[REFUTED]`)**: Spinless control produced `0/16` crystals and `0/16` bipartite graphs (`16` vs `0` pooled bip **`p = 1.526e-5`**), missing only `N = 36` crystal `p = 0.125` (`3` vs `0`).
- **Operational note**: Wall time was `1223.23s` vs `<= 240s` due to degree-5 MCF curvature fallbacks on `|M| > 0` runs and concurrent host load; archived data size was `89 KB <= 15 MB`.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
