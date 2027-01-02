# EXP-062f · 2×2 Crossed Separation of Positive-Curvature Stiffness and Neighbor Averaging, Connected $Q_4$-Handle Theorem, Literal Round-Trips, and Coarsening Audit

**Date**: 2027-01-02  
**Author**: Aleksandr Safronov, in collaboration with AI  
**Verdict**: `H104a OBSERVED (3/3)` · `H104b OBSERVED (3/3)` · `H104c REFUTED (3/4; 107/108 active, 1 exploratory flat-vacuum metastable freeze)` · Overall `9/10` pre-registered subchecks passed (archived strictly without post-hoc threshold relaxation).

[Protocol (`617a05c`)](../../experiments/EXP-062f/SPECIFICATION.md) · [Runner (`ef5446f`)](../../experiments/EXP-062f/run_exp062f.py) · [Seed rows](../../results/EXP-062f/runs.csv) · [Summary](../../results/EXP-062f/summary.json) · [Zero-import verifier](../verification/check_062f.py) · [Paper XV PDF](../../mathematics/papers/paper_15_connected_q4_handle_and_crossed_stabilization.pdf) · [Independent review](../negative_results/adversarial_review_exp062f.md)

---

## 1. Pre-Registration & Disjoint Seed Hygiene

- **Freeze commit**: `617a05c` (`SPECIFICATION.md`, frozen Lean 4 challenge template `ConnectedQ4HandleChallenge.lean.in` [SHA-256 `6527036d...`], shared defs `ConnectedQ4HandleDefs.lean` [SHA-256 `46e2f25a...`], exact zero-LP primal-dual graph verifier `check_connected_q4_graphs.py`).
- **Implementation & pre-data test commits**: `e5133ae` + bugfix `ef5446f` (`7/7` unit tests passed on disjoint synthetic seeds; `4/4` Lean 4.37.1 tests passed across `112` audited statements; `3/3` academic PDF tests passed across all 15 papers).
- **Seed stream separation**: Development pilots used `[620660, 101]`; pre-data unit tests used `[620669, 77]` and synthetic `seed_idx = 999`; primary evaluation ran strictly unseen on `[62066, 409]` (`10` seeds at $N = 36$, `8` seeds at $N = 48$; $M = 18$ paired seeds $\times 7$ arms $= 126$ trajectories, `636.2s` wall time).

---

## 2. Arm Means Across All 7 Arms (`126` Trajectories)

| Arm | $\alpha_+$ | $B$ | $t$ | $d_{12}$ (36 / 48) | $P_1$ (36 / 48) | $S_+ = \sum\max(0,\kappa)$ (36 / 48) | Bipartite snaps (36 / 48) | $d_{12}$ drift (36 / 48) | Literal trips (36 / 48) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `cell_a0_t0` | 0 | 16 | 0 | 3.445 / 3.331 | 0.388 / 0.519 | 3.017 / 3.576 | 0.605 / 0.375 | -0.010 / -0.213 | 2.80 / 1.75 |
| `cell_a0_t23` | 0 | 16 | 2/3 | 1.280 / 1.028 | 0.928 / 0.972 | **5.486 / 5.185** | 0.400 / 0.500 | -0.220 / -0.019 | 1.50 / 2.38 |
| `cell_a3_t0` | 3 | 16 | 0 | 2.933 / 2.906 | 0.523 / 0.538 | 2.280 / 2.563 | 0.500 / 0.125 | -0.235 / +0.075 | 0.20 / 0.38 |
| `cell_a3_t23` | 3 | 16 | 2/3 | **1.045 / 1.316** | **0.965 / 0.931** | **2.311 / 2.351** | 0.500 / 0.125 | -0.020 / +0.006 | 3.60 / 3.25 |
| `interior_a3_t12` | 3 | 16 | 1/2 | 1.298 / 1.484 | 0.890 / 0.900 | 2.190 / 2.342 | 0.500 / 0.500 | +0.135 / -0.244 | 78.50* / 2.88 |
| `null_B0_2p` | 3 | 0 | 0 | 2.948 / 3.194 | 0.118 / 0.084 | 0.056 / 0.155 | 0.808 / 0.375 | +0.005 / +0.013 | 992.0 / 992.0 |
| `frozen_flat_2p` | 3 | 16 | 2/3 | 3.068 / 3.560 | 0.102 / 0.086 | 0.000 / 0.000 | 1.000 / 1.000 | -0.013 / -0.042 | 518.0 / 518.0 |

\*`interior_a3_t12` at $N=36$ includes seed 2, which crystallized into the exact Ricci-flat shifted torus $T(12, 0; 5, 3)$ (`sum_kappa_pos = 0`, `bulk_rms_kappa = 0`, `eq_graph_acc = 0`) and underwent `780` sterile flat-torus round-trips (across the other 9 active seeds, the **mean** is `0.56` [`5/9`] and the **median** is `0.0`, with `5/9` seeds recording `0` literal trips).

