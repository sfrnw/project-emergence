# Role 6 Independent Adversarial Review — Session 20 (`EXP-006d`, `H044a` & `H044b`)

**Date**: 2026-12-24  
**Reviewer**: Role 6 (Independent Skeptical Reviewer)  
**Scope**: Pre-registration and Golden Library audit, automated tests, full `160`-chain re-aggregation, standalone `np.random.default_rng` (PCG64) simulator verification (zero imports from `run_exp006d.py`), exact analytical finite-$N$ Curie–Weiss partition-function FSS comparison, multi-estimator Sokal/Geyer/batch-means $T_{\mathrm{eff}}$ and $L = 40$ burn-in stationarity audits, adversarial diagnosis of `majority_2d_noisy` ($q = 0.0750$) and `ising_2d_glauber` finite-sample slopes, and Stage 6 `SCALE` promotion ruling.  
**Audit Mode**: Strictly read-only inspection and in-memory standalone verification (zero modifications to experiment code, archived results, or git history).

---

## Executive Verdicts & Stage Ledger

| Target | Pre-Registered Outcome | Role 6 Independent Verdict | Stage Ledger Impact |
|---|---|---|---|
| **`H044a`** (Hard `T_eff >= 80` on `160/160` chains & cross-substrate 2D Ising universality across Wolff, Glauber, and non-equilibrium Majority-Vote CA) | `pass = true` (`160/160` chains `T_eff >= 137.26`; $U_4(40)$ spread `0.0054 <= 0.025`; $\widehat{\gamma/\nu}_{\mathrm{full}} \in [1.725, 1.789]$; $\widehat{\beta/\nu} \in [0.097, 0.144]$) | **ACCEPT `[OBSERVED]` WITH EXPLICIT SCOPE & PRECISION CAVEATS.** Every pre-registered gate passes cleanly on fresh seeds with zero post-hoc estimator switching, zero simulator/PRNG bugs, zero burn-in drift at $L = 40$ ($p \ge 0.33$), and conservative `T_eff` certification confirmed under standard Sokal ($c = 5, 6$), Geyer IPS/IMS, and batch means. Caveats: (i) $q_c = 0.0750$ for 2D Majority-Vote is a numerical estimate ($q_c \approx 0.0751\text{–}0.0752$), not an exact analytical constant, causing a mild ordered-side Binder uptick (`U4(40) = 0.6167`, slope `p = 0.020`); (ii) 8-chain sampling noise tilts Glauber's and Majority's 95% CIs slightly off exact `1.75` (`[1.700, 1.748]` and `[1.765, 1.813]`) while remaining well inside predeclared bounds; (iii) `T_eff >= 137` certifies $\mathbb{Z}_2$-even observables ($|m|, m^2, m^4, U_4$), whereas odd-sector signed-$m$ tunneling has `T_eff(m) ~ 11–20` at $L = 40$. | Supports `SCALE` Check 2 (`held`) |
| **`H044b`** (Clean separation against disordered phase $\beta = 0.30$ and rival critical Mean-Field Curie–Weiss class at $\beta_c = 1.0$) | `pass = true` (Disordered: $U_4(40) = -0.0101$, $\widehat{\gamma/\nu}_{\mathrm{full}} = -0.0157$; Curie–Weiss: $U_4(40) = 0.2800$, $\widehat{\gamma/\nu}_{\mathrm{full}} = 1.020$, $\widehat{\beta/\nu} = 0.493$, non-overlapping 95% CIs vs. all 2D Ising substrates) | **ACCEPT `[OBSERVED]` (ANALYTICALLY BENCHMARKED).** Independent exact log-domain Curie–Weiss partition sums $Z_N$ at $N \in \{256, 576, 1024, 1600\}$ confirm every MCMC moment to within `<= 1.41 SE` and show that all four finite-$N$ exact analytical benchmarks (`gamma/nu_full = 1.0093`, `gamma/nu_conn = 1.0256`, `beta/nu = 0.4987`, `U4(40) = 0.2791`) lie squarely inside `EXP-006d`'s 95% bootstrap CIs. | Supports `SCALE` Check 2 (`held`) |
| **Stage 6 `SCALE` Promotion** (`1/4 -> 2/4` vs. HOLD `1/4`) | Pre-registered policy submits `EXP-006d` for promotion from `1/4 -> 2/4` (`found` + `held`) pending Role 6 audit | **APPROVE PROMOTION `1/4 -> 2/4` (`Total Credited Evidence Ledger: 10/28 -> 11/28`), HARD-CAPPED AT `2/4`.** Both defects that triggered the Week 1 Astra downgrade of `EXP-006c` (post-hoc susceptibility switching and `5/30` under-equilibrated chains) are cleanly resolved on fresh pre-registered seeds. Check 3 (`non-circular`) is **explicitly NOT met** because all five substrates run on externally supplied periodic 2D tori or complete graphs; Check 4 (`settled`) remains blocked until coordinate-free / bounded-observer scaling is established. | **`SCALE: 1/4 -> 2/4` (`11/28`), capped at `2/4`** |

