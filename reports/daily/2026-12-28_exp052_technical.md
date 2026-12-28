# EXP-052 Technical Report: Unconstrained-Topology Parallel Tempering, Macro-Component Fusion, First-Order Two-Universe Hysteresis & Theorem 18 Equilibrium Fission

**Date**: 2026-12-28  
**Pre-Registered Specification**: [experiments/EXP-052/SPECIFICATION.md](../../experiments/EXP-052/SPECIFICATION.md) (frozen at `58e4d43`, strictly before code `f7e0a6f` and primary data `ed37b2f`)  
**Companion Certified Theorem (#18)**: [Theorem 18: Asymptotic Equilibrium Topological Fission](../../mathematics/proofs/unconstrained_flat_surface_fission_theorem.md) (`[DERIVED]`, certified by independent skeptical audit)  
**Seed Stream**: `np.random.SeedSequence([52052, 109])` (strictly disjoint from all prior streams)  
**Primary Runner / Verifier / Audit**: [run_exp052.py](../../experiments/EXP-052/run_exp052.py) · [check_052.py](../../reports/verification/check_052.py) · [Independent Skeptical Review](../negative_results/adversarial_review_exp052.md)  
**Evidence Ledger Impact**: **`14/28` (unchanged)** — Stage 2 `SPACE` remains **`3/4`**; certified `[DERIVED]` theorems advance **`17 -> 18`**.

---

## 1. Executive Summary

`EXP-052` investigates the central thermodynamic question opened by `EXP-050`'s zero-connectivity-guard crystallization: **when hard global graph connectivity is removed completely under an additive local Hamiltonian, does single-component flat 2D space represent true Boltzmann equilibrium, or does exact $T \to 0$ equilibrium shatter into multiple disjoint flat universes?**

Combining an exact combinatorial theorem (**Theorem 18**) with unconstrained-topology `R = 12` Parallel Tempering (`T in [0.28, 1.35]`, `0` connectivity guards, all-1,024-graph `N = 5` 2-replica PT Boltzmann detailed balance verified) across three paired initial-topology arms (`pt_from_er`, `pt_from_two_lobe_er` $G_{N/2} \sqcup G_{N/2}$, and `pt_from_two_tori` $T_{N/2} \sqcup T_{N/2}$) at `N = 48, 64` (`n = 6` seeds/arm, `36` runs total; runtime `262.76 s` vs soft `240 s` target [`+9.5%`, disclosed transparently]; total outputs `1.134 MB <= 15 MB`), **`EXP-052` passed all `3/3` pre-registered gates (`29/29` atomic checks):**

- **`H088a` (`OBSERVED`, `6/6` checks passed — Exact Theorem 18 Equilibrium Fission, `N = 18..120`):** Exact exponential generating function evaluation over the complete bipartite flat-surface census confirms $P_{\mathrm{eq}}(\text{connected} \mid H = -6N) = 100.0\%$ at $N \in \{18, 24, 32\}$, $96.55\%$ at $N = 36$, **$85.34\%$ at $N = 48$**, **$62.14\%$ at $N = 64$**, flipping to **majority disconnected at $N = 96$ (`36.08%` connected, `63.92%` split)** and **`24.50%` at $N = 120$ (`75.50%` split)**, while $a_N \le \frac{5}{2}\sigma_1(N)/N$ holds universally (`max ratio = 0.1061`) and `diagonal-6-q-0` maintains $|\mathrm{Aut}| = 24$ across all $q = 3..20$.
- **`H088b` (`OBSERVED`, `14/14` checks passed — 100% Spontaneous Macro-Component Fusion from Balanced $G_{N/2} \sqcup G_{N/2}$):** Starting from two completely disjoint half-size ER lobes (`init_lcc_frac <= 0.50`), **`12/12` (`100%`)** PT ladders spontaneously fused into a single 4-connected 2D sheet (`cold_conn_frac = 1.000`, `t052_conn_frac = 1.000`, `round_trips = 4.0 / 5.5`, `min_sw = 0.390 / 0.290`, `med_sw = 0.549 / 0.482`), converging with `pt_from_er` on cold connectivity and energy gap (`N = 64`: `10.26` vs `10.95`), crystallizing **`4/6`** exact `N = 48` flat surfaces (`2` compact `torus-16-7-3`, `diagonal-8-6-0`) alongside **`5/6`** (`83.3%`) from `pt_from_er` (**`9/12 = 75.0%`** combined equilibrium PT crystallization at `N = 48` without a cooling ramp or connectivity guard!), and clearing `N = 64` MILP `lb >= 10` (`6/6`), `d_s_loc_15 = 1.827`, and `reeb_1width = 5.67`.
- **`H088c` (`OBSERVED`, `9/9` checks passed — First-Order Crystal–Fluid Two-Universe Hysteresis):** Starting on the identical unconstrained `R = 12` PT ladder from two disjoint exact flat tori ($T_{N/2} \sqcup T_{N/2}$, exact `init_energy_gap = 0.0`), **`12/12` (`100%`)** runs remained locked in `2` disjoint components (`cold_conn_frac = 0.000`, `t052_conn_frac = 0.000`, `cold_mean_gap = 0.000`), while hot-to-cold round trips collapsed **`12x`** at `N = 48` (`0.33` vs `4.0`) and to **`0.0`** at `N = 64` (`0.0` vs `5.5`). Exact paired sign test vs `pt_from_two_lobe_er`: **`12/12` (`p = 2.441e-4 < 0.001`)**.

---

## 2. Quantitative Results (`36/36` + EGF Independently Verified, `max_raw_diff = 0.000e+00`)

| Arm | `N` | Init Comps | Cold `P(conn)` | `T=0.52` `P(conn)` | Final `1`-Comp | Exact Flat Crystals | Cold Mean Gap `H+6N` | Round Trips | Min / Med Swap Acc. | MILP `min_lb` | `d_s_loc(15)` | Exact Reeb `rw` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| `pt_from_er` | 48 | ER (`1-4`) | **100.0%** | **100.0%** | **6/6** | **5/6 (83.3%)** | 0.87 | 4.50 | `0.217 / 0.565` | 12 | 1.691 | 6.00 |
| `pt_from_two_lobe_er` | 48 | `2` (`24+24`) | **100.0%** | **100.0%** | **6/6** | **4/6 (66.7%)** | 2.87 | 4.00 | `0.390 / 0.549` | 12 | 1.792 | 6.00 |
| `pt_from_two_tori` | 48 | `2` ($T_{24} \sqcup T_{24}$) | **0.0%** | **0.0%** | **0/6** (`6/6` `2`-comp) | 0/6 (2-comp exact) | **0.00** | **0.33** | `0.267 / 0.611` | 0 | 0.979 | 0.00 |
| `pt_from_er` | 64 | ER (`1-4`) | **100.0%** | **100.0%** | **6/6** | 0/6 | 10.95 | 5.00 | `0.318 / 0.494` | 8 (`s2`) | 1.866 | 6.00 |
| `pt_from_two_lobe_er` | 64 | `2` (`32+32`) | **100.0%** | **100.0%** | **6/6** | 0/6 | 10.26 | 5.50 | `0.290 / 0.482` | 10 | 1.827 | 5.67 (`s1=4`) |
| `pt_from_two_tori` | 64 | `2` ($T_{32} \sqcup T_{32}$) | **0.0%** | **0.0%** | **0/6** (`6/6` `2`-comp) | 0/6 (2-comp exact) | **0.00** | **0.00** | `0.236 / 0.501` | 0 | 1.365 | 0.00 |

![EXP-052 4-panel summary](../../visualizations/figures/exp052_free_topology_pt_fission.png)

### Real-Data 3D Animation & Interactive Viewer

[![EXP-052 Macro-Fusion vs Two-Tori Hysteresis](../../assets/exp052-macro-fusion-vs-two-tori.gif)](../../visualizations/interactive/exp052_macro_fusion_vs_two_tori_live.html)

Side-by-side real trajectories at `N = 48, seed = 0` on the identical unconstrained `R = 12` PT ladder (`0` connectivity guards): `pt_from_two_lobe_er` fuses two disjoint disordered lobes into a single compact flat torus (`torus-16-7-3`, `H = -288.0`), while `pt_from_two_tori` stays locked in `2` disjoint exact surfaces (`gap = 0.0`, `round_trips = 0`).

---

## 3. Theorem 18 Summary & Independent Audit Findings

Independent skeptical review ([adversarial_review_exp052.md](../negative_results/adversarial_review_exp052.md)) audited all four parts of [Theorem 18](../../mathematics/proofs/unconstrained_flat_surface_fission_theorem.md), independently verified all `100%` of even $N \in [18, 120]$ against `research/astra/A01/census.py`, constructed `diagonal(6, q, 0)` from scratch for $q = 3..12$ with exact NetworkX `GraphMatcher` $|\mathrm{Aut}| = 24$ verification on $q = 3..6$, verified all `4/4` pre-data unit tests (`tests/test_exp052.py`), verified all `36/36` runs + EGF table via `check_052.py` (`max_raw_diff = 0.000e+00`, `0` mismatches), and ran bit-exact from-scratch trajectory replays of `pt_from_two_lobe_er_N48_s0` and `pt_from_two_tori_N48_s0` (`A_eq = S_eq = True`). All four minor expositional patches requested by the referee were applied verbatim, certifying Theorem 18 as **`[DERIVED]` (`proved_theorems: 17 -> 18`)**.

### Forensic Findings & Honest Limitations
1. **Intra-component metamorphosis inside the two-universe lock**: Although `pt_from_two_tori` never fused its two components (`12/12` `n_components = 2`), `9/12` `N = 48` components and `4/12` `N = 64` components mutated out of their initial torus classes (`torus-6-2-4` / `torus-8-2-4`) into other exact flat surfaces including Klein bottles (`diagonal-6-4-0`, `diagonal-8-3-0`, `diagonal-8-4-0`), and `N = 48 s3` even completed `2` round trips without ever merging the two universes.
2. **Pinched `N = 64` connected-sum dumbbells persist under PT**: At `N = 64`, neither disordered arm achieved exact flat crystals (`0/12`, `cold_mean_gap = 10.95 / 10.26`), and forensic dissection exposed two connected-sum dumbbells (`pt_from_er_N64_s2`: `30 + 34` cut-6 dumbbell, `bal_cut = 8`, `16/16` defects within `d <= 1` of the cut; `pt_from_two_lobe_er_N64_s1`: asymmetric `40 + 24` cut-4 umbilical dumbbell, `reeb_1width = 4`, `8/8` defects on the 4-edge neck, both lobe interiors 100% Ricci-flat).
3. **Scope & soft runtime note**: Runtime was `262.76 s` (`+9.5%` over the soft `240 s` target; outputs `1.134 MB <= 15 MB`). `EXP-052` establishes disordered-start macro-fusion, first-order crystal–fluid hysteresis, and exact asymptotic $T \to 0$ equilibrium fission (**Theorem 18**); it does **not** equilibrate across the crystal–fluid barrier from `two_tori`, still retains the soft target-4 valence prior $\lambda$, and does **not** promote `SPACE` beyond **`3/4`** (`14/28`).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