---

## 3. Orthogonal 2×2 Factorial Decomposition ($M = 18$ Paired Seeds)

| Contrast | Mean | Wins / Ties | Sign $p$ | Exact Wilcoxon $p$ | Worst 18-fold LOSO Wilcoxon $p$ |
|---|---:|---:|---:|---:|---:|
| $\mathrm{ME}_t(d_{12})$ | **-1.991** | 17 / 1 | `1.53e-5` | `1.53e-5` | **`3.05e-5`** |
| $\mathrm{ME}_t(P_1)$ | **+0.461** | 17 / 1 | `1.53e-5` | `1.53e-5` | **`3.05e-5`** |
| $\mathrm{ME}_{\alpha_+}(d_{12})$ | -0.238 | 10 / 1 | `0.629` | `0.353` | `0.528` (NS) |
| $\mathrm{ME}_{\alpha_+}(P_1)$ | +0.043 | 10 / 1 | `0.629` | `0.404` | `0.632` (NS) |
| $\mathrm{ME}_{\alpha_+}(S_+)$ | **-1.941** | **18 / 0** | **`7.63e-6`** | **`7.63e-6`** | **`1.53e-5`** |
| $\mathrm{INT}_{\alpha_+ \times t}(S_+)$ | **-2.164** | 16 / 0 | `1.31e-3` | **`7.63e-5`** | — |
| Simple $t$ on $d_{12}$ at $\alpha_+=3$ | -1.756 | 16 / 2 | `3.05e-5` | `3.05e-5` | — |
| Simple $t$ on $d_{12}$ at $\alpha_+=0$ | -2.226 | 16 / 1 | `2.75e-4` | `3.05e-5` | — |
| Simple $\alpha_+$ on $S_+$ at $t=2/3$ | **-3.023** | **18 / 0** | **`7.63e-6`** | **`7.63e-6`** | — |
| Simple $\alpha_+$ on $S_+$ at $t=0$ | -0.859 | 17 / 0 | `1.45e-4` | `5.34e-5` | — |

**Physical interpretation.** At matched weight $B = 16$, the two factors separate orthogonally on binding (`d12`, `P1`) and interact strongly on positive curvature (`INT_alpha_t(S_+) = -2.164`, `p = 7.63e-5`):
1. **Neighbor averaging ($t = 2/3$)** drives pair attraction and contact (`17/18` pooled, `16/18` in both $\alpha_+$ slices), while at $\alpha_+ = 0$ it inflates positive curvature to `5.49 / 5.18`. Forensic inspection of `final_graphs.npz` shows that `cell_a0_t23` is a three-part mixture: **`6/18` runs (`4/4` bipartite $N=36$ and `2/4` bipartite $N=48$) literally nucleated exact 2-edge-cut connected $Q_4 - e$ handles** with both particles on the antipodal edge and $(X, Y) = (2, 2)$ (versus `0/90` in all other dynamic arms), alongside `2/18` 4-connected bipartite clusters ($P = 4.75, 5.50$) and `10/18` non-bipartite graphs (`8` triangle-bearing, `2` triangle-free with odd cycles).
2. **Positive-curvature stiffness ($\alpha_+ = 3$)** suppresses positive-curvature bloat in `18/18` seeds (`-3.17` at $N=36$, `-2.83` at $N=48$ under $t = 2/3$, dropping connected $Q_4 - e$ handle nucleation from `6/18` to `0/18`) without significantly altering pair binding on its own at $B = 16$.
3. `cell_a3_t23` beats both `null_B0_2p` (`18/18`, `p = 7.63e-6`) and `frozen_flat_2p` (`18/18`, `p = 7.63e-6`), with non-overlapping 10,000-resample bootstrap 95% CIs on pooled `mean_d12`: `cell_a3_t23` `[1.019, 1.386]` vs. `null_B0_2p` `[2.939, 3.176]` and `frozen_flat_2p` `[3.168, 3.413]`.

---

## 4. Exact Connected $Q_4$-Handle Theorem (Paper XV & Lean 4.37.1)

