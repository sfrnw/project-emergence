# Independent Adversarial Review of `EXP-066d` (`H100g`, `H100h`, `H100i`), `SynapticInertiaFlatBarrier.lean`, and Stage 3 `LOCALITY` Governance

**Author**: Aleksandr Safronov, in collaboration with AI  
**Date**: 2027-01-02  
**Audited Branch / HEAD**: `84020bb`  
**Audited Commits & Immutable Artifacts**:
- `822293c` (`2027-01-02 09:10:34 UTC`): Frozen pre-registration `experiments/EXP-066d/SPECIFICATION.md` (`76` lines), `mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean` (`145` lines), `mathematics/proofs/synaptic_inertia_flat_barrier_theorem.md` (`69` lines), `mathematics/lean/CheckAxioms.lean`, `mathematics/lean/EmergenceProofs.lean`, `tests/test_lean_proofs.py`
- `0928c28` (`2027-01-02 09:16:19 UTC`): Pre-data runner `experiments/EXP-066d/run_exp066d.py` (`1,137` lines), zero-import verifier `reports/verification/check_066d.py` (`362` lines), figure builder `src/emergence/visualize_exp066d.py` (`181` lines), pre-data unit tests `tests/test_exp066d.py` (`216` lines)
- `84020bb` (`2027-01-02 10:00:45 UTC`): Primary data `results/EXP-066d/{runs.csv, summary.json, final_graphs.npz}`, figure `assets/exp066d-synaptic-inertia-locality.png`, daily reports `reports/daily/2027-01-02_exp066d_{summary,technical}.md`, and cosmetic layout refinement in `src/emergence/visualize_exp066d.py`

---

## 1. Executive Summary & Binding Rulings

| Target | Binding Verdict | Epistemic / Ledger Ruling | Mandatory Conditions & Required Revisions |
|---|---|---|---|
| **`H100g`** (Simultaneous flat-2D closure & initial-coupling/geometric memory) | **PASS (`3/3` subchecks)** | **`[OBSERVED]`** | Explicitly frame $W^{(0)}$ as a **static quenched external field** fixed at $t = 0$ (not dynamically evolved in Phase 2). Disclose individual closed-sheet spread (`4/16` closed `mem_int` sheets have $\rho_S < 0.08$, min `+0.026` at `N=48 s5` and `+0.038` at `N=64 s8`) and `50%` (`6/12`) closure rate at `N = 64`. |
| **`H100h`** (Sharp Lean 4 over-pinning ceiling $\mu^* = 12.5$) | **PASS (`2/2` subchecks)** | **`[OBSERVED]`** | Decisive collapse (`16/24` vs. `0/24`, Fisher $p = 3.26 \times 10^{-7}$; `rms_kappa` `23/24` wins, $p = 2.98 \times 10^{-7}$; $\Delta W^{(0)}_{\mathrm{bip}}$ `24/24` wins). Note transparently the single non-closed loss (`N=64 s9`: `mem_over 0.0827 <= mem_int 0.0938`). |
| **`H100i`** (Thermodynamic $W^{(0)}$-orbit anchoring vs. continuous $P_3$ pre-wiring) | **PASS (`2/2` subchecks)** | **`[OBSERVED]`** | Disclose that: (i) static quenched-field anchoring (`shuf_mem_int - mem0`) accounts for **`99.5%` of $\Delta W^{(0)}_{\mathrm{bip}}$**, **`77.3%` of link-retention lift**, and **`54.9%` of $\rho_S$ lift** over `mem0`; (ii) `H100i.s2` (`mem_int > ablate_b0_mem_int` on $\rho_S$, pooled $p = 0.0212$) is **non-significant at `N = 64` alone ($p = 0.133$)** and **marginal on closed-only sheets ($p = 0.055\text{--}0.062$)**, while `ablate_b0_mem_int` beats `mem_int` on raw link retention (`19/24`, two-sided $p = 4.0 \times 10^{-5}$); (iii) replace *"hysteresis bonus"* with *"finite-time basin-selection / first-closure kinetic memory bonus"* and note that `mem_int` vs. `shuf_mem_int` closure count (`16/24` vs. `11/24`, McNemar two-sided $p = 0.227$) and `T2` share (`8/16` vs. `2/11`, Fisher $p = 0.124$) are non-significant. |
| **`SynapticInertiaFlatBarrier.lean` & Proof Note** | **PASS WITH CLARIFICATION PATCH; NO NEW THEOREM CREDIT** | **Lean library `127 -> 134` (`+7` linear-perturbation arithmetic identities across `23` modules); `proved_theorems` HELD AT `29`** | Elementary linear-perturbation corollary of `FlatSheetLocalBarrier.lean` (zero graph types in Lean; unused import of `FlatSheetLocalBarrier`). Clarify the **parameter mismatch** between Lean Theorem 7 / proof-note Proposition 1 (which instantiate concrete interior witness $\mu = 8.0$, barrier $+1.8$) and `EXP-066d`'s operating point ($\mu = 6.5$, barrier $+2.4$), both governed by the general Theorem 4 ceiling $\mu < 12.5$. |
| **Stage 3 `LOCALITY` Ledger** | **HOLD AT `3/4` (WITHHOLD `4/4`)** | **`LOCALITY = 3/4` (Total `18/28`)** | `EXP-066d` cleanly solves the finite-size (`N = 48, 64`) memory-erasure wall under quenched initial-coupling inertia, but `LOCALITY 4/4` (`settled`) remains unmet due to four explicit gaps: (1) reliance on a static quenched external field $W^{(0)}$ fixed from $t = 0$; (2) finite size `N <= 64` with declining closure (`83% -> 50%`) and declining memory (`ret 34.3% -> 25.3%`, $\rho_S$ `+0.160 -> +0.093`); (3) modest, size-fragile `P_3` increment over ablated Phase 1; and (4) pending independent cross-model audit. |

