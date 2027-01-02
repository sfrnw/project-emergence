# EXP-066d Technical Report — Breaking the Defect-Healing Memory-Erasure Wall via Coordinate-Free Initial-Coupling Synaptic Inertia

**Date**: 2027-01-02  
**Author**: Aleksandr Safronov, in collaboration with AI  
**Experiment ID**: `EXP-066d`  
**Pre-Registration Commit**: `822293c` (`experiments/EXP-066d/SPECIFICATION.md`, frozen before implementation and data)  
**Pre-Data Implementation Commit**: `0928c28` (`run_exp066d.py`, `check_066d.py`, `visualize_exp066d.py`, `tests/test_exp066d.py`; `9/9` unit + Lean 4 tests passed prior to primary execution)  
**Companion Formalization**: `mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean` (`7` Lean 4.37.1 statements; `134` audited statements across `23` modules; prose bridge `mathematics/proofs/synaptic_inertia_flat_barrier_theorem.md`)  
**Unseen Evaluation Stream**: `np.random.SeedSequence([660665, 443])` (strictly disjoint from calibration streams `[660664, 101/102/103]`, unit-test stream `[660669, 77]`, and all prior experiments)

---

## 1. Hamiltonian, Strictly-Local Kernel, and Theoretical Ceiling

Each paired seed $(N, s)$ initializes a symmetric all-to-all random coupling matrix $W^{(0)}_{uv} \sim U(0.4, 0.6)$ ($\tilde{w}_{uv} = W^{(0)}_{uv} - 0.5 \in [-\delta, +\delta]$ with $\delta = 0.1$) and binary spin vector $S^{(0)} \in \{-1, +1\}^N$. Phase 1 executes continuous $P_3$ plaquette self-wiring (`J1 = -108, alpha1 = 14, eta1 = 4, beta1 = 45`) or the plaquette-ablated control (`J1 = -98, beta1 = 0`), binarizing at threshold $0.5$ to $(A_1, S_1)$.

Phase 2 executes the **100% strictly local radius-$\le 3$ Markov kernel** (`L2 + L3 + LS + radius-1 single-spin heat-bath`, `spin_picks = 1`, `p_2hop = 0.002`, `p_3hop = 0.020`) under the coordinate-free, zero-target-4 synaptic-inertia Hamiltonian (where $-\mu \sum_{e \in E(A)} (W^{(0)}_e - 0.5)$ acts as a **static quenched external field** fixed from $t = 0$ and never dynamically updated during Phase 2):

$$H_{\mathrm{mem}}(A, s) = -J_2 \sum_{\{u,v\} \in E(A)} s_u s_v + \alpha \sum_{v \in V} \binom{d_v}{2} + \gamma \sum_{e \in E(A)} \kappa(e)^2 + \eta \sum_{u < v} (\mathrm{cn}(u,v) - 2)_+^2 - \mu \sum_{\{u,v\} \in E(A)} (W^{(0)}_{uv} - 0.5)$$

with frozen `EXP-066c` symmetric midpoint parameters $(J_2, \alpha, \gamma, \eta) = (-28.0, 4.0, 10.0, 2.0)$ ($r = 7$), **zero** global moves, **zero** Tarjan/BFS bridge checks, **zero** Wolff cluster updates, **zero** target-degree integer, and **zero** access to $A_1$ inside Phase 2.

By `SynapticInertiaFlatBarrier.lean` (7 kernel-checked statements, standard axioms `[propext, Classical.choice, Quot.sound]` only; linear-perturbation extension of `FlatSheetLocalBarrier.lean`, no standalone credited theorem claimed), the four-edge local switch (`LS`, whose base flat-sheet barrier is $\gamma/2 = 5.0$) is the unique binding bottleneck under bounded disorder $|\tilde{w}_{uv}| \le \delta = 0.1$:
- **Stability ceiling**: $\mu < \mu^* = \gamma / (8\delta) = 12.5$ guarantees strictly positive worst-case energy barriers for all four strictly-local move families (`L2`, `L3-add`, `L3-del`, `LS`). In Lean 4 Theorem 7 (`concrete_inertia_stability_window`), the concrete interior witness is instantiated at $\mu = 8.0$ ($\Delta H_{\mathrm{LS}} \ge +1.8$); `EXP-066d` operates at the safer interior point $\mu = 6.5 < 8.0 < 12.5$, where the same universal bound (Theorem 4) guarantees $\Delta H_{\mathrm{LS}} \ge 5.0 - 4(6.5)(0.1) = +2.4 > 0$.
- **Over-pinning regime**: for $\mu > 12.5$, explicit bounded disorder creates strictly downhill `LS` defect moves out of a flat 2D manifold; at $\mu = 22.0$, the exact witness achieves $\Delta H_{\mathrm{LS}} = 5.0 - 4(22.0)(0.1) = -3.8 < 0$.