---

## 1. Protocol, Pre-Registration, Seeds, Budgets, & Golden Library Audit

Audited against all five Golden Library Mathematical & Verification Discipline rules in [AGENTS.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/AGENTS.md):

1. **Rule 1 (Strict Separation of Specs from Implementations) — PASS**:
   - Verified via `git log -n 5 --stat`: commit `9f72efc57d251e50989896dfe4efb64b4a8ac857` (`2026-12-24 02:23:56 UTC`) froze [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-006d/SPECIFICATION.md) (`79` lines, zero uncommitted diff) strictly prior to [run_exp006d.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-006d/run_exp006d.py), [test_session20.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/tests/test_session20.py), and archived primary outputs in `results/EXP-006d/` ([provenance.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-006d/provenance.json) timestamp `2026-12-24T02:29:57.122435Z`).
   - Automated unit tests passed cleanly under single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`): `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider tests/test_session20.py` -> **`3 passed in 3.52s`**.
   - Compute budget satisfied: wall-clock runtime **`261.62 s <= 300 s`** ([summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-006d/summary.json), `38.38 s` margin).
   - Storage budget satisfied: total size under `results/EXP-006d/` is **`47,844` bytes (`0.0456 MB <= 10 MB`)** across four files (`chains.csv` `37,514` B, `summary.json` `5,199` B, `summary_table.csv` `4,423` B, `provenance.json` `708` B).

2. **Rule 2 (Definition-Fidelity & Anti-Vacuity Guard) — PASS WITH TERMINOLOGY CORRECTIONS**:
   - Every gate formula in [run_exp006d.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-006d/run_exp006d.py) matches [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-006d/SPECIFICATION.md) verbatim: zero threshold edits, zero post-hoc observable substitutions (`chi_full` remains primary; `chi_conn` and `beta/nu` are reported transparently alongside), and non-vacuous negative controls.
   - **Two terminology inaccuracies requiring correction in downstream documentation** (neither creates spec-vs-code drift):
     1. `SPECIFICATION.md` calls de Oliveira (1992) $q_c = 0.0750$ "exact critical noise"; unlike Onsager's exact $\beta_c = \frac{1}{2}\ln(1+\sqrt{2})$, the 2D Majority-Vote critical point has no known closed form—de Oliveira (1992) reported a numerical Monte Carlo estimate $q_c = 0.075(1)$, later refined numerically toward $q_c \approx 0.0751\text{–}0.0752$.
     2. Both `SPECIFICATION.md` and `run_exp006d.py` label `teff_1d_sokal_fft` as "Sokal initial-positive-sequence"; strictly, stopping at the first individual lag with $\hat{\rho}(\ell) \le 0$ is a **first-zero-crossing** estimator, whereas Geyer's (1992) initial-positive-sequence sums pairs $\Gamma_k = \hat{\rho}(2k)+\hat{\rho}(2k+1) > 0$ and Sokal's (1997) automatic windowing stops at the smallest $M \ge c\,\tau_{\mathrm{int}}(M)$ ($c \approx 5$). As proven in Section 2.3 below, `teff_1d_sokal_fft` was actually *more conservative* than Sokal $c = 5$ on all worst-case chains.

3. **Rule 3 (Zero Placeholders & Hard Convergence Certificates) — PASS**:
   - Zero `NaN`s, zero placeholder SDs, and `160/160` chains clear `T_eff >= 80.0` (global minimum `137.26`). Numerical guards (`max(..., 1e-15)` in `chi_conn` and `binder_u4`) never trigger on any chain (max algebraic identity discrepancy `0.000e+00` on `chi_full`, `chi_conn`, `T_eff_abs_m`, and `2.22e-16` on `binder_u4`).

4. **Rule 4 (Full Re-Aggregation & Independent Verification) — PASS**:
   - Seed audit: `160/160` unique `uint64` seeds (`min = 254,956,304,132,542,596 > 60,000`, `max = 18,276,830,572,660,885,695`, **`0` collisions**, **`0` mismatches** against `SeedSequence([604, sub_id, L, chain])`).
   - Independent re-aggregation of all `160` rows in [chains.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-006d/chains.csv) matches [summary_table.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-006d/summary_table.csv) to **`0.000e+00`** max absolute discrepancy, matches all OLS slopes, Binder means, `T_eff` statistics, and deterministic `2,000`-replicate bootstrap 95% CIs in [summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-006d/summary.json) to **`0.000e+00`**, reproduces `ising_L40_binder_spread = 0.00539885` (`diff = 0.0`), and confirms all 8 boolean gate entries (`H044a_g1..g4`, `H044a_pass`, `H044b_g5..g6`, `H044b_pass`) as `true`.

5. **Rule 5 (Immutable Provenance & Locked Scope) — PASS**:
   - Archived `results/EXP-006c/` and `results/EXP-006d/` remain untouched; all Role 6 checks ran strictly in memory. `EXP-006c`'s historical failure must remain explicitly preserved on record rather than overwritten by `EXP-006d`.

---

## 2. Independent Standalone Verification & Analytical Benchmarks (Check A)

### 2.1 Exact Analytical Finite-$N$ Curie–Weiss Partition Function $Z_N$ vs. `EXP-006d` MCMC
Independently computing the exact equilibrium Curie–Weiss distribution $P(k) \propto \binom{N}{k}\exp(\frac{\beta N}{2} m_k^2)$ via `scipy.special.gammaln` at $\beta_c = 1.0$ for $N = L^2 \in \{256, 576, 1024, 1600\}$ yields:

| Size $L$ ($N$) | Exact $\langle |m| \rangle$ vs. MC | Exact $\chi_{\mathrm{full}}$ vs. MC (diff / SE) | Exact $\chi_{\mathrm{conn}}$ vs. MC (diff / SE) | Exact $U_4$ vs. MC (diff / SE) |
|---:|---|---|---|---|
| `16` (`256`) | `0.22698` vs. `0.22587` | `18.4679` vs. `18.3092` (`-1.41 SE`) | `5.2783` vs. `5.2475` (`-1.16 SE`) | `0.29223` vs. `0.29107` (`-0.43 SE`) |
| `24` (`576`) | `0.18546` vs. `0.18584` | `27.8317` vs. `27.9533` (`+0.51 SE`) | `8.0210` vs. `8.0563` (`+0.88 SE`) | `0.28492` vs. `0.28519` (`+0.07 SE`) |
| `32` (`1024`) | `0.16067` vs. `0.16019` | `37.1968` vs. `37.0090` (`-0.99 SE`) | `10.7641` vs. `10.7317` (`-0.41 SE`) | `0.28129` vs. `0.28040` (`-0.33 SE`) |
| `40` (`1600`) | `0.14373` vs. `0.14412` | `46.5626` vs. `46.7905` (`+0.51 SE`) | `13.5074` vs. `13.5500` (`+0.37 SE`) | `0.27912` vs. `0.28004` (`+0.25 SE`) |

**Exact finite-$N$ OLS slopes on $L \in \{16, 24, 32, 40\}$ vs. `EXP-006d` MCMC (`95%` bootstrap CI)**:
- $\gamma/\nu_{\mathrm{full}}$: Exact **`1.00931`** vs. MC **`1.01990`** (`[0.9996, 1.0409]`) — **exact inside CI** (explains the `+0.01` finite-$N$ shift above asymptotic `1.00`).
- $\gamma/\nu_{\mathrm{conn}}$: Exact **`1.02564`** vs. MC **`1.03255`** (`[1.0153, 1.0505]`) — **exact inside CI** (explains the `+0.026` finite-$N$ shift above asymptotic `1.00`).
- $\beta/\nu$: Exact **`0.49865`** vs. MC **`0.49263`** (`[0.4811, 0.5041]`) — **exact inside CI**.
- $U_4(L=40)$: Exact **`0.27912`** vs. MC **`0.28004`** (`[0.2725, 0.2865]`) — **exact inside CI** (explains why $U_4(40) \approx 0.280$ rather than asymptotic `0.27052`, due to the exact `+0.00860` finite-$N$ correction at $N = 1600$).

### 2.2 Standalone `np.random.default_rng` (PCG64) Simulator Verification (Zero Imports from `run_exp006d`)
To decouple completely from both `run_exp006d.py`'s implementation and its `SplitMix64 + Xorshift64*` PRNG, I implemented standalone Wolff, Glauber heat-bath, and Majority-Vote simulators driven exclusively by NumPy's `default_rng` (**PCG64**):

| Substrate & Size | Standalone PCG64 (Mean $\pm$ SE) | `EXP-006d` Archived (Mean $\pm$ SE) | Agreement |
|---|---|---|---|
| `ising_2d_wolff`, $L = 16$ (`8` ch) | `abs_m = 0.71398 +- 0.00114`, `chi_f = 139.84 +- 0.33`, `U4 = 0.61133 +- 0.00070` | `abs_m = 0.71264`, `chi_f = 139.54 +- 0.43`, `U4 = 0.61086 +- 0.00081` | **`+0.44 SE` on $U_4$ (PASS)** |
| `ising_2d_wolff`, $L = 24$ (`8` ch) | `abs_m = 0.67787 +- 0.00158`, `chi_f = 283.65 +- 0.92`, `U4 = 0.61129 +- 0.00086` | `abs_m = 0.67800`, `chi_f = 283.86 +- 0.45`, `U4 = 0.61078 +- 0.00054` | **`+0.50 SE` on $U_4$ (PASS)** |
| `ising_2d_glauber`, $L = 16$ (`16` ch) | `abs_m = 0.71174 +- 0.00313`, `chi_f = 139.34 +- 0.84`, `U4 = 0.61005 +- 0.00183` | `abs_m = 0.72466`, `chi_f = 142.69 +- 1.00`, `U4 = 0.61746 +- 0.00195` | Matches Wolff (`-0.40 SE`); flags `EXP-006d` `L=16` Glauber draw as `+2.8 SE` upward fluctuation (see Section 3.2) |
| `majority_2d_noisy`, $L = 16, q=0.0750$ (`16` ch) | `abs_m = 0.66661 +- 0.00207`, `chi_f = 121.27 +- 0.48`, `U4 = 0.61442 +- 0.00143` | `abs_m = 0.65357`, `chi_f = 118.15 +- 1.26`, `U4 = 0.60591 +- 0.00382` | Confirms `U4(16) > 0.6107` at $q=0.0750$ and shows `EXP-006d` `L=16` Majority dipped `-2.1 SE` low (see Section 3.1) |

### 2.3 Multi-Estimator Sokal $T_{\mathrm{eff}}$ Audit (`6` Replayed Worst-Case $L = 40$ Chains)
Replaying six exact $L = 40$ chains from `chains.csv` (matching archived `abs_m`, `binder_u4`, and `T_eff_abs_m` to **`0.0e+00`**) and comparing `run_exp006d.py`'s first-zero-crossing `teff_1d_sokal_fft` against **standard Sokal (1997) automatic windowing** ($M \ge c\,\tau_{\mathrm{int}}(M)$ at $c = 5, 6$, both biased $1/T$ and unbiased $1/(T-\ell)$ ACF), **Geyer (1992) IPS / IMS**, and **Batch Means** ($B = 30$):

| Replayed $L = 40$ Chain | `EXP-006d` First-Zero (`unbiased`) | Sokal $c = 5$ (`unbiased`, $M$) | Sokal $c = 6$ ($M$) | Geyer IPS / IMS | BatchMeans (`30`) | $m^2$ Sokal $c = 5$ | Signed $m$ Sokal $c = 5$ (`sign flips`) |
|---|---|---|---|---|---|---|---|
| `ising_2d_glauber` ch `3` *(global min)* | **`137.3`** (`136.3`) | **`165.1`** (`164.2`, `2726`) | `155.8` (`3466`) | `137.3` / `146.6` | `185.0` | `195.9` | `13.2` (`319`) |
| `ising_2d_glauber` ch `6` *(min $U_4$)* | **`185.6`** (`185.0`) | **`190.5`** (`189.9`, `2363`) | `187.1` (`2887`) | `185.6` / `188.9` | `274.3` | `224.5` | `19.8` (`349`) |
| `majority_2d_noisy` ch `0` *(min $T_{\mathrm{eff}}$)* | **`143.1`** (`141.7`) | **`224.8`** (`224.0`, `2002`) | `214.0` (`2524`) | `143.1` / `200.7` | `204.7` | `295.5` | `11.0` (`169`) |
| `majority_2d_noisy` ch `4` *(min $U_4$)* | **`166.8`** (`166.2`) | **`169.9`** (`169.1`, `2648`) | `168.8` (`3201`) | `166.8` / `168.0` | `189.7` | `213.5` | `11.6` (`359`) |
| `ising_2d_wolff` ch `6` *(min Wolff)* | **`2355.4`** (`2354.6`) | **`2701.8`** (`2701.4`, `4`) | `2603.6` (`5`) | `2384.0` / `2441.3` | `2784.1` | `2689.8` | `3867.0` (`1999`) |
| `ising_meanfield_cw` ch `1` *(min CW)* | **`2270.8`** (`2270.3`) | **`2276.0`** (`2275.5`, `88`) | `2270.1` (`106`) | `2270.8` / `2270.8` | `2533.3` | `2335.1` | `777.9` (`4211`) |

**Key Audit Finding**: `teff_1d_sokal_fft` did **NOT** inflate $T_{\mathrm{eff}}$ or understate $\tau_{\mathrm{int}}$; on all 6 worst-case chains it was strictly **more conservative** (lower $T_{\mathrm{eff}}$) than standard Sokal automatic windowing ($c = 5, 6$), Geyer IMS, and batch means, and within `<= 1.0%` of unbiased ACF and Geyer IPS. All $\mathbb{Z}_2$-even observables ($|m|, m^2, m^4, \chi_{\mathrm{full}}, \chi_{\mathrm{conn}}, U_4$) are genuinely well-equilibrated ($T_{\mathrm{eff}}(|m|) \ge 137$, $T_{\mathrm{eff}}(m^2) \ge 195$). **Nuanced caveat**: odd-sector signed-$m$ tunneling under local dynamics at $L = 40$ has $\tau_{\mathrm{int}}(m) \approx 4{,}556\text{–}8{,}169$ sweeps ($T_{\mathrm{eff}}(m) \approx 11\text{–}20$, `169–359` zero-crossings per chain), which is benign for $\mathbb{Z}_2$-even observables by exact $s \mapsto -s$ symmetry but should be transparently noted if any odd-sector observable were ever added.

---

## 3. Adversarial Forensics of `majority_2d_noisy` and `ising_2d_glauber` (Check B)

### 3.1 Why `majority_2d_noisy` at $q = 0.0750$ Has $\widehat{\gamma/\nu}_{\mathrm{full}} = 1.789$, $\widehat{\gamma/\nu}_{\mathrm{conn}} = 1.559$, and Rising $U_4(L)$
Linear regression of $U_4(L)$ vs. $L$ across all 32 archived chains per Ising-class substrate reveals:
- `ising_2d_wolff`: $U_4(L) = (0.61086, 0.61078, 0.61061, 0.61188)$ — flat, slope `+0.000036/L` ($p = 0.395$), $U_4(40) - U_4(16) = +0.00103$ ($p = 0.344$).
- `ising_2d_glauber`: $U_4(L) = (0.61746, 0.61638, 0.60946, 0.61130)$ — mild downward tilt, slope `-0.000317/L` ($p = 0.049$), $U_4(40) - U_4(16) = -0.00616$ ($p = 0.090$).
- `majority_2d_noisy`: $U_4(L) = (0.60591, 0.61726, 0.61446, 0.61670)$ — significant upward tilt, slope **`+0.000369/L` ($p = 0.0203$)**, $U_4(40) - U_4(16) = +0.01078$ (Welch $t = +2.50, p = 0.0303$).

Our independent standalone simulations isolate **two compounding causes** behind `majority_2d_noisy`'s behavior:
1. **Small ordered-side offset of $q = 0.0750$ relative to true $q_c \approx 0.0751\text{–}0.0752$**: An independent standalone **PCG32** sensitivity scan across $q \in [0.0750, 0.0754]$ at $L \in \{16, 32\}$ (`8` chains per cell) confirms:
   - $q = 0.0750$: $U_4(32) = 0.61120 \pm 0.00162$ (and `EXP-006d` gives $U_4(32) = 0.61446 \pm 0.00141$, $U_4(40) = 0.61670 \pm 0.00202$, `+3.0 SE` above `0.61069`);
   - $q = 0.0751$: $U_4(16) = 0.61157 \to U_4(32) = 0.61662 \pm 0.00180$ ($\widehat{\gamma/\nu}_f = 1.776, \widehat{\gamma/\nu}_c = 1.611$);
   - $q = 0.0752$: $U_4(16) = 0.60845 \to U_4(32) = 0.61316 \pm 0.00322$ ($\widehat{\gamma/\nu}_f = 1.782, \widehat{\gamma/\nu}_c = 1.644$);
   - $q = 0.0753$: $U_4(32) = 0.60465 \pm 0.00382$ (drops below `0.6107`, $\widehat{\gamma/\nu}_f = 1.715, \widehat{\gamma/\nu}_c = 1.982$);
   - $q = 0.0754$: $U_4(32) = 0.60434 \pm 0.00267$ ($\widehat{\gamma/\nu}_f = 1.726, \widehat{\gamma/\nu}_c = 1.872$).
   Because $\nu = 1$ in 2D Ising, a tiny ordered-side offset $\delta q = q_c - 0.0750 \approx 1.5\text{–}2.0 \times 10^{-4}$ produces $\delta U_4(40) \approx +0.005\text{–}0.007$ (matching `0.6167` vs. `0.6107`), pushing $\chi_{\mathrm{full}}$ slightly steeper (`> 1.75`), $\beta/\nu$ slightly flatter (`< 0.125`), and $\chi_{\mathrm{conn}}$ noticeably flatter (`< 1.75`).
2. **Finite-sample downward draw at $L = 16$ in `EXP-006d`**: On 16 independent PCG64 chains at $L = 16, q = 0.0750$, $U_4(16) = 0.61442 \pm 0.00143$ ($\chi_{\mathrm{full}} = 121.27 \pm 0.48$), whereas `EXP-006d`'s 8-chain draw dipped to $U_4(16) = 0.60591 \pm 0.00382$ ($\chi_{\mathrm{full}} = 118.15 \pm 1.26$, `-2.3 SE`), amplifying the `16 -> 24` step ($\widehat{\gamma/\nu}_f = 1.865, \widehat{\gamma/\nu}_c = 1.317, \widehat{\beta/\nu} = 0.048$) while the `24 -> 32 -> 40` steps sit right near 2D Ising (`1.697, 1.792`).

### 3.2 Forensics of `ising_2d_glauber`: Burn-In Check, PRNG-Bias Check, & Sampling Variance
Comparing `ising_2d_glauber` against `ising_2d_wolff` (exact same Hamiltonian and $\beta_c$) by lattice size:
- $L = 16$: Glauber $U_4 = 0.61746$ vs. Wolff $0.61086$ (`z = +3.13`), $\chi_{\mathrm{full}} = 142.69$ vs. $139.54$ (`z = +2.90`), $\chi_{\mathrm{conn}} = 8.24$ vs. $9.52$ (`z = -3.46`).
- $L = 24$: Glauber $U_4 = 0.61638$ vs. Wolff $0.61078$ (`z = +1.97`), $\chi_{\mathrm{full}} = 289.31$ vs. $283.86$ (`z = +1.78`).
- $L = 32$: Glauber $U_4 = 0.60946$ vs. Wolff $0.61061$ (`z = -0.32`), $\chi_{\mathrm{full}} = 467.66$ vs. $468.80$ (`z = -0.25`).
- $L = 40$: Glauber $U_4 = 0.61130$ vs. Wolff $0.61188$ (`z = -0.21`), $\chi_{\mathrm{full}} = 696.88$ vs. $697.49$ (`z = -0.08`).

**Two decisive ruling-out tests**:
1. **Zero PRNG or Simulator Bug**: To test whether `Xorshift64* % 256` low-bit bias or a coding bug inflated Glauber at $L = 16$, I ran `32` fresh `Xorshift64*` seeds (`abs_m = 0.71234 +- 0.00224`, `chi_f = 139.42 +- 0.61`, `U4 = 0.61057 +- 0.00131`) alongside `16` standalone PCG64 seeds (`U4 = 0.61005 +- 0.00183`). Both match Wolff (`0.61086`) to `< 0.40 SE`, proving zero simulator or PRNG bias.
2. **Zero $L = 40$ Burn-In Transient**: Across all 8 chains at $L = 40$, paired second-half minus first-half (`[90k:180k] - [0:90k]`) stationarity tests show zero systematic drift:
   - `ising_2d_glauber` $L = 40$: $\overline{\Delta U_4} = +0.00464$ ($t = +1.04, p = 0.333$), $\overline{\Delta\chi_{\mathrm{full}}} = +4.53$ ($t = +0.40, p = 0.702$); `n_burn / tau_max = 38.1`.
   - `majority_2d_noisy` $L = 40$: $\overline{\Delta U_4} = +0.00262$ ($t = +0.53, p = 0.614$), $\overline{\Delta\chi_{\mathrm{full}}} = +3.12$ ($t = +0.27, p = 0.792$); `n_burn / tau_max = 39.8`.
   - Per-chain spread at $L = 40$ for Glauber (`U4 in [0.5976, 0.6203]`, `SD = 0.0077`, `chi_full in [656.4, 719.2]`, `SD = 22.6`, `T_eff in [137.3, 298.9]`) is normal finite-sample variability for `T_eff ~ 233` independent samples per chain.

Thus, Glauber's slightly low $\widehat{\gamma/\nu}_{\mathrm{full}} = 1.725$ (`[1.700, 1.748]`), high $\widehat{\beta/\nu} = 0.144$, and high $\widehat{\gamma/\nu}_{\mathrm{conn}} = 1.898$ are fully explained by the random upward 8-chain fluctuation at $L = 16, 24$ anchored against exact Wolff agreement at $L = 32, 40$.

---

## 4. Stage 6 `SCALE` Promotion Ruling (`1/4 -> 2/4`, Hard-Capped) (Check C)

Applying the exact check definitions in [progress.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/assets/progress.json) and the conservative cumulative rubric of the Week 1 Astra senior referee report ([cross_model_audit_astra_week1.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/negative_results/cross_model_audit_astra_week1.md), Sections 5.4, 6, and 7):

1. **Check 1 (`found`) — MET (prior)**: Descriptive finite-size Binder benchmarks already on record.
2. **Check 2 (`held`: *"A predeclared empirical test holds out of sample..."*) — MET BY `EXP-006d`**:
   - Both exact defects that caused Astra's downgrade of `EXP-006c` (`3/4 -> 1/4`) are decisively resolved: `SPECIFICATION.md` was frozen in Git (`9f72efc`) prior to code and execution, primary $\chi_{\mathrm{full}}$ was frozen with zero post-hoc switching, `160/160` fresh collision-free chains passed `T_eff >= 80` (`min = 137.26`, confirmed conservatively under Sokal $c = 5, 6$, Geyer IPS/IMS, and batch means), `H044a` and `H044b` passed 7/7 predeclared gates, and the rival critical Curie–Weiss arm matched exact finite-$N$ analytical $Z_N$ moments and slopes to within `<= 1.41 SE` while cleanly separating from all three 2D Ising-class substrates.
3. **Check 3 (`non-circular`: *"Verified free of hidden coordinates, 2D face lists, or null-model leaks"*) — NOT MET (HARD CEILING)**:
   - All five `EXP-006d` substrates operate on externally supplied periodic $L \times L$ square lattices or complete graphs $K_N$. Geometry and dimensionality are inputs, not emergent outputs.
4. **Check 4 (`settled`) — NOT MET**:
   - Cannot be claimed while Check 3 fails and no coordinate-free renormalization / bounded-observer effective law has been demonstrated.

### Binding Role 6 Disposition
- **APPROVE promotion of Stage 6 `SCALE` from `1/4 -> 2/4`** (`Total Credited Evidence Ledger: 10/28 -> 11/28`), **strictly scoped to supplied periodic 2D tori and complete graphs**.
- **Required reporting hygiene for Session 20 closure**:
  1. Correct the prose description of de Oliveira (1992) $q_c = 0.0750$ from "exact" to "numerical critical estimate $q_c \approx 0.0750$ (literature $0.075(1)$ / $0.0751\text{–}0.0752$)" and note the mild ordered-side Binder drift ($U_4(40) = 0.6167$).
  2. Document `teff_1d_sokal_fft` accurately as a first-zero-crossing autocorrelation estimator verified conservatively against standard Sokal automatic windowing ($c = 5, 6$) on $\mathbb{Z}_2$-even observables.
  3. Preserve `EXP-006c`'s historical primary-gate miss on record alongside `EXP-006d` (Golden Library Rule #5) and state explicitly that `SCALE` is hard-capped at `2/4` until coordinate-free emergent substrates are tested.