---

## 2. Check 1 — Strict Pre-Registration Provenance, Zero Post-Hoc Tampering & Budgets

### 2.1 Linear Chronological Git Ancestry & Post-Freeze Diff Audit
Linear Git ancestry verified via `git merge-base --is-ancestor`:
- `822293c -> 0928c28`: exit code `0` (`True`, `+5m 45s`, `09:10:34 -> 09:16:19 UTC`)
- `0928c28 -> 84020bb`: exit code `0` (`True`, `+44m 26s`, `09:16:19 -> 10:00:45 UTC`)

Post-freeze diff checks:
1. **`git diff --stat 822293c..84020bb -- experiments/EXP-066d/SPECIFICATION.md mathematics/ tests/test_lean_proofs.py`**: **empty output** (`0` lines modified). Every pre-registered hypothesis gate (`H100g/h/i`), threshold, sample size, seed stream `[660665, 443]`, Lean 4 proof statement, and prose proof note remained completely immutable from pre-registration through final data archival.
2. **`git diff --stat 0928c28..84020bb -- experiments/EXP-066d/ tests/ reports/verification/`**: **empty output** (`0` lines modified). Neither the simulation runner `run_exp066d.py`, nor the unit tests `test_exp066d.py`, nor the decoupled verifier `check_066d.py` was edited after pre-data commit `0928c28`.
3. **Only code diff in `84020bb`**: `src/emergence/visualize_exp066d.py` (`+21/-16` lines), strictly cosmetic layout adjustments (figure width `13.8 -> 14.4`, `wspace 0.29 -> 0.38`, unicode `μ*`, non-overlapping `0/12 (both)` text placement, and legend repositioning). Zero data or metric manipulation.

### 2.2 Compute Budget, Archive Budget, Automated Tests & Zero-Import Verification
- **Wall-clock runtime**: **`1000.63 s <= 1500 s`** (`jit_seconds = 0.77 s`, `phase1_seconds = 47.62 s`, `max_workers = 6`) — **PASS**.
- **Archive size (`results/EXP-066d/`)**: **`601,716 bytes = 0.574 MB <= 15 MB`** (`final_graphs.npz`: `522,116 B`, `runs.csv`: `66,468 B`, `summary.json`: `13,132 B`) — **PASS**.
- **Automated test suite** (`pytest -v tests/test_lean_proofs.py tests/test_exp066d.py`): **`9 passed in 7.30 s`** (`4/4` Lean 4.37.1 build, zero-`sorry`, `134/134` `#print axioms`, and frozen Q4/connected-Q4 challenge tests + `5/5` EXP-066d frozen-constant/disjoint-seed, AST zero-global-move, `C_6 \square C_6` & `C_8 \square C_8` barrier/witness, exact 728-graph $N=5$ Boltzmann detailed-balance & zero-drift, and bipartition-preserving shuffle tests).
- **Decoupled zero-import verifier** (`python reports/verification/check_066d.py`): **`exit = 0`**:
  - AST check on `run_strictly_local_mem`: zero global moves, Tarjan, BFS, Wolff, target-degree integer, or `A1` references.
  - `120/120` archived graphs & `24/24` `A1_shuf` controls matched `runs.csv` with **`0` mismatches (`max_diff = 0.000e+00`)**.
  - `64/64` independent SciPy HiGHS LP Ollivier–Ricci curvature + exact $H_{\mathrm{final}}$ checks (covering **`100%` of all `59` closed flat 2D sheets across all arms** plus `seed == 0` non-closed controls) passed with **`max_lp_diff = 1.388e-17`**.
  - All `3/3` gates (`7/7` subchecks) independently confirmed.
  - `2/2` bit-exact fresh subprocess trajectory replays (`mem_int N=48 s=0`, `shuf_mem_int N=64 s=0`) passed.
- **Additional independent unaudited bit-exact replay**: Independently replayed **`mem_int N=64 s=1`** (`4,790,504` steps closing into `torus-64-19-1`, `22.0 s` wall time) from scratch via fresh subprocess. All `7/7` checks — SHA-256 digests of `W0`, `A1`, `S1`, `A`, `S`, exact `steps_done`, and `H_final` (`< 1e-12`) — matched **bit-for-bit**.

---

## 3. Check 2 — Audit of `SynapticInertiaFlatBarrier.lean` & Binding Ruling on `proved_theorems`