Five paired arms were evaluated across `12` seeds at `N = 48` (`T = 0.35`, max `12,000,000` steps) and `12` seeds at `N = 64` (`T = 0.42`, max `18,000,000` steps) — **$120$ unseen trajectories total**, early-stopping upon exact zero-curvature flat 2D manifold closure:
1. `mem_int`: `af_plaq` Phase 1 $\to$ Phase 2 at $\mu = 6.5 < 12.5$.
2. `mem0`: `af_plaq` Phase 1 $\to$ memoryless Phase 2 at $\mu = 0.0$.
3. `mem_over`: `af_plaq` Phase 1 $\to$ over-pinned Phase 2 at $\mu = 22.0 > 12.5$.
4. `shuf_mem_int`: `af_plaq` Phase 1 $\to$ connected degree- and bipartition-preserving Maslov–Sneppen shuffle $A_1^{\mathrm{shuf}}$ $\to$ Phase 2 at $\mu = 6.5$ with identical $(W^{(0)}, S_1)$.
5. `ablate_b0_mem_int`: `af_ablate_b0` Phase 1 ($\beta_1 = 0$) $\to$ Phase 2 at $\mu = 6.5$.

---

## 2. Quantitative Results Across All 120 Runs

Every single run remained connected (`120/120`, `all_connected = true`) with maximum terminal incremental-vs-recomputed Hamiltonian error **`2.96e-12`** (`< 1e-10`).

### 2.1 Per-Arm & Per-Size Aggregates

