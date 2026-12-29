# EXP-066 Technical Report: Continuous Plaquette-Flatness Self-Wiring, Strictly-Local Edge Retention, and Certified Theorem #26

**Date**: 2026-12-29 | **Stage**: Stage 3 (`LOCALITY`: held strictly at `2/4`; total audited ledger `14/28`)  
**Specification**: [`experiments/EXP-066/SPECIFICATION.md`](../../experiments/EXP-066/SPECIFICATION.md) (`f66a9a8`)  
**Runner & Tests**: [`experiments/EXP-066/run_exp066.py`](../../experiments/EXP-066/run_exp066.py), [`tests/test_exp066.py`](../../tests/test_exp066.py) (`4d2c89d`, `7/7` pre-data tests PASS)  
**Certified Theorem**: [Theorem #26 (`continuous_plaquette_locality_theorem.md`)](../../mathematics/proofs/continuous_plaquette_locality_theorem.md) + **6 Lean 4.37.1 Proofs** ([`ContinuousPlaquetteLocality.lean`](../../mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean), `50` total kernel-verified proofs across `10` modules)  
**Independent Verification & Audit**: [`reports/verification/check_066.py`](../../reports/verification/check_066.py) (`0` mismatches, `48/48` certified-optimal MILP, `2/2` bit-exact replays) · [`reports/negative_results/adversarial_review_exp066.md`](../negative_results/adversarial_review_exp066.md)

---

## 1. Executive Summary

`EXP-066` directly attacked every mechanistic blocker from `EXP-060`'s Stage 3 `LOCALITY` veto by replacing `EXP-060`'s plaquette-blind Phase 1 and edge-erasing global Phase 2 with:
1. A **coordinate-free, target-degree-free, $S_N$-equivariant continuous Phase 1** from dense all-to-all weights $W_0 \sim \mathrm{Uniform}(0.4, 0.6)$ incorporating the exact simple 3-path matrix $P_3(W)_{uv} = (W^3)_{uv} - W_{uv}(s_u + s_v - W_{uv}^2)$ and bounded $C^\infty$ 2-sheet plaquette penalty $\Phi(z) = \frac{(z - 2)^2}{1 + (z - 2)^2}$;
2. A **100% strictly local radius-$\le 3$ Phase 2** (`L2 + L3 + LS` + single-spin heat-bath, zero global moves, zero Wolff, zero Tarjan/BFS, zero target-degree `4`).

### Binding Audited Verdicts (Zero Goalpost Moving)
- **Theorem #26**: **`CERTIFIED [DERIVED]`** (`proved_theorems: 25 -> 26`, `50` total Lean 4.37.1 proofs) after the hostile referee caught and forced correction of a local binary-toggle error in Part 2(c) (where newly closed 4-cycles alter up to $3M$ existing edges' $\Phi$ values) and 3 expositional citations, verified in the post-revision re-audit addendum.
- **`H096a` (`REFUTED`, `6/7` archived sub-checks PASS; `7/7` under `120s` certified-optimal MILP)**: Sole archived miss was `p1_exact_milp_opt_16_16` (`14/16` converged within `40s` under sibling CPU contention; all `16/16` solved to `opt = True` in `<= 10s` standalone).
- **`H096b` (`REFUTED`, `8/10` archived sub-checks PASS; `9/10` under `120s` certified-optimal MILP)**: Missed `exact_milp_opt_32_32_N48` (`21/32` pairs converged at `40s`; `32/32` solved to `opt = True` standalone) AND one genuine non-solver threshold (`af_plaq_local_N64_s4` retained `43/127 = 33.86% < 35.0%` individual minimum, though both pre-registered means PASSED at `55.25%` and `47.20%`). Wall-clock runtime also overran (`1546.3 s > 420 s`, `1397.9 s` in MILPs).
- **`H096c` (`OBSERVED`, `5/5` PASS, `100%`)**: Causal necessity of both the continuous plaquette term (`16/16` wins over `af_ablate_b0`, `p = 1.53e-5`) and the antiferromagnetic spin sign (`hebb_pos_plaq`: `0/16` bipartite, `16/16` triangles > 0, `16/16` losses on squares).
- **Stage 3 `LOCALITY` Ledger**: **Held strictly at `2/4`** (`14/28` total) pending a clean fresh-seed `3/3` PASS follow-up (`EXP-066b` with interior $|J_1| \in [104, 108]$ to curb Phase-1 over-wiring and `MILP_TIME_LIMIT = 120s`).

---

## 2. Quantitative Results (`N = 48, 64`, `n = 8` Paired Dense Starts, `48` Runs)

| Metric (Mean across `n = 8`) | `af_plaq_local` (`N = 48`) | `af_ablate_b0` (`N = 48`) | `hebb_pos_plaq` (`N = 48`) | `af_plaq_local` (`N = 64`) | `af_ablate_b0` (`N = 64`) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Phase-1 `dist_ratio_bip` (`A1`, zero MCMC)** | **1.0885** (`8/8`) | 0.9955 | 1.0072 | **1.1109** (`8/8`) | 0.9906 |
| **Phase-1 `squares` (`A1` vs bip-shuf)** | **46.0** vs 24.8 | 24.4 | 31.6 | **63.0** vs 28.8 | 28.0 |
| **Phase-1 `rms_kappa` (`A1`)** | **0.164** | 0.345 | 0.422 | **0.198** | 0.397 |
| **Phase-1 Exact MILP `A1` vs `bip_shuf` (`opt=True` `16/16`)** | **14.88 vs 16.63** (`7W/0L`, `p=0.0078`) | — | — | — | — |
| **Phase-2 Edge Retention (vs `16.7% / 12.5%` chance)** | **55.25%** (`min 44.8%`) | 37.2% | 34.4% | **47.20%** (`min 33.9%`) | 30.7% |
| **Initial `W0` Memory (`w0_on_A` vs `w0_off_A`)** | **0.5361 vs 0.4954** (`8/8`) | 0.506 vs 0.499 | 0.511 vs 0.499 | **0.5380 vs 0.4974** (`8/8`) | 0.504 vs 0.499 |
| **Terminal `dist_ratio_bip` / `dist_ratio_gen`** | **1.1205 / 1.1606** (`8/8`) | 1.053 / 1.092 | 1.028 / 1.064 | **1.1472 / 1.1882** (`8/8`) | 1.065 / 1.104 |
| **Terminal `lambda2` (vs bip / gen shuf)** | **0.502** vs 0.787 / 0.760 | 0.631 | 0.746 | **0.372** vs 0.722 / 0.686 | 0.517 |
| **Terminal `d_s_loc_15` / `Reeb 1-width`** | **1.757 / 5.75** | 1.54 / 5.13 | 1.38 / 5.38 | **1.955 / 6.00** | 1.71 / 5.50 |
| **Terminal Certified-Optimal MILP (`32/32 opt=True`)** | **13.25** (`min 11`) vs 16.94 / 17.00 (`8W/0L`, `7W/0L`) | — | — | — | — |

### Visual Documentation

![EXP-066 Continuous Plaquette Self-Wiring & Strictly-Local Edge Retention](../../assets/exp066-continuous-local-self-wiring.png)

![EXP-066 Real-Data All-to-All Phase 1 to Emergent 2D Locality Movie](../../assets/exp066-all-to-all-phase1-to-2d.gif)

---

## 3. Standalone Verification & Audit Summary

- `reports/verification/check_066.py`: `48/48` standalone HiGHS LP ORC + `48/48` certified-optimal MILP (`120s` timeout) + Reeb width + `W0`/retention + Lean step-bound + `2/2` bit-exact replays (`N48_s0`, `N64_s0`), `max_diff = 4.971e-09`, `mismatches = 0`.
- `tests/test_lean_proofs.py` + `tests/test_exp066.py`: `7/7` PASS, including exact all-728-connected-graph `N = 5` Boltzmann detailed balance for `L2 + L3 + LS` at both `J = -5` and `J = +5` and `50/50` Lean 4.37.1 kernel axiom verification.
- Independent hostile referee (`adversarial_review_exp066.md`): certified Theorem #26 `[DERIVED]` post-revision, independently re-verified `48/48` `opt = True` MILP wins (`7W/0L`, `8W/0L`, `7W/0L`), held `LOCALITY` strictly at `2/4` pending a clean `3/3` PASS `EXP-066b`.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