### 3.1 Lean 4 Formalization Audit
- Pure Lean 4.37.1 (`lake build` and `CheckAxioms.lean` pass cleanly; `134/134` audited statements across `23` modules; zero `sorry`, zero `native_decide`, standard kernel axioms `[propext, Classical.choice, Quot.sound]` only).
- **Mathematical substance vs. `FlatSheetLocalBarrier.lean`**:
  - Every one of the 7 statements in `SynapticInertiaFlatBarrier.lean` (`l2_add_inertia_barrier`, `l3_add_inertia_barrier`, `l3_del_inertia_barrier`, `ls_twist_inertia_sharp_bound`, `ls_twist_overpinning_instability_witness`, `flat_orbit_degeneracy_breaking`, `concrete_inertia_stability_window`) is a 1-to-8-line elementary `Int` linear-perturbation inequality (`Int.mul_le_mul_of_nonneg_left` + `omega`/`grind`, one trivial existential witness `⟨delta, delta, -delta, -delta, ...⟩`, and one 1-line `omega` check on integer constants).
  - Notably, line 23 writes `import EmergenceProofs.FlatSheetLocalBarrier`, yet **not a single definition or theorem from `FlatSheetLocalBarrier` is referenced anywhere in `SynapticInertiaFlatBarrier.lean`**. Zero graph types, zero `L2`/`L3`/`LS` transitions, zero Ollivier–Ricci transport LPs, and zero 8-edge incidence proofs exist in Lean.
  - To its credit, `mathematics/proofs/synaptic_inertia_flat_barrier_theorem.md` (line 4) explicitly discloses: *"Companion engineering corollary extending `FlatSheetLocalBarrier.lean` (no standalone credited theorem claimed)."*

### 3.2 Concrete Parameter Discrepancy Caught (`mu = 8.0` vs. `mu = 6.5`)
- **Finding**: Theorem 7 (`concrete_inertia_stability_window`) of `SynapticInertiaFlatBarrier.lean` and Proposition 1 of `mathematics/proofs/synaptic_inertia_flat_barrier_theorem.md` certify interior witness **`mu = 8.0`** (`50 - 4*8 = 18`, minimum `LS` barrier `+1.8 > 0`), whereas `EXP-066d` (`SPECIFICATION.md`, `run_exp066d.py`, `tests/test_exp066d.py`, and daily reports) actually operated at **`mu = 6.5`** (minimum `LS` barrier `+2.4 > 0`).
- **Severity**: Non-fatal (Theorem 4 proves `8 * mu * delta < gamma` uniformly for all integer-scaled parameters, so `mu = 6.5 < 8.0 < 12.5` is strictly inside the proved stability band with an even larger barrier `+2.4 > +1.8 > 0`, and `tests/test_exp066d.py` explicitly verifies `+2.4` and `-3.8` on both `C_6 \square C_6` and `C_8 \square C_8`).
- **Required clarification patch**: Update `mathematics/proofs/synaptic_inertia_flat_barrier_theorem.md` and `reports/daily/2027-01-02_exp066d_technical.md` to explicitly state that `SynapticInertiaFlatBarrier.lean` Theorem 7 certifies the concrete interior witness $\mu = 8.0$ ($\Delta H_{\mathrm{LS}} \ge +1.8$) while `EXP-066d` executed at the stricter interior operating point $\mu = 6.5$ ($\Delta H_{\mathrm{LS}} \ge +2.4$), both governed by Theorem 4's exact ceiling $\mu < 12.5$.

### 3.3 Binding Ruling on `proved_theorems`
- **HOLD `proved_theorems` AT `29`** (do **NOT** advance to `30`).
- Record the 7 audited Lean statements honestly in the Lean library inventory (**`127 -> 134` statements across `23` modules**) described explicitly as *seven integer linear-perturbation arithmetic identities extending `FlatSheetLocalBarrier.lean` (no standalone credited theorem)*, preserving strict consistency with prior rulings on `FlatSheetLocalBarrier.lean` (`EXP-066c`) and `FlatSurfaceDistanceBound.lean` (`EXP-085`).

---

## 4. Check 3 — Independent Forensic Audit of Data & Subtle Confounds

### 4.1 Confound (a) — Static Quenched External Field $W^{(0)}$ vs. Autonomous Memory

In `run_exp066d.py`, the coupling matrix $W^{(0)}_{uv} \sim U(0.4, 0.6)$ is drawn once at $t = 0$ and enters Phase 2 as a **static, time-independent quenched external edge field** $-\mu \sum_{e \in E(A)} (W^{(0)}_e - 0.5)$ that is never updated dynamically. Independent decomposition across all `120` runs reveals three sharp facts that must be stated explicitly in every summary:

1. **100% bipartition lock-in (`120/120` runs)**: In every run across all five arms, terminal spins satisfy $S = S_1$ or $S = -S_1$, locking the accessible edge set to Phase 1's opposite-spin bipartite cut.
2. **Direct external-field re-selection on *newly created* edges (`24/24` runs)**: Partitioning opposite-spin pairs into retained `A1` edges (`ret`), newly formed non-`A1` edges (`new`), lost `A1` edges (`lostA1`), and remaining opposite-spin non-edges (`bg`) yields:

| Arm (`n = 24`) | `same_bip` | Mean `W0(ret)` | **Mean `W0(new)`** | Mean `W0(lostA1)` | **Mean `W0(bg)`** | `new > bg` (`p < 1e-3`, `max p`) |
|---|---:|---:|---:|---:|---:|---|
| `mem0` | `24/24` | `0.56246` | `0.49511` | `0.56288` | `0.49565` | `0/24` (`9.37e-1`) |
| **`mem_int`** | `24/24` | `0.57113` | **`0.53102`** | `0.55921` | **`0.49072`** | **`24/24` (`2.53e-5`)** |
| **`shuf_mem_int`** | `24/24` | `0.57220` | **`0.53207`** | `0.55955` | **`0.49029`** | **`24/24` (`8.44e-7`)** |
| `ablate_b0_mem_int` | `24/24` | `0.58385` | `0.52136` | `0.58213` | `0.48875` | `23/24` (`1.06e-3`) |
| `mem_over` | `24/24` | `0.57655` | `0.56148` | `0.55108` | `0.48884` | `24/24` (`9.67e-15`) |