| Arm | $N$ | Closed (`T2 / K2`) | Mean $\mathrm{RMS}(\kappa)$ | Flat edges | All $\Delta W^{(0)}_{\mathrm{bip}}$ | Closed $\Delta W^{(0)}_{\mathrm{bip}}$ (max Welch $p$) | All `ret` / Closed `ret` | All $\rho_S$ / Closed $\rho_S$ | Mean steps (closed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `mem0` | 48 | `10/12` (`2 / 8`) | `0.0134` | `98.26%` | `-0.0001` | `+0.00001` (`0.941`) | `17.44%` / `16.80%` | `+0.0130` / `+0.0098` | `3.10M` |
| `mem0` | 64 | `7/12` (`2 / 5`) | `0.0312` | `96.42%` | `+0.0009` | `+0.00209` (`0.964`) | `14.06%` / `14.49%` | `+0.0029` / `+0.0082` | `4.23M` |
| **`mem_int`** | **48** | **`10/12`** (`6 / 4`) | **`0.0134`** | **`98.26%`** | **`+0.0448`** | **`+0.04432`** (`7.31e-9`) | **`34.18%` / `34.28%`** | **`+0.1527` / `+0.1604`** | `4.67M` |
| **`mem_int`** | **64** | **`6/12`** (`2 / 4`) | **`0.0386`** | **`95.51%`** | **`+0.0425`** | **`+0.04397`** (`7.35e-17`) | **`23.20%` / `25.27%`** | **`+0.0805` / `+0.0933`** | `9.40M` |
| `mem_over` | 48 | **`0/12`** (`0 / 0`) | `0.1073` | `80.62%` | `+0.0737` | — | `52.07%` / — | `+0.2967` / — | — (`12.0M`) |
| `mem_over` | 64 | **`0/12`** (`0 / 0`) | `0.1080` | `79.94%` | `+0.0741` | — | `39.18%` / — | `+0.2471` / — | — (`18.0M`) |
| `shuf_mem_int` | 48 | `6/12` (`1 / 5`) | `0.0365` | `95.66%` | `+0.0451` | `+0.04347` (`2.27e-11`) | `30.79%` / `30.22%` | `+0.0831` / `+0.0682` | `5.45M` |
| `shuf_mem_int` | 64 | `5/12` (`1 / 4`) | `0.0508` | `93.16%` | `+0.0418` | `+0.03783` (`1.72e-10`) | `20.71%` / `18.29%` | `+0.0522` / `+0.0361` | `12.38M` |
| `ablate_b0_mem_int` | 48 | `9/12` (`2 / 7`) | `0.0157` | `97.74%` | `+0.0450` | `+0.04526` (`1.30e-8`) | `39.19%` / `40.27%` | `+0.1105` / `+0.1182` | `5.08M` |
| `ablate_b0_mem_int` | 64 | `6/12` (`1 / 5`) | `0.0356` | `94.14%` | `+0.0435` | `+0.04470` (`7.41e-17`) | `31.10%` / `31.28%` | `+0.0600` / `+0.0546` | `7.48M` |

*Random bipartite link-retention baseline ($8/N$): `16.67%` at $N = 48$, `12.50%` at $N = 64$. Closed `mem_int` sheets achieve `2.06×` ($N = 48$) and `2.02×` ($N = 64$) the random bipartite floor.*

### 2.2 Pre-Registered Hypothesis Gates (`3/3` Gates, `7/7` Subchecks Passed)

| Gate | Subcheck | Pre-registered threshold | Observed value | Verdict |
|---|---|---|---|---|
| **`H100g`** | `s1_closure_yield` | `N=48 >= 5/12`, `N=64 >= 4/12`, pooled `>= 10/24` | `10/12`, `6/12`, `16/24` | **PASS** |
| **`H100g`** | `s2_closed_w0_memory` | Closed $\Delta W^{(0)}_{\mathrm{bip}} \ge +0.025$ both sizes; all closed $p < 10^{-3}$; `mem_int > mem0` $\ge 22/24$ ($p < 10^{-4}$) | `+0.0443 / +0.0440`; max $p = 7.31 \times 10^{-9}$ (`16/16`); `24/24` wins ($p = 5.96 \times 10^{-8}$) | **PASS** |
| **`H100g`** | `s3_closed_ret_and_rho` | Closed `ret >= 0.27 / 0.20`, $\rho_S \ge +0.08 / +0.08$; paired Wilcoxon vs `mem0` $p < 10^{-3}$ on both | `0.3428 / 0.2527`, `+0.1604 / +0.0933`; `ret` `24/24` ($p = 5.96 \times 10^{-8}$), $\rho_S$ `22/24` ($p = 2.98 \times 10^{-7}$) | **PASS** |
| **`H100h`** | `s1_overpin_kills_closure` | `mem_int > mem_over` (Fisher $p < 0.01$) and `mem_over <= 3/24` | `16/24` vs. `0/24`, Fisher $p = 3.26 \times 10^{-7}$ | **PASS** |
| **`H100h`** | `s2_overpin_raises_curvature_while_pinning_w0` | `mem_over > mem_int` on `rms_kappa` ($\ge 20/24$, Wilcoxon $p < 10^{-3}$) AND on $\Delta W^{(0)}_{\mathrm{bip}}$ ($\ge 20/24$) | `rms_kappa`: `23/24` wins ($p = 2.98 \times 10^{-7}$); $\Delta W^{(0)}_{\mathrm{bip}}$: `24/24` wins ($p = 5.96 \times 10^{-8}$) | **PASS** |
| **`H100i`** | `s1_shuf_equilibrium_anchoring` | `shuf_mem_int` $\ge 6/24$ closures AND `shuf > mem0` on $\Delta W^{(0)}_{\mathrm{bip}}$ $\ge 22/24$ ($p < 10^{-4}$) | `11/24` closures; `24/24` wins ($p = 5.96 \times 10^{-8}$) | **PASS** |
| **`H100i`** | `s2_plaq_beats_ablate_rho` | `mem_int > ablate_b0_mem_int` on $\rho_S$ (exact Wilcoxon $p < 0.05$) | `17/24` wins, mean diff `+0.0313`, exact Wilcoxon $p = 0.0212$ (two-sided $p = 0.0425$) | **PASS** |

### 2.3 Transparent Mechanistic Decomposition (`mem_int` vs. `shuf_mem_int` and `ablate_b0_mem_int`)

1. **Dominant mechanism — static quenched $W^{(0)}$ external-field anchoring**: Because $W^{(0)}$ is fixed at $t = 0$ and never dynamically updated in Phase 2, even starting from a scrambled bipartite graph (`shuf_mem_int`), the local Hamiltonian at $\mu = 6.5$ closes `11/24` exact flat sheets and accounts for **`99.5%`** of the $\Delta W^{(0)}_{\mathrm{bip}}$ contrast (`+0.0451 / +0.0418` vs. `mem_int`'s `+0.0448 / +0.0425`), **`77.3%`** of the link-retention lift over `mem0`, and **`54.9%`** of the $\rho_S$ lift over `mem0`. Moreover, newly created non-$A_1$ edges in `mem_int` are themselves strongly $W^{(0)}$-enriched on **`24/24` runs** (`max p = 2.53e-5`), directly confirming thermodynamic selection by the static quenched external field.
2. **Statistically significant secondary finite-time basin-selection / first-closure kinetic memory bonus from continuous $P_3$ Phase 1**: Comparing `mem_int` against `shuf_mem_int` across the `24` paired seeds reveals:
   - **Mesoscopic distance memory $\rho_S$**: `mem_int > shuf_mem_int` in `19/24` pairs, mean diff `+0.0490`, exact one-sided Wilcoxon **$p = 0.00112$** (two-sided $p = 0.00225$); on closed sheets, `+0.160 / +0.093` vs. `+0.068 / +0.036`. Across closed `mem_int` sheets, `16/16` are strictly positive (`> 1.68×` random link retention, `0/16` thin sheets), though `4/16` individual closed sheets sit below `+0.08` (min `+0.026` at `N = 48`, `+0.038` at `N = 64`).
   - **Microscopic link retention `ret`**: `mem_int > shuf_mem_int` in `18/24` pairs (`1` tie), mean diff `+2.94 pp`, exact one-sided Wilcoxon **$p = 0.00558$** (two-sided $p = 0.0112$).
   - **Kinetic relaxation signature**: Earlier closures retain significantly stronger memory (`corr(steps, rho_S) = -0.613` at `N = 48`, `corr(acc_ls, ret) = -0.608` at `N = 64`), identifying the `mem_int - shuf_mem_int` lift as a finite-time basin-selection / first-closure kinetic memory bonus rather than permanent equilibrium hysteresis.
   - **Non-significant topological contrasts**: Closure speed on mutually closed pairs (`n = 8`, `5/8` faster for `mem_int`, $p_{1s} = 0.191$), overall closure count (`16/24` vs. `11/24`, McNemar $p_{2s} = 0.227$), and torus share (`8/16` vs. `2/11`, Fisher $p_{2s} = 0.124$) are **not** statistically significant.
3. **Why `ablate_b0_mem_int` has higher raw `ret` but lower $\rho_S$ (and per-size fragility of `H100i.s2`)**: Without Phase-1 plaquette coupling ($\beta_1 = 0$), `A1_b0` greedily selects the heaviest individual $W^{(0)}$ edges without 2D plaquette coherence, so `ablate_b0_mem_int` beats `mem_int` on raw `edge_retention` in **`19/24` paired seeds** (`39.2% / 31.1%` vs. `34.2% / 23.2%`, two-sided exact Wilcoxon $p_{2s} = 4.0 \times 10^{-5}$). Conversely, `mem_int` beats `ablate_b0_mem_int` on pooled mesoscopic distance memory $\rho_S$ (`17/24` wins, exact one-sided Wilcoxon $p_{1s} = 0.0212$, LOO `0/24` breaks), though this increment is modest and **size-fragile**: non-significant at `N = 64` alone ($p_{1s} = 0.133$) and marginal on closed-only sheets ($p_{1s} = 0.055\text{--}0.062$).

---

## 3. Independent Decoupled Verification & Reproducibility

Executed via zero-import verifier `reports/verification/check_066d.py`:
- **AST strictly-local audit**: `run_strictly_local_mem` contains zero global moves, Tarjan/BFS, Wolff clusters, target-degree integers, or `A1` references.
- **Archive & shuffle audit**: `120/120` archived terminal graphs and `24/24` `A1_shuf` controls verified directly from `results/EXP-066d/final_graphs.npz` against `runs.csv` with **`0` mismatches** (`max_diff = 0.000e+00`).
- **100% HiGHS LP Ollivier–Ricci curvature + exact $H_{\mathrm{final}}$ audit**: **`64/64` runs** — covering **100% of all `59` closed flat 2D sheets across all arms** plus `seed == 0` non-closed controls — independently verified via SciPy HiGHS linear programming (`max_lp_diff = 1.388e-17`) and `A01` surface classification.
- **Bit-exact fresh subprocess trajectory replays**: `2/2` independent fresh-process replays (`mem_int N=48 s=0` and `shuf_mem_int N=64 s=0`) matched archived `W0`, `A`, `S` SHA-256 hashes, `steps_done`, and `H_final` bit-for-bit.

---

## 4. Limitations & Independent Review Verdict

- **Static quenched external-field reliance**: $W^{(0)}$ is fixed at $t = 0$ rather than dynamically evolved during Phase 2 (`99.5% / 77.3% / 54.9%` field shares; `24/24` $W^{(0)}$ enrichment on newly created non-$A_1$ edges).
- **Finite size (`N = 48, 64`) & declining yield/memory**: Closure drops `10/12 -> 6/12`, closed retention drops `34.3% -> 25.3%`, and closed $\rho_S$ drops `+0.160 -> +0.093` from `N = 48` to `N = 64`; extending strictly-local closure to $N \ge 80\text{--}100$ remains open (connected to the `EXP-085` annealing wall).
- **Modest, size-fragile $P_3$ increment (`H100i.s2`)**: Pooled $p_{1s} = 0.0212$, non-significant at `N = 64` alone ($p_{1s} = 0.133$), marginal on closed-only sheets ($p_{1s} = 0.055\text{--}0.062$).
- **Binding independent review ruling (`reports/negative_results/adversarial_review_exp066d.md`)**: All `3/3` gates (`7/7` subchecks) are **`[OBSERVED]`** with `0` verifier mismatches and an additional independent replay (`mem_int N=64 s=1` -> `torus-64-19-1`, bit-exact `7/7`), while Stage 3 **`LOCALITY` stays at `3/4`** (`18/28` overall) and credited theorems stay at **`29`** (Lean library inventory advances to **`134` statements across `23` modules**).