- Constructed connected bipartite 4-regular zero-congestion $C_{\mathrm{conn}}(N)$ for $N \in \{36, 48, 64\}$ with exact primal-dual Kantorovich invariants $(K, P, X, Y, d_{12}) = (9/4, 11/2, 2, 2, 1)$ ([`check_connected_q4_graphs.py`](../verification/check_connected_q4_graphs.py)).
- Proved in pure Lean 4.37.1 ([`ConnectedQ4Handle.lean`](../../mathematics/lean/EmergenceProofs/ConnectedQ4Handle.lean), 10 statements matching frozen challenge `ConnectedQ4HandleChallenge.lean.in`, zero custom axioms):
  1. Connected-sector pure-quadratic obstruction against both $D$ ($\frac{6}{7}E(A)+\frac{1}{7}E(C_{\mathrm{conn}}) = E(D)-\frac{1}{14}\gamma$) and $D^*$ ($\frac{11}{14}E(A)+\frac{3}{14}E(C_{\mathrm{conn}}) = E(D^*)-\frac{5}{14}\gamma$).
  2. Connected handle beats disconnected $Q_4 \sqcup T_{N-16}$ whenever $\alpha_+ > \gamma/10$ ($\Delta E = \frac{1}{4}\gamma - \frac{5}{2}\alpha_+$).
  3. Exact connected-sector window $\gamma < Bt < \frac{2}{3}\gamma + 2\alpha_+$ (nonempty iff $\alpha_+ > \gamma/6$), proving Paper XIII's point $(5,3,16,2/3)$ lies outside the connected window ($E(C_{\mathrm{conn}}) = -17/4 < E(D) = -9/4$) while $(5,3,16,1/2)$ lies strictly inside ($E(D) = -25/4 < E(D^*) = -49/8 < E(A) = -11/2 < E(C_{\mathrm{conn}}) = -17/4 < 0$).
  4. Exact additive separation $E(A) - E(D^*) = -\frac{5}{8}\gamma + \frac{1}{4}\alpha_+ + \frac{3}{8}Bt$.

---

## 5. Honest Diagnostics, Failure Analysis, & Scope Limits

1. **Why `H104c s2_literal_same_walker_trips` failed (`107/108`)**: All `90/90` primary dynamic trajectories had active equilibrium graph rewiring (`eq_graph_acc >= 7`, min `22` in `cell_a3_t23`), and `cell_a3_t23` achieved `3.60` ($N=36$) and `3.25` ($N=48$) literal same-walker round-trips. The sole failure was `interior_a3_t12_N36_s2` (exploratory arm), which pre-quenched into the exact Ricci-flat shifted torus $T(12, 0; 5, 3)$ (`72/72` edges $\kappa = 0$, $H_0 = -468.0$), where every local bipartition-preserving 2-switch faces $\Delta H \ge +8.50$ ($\exp(-\Delta H/T_0) \le 2.9 \times 10^{-12}$) and `L2` moves face $\Delta H \approx +35$, locking the graph (`eq_graph_acc = 0`) while flat replicas swap sterily (`780` trips).
2. **Incomplete equilibration in `cell_a3_t0` and active `interior_a3_t12`**: Literal same-walker round-trips averaged only `0.20` ($N=36$) and `0.38` ($N=48$) in `cell_a3_t0` — with **`14/18` seeds recording `0` literal trips** (median `0.0`) despite `pt_swap_rate = 0.64–0.72` — and `5/9` active `interior_a3_t12` $N=36$ seeds also recorded `0` trips, confirming that replica swaps cannot be equated with full thermal equilibration.
3. **Non-bipartiteness at $N = 48$**: Only `12.5%` (`1/8`) of `cell_a3_t23` and `cell_a3_t0` runs at $N = 48$ remained strictly bipartite (`tri_ratio ~ 0.017`; the lone bipartite `cell_a3_t23` $N=48$ run `s6` had `d12 = 2.600, P1 = 0.625` vs `P1 = 0.975` on the `7/8` non-bipartite runs, though pooled bipartite `cell_a3_t23` still won `6/6` vs `null_B0_2p` and `cell_a3_t0` with `mean_d12 = 1.342, P1 = 0.879`), whereas `interior_a3_t12` maintained `50.0%` (`4/8`) bipartiteness at $N = 48$ (`tri_ratio = 0.0082`). Bipartite analytical energy comparisons therefore do not exhaust the sampled non-bipartite configurations.
4. **All 4,320 dynamic snapshots checked**: Maximum incremental-vs-exact energy discrepancy across every snapshot (`40/40` per dynamic trajectory) was `2.27e-13 < 1e-10`.
5. **Independent zero-import HiGHS LP verification ([`check_062f.py`](../verification/check_062f.py))**: Recomputed exact $\alpha = 1/2$ Ollivier–Ricci curvature and full Hamiltonian on all `126/126` archived terminal graphs (`max_R_err = 8.88e-16`, `max_Rbar_err = 8.88e-16`, `max_skp_err = 8.88e-16`, `max_H_err = 0.0`, `0` mismatches) plus `2/2` bit-exact subprocess replays (`cell_a3_t23_N36_s0`, `cell_a0_t23_N48_s0`).
6. **Ledger verdict**: Following the [independent skeptical review](../negative_results/adversarial_review_exp062f.md), **Stage 7 `REALITY` remains `1/4`** (`18/28` total).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