Even edges **never present in `A1`** are strongly enriched for heavy $W^{(0)}_{uv}$ (`+0.0403` above background, `24/24` with $p \le 2.53 \times 10^{-5}$), identically on `mem_int` and `shuf_mem_int` — proving that the Hamiltonian actively re-selects heavy $W^{(0)}$ bonds throughout Phase 2.

3. **Exact quantitative share of gain over `mem0` attributable to the static quenched field (`shuf_mem_int - mem0`) vs. starting at `A1` (`mem_int - shuf_mem_int`)**:

| Observable | Subset | Total Gain (`mem_int - mem0`) | **Static Field Share (`shuf - mem0`)** | **Phase-1 Basin Share (`int - shuf`)** |
|---|---|---:|---:|---:|
| $\Delta W^{(0)}_{\mathrm{bip}}$ | All `24` (`N=48 / N=64`) | `+0.04327` (`+0.04491 / +0.04162`) | **`99.5%`** (`100.5% / 98.3%`, $p=5.96\times 10^{-8}$) | `0.5%` (`-0.5% / 1.7%`) |
| `edge_retention` | All `24` (`N=48 / N=64`) | `+12.94 pp` (`+16.74 / +9.14 pp`) | **`77.3%`** (`79.8% / 72.8%`, $p=2.38\times 10^{-7}$) | `22.7%` (`20.2% / 27.2%`) |
| $\rho_S(D_{A_1}, D_A)$ | All `24` (`N=48 / N=64`) | `+0.10864` (`+0.13967 / +0.07762`) | **`54.9%`** (`50.1% / 63.5%`, $p=5.96\times 10^{-8}$) | `45.1%` (`49.9% / 36.5%`) |
| `edge_retention` | Closed (`N=48 / N=64`) | `+17.48 / +10.77 pp` | `76.8% / 35.3%` | `23.2% / 64.7%` |
| $\rho_S(D_{A_1}, D_A)$ | Closed (`N=48 / N=64`) | `+0.1506 / +0.0851` | `38.8% / 32.8%` | `61.2% / 67.2%` |

- **Framing verdict**: Retaining memory on closed flat sheets under `EXP-066d` is **not** memoryless spontaneous preservation — it works primarily because Phase 2 retains $W^{(0)}$ permanently as a static quenched external disorder field. The mechanism is 100% coordinate-free, strictly local, and valid under the pre-registered rules, **but calling it "synaptic inertia" without explicitly stating that $W^{(0)}$ is a static quenched external field fixed at $t = 0$ would be misleading.**

---

### 4.2 Confound (b) — Why `ablate_b0_mem_int` Beats `mem_int` on `edge_retention`, and Per-Size / Closed-Only Scrutiny of `H100i.s2`

