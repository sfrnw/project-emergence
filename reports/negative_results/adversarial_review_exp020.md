# Adversarial Audit (Role 6) — EXP-020 (`H067a` / `H067b` / `H067c`, Stage 4 `TIME`)

**Reviewer**: Role 6 (Independent Skeptical Reviewer / Adversarial Auditor)  
**Date**: 2026-12-27  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp020-time`)  
**Audited Specification**: `experiments/EXP-020/SPECIFICATION.md` (pre-registered at commit `c4e0816`)  
**Audited Code & Tests**: `experiments/EXP-020/run_exp020.py`, `tests/test_exp020.py` (commit `b63f55b`), `reports/verification/check_020.py`  
**Audited Outputs**: `results/EXP-020/{summary.json, provenance.json, part_a_echo_trials.csv, part_b_otoc_trials.csv, part_b_otoc_curves.csv, echo_animation_data.json}`

---

## 1. Executive Summary & Binding Rulings

`EXP-020` is a clean, pre-registered, bit-reproducible computational study with zero integrity violations, zero reversal errors, zero superluminal light-cone violations, and two genuinely interesting scientific discoveries (one prospective pass, one prospective surprise that broke two pre-registered gates). However, under strict Anthropic Golden Library Rule #2 (**zero goalpost moving**), the two failed pre-registered hypotheses cannot be waived, and **the Stage 4 `TIME` promotion (`1/4 -> 2/4`) is VETOED**.

| Target | Pre-Registered Outcome | Binding Role 6 Ruling | Key Evidence & Reason |
|---|---|---|---|
| **`H067a`** | `g1=PASS, g2=PASS, g3=PASS` | **`[OBSERVED]`** (with periodic-phase caveat for `margolus_gas`) | `0/320` reversal errors, `0/7840` light-cone violations, all 4 interacting rules pass `g3` (`imb <= 0.00433`, `|dS_eq| <= 0.00253`). Caveat: `margolus_gas` refocuses at `t = kL/2` just like `free_shift_null`. |
| **`H067b`** | `g4=PASS, g5=FAIL, g6=PASS` | **`[REFUTED]`** (strictly on `g5`) | `g5` fails TWO independent clauses: `critters` `alpha = 2.2781 > 2.25` (finite-time delayed-onset transient) AND `M_critters(48) / M_margolus_gas(48) = 1.569x < 5.0x`. Sub-discovery `g6` (`r2d: 0 -> 1`) independently confirmed `[OBSERVED]`. |
| **`H067c`** | `g7=PASS, g8=PASS, g9=FAIL` | **`[REFUTED]`** (strictly on `g9`) | `g9` fails badly: `Spearman rho_S = 0.3000 < 0.80` (`p = 0.6238`). `margolus_gas` ranks #1 in dilute butterfly mass (`M_p20 = 1065.4`) yet #4 in droplet echo (`H_echo = 0.0705`, `dS_echo = +0.0008`). |
| **Stage 4 `TIME`** | Requested review `1/4 -> 2/4` | **VETO — REMAIN AT `1/4`** (`12/28` overall) | `SPECIFICATION.md` Section 4 explicitly required **`H067a` AND `H067c` AND `H067b_g4/g5`** to pass. Both `H067c` and `H067b_g5` failed, and independent audit proved that rectangular droplet + `T = 5L/4` confounds `margolus_gas` and `free_shift_null` dispersion. |

---

## 2. Provenance, Pre-Registration & Reproducibility Audit

1. **Strict Chronological Chain (Golden Library Rule #1)**:
   - Pre-registration commit `c4e08164b26567818db3508168af1f4cc3409b69` (`experiments/EXP-020/SPECIFICATION.md`, 91 lines): `2026-12-27 12:58:54 UTC`.
   - Code and unit-test commit `b63f55bb34f5ee4e7d5f1437467eb6974acf6d55` (`experiments/EXP-020/run_exp020.py`, `src/emergence/visualize_exp020.py`, `tests/test_exp020.py`): `2026-12-27 13:00:59 UTC`.
   - Primary results in `results/EXP-020/` generated at `2026-12-27 13:01:11–13:01:12 UTC` (`elapsed_seconds = 8.44 s`), strictly after both commits.
   - Zero post-hoc modifications to `SPECIFICATION.md`, `run_exp020.py`, `test_exp020.py`, or any file in `results/EXP-020/`. (The only working-tree diff in tracked files is a 1-line cosmetic `ax.set_ylim(-0.03, 0.56)` in `src/emergence/visualize_exp020.py`.)
2. **Budget & Hygiene**:
   - Runtime: `8.44 s` (budget `<= 180 s`).
   - Output footprint: `1.198 MB` across 6 files in `results/EXP-020/` (budget `<= 15 MB`).
   - Language audit: `0` Cyrillic characters across `SPECIFICATION.md`, `run_exp020.py`, `test_exp020.py`, `check_020.py`, `check_020.json`, `visualize_exp020.py`, and `summary.json`.
   - Unit tests: `pytest -q -p no:cacheprovider tests/test_exp020.py` -> **`4 passed in 3.94s`**.
3. **100% Independent Pure-NumPy Replay (Zero Imports from `run_exp020.py` or `check_020.py`)**:
   - Constructed all 5 LUTs independently from `SPECIFICATION.md` Section 1. All 5 are exact bijections on `{0..15}` with exact inverses `inv[fwd[x]] == x` and `fwd[inv[x]] == x`. Exact array equality confirmed against `summary.json`, against `experiments/EXP-007i/run_exp007i.py` (`critters`, `c4comp_1_1_0_3`, `c4comp_1_0_0_3`), and against `simulations/cellular_automata/reversible_ca.py` (`margolus_critters`, `margolus_gas`, 30 steps on `32x32`).
   - Independently replayed **all 160/160 Part A trials** (`5 rules x 2 sizes x 16 seeds`) from `SeedSequence([2020, 42])`: `0` forward-backward bit errors, `0` backward-forward bit errors, `0` `echo_bits` mismatches against `part_a_echo_trials.csv`, and maximum entropy discrepancy `3.33e-16` bits/site.
   - Independently replayed **all 160/160 Part B trials** (`5 rules x 2 densities x 16 seeds x 49 ticks`): `0` superluminal light-cone violations (`R_max(t) <= t` at all `7,840` tick-trial pairs), `0` mismatches on `mass_t48` or `r_max_t48` against `part_b_otoc_trials.csv`, and `0` violations of `R_theta(t) <= R_max(t) <= t` at every tick for all 5 rules and both densities.
   - Verified `echo_animation_data.json` structure (`L = 64`, `T_fwd = 60`, `flip_site = [32, 32]`, `61` even-tick frames per rule, consistent with `check_020.py` bit-exact verification).

---

## 3. Independent Scientific Findings & Failure Mode Diagnostics

### 3.1 The `margolus_gas` Paradox — Exact Algebraic Theorem Behind `H067b_g5` and `H067c_g9`

Why does `margolus_gas` exhibit rapid microscopic butterfly chaos in uniform equilibrium (`v_B = 0.952` at `p = 0.50`, `M(48) = 2109.6`; `v_B = 1.013` [artifact, see Section 3.2], `alpha = 3.041`, `M(48) = 1065.4` at `p = 0.20`), YET in the 1-bit droplet Loschmidt echo (`L = 96, T = 120`) produces `H_echo = 0.0705` (`mean = 650.1` flipped bits) with **`dS_echo = +0.00078` bits/site** (virtually exact macroscopic droplet reassembly)?

Independent audit uncovered **two exact algebraic conservation mechanisms** of `margolus_gas` (the Margolus-partitioned HPP elastic lattice gas):

1. **Exact Conservation of $2L$ Diagonal Line Momenta**:
   At every even step, the four 2x2 sublattice positions carry fixed diagonal velocities: `(0,0) -> (+1,+1)`, `(1,1) -> (-1,-1)`, `(0,1) -> (+1,-1)`, `(1,0) -> (-1,+1)`. Every non-colliding transition (`k in {0,1,3,4}` and adjacent `k=2`) acts as `rot180` (pure ballistic streaming along diagonals), while the sole interaction (`k=2` diagonal head-on collision `6 <-> 9`) converts `(+1,+1) + (-1,-1) <-> (+1,-1) + (-1,+1)`, which changes net momentum on every diagonal line `r - c = const` and `r + c = const` by `0`. Independent numerical verification on `32x32` over 20 steps confirmed **`max|dp_minus| = 0` and `max|dp_plus| = 0` across all `2L = 64` diagonal lines** (vs `max|dp| = 10` for `critters`).

2. **Exact Cartesian-Envelope Invariant Theorem for Rectangular Droplets**:
   Let $B_0 = I \times J$ be any even-aligned Cartesian rectangle on the $L \times L$ torus (in `EXP-020`, $I = J = [L/4, 3L/4)$). Define the four ballistically translated velocity-channel boxes:
   $$B_{\sigma_x \sigma_y}(t) = (I + \sigma_x t) \times (J + \sigma_y t) \pmod L, \qquad \sigma_x, \sigma_y \in \{+1, -1\}.$$
   A head-on collision `9 -> 6` at $(x, y, t)$ requires incoming particles in both $B_{++}(t)$ and $B_{--}(t)$, meaning $x - t \in I$, $x + t \in I$, $y - t \in J$, and $y + t \in J$. This **immediately implies** $(x, y) \in B_{+-}(t) \cap B_{-+}(t)$ as well (and symmetrically for `6 -> 9`). By induction on $t$, the 4-channel support $S(t) = B_{++}(t) \cup B_{--}(t) \cup B_{+-}(t) \cup B_{-+}(t)$ is an **exact invariant** of `margolus_gas`!

   **Direct consequences verified numerically**:
   - **Macroscopic periodic refocusing in forward time**: On `L = 96`, `margolus_gas` forward droplet entropy `dS_fwd(t)` oscillates identically to `free_shift_null`: `+0.4445` (`t = 24`), **`-0.0007` (`t = 48`)**, `+0.4447` (`t = 72`), **`-0.0012` (`t = 96`, with `0` particles outside `B_0`)**, `+0.4453` (`t = 120`), **`-0.0024` (`t = 144`)**. By contrast, `critters`, `c4comp_1_1_0_3`, and `c4comp_1_0_0_3` grow monotonically without refocusing.
   - **100.0% spatial confinement of echo damage**: At `T = 5L/4` (`T = 80` on `L = 64`; `T = 120` on `L = 96`), the center flip site `(L/2, L/2)` is `(even, even)` and maps backward by `(-L/4, -L/4)` to `(L/4, L/4) in B_0`. Hence the perturbed state `g_fwd_pert` STILL lies inside the exact invariant support $S(T)$! Upon rewinding $T$ steps to $t = 0$, $S(0) = B_0$, forcing **every single particle and every single flipped bit back inside `B_0`**:
     - Across **all 16/16 seeds at `(L=64, T=80)`**: `mean diff_tot = 263.6` (`100.0%` inside `B_0`), **`0` particles outside `B_0` on `16/16` seeds**.
     - Across **all 16/16 seeds at `(L=96, T=120)`**: `mean diff_tot = 650.1` (`100.0%` inside `B_0`), **`0` particles outside `B_0` on `16/16` seeds**.
     - Because `rho_in` stays `0.80` (up to `+-1` particle) and `rho_out` stays identically `0.0000`, coarse 4x4 Boltzmann entropy recovers almost completely (`dS_echo = +0.00078` bits/site), even while `~650` microscopic bits are scrambled strictly inside the box!
     - Contrast with `critters` (`seed 0`, `L = 96, T = 120`): `2,269` flipped bits (`1,322` inside, `947` [`41.7%`] spilled outside `B_0`), collapsing `rho_in: 0.7999 -> 0.3893`, `rho_out: 0.0000 -> 0.1370`, `dS_echo = +0.3077`.
   - **Falsification test of the Cartesian-envelope theorem (non-Cartesian shapes on `L = 96`)**:
     - `square_L/2` (`I x J`): `out_of_mask(t=96) = 0`, `echo out_of_mask(T=120) = 0`, `dS_echo = -0.0015`.
     - `small_sq_L/4` (`I x J`): `out_of_mask(t=96) = 0`, `dS(96) = -0.0004`.
     - `disk_r24` (non-Cartesian): `out_of_mask(t=96) = 112`, `echo out_of_mask(T=120) = 104`, `dS_echo = +0.0219`.
     - `diamond_r30` (non-Cartesian in `(x, y)`): `out_of_mask(t=96) = 177`, `echo out_of_mask(T=120) = 140`, `dS_echo = +0.0277`.
     - `L_shape` (non-Cartesian): `out_of_mask(t=96) = 85`, `echo out_of_mask(T=120) = 52`, `dS_echo = +0.0206`.
     Even for non-Cartesian droplets, `margolus_gas` `dS_echo` (`~0.02–0.03`) remains `>10x` smaller than `critters` (`~0.30`) because the `2L` diagonal line-momentum invariants still severely restrict macroscopic transport — proving a genuine separation between **microscopic butterfly chaos** and **macroscopic hydrodynamic mixing**.

### 3.2 Why `margolus_gas` Reported `v_B = 1.013 > 1.00` at `p = 0.20` (Strictly Causal Delayed-Onset OLS Artifact)

Independent verification confirmed **zero causality violations**: for `margolus_gas` at BOTH `p = 0.50` and `p = 0.20`, `R_theta(t) <= R_max(t) <= t` holds at **every single tick** `t in [0, 48]` (`max(R_theta(t) - t) = 0.000`, `max(R_theta(t) - R_max(t)) = 0.000`).

The apparent slope `v_B = 1.0130` (`95% CI [0.9353, 1.0899]`) at `p = 0.20` is a **finite-time delayed-onset OLS slope artifact**:
- At `t = 12`, `R_max(12) = 12`, yet `R_theta(12) = 3.0` (`t - R_theta = 9.0` lag) because in dilute `p = 0.20` gas, the outer shells of size `8r` have sparse collisions and have not yet crossed `theta = 0.05` (`mean_mass(12) = 17.5`).
- Between `t = 16` (`R_theta = 7.0`, lag `9.0`) and `t = 20` (`R_theta = 13.0`, lag `7.0`), the collisional cascade fills the interior of the ballistic cone (`v_front = 1.0000`), reducing the lag `t - R_theta(t)` from `9.0` to `7.0–8.0`.
- An unconstrained OLS fit over `t in [12, 48]` yields `R_theta(t) ≈ 1.0130 t - 8.55` (`R^2 = 0.9967`) because the catch-up of `2` lattice units over `36` ticks adds `~+0.013` above the true causal ceiling `1.000`.
- Over the asymptotic late window `t in [30, 48]`, the slope settles to **`v_B = 1.0000` (`intercept = -8.00`, `R^2 = 1.0000`)**, with `R_theta(48) = 40.0 < 48` strictly inside the light cone!
- Similarly, `margolus_gas` `alpha = 3.041` (`p = 0.20`) and `2.882` (`p = 0.50`) reflect rapid interior filling of an already-ballistic (`R_max(t) = t`) cone (`t^3` transient before local saturation `D -> 1/2` forces asymptotic `t^2`).

### 3.3 Why `critters` Reported `alpha = 2.278 > 2.25` at `p = 0.50` (Finite-Time Delayed-Onset Quadratic Transient)

`critters` at `p = 0.50` gave `alpha = 2.2781` on `t in [12, 48]`, exceeding the pre-registered `H067b_g5` upper bound `2.25` by `+0.0281`. Independent diagnostics prove this is a pure **delayed-onset quadratic transient**:
- Fitting `sqrt(M(t))` linearly against `t` over `t in [12, 48]` gives:
  $$\sqrt{M(t)} = 1.2753 \, (t - 3.141), \qquad R^2 = 0.999710.$$
- For any exact quadratic cone with onset delay $t_0 > 0$, $M(t) = A (t - t_0)^2$, the instantaneous log-log exponent is $\alpha_{\mathrm{eff}}(t) = \frac{d \ln M}{d \ln t} = \frac{2t}{t - t_0} > 2$ (`2.301` at `t = 24`, `2.140` at `t = 48`).
- Shifting the fit window later monotonically lowers `alpha`: `[12,48]: 2.2781` -> `[20,48]: 2.2602` -> `[28,48]: 2.2437` -> `[36,48]: 2.2140`.
- An independent extended probe at `L = 192, T = 80` (`8` fresh seeds, still strictly boundary-free since `80 < 96`) confirms decay toward `2.0`: `[40,80]: alpha = 2.1265`, `[50,80]: alpha = 2.1049`.
- Crucially, even if `alpha` had been `<= 2.25`, **`H067b_g5` still decisively failed its `5x` mass-ratio clause** (`3309.5 / 2109.6 = 1.569x < 5.0x`). Thus `H067b` is unambiguously `[REFUTED]`.

### 3.4 Independent Verification of `H067b_g6` (`r2d = 0 -> 1` Single-Bit Scattering Contrast)

`c4comp_1_1_0_3` (`r2d = 1`) and `c4comp_1_0_0_3` (`r2d = 0`) are identical on `14/16` LUT entries and differ ONLY on the two diagonal 2-body entries (`LUT[6]: 6 -> 9`, `LUT[9]: 9 -> 6`). Independent verification confirms the prospective discovery (`H067b_g6 = PASS`) with massive separation and non-overlapping 95% CIs across every regime:
- **Dilute `p = 0.20` (pre-registered `g6`)**:
  - `M(48)`: `504.75 [428.11, 585.02]` (`r2d = 0`) -> **`1063.75 [977.49, 1136.63]` (`r2d = 1`)**, a **`2.107x`** boost (independent 10,000-resample bootstrap: `P(r2d=1 > r2d=0) = 1.0000`).
  - `v_B`: `0.5699 [0.5318, 0.5932]` (`r2d = 0`) -> **`0.7347 [0.7079, 0.7468]` (`r2d = 1`)**, a **`1.289x`** boost; both strictly satisfy `v_B <= 1.00`.
- **Dense `p = 0.50` (corroborating)**:
  - `M(48)`: `788.50 [670.75, 908.64]` -> **`2387.00 [2261.37, 2499.88]`** (`3.027x`, `P = 1.0000`).
  - `v_B`: `0.5455 [0.5216, 0.5813]` -> **`0.8210 [0.8084, 0.8395]`** (`1.505x`).
- **Droplet Loschmidt Echo (Part A corroborating)**:
  - `L = 96, T = 120`: `H_echo` rises `0.2607 -> 0.2955` and `dS_echo` rises `+0.3559 -> +0.4067` bits/site.

### 3.5 `free_shift_null` Exact Period-`L` Revival & `T = 5L/4` Phase Caveat

Independent verification confirms that `free_shift_null` rigidly translates each of the four `(r mod 2, c mod 2)` sublattices by `(+-t, +-t) mod L`. Consequently:
- At `t = L/2` (`32` on `L = 64`; `48` on `L = 96`), all four sublattices shift by `(L/2, L/2)` and refocus into a single shifted square droplet (`dS_+(L/2) = 0.0000`).
- At `t = L` (`64` on `L = 64`; `96` on `L = 96`), every bit returns to its exact initial coordinate (`g(L) == g(0)` identically, `dS_+(L) = 0.0000`).
- The chosen evaluation horizon `T = 5L/4` (`80 mod 64 = 16 = L/4`; `120 mod 96 = 24 = L/4`) sits at the **exact phase of maximal 4-quadrant separation** (`dS_+ = +0.445`), where the four shifted copies tile the torus without overlap.
- This caveat must be stated honestly whenever citing `H067c_g7`: `free_shift_null`'s forward entropy growth is strictly periodic dispersion on a finite torus (`dS_+(kL/2) = 0`), NOT sustained thermalization, and the exact same periodic macroscopic revival occurs for `margolus_gas` on any rectangular droplet!

---

## 4. Binding Stage 4 `TIME` Decision & Constructive Path Forward

**Binding Decision**: **VETO promoting Stage 4 `TIME` from `1/4` to `2/4`.** Stage 4 `TIME` remains at **`1/4`** (`12/28` overall).

**Rationale**:
1. `SPECIFICATION.md` Section 4 explicitly pre-registered passing **`H067a` AND `H067c` AND `H067b_g4/g5`** as the promotion criterion for `TIME: 1/4 -> 2/4`. Both `H067c` (`g9`: `rho_S = 0.30 < 0.80`) and `H067b_g5` (`alpha = 2.278 > 2.25` and `1.57x < 5.0x`) failed. Granting stage credit despite failing two pre-registered promotion prerequisites would violate Golden Library Rule #2.
2. Beyond procedural discipline, the failures revealed a real methodological confound: the rectangular `L/2 x L/2` droplet evaluated solely at `T = 5L/4` sits at a maximal-separation phase of exact periodic macroscopic revival for BOTH `free_shift_null` and `margolus_gas`, and forces 100.0% of `margolus_gas` echo damage back inside the initial droplet box.

**What `EXP-020` Legitimately Establishes (Preserved on Record)**:
- `H067a` **`[OBSERVED]`**: Exact bit-reversibility (`0/320` round-trip errors), strict discrete light cones (`0/7,840` violations), and $T$-symmetric droplet entropy growth across 5 bijective rules (with periodic-refocusing caveat documented for `margolus_gas` and `free_shift_null`).
- `H067b_g6` **`[OBSERVED]`**: Turning on the single diagonal 2-body scattering bit `r2d = 0 -> 1` in chiral open-photon Margolus rules increases dilute butterfly damage mass by `2.11x` (`3.03x` at `p = 0.50`) and butterfly velocity by `1.29x` (`1.51x` at `p = 0.50`).
- **New Negative-Result / Structural Insight**: Microscopic OTOC butterfly chaos (`v_B ~ 1`, large `M(t)`) is **necessary but NOT sufficient** for macroscopic Loschmidt-echo irreversibility (`dS_echo >> 0`), because extensive conservation laws (`2L` diagonal line momenta + exact Cartesian-envelope invariance in `margolus_gas`) can trap rapid microscopic scrambling inside a reversible macroscopic envelope.

**Exact Requirements for a Prospective Follow-Up (`EXP-020b`) to Earn `TIME: 1/4 -> 2/4` (Hard-Capped at `2/4` on Supplied Lattices)**:
1. Replace the square `L/2 x L/2` droplet with a **non-Cartesian initial macrostate** (e.g., an off-center circular disk or asymmetric multi-scale patch) and sample forward/backward entropy across a **multi-time window spanning `t in [0, 2L]`** so sustained irreversible plateauing is cleanly separated from periodic revival (`dS(kL/2) -> 0`).
2. Test the **explicitly predicted decoupling** between microscopic butterfly spreading (`v_B`, `M(t)`) and macroscopic echo irreversibility (`dS_echo`, out-of-support leakage, and breaking of the `2L` diagonal line-momentum invariants) as a prospective hypothesis rather than assuming naive rank monotonicity (`g9`).
3. Measure `v_B` and `alpha` on a larger boundary-free lattice (`L = 192, T = 80`) using an asymptotic window (`t in [32, 80]`) or explicit delayed-onset quadratic fit `sqrt(M(t)) = c(t - t0)` so finite-time transients do not push `v_B > 1` or `alpha > 2.25`.