1. **Why `ablate_b0_mem_int` has significantly higher `edge_retention` (`19/24` wins, two-sided $p = 4.0 \times 10^{-5}$)**:
   - On `edge_retention`, `ablate_b0_mem_int` exceeds `mem_int` by **`+5.01 pp`** at `N = 48` (`39.2%` vs. `34.2%`, `9/12`, two-sided $p = 0.0161$) and **`+7.90 pp`** at `N = 64` (`31.1%` vs. `23.2%`, `10/12`, two-sided $p = 0.00244$).
   - The reason is transparent in Phase 1: with $\beta_1 = 0$, `af_ablate_b0` greedily selects the heaviest bipartite $W^{(0)}$ edges without paying for 2D squares (`p1_w0_diff_bip = +0.0898 / +0.0911` vs. `af_plaq`'s `+0.0689 / +0.0655`, **`24/24` higher, $p < 10^{-6}$**; while collapsing `p1_squares` from `45.0 / 61.4` to `21.8 / 21.2` and `p1_mean_dist` from `3.346 / 3.685` to `2.999 / 3.255`, **`0/24`**). Because Phase 2 then applies the same quenched $W^{(0)}$ field at $\mu = 6.5$, Phase 2 naturally overlaps more heavily with `A1_b0`'s greedily top-weighted edges (`W0(ret) = 0.58385` vs. `0.57113`), even though `A1_b0` had no 2D spatial coherence.
   - Note also that `ablate_b0_mem_int` achieves virtually identical closure yield (`15/24`: `9/12, 6/12` vs. `mem_int`'s `16/24`: `10/12, 6/12`) and slightly higher terminal `dist_ratio_bip` (`15/24`, two-sided $p = 0.0194$; `N=64` `1.278` vs. `1.218`, $p = 0.0269$) due to a higher fraction of `diagonal-8-8-0` vs. ultra-compact `torus-64-19-1` closures.

2. **Hostile scrutiny of `H100i.s2` (`mem_int > ablate_b0_mem_int` on $\rho_S$)**:

| Contrast (`mem_int - ablate_b0_mem_int` on $\rho_S$) | Sample | Wins/Losses | Mean Diff | Exact $p$ (1-sided) | Exact $p$ (2-sided) |
|---|---:|---:|---:|---:|---:|
| **Pooled paired (pre-registered gate)** | `n = 24` | **`17W / 7L`** | **`+0.03135`** | **`0.02124`** | **`0.04249`** |
| Pooled worst leave-one-seed-out (drop `N=48 s4`) | `n = 23` | `16W / 7L` | `+0.02738` | `0.03743` (`0/24 >= 0.05`) | `0.07487` |
| `N = 48` alone (paired Wilcoxon) | `n = 12` | `9W / 3L` | `+0.04219` | `0.04614` | `0.09229` |
| **`N = 64` alone (paired Wilcoxon)** | `n = 12` | `8W / 4L` | `+0.02050` | **`0.13306` (n.s.)** | **`0.26611` (n.s.)** |
| **Mutually closed pairs (paired Wilcoxon)** | `n = 11` | `8W / 3L` | `+0.04031` | **`0.06152` (marginal)** | **`0.12305` (n.s.)** |
| **All closed sheets (unpaired Mann–Whitney U)** | `16` vs. `15` | — | `0.1352` vs. `0.0928` | **`0.05470` (marginal)** | **`0.10940` (n.s.)** |
| Closed `N = 48` / Closed `N = 64` (unpaired MWU) | `10v9` / `6v6` | — | `+0.0422 / +0.0387` | `0.1028 / 0.1548` | `0.2057 / 0.3095` |

- **Verdict**: `H100i.s2` legitimately **passes** its pre-registered pooled one-sided gate ($p = 0.0212 < 0.05$) and survives all `24/24` leave-one-seed-out checks (worst $p = 0.0374$). However, the effect is **modest (`+0.031`) and underpowered per size (`N = 64` alone $p = 0.133$) and marginal on closed-only sheets ($p = 0.055\text{--}0.062$)**. Reports must explicitly state this scope limit.

---

### 4.3 Confound (c) — `mem_int` vs. `shuf_mem_int` & Compliance with `SPECIFICATION.md` Section 4

Per `SPECIFICATION.md` Section 4: *"The paired contrast `mem_int - shuf_mem_int` on `edge_retention`, `rho_S`, and `steps_to_close` is reported transparently without claiming hysteresis unless `p < 0.01`."*

| Contrast (`mem_int - shuf_mem_int`) | Sample | Wins/Losses/Ties | Mean Diff | Exact $p$ (1-sided) | Exact $p$ (2-sided) |
|---|---:|---:|---:|---:|---:|
| **`rho_S` — Pooled paired** | `n = 24` | `19W / 5L / 0T` | `+0.04897` | **`0.00112`** (`< 0.01`) | **`0.00225`** (`< 0.01`) |
| `rho_S` — `N = 48` paired | `n = 12` | `10W / 2L / 0T` | `+0.06963` | **`0.00464`** (`< 0.01`) | **`0.00928`** (`< 0.01`) |
| `rho_S` — `N = 64` paired | `n = 12` | `9W / 3L / 0T` | `+0.02832` | `0.04614` | `0.09229` |
| **`rho_S` — Closed-only unpaired MWU (`N=48 / N=64 / Pooled`)** | `10v6 / 6v5 / 16v11` | — | `+0.092 / +0.057 / +0.082` | **`0.0055 / 0.0087 / 0.0014`** | `0.0110 / 0.0173 / 0.0028` |
| **`edge_retention` — Pooled paired** | `n = 24` | `18W / 5L / 1T` | `+2.94 pp` | **`0.00558`** (`< 0.01`) | **`0.01116`** (`> 0.01`) |
| `edge_retention` — `N = 48` paired | `n = 12` | `9W / 2L / 1T` | `+3.39 pp` | `0.03369` | `0.06738` |
| `edge_retention` — `N = 64` paired | `n = 12` | `9W / 3L / 0T` | `+2.49 pp` | `0.06470` (n.s.) | `0.12939` (n.s.) |
| `edge_retention` — Closed-only unpaired MWU (`N=48 / N=64 / Pooled`) | `10v6 / 6v5 / 16v11` | — | `+4.06 / +6.98 / +6.10 pp` | `0.0578 / 0.0087 / 0.0132` | `0.1155 / 0.0174 / 0.0263` |
| `steps_to_close` (mutually closed) | `n = 8` | `5W / 3L` (`int` faster) | `-1.44M` | `0.19141` (n.s.) | `0.38281` (n.s.) |
| `is_closed` (`16/24` vs. `11/24`) | `n = 24` | discordant `8 vs 3` | `+5` closures | McNemar `0.1133` (n.s.) | McNemar `0.2266` / Fisher `0.2443` |

- **Critical mechanistic distinction (kinetic first-closure basin selection vs. equilibrium hysteresis)**:
  - Pooled `rho_S` clears $p < 0.01$ on both one- and two-sided tests ($p = 0.00112 / 0.00225$), and closed-sheet `rho_S` clears $p < 0.01$ one-sided at both sizes separately (`0.0055` at `N=48`, `0.0087` at `N=64`). Pooled `edge_retention` clears $p < 0.01$ one-sided (`0.00558`) but is marginally above `0.01` two-sided (`0.01116`) and non-significant at `N = 64` alone (`0.0647`).
  - Crucially, Phase 2 **early-stops immediately upon first flat closure** (and `mem_int` starts at `100%` overlap with `A1` while `shuf_mem_int` starts at chance overlap `17.5% / 13.5%` and executes more steps on average: `8.73M / 15.66M` vs. `5.89M / 13.70M`, paired two-sided $p = 0.0546$). Within `mem_int` itself, longer trajectories lose geometric memory (`N = 48`: `Spearman(steps, rho_S) = -0.613, p = 0.034`; `N = 64`: `Spearman(acc_ls, ret) = -0.608, p = 0.036`).
  - Therefore, the `mem_int > shuf_mem_int` lift is genuinely real **finite-time basin selection / first-closure kinetic memory** (starting inside `A1`'s basin reaches a nearby flat manifold before full thermal mixing), **NOT** proven infinite-time ergodicity-breaking hysteresis. Section 2.3 of `2027-01-02_exp066d_technical.md` should replace *"basin-selection / hysteresis bonus"* with *"finite-time basin-selection / first-closure kinetic memory bonus"* and explicitly note that closure count (`16/24` vs. `11/24`, $p = 0.227$) and `T2` share (`8/16` vs. `2/11`, $p = 0.124$) are non-significant.

---

### 4.4 Confound (d) — Complete Census of All `16` Closed `mem_int` Sheets, Connectivity, Orientability & Aspect Ratios

- **Connectivity & bipartiteness**: **`120/120` connected, `120/120` bipartite** across all five arms (zero disconnected or non-bipartite runs anywhere in the dataset).
- **Complete independent census of all `16/16` closed `mem_int` sheets** (every sheet independently checked for exact 4-regularity, `tri == 0`, `squares == N`, `sum_cong == 0`, `node_connectivity == 4`, HiGHS LP `rms_kappa == 0.0`, `A01` class, $\mathrm{GF}(2)$ homology systole $L_{\mathrm{sys}}$, and symmetric edge difference `|E(A) Δ E(A1)|`):

| `N` | Seed | `A01` Class | Ori. | $L_{\mathrm{sys}}$ | `nc` | `|E(A) Δ E(A1)|` | `ret` | `rho_S` | $\Delta W^{(0)}_{\mathrm{bip}}$ | `w0_bip_p` | `mean_dist` | `diam` | `drB` | Closed Step | `acc_ls` |
|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 48 | 0 | `torus-48-5-1` | `T2` | `6` | `4` | `117` | `38.71%` | `+0.1429` | `+0.04704` | `7.44e-14` | `3.617` | `6` | `1.204` | `8.31M` | `3,729` |
| 48 | 1 | `torus-16-7-3` | `T2` | `8` | `4` | `121` | `36.56%` | `+0.1020` | `+0.05188` | `2.80e-20` | `3.404` | `6` | `1.131` | `10.27M` | `3,734` |
| 48 | 3 | `diagonal-8-6-0` | `K2` | `8` | `4` | `135` | `29.03%` | `+0.1438` | `+0.03527` | `7.31e-09` | `3.454` | `6` | `1.148` | `1.53M` | `606` |
| 48 | 4 | `torus-48-11-1` | `T2` | `8` | `4` | `124` | `35.11%` | `+0.2560` | `+0.05461` | `9.21e-19` | `3.489` | `6` | `1.160` | `1.50M` | `1,013` |
| 48 | 5 | `torus-8-4-6` | `T2` | `8` | `4` | `138` | `28.12%` | `+0.0263` | `+0.03945` | `6.05e-13` | `3.319` | `5` | `1.103` | `3.06M` | `1,880` |
| 48 | 6 | `diagonal-8-6-0` | `K2` | `8` | `4` | `122` | `36.46%` | `+0.1950` | `+0.04330` | `2.71e-14` | `3.454` | `6` | `1.148` | `9.05M` | `768` |
| 48 | 7 | `torus-6-2-8` | `T2` | `6` | `4` | `119` | `37.63%` | `+0.2085` | `+0.04574` | `7.54e-14` | `3.489` | `6` | `1.156` | `1.97M` | `2,460` |
| 48 | 8 | `torus-16-5-3` | `T2` | `8` | `4` | `117` | `38.46%` | `+0.1756` | `+0.04901` | `2.13e-16` | `3.447` | `6` | `1.143` | `4.99M` | `3,307` |
| 48 | 9 | `diagonal-8-6-0` | `K2` | `8` | `4` | `126` | `33.70%` | `+0.1410` | `+0.03785` | `4.37e-10` | `3.454` | `6` | `1.146` | `4.42M` | `1,680` |
| 48 | 11 | `diagonal-8-6-0` | `K2` | `8` | `4` | `135` | `29.03%` | `+0.2129` | `+0.03907` | `1.80e-10` | `3.454` | `6` | `1.146` | `1.62M` | `1,841` |
| 64 | 0 | `torus-64-19-1` | `T2` | `10` | `4` | `200` | `21.88%` | `+0.0673` | `+0.04176` | `4.99e-17` | `3.841` | `6` | `1.175` | `15.98M` | `17,722` |
| 64 | 1 | `torus-64-19-1` | `T2` | `10` | `4` | `198` | `23.08%` | `+0.0855` | `+0.04242` | `1.14e-17` | `3.841` | `6` | `1.174` | `4.79M` | `3,901` |
| 64 | 3 | `axial-8-8-0` | `K2` | `8` | `4` | `182` | `28.91%` | `+0.1425` | `+0.04564` | `1.22e-23` | `3.968` | `8` | `1.213` | `9.60M` | `7,587` |
| 64 | 4 | `diagonal-8-8-0` | `K2` | `8` | `4` | `177` | `30.71%` | `+0.1754` | `+0.04911` | `3.68e-27` | `4.143` | `8` | `1.268` | `7.41M` | `9,548` |
| 64 | 7 | `diagonal-8-8-0` | `K2` | `8` | `4` | `190` | `25.78%` | `+0.0516` | `+0.04111` | `7.35e-17` | `4.143` | `8` | `1.271` | `12.91M` | `14,696` |
| 64 | 8 | `diagonal-8-8-0` | `K2` | `8` | `4` | `201` | `21.26%` | `+0.0375` | `+0.04380` | `7.77e-20` | `4.143` | `8` | `1.269` | `5.71M` | `6,772` |

Key geometric findings across all `59` closed sheets:
1. **Zero thin tubes (`0/16` in `mem_int`, `0/59` across all five arms)**: `mem_int` yields **`14/16` compact ($L_{\mathrm{sys}} \ge 8$, including `6/6` at `N = 64` with two ultra-compact `torus-64-19-1` at $L_{\mathrm{sys}} = 10$)** and `2/16` intermediate ($L_{\mathrm{sys}} = 6$).
2. **Genuinely distinct from `A1`**: Every closed `mem_int` sheet differs from `A1` by **`117–138` edges** (`N = 48`) and **`177–201` edges** (`N = 64`) after `606–17,722` accepted `LS` switches — zero frozen-start artifacts.
3. **Individual retention & $\rho_S$ spread**: Every single closed `mem_int` sheet (`16/16`) exceeds `1.68×` random bipartite chance (`min 28.12%` at `N = 48`, `min 21.26%` at `N = 64`), has positive $\rho_S$ (`16/16 > 0`), and clears $p < 10^{-8}$ on within-bipartition $W^{(0)}$ (`max p = 7.31e-9`). Transparently, `4/16` individual closed sheets fall below `rho_S = 0.08` (`N48 s5: +0.0263`, `N64 s0: +0.0673`, `N64 s7: +0.0516`, `N64 s8: +0.0375`), while ensemble means clear cleanly (`+0.1604` at `N = 48`; `+0.0933` at `N = 64`, margin `+0.0133`).
4. **Orientability (`T2` vs. `K2`) and aspect ratios**: `mem_int` has `8 T2 / 8 K2` (`50.0% T2`) vs. `mem0` (`4/13`, `23.5%`), `shuf_mem_int` (`2/9`, `18.2%`), and `ablate_b0_mem_int` (`3/12`, `20.0%`); the higher `T2` share is non-significant (Fisher two-sided $p = 0.124$ vs. `shuf`, $p = 0.157$ vs. `mem0`). Closed aspect ratios are compact and isotropic (`N = 48`: `mean_dist = 3.458`, `diam 5–6`, `drB = 1.1486`; `N = 64`: `mean_dist = 4.013`, `diam 6–8`, `drB = 1.2282`).
5. **Non-closed `mem_int` traps (`2` at `N = 48`, `6` at `N = 64`)**: All `8/8` are strictly 4-regular (`frac_d4 = 100.0%`), `7/8` have `sum_cong = 0` (`1` run `N=64 s10` has `sum_cong = 1`), stuck in shallow dislocation traps (`squares = 45..47` / `61..63`, `82.0%–98.4%` flat edges, `rms_kappa = 0.054–0.113`). On `N = 64 s = 9`, `mem_int` stalled at `rms_kappa = 0.0938` vs. `mem_over = 0.0827`, accounting for the single loss in `H100h.s2` (`23/24` wins).

---

### 4.5 Confound (e) — Visual Inspection of Figure & Text Hygiene Audit

- **Figure (`assets/exp066d-synaptic-inertia-locality.png`)**: High-resolution visual inspection confirms a crisp warm-paper (`#FAF7F0`) three-panel figure with zero overlapping text, zero clipped legends/axes, and 100% numerical fidelity against `summary.json` and `runs.csv` (`Panel A`: `10/12, 10/12, 0/12` and `7/12, 6/12, 0/12`, pooled `Mean RMS(κ)` `0.0223 / 0.0260 / 0.1076`, vertical dashed ceiling $\mu^* = 12.5$; `Panel B`: `0.17 vs 0.34`, `0.14 vs 0.25`, `0.01 vs 0.16`, `0.01 vs 0.09` with exact `8/N` floor bars; `Panel C`: all 5 arms vertically stacked at $\Delta W^{(0)}_{\mathrm{bip}} \approx +0.044$ for $\mu = 6.5$, visually illustrating the quenched-field dominance). Publication-ready as-is.
- **Reports & text hygiene**: Sole authorship (`Aleksandr Safronov, in collaboration with AI`), `0` Cyrillic characters, `0` internal model/agent/role identifiers across all prose, specs, Lean proofs, tests, and figure text, and `0` numerical inaccuracies against `summary.json` / `runs.csv`.

---

## 5. Adjudication of Stage 3 `LOCALITY` (`3/4` vs. `4/4`)

Under Project Emergence's four-check rubric (`found`, `held`, `non-circular`, `settled`), **no stage across the entire project currently holds `4/4`** (`METRIC 3/4, SPACE 3/4, LOCALITY 3/4, TIME 3/4, OBJECTS 3/4, SCALE 2/4, REALITY 1/4`). Furthermore, the prior `LOCALITY` promotion review (`adversarial_review_exp066b.md`) and `RESEARCH_STATE.md` explicitly reserved **`LOCALITY 4/4` (`settled`)** for: (i) simultaneous exact `rms_kappa == 0` flat closure with memory retention, (ii) certified scaling beyond `N = 64`, (iii) ruling out competing/confounding mechanisms, and (iv) an independent cross-model audit.

**Binding Ruling — WITHHOLD `4/4`; KEEP STAGE 3 `LOCALITY` STRICTLY AT `3/4` (Total Ledger `18/28`)**:
While `EXP-066d` is an exemplary, strictly pre-registered `3/3` PASS (`7/7` subchecks, `0` verifier mismatches, `100%` HiGHS LP verified, `3/3` bit-exact replays) that cleanly resolves the finite-size (`N = 48, 64`) memory-erasure wall under quenched initial-coupling inertia and validates the sharp Lean 4 over-pinning ceiling $\mu^* = 12.5$, **four concrete scientific gaps bar promotion to `4/4` (`settled`)**:

1. **Static quenched external-field reliance**: Memory survival depends primarily on retaining the $t = 0$ coupling table $W^{(0)}$ permanently frozen as an external field inside $H_{\mathrm{mem}}$ (`99.5%` of $\Delta W^{(0)}_{\mathrm{bip}}$, `77.3%` of link-retention lift, and `54.9%` of $\rho_S$ lift over `mem0` occur even from scrambled starts `shuf_mem_int`, and newly formed non-`A1` edges are enriched for $W^{(0)}$ in `24/24` runs). Whether a dynamically co-evolving/plastic (or decaying-trace) local memory mechanism can preserve flat-sheet memory without an immutable external field remains untested.
2. **Finite-size ceiling (`N <= 64`) and declining yield/memory**: Between `N = 48` and `N = 64`, `mem_int` closure drops from `10/12 (83.3%)` to `6/12 (50.0%)`, closed retention drops `34.3% -> 25.3%`, and closed $\rho_S$ drops `+0.160 -> +0.093`. Simultaneous flat closure + memory is completely untested at `N >= 80–100`, where strictly local healing directly confronts `EXP-085`'s Shortcut-Torus Scaling Wall.
3. **Modest, size-fragile `P_3` increment above the quenched-field baseline**: Over `ablate_b0_mem_int`, `mem_int`'s $\rho_S$ advantage (`+0.031`, pooled $p = 0.0212$) is non-significant at `N = 64` alone ($p = 0.133$) and marginal on closed-only sheets ($p = 0.055\text{--}0.062$), while `ablate_b0_mem_int` achieves significantly higher raw link retention (`19/24`, two-sided $p = 4.0 \times 10^{-5}$).
4. **Pending independent cross-model audit**: Per `LOCALITY` governance, `4/4` requires an independent cross-model audit of the full `EXP-066 / 066b / 066c / 066d` locality package.

---

## 6. Summary of Required Revisions Before Publication / Sync

1. **Quenched external-field disclosure (`2027-01-02_exp066d_summary.md` & `_technical.md`)**: Explicitly label $-\mu \sum_{e \in E(A)} (W^{(0)}_e - 0.5)$ as a **static quenched external field fixed at $t = 0$** (never dynamically updated in Phase 2), report the field-vs-basin share (`99.5%` $\Delta W^{(0)}_{\mathrm{bip}}$, `77.3%` retention, `54.9%` $\rho_S$ from `shuf_mem_int - mem0`), and disclose the `24/24` enrichment of $W^{(0)}$ on newly formed non-`A1` edges (`max p = 2.53e-5`).
2. **Per-size, closed-only & kinetic-memory disclosures (`2027-01-02_exp066d_summary.md` & `_technical.md`)**:
   - Disclose that `H100i.s2` (`mem_int > ablate_b0_mem_int` on $\rho_S$, pooled $p = 0.0212$) is non-significant at `N = 64` alone ($p = 0.133$) and marginal on closed sheets ($p = 0.055\text{--}0.062$), while `ablate_b0_mem_int` significantly beats `mem_int` on raw link retention (`19/24`, two-sided $p = 4.0 \times 10^{-5}$).
   - Replace *"hysteresis bonus"* with *"finite-time basin-selection / first-closure kinetic memory bonus"*, note that `mem_int` vs. `shuf_mem_int` closure count (`16/24` vs. `11/24`, McNemar $p = 0.227$) and `T2` share (`8/16` vs. `2/11`, Fisher $p = 0.124$) are non-significant, and disclose the `4/16` closed `mem_int` sheets with $\rho_S < 0.08$ (`min +0.026 / +0.038`).
3. **Lean `mu = 8.0` vs. `mu = 6.5` clarification (`synaptic_inertia_flat_barrier_theorem.md` & `2027-01-02_exp066d_technical.md`)**: Clarify explicitly that `SynapticInertiaFlatBarrier.lean` Theorem 7 certifies interior witness $\mu = 8.0$ ($\Delta H_{\mathrm{LS}} \ge +1.8$) while `EXP-066d` operated at the safer interior point $\mu = 6.5$ ($\Delta H_{\mathrm{LS}} \ge +2.4$), both covered by Theorem 4 ($\mu < 12.5$).
4. **Keep Ledger & Theorem Counters Strictly Honest**:
   - Stage 3 **`LOCALITY` stays at `3/4`** (total **`18/28`**).
   - **`proved_theorems` stays at `29`**; Lean library count advances to **`134` statements across `23` modules** (recording `SynapticInertiaFlatBarrier.lean` as 7 elementary linear-perturbation arithmetic identities extending `FlatSheetLocalBarrier.lean`).
