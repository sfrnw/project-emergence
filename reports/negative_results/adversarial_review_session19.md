# Role 6 Independent Adversarial Review — Session 19 (`EXP-001f`, `H043a` & `H043b`)

**Date**: 2026-12-24  
**Reviewer**: Role 6 (Independent Skeptical Reviewer)  
**Scope**: Pre-registration and Golden Library audit, automated tests, full `630`-row re-aggregation, standalone pure-NumPy/SciPy kernel replay (`14` trials, zero imports from `run_exp001f.py`), true numeric-order vertex permutation equivariance, diagnostic forensics of both `H043b` negative results, adversarial boundary stress tests, and Stage 1 `METRIC` promotion ruling for `EXP-001f` (`H043a` & `H043b`).  
**Audit Mode**: Strictly read-only inspection and in-memory standalone verification (zero modifications to experiment code, archived results, or git history).

---

## Executive Verdicts & Stage Ledger

| Target | Pre-Registered Outcome | Role 6 Independent Verdict | Stage Ledger Impact |
|---|---|---|---|
| **`H043a`** (Multi-lag global-null FWER across iid, AR(1) $\phi=0.70$, oscillatory AR(2), and Session-13 sticky noisy-HMM nulls) | `pass = true` for both new estimators (`flattop_pw_precision_bonf`: `3/120 = 0.025`, `0/30` noisy HMM; `circular_shift_precision_fwer`: `4/120 = 0.033`, `1/30` noisy HMM) vs. legacy positive-control failure (`30/30 = 1.000`, `54.5` FPs/run on `null_noisy_hmm`) | **ACCEPT `[OBSERVED]` WITH EXPLICIT SCOPE BOUNDS.** Both new estimators pass every pre-registered `H043a` gate and decisively repair the Session 13 lag-1 Bartlett breakdown on `null_noisy_hmm`. Scope must be explicitly restricted to: (i) for `flattop_pw_precision_bonf`, stationary global nulls whose autocorrelation tail exceeds the Politis–White threshold $c_T = 2\sqrt{\ln(T)/T}$ (Check D2 breaks FWER to `60–80%` on sub-$c_T$ heavy-noise sticky-tail HMMs); (ii) for `circular_shift_precision_fwer`, global-null calibration only (breaks on coupled graphs under shift collisions). | **`METRIC` remains `3/4`** |
| **`H043b`** (Simultaneous disconnected exact partitioning, connected $\beta = 0.30$ Wolff Ising recovery, and connected sticky noisy-HMM 2D Gaussian MRF recovery) | `pass = false` (`0/2` new estimators pass the full conjunction; `flattop_pw_precision_bonf` passes disconnected + connected Ising but fails `connected_gauss_hmm_2d` at `F1 = 0.0024`; `circular_shift_precision_fwer` fails all three structural blocks) | **CLEANLY `[REFUTED]`** on the pre-registered conjunction, with **two distinct, causally proved failure mechanisms**: (1) on `connected_gauss_hmm_2d`, an **information-theoretic $T_{\mathrm{eff}}$ power barrier** ($r_X^{(1)} = 0.1483 < r_{\min} = 0.3111$ at $T = 4000, \mathrm{VIF} = 16.90$) that `flattop_pw_precision_bonf` cleanly overcomes once $T$ clears the threshold (`F1 = 0.9919`, `0` FPs at `T = 30,000`); (2) in `circular_shift_precision_fwer`, **birthday-paradox shift-collision contamination** ($\tau_u = \tau_v$ injecting unconditioned marginal correlations `0.23–0.47` into the upper 5% max-stat tail, driving `q_crit = 0.3044` and `recall = 0.000` on `disjoint_4x_grid4x4`). **Verified surviving strength**: `flattop_pw_precision_bonf` achieves `30/30` exact disconnected vertex partitions (`0` cross-component bridges, `F1 = 0.9995–1.0000`) and `F1 = 0.9995–1.0000` (`1/45` strong FWER, $\rho_S = 0.9984\text{–}1.0000$) on all three $\beta = 0.30$ connected Ising topologies. | **`METRIC` remains `3/4`** |
| **Stage 1 `METRIC` Promotion** (`3/4` vs. `4/4`) | Pre-registered policy withholds promotion pending Role 6 audit and Week 1 Astra rubric check | **HOLD AT `3/4` (`Total Credited Evidence Ledger = 10/28`).** Under the conservative Week 1 Astra rubric (`check 4 = "settled"`, Section 6), `METRIC` cannot promote to `4/4`: `H043b` is `[REFUTED]`, `flattop_pw_precision_bonf` exhibits both a sub-$c_T$ sticky-tail FWER break (`12/20–16/20`) and supercritical $\beta = 0.55$ 2-hop linear-precision leakage (`6/10`), `circular_shift_precision_fwer` fails on coupled graphs, and inverse conditional-independence recovery on equilibrium spin/Gaussian trajectories does not settle a universal labeled-agent metric or coordinate-free emergent geometry. | **No stage promotion (`10/28`)** |

---

## 1. Protocol, Pre-Registration, Budgets, & Golden Library Audit

Audited against all five Golden Library Mathematical & Verification Discipline rules in [AGENTS.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/AGENTS.md):

1. **Rule 1 (Strict Separation of Specs from Implementations) — PASS**:
   - Verified via `git log -n 5 --stat`: commit `df99cd3337935cc2c75e794d21b43192deb6e1f2` (`2026-12-24 02:02:49 UTC`) froze [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-001f/SPECIFICATION.md) (`89` lines) strictly prior to [run_exp001f.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-001f/run_exp001f.py), [test_session19.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/tests/test_session19.py), and all archived primary outputs in `results/EXP-001f/` (provenance timestamp `2026-12-24T02:09:29.963256Z` in [provenance.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-001f/provenance.json)).
   - Automated unit tests executed cleanly under single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`): `.\.venv\Scripts\python.exe -m pytest -q tests\test_session19.py` -> **`3 passed in 4.60s`** (exit code `0`).
   - Compute budget satisfied: wall-clock runtime **`291.70 s <= 300 s`** ([summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-001f/summary.json)), leaving a tight `8.30 s` margin.
   - Storage budget satisfied: total size under `results/EXP-001f/` is **`94,233` bytes (`0.0899 MB <= 10 MB`)** across four files (`trials.csv` `86,104` B, `summary_table.csv` `4,806` B, `summary.json` `2,606` B, `provenance.json` `717` B).

2. **Rule 2 (Definition-Fidelity & Anti-Vacuity Guard) — PASS WITH MINOR IMPLEMENTATION NOTES**:
   - All estimator formulas (ridge $\lambda = 10^{-4}$, $L_{\max} = \lfloor T/10 \rfloor = 400$, $c_T = 2\sqrt{\ln(T)/T} = 0.09107$, $K_T = 5$, trapezoidal flat-top weights, pairwise $M_{ij} = \min(\max(M_i, M_j), L_{\max})$, Westfall–Young `190th` of `199` order statistic) and all pre-registered `H043a`/`H043b` pass/fail gates in [run_exp001f.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-001f/run_exp001f.py) match [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-001f/SPECIFICATION.md) strictly without moving goalposts.
   - `evaluate_graph_recovery` properly checks exact `frozenset` vertex-partition equality (`true_parts == hat_parts`), closing the Session 13 component-count-only shortcut.
   - Minor implementation notes (non-material to verdicts): (a) `bartlett_lag1_legacy` estimates lag-1 autocorrelation with the unbiased `1/(T-1)` divisor (`np.mean(Xs[:-1] * Xs[1:])`), whereas `flattop_pw_precision_bonf` uses the biased `1/T` divisor (`sample_acf_fft`); (b) `circular_shift_precision_fwer` is permutation-equivariant only in distribution (not deterministically for fixed `perm_seed`, because `all_shifts` are indexed by column position), consistent with the spec restricting the deterministic equivariance requirement to `flattop_pw_precision_bonf`.

3. **Rule 3 (Zero Placeholders & Hard Convergence) — PASS**: Direct matrix inversions (`ridge = 1e-4`) and FFT/loop computations contain no silent fallbacks or placeholder metrics; `geodesic_spearman` is properly `NaN` on edgeless/disconnected regimes and `mean_vif` is `NaN` for the nonparametric circular-shift estimator.

4. **Rule 4 (Independent Re-Aggregation, Kernel Replay, & Equivariance) — PASS**:
   - Independent re-aggregation of all **`630` rows** (`210` trials $\times$ `3` estimators) in [trials.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-001f/trials.csv) matches [summary_table.csv](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-001f/summary_table.csv) to **`0.000e+00`** max absolute discrepancy and [summary.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/results/EXP-001f/summary.json) to **`0.000e+00`** max absolute discrepancy.
   - Seed schedule `SeedSequence([106, regime_id, n, seed, slot])` independently verified: **`630` distinct seeds** (`min = 13,880,211 > 60,000`, `max = 4,293,228,312`, `0` collisions, disjoint from Session 13's prefix `105`).

5. **Rule 5 (Immutable Provenance & Locked Scope) — PASS**: All exploratory sensitivity checks and stress tests below were executed strictly in memory; archived `results/EXP-001f/` files and `SPECIFICATION.md` remain completely unmodified.

### Independently Verified Primary Results Summary (`630` rows)

| Regime (`n_runs`) | Exact Null VIF | `bartlett_lag1_legacy` FWER (`FP`, `F1`, `VIF`) | `flattop_pw_precision_bonf` FWER (`FP`, `F1`, `VIF`, `BW`) | `circular_shift_precision_fwer` FWER (`FP`, `F1`, `q_crit`) |
|---|---:|---|---|---|
| `null_iid` (`30`) | `1.000` | `1/30` `.033` (`0.03`, `.967`, `1.00`) | `1/30` `.033` (`0.03`, `.967`, `1.00`, `0.0`) | `1/30` `.033` (`0.03`, `.967`, `.0674`) |
| `null_ar1_phi70` (`30`) | `2.922` | `2/30` `.067` (`0.07`, `.933`, `2.92`) | `2/30` `.067` (`0.07`, `.933`, `2.91`, `12.6`) | `2/30` `.067` (`0.07`, `.933`, `.1136`) |
| `null_ar2_osc` (`30`) | `2.940` | `0/30` `.000` (`0.00`, `1.00`, `3.24`) | `0/30` `.000` (`0.00`, `1.00`, `2.93`, `19.8`) | `0/30` `.000` (`0.00`, `1.00`, `.1148`) |
| `null_noisy_hmm` (`30`) | `7.286` | **`30/30` `1.000`** (`54.5`, `.000`, `1.27`) | **`0/30` `.000`** (`0.00`, `1.00`, `6.72`, `142.0`) | **`1/30` `.033`** (`0.03`, `.967`, `.1433`) |
| **Pooled Global Null (`120`)** | — | **`33/120` `.275` (`H043a FAIL`)** | **`3/120` `.025` (`H043a PASS`)** | **`4/120` `.033` (`H043a PASS`)** |
| `disjoint_2x_grid4x4` (`15`) | — | `1/15` `.067` (`0.07`, `.9995`, `15/15` part) | `1/15` `.067` (`0.07`, `.9995`, `1.00`, `0.0`; `15/15` part) | `0/15` `.000` (`rec=.369`, `.409`, `.2059`; `5/15` part) |
| `disjoint_4x_grid4x4` (`15`) | — | `0/15` `.000` (`0.00`, `1.000`, `15/15` part) | `0/15` `.000` (`0.00`, `1.000`, `1.00`, `0.0`; `15/15` part) | **`0/15` `.000` (`rec=.000`, `.000`, `.3044`; `0/15` part)** |
| `connected_ising_2d` (`15`) | — | `0/15` `.000` (`0.00`, `1.000`, $\rho_S=1.00$) | `0/15` `.000` (`0.00`, `1.000`, `1.00`, `0.01`, $\rho_S=1.00$) | `0/15` `.000` (`rec=.924`, `.929`, `.1624`, $\rho_S=.930$) |
| `connected_ising_tree` (`15`) | — | `1/15` `.067` (`0.07`, `.9995`, $\rho_S=.998$) | `1/15` `.067` (`0.07`, `.9995`, `1.03`, `1.50`, $\rho_S=.998$) | `1/15` `.067` (`rec=1.00`, `.9995`, `.0733`, $\rho_S=.998$) |
| `connected_ising_regular4` (`15`) | — | `0/15` `.000` (`0.00`, `1.000`, $\rho_S=1.00$) | `0/15` `.000` (`0.00`, `1.000`, `1.00`, `0.00`, $\rho_S=1.00$) | `0/15` `.000` (`rec=.940`, `.947`, `.1715`, $\rho_S=.997$) |
| `connected_gauss_hmm_2d` (`15`) | `16.897` | `15/15` `1.000` (`22.0`, `.573`, `4.25`) | **`0/15` `.000` (`rec=.001`, `.0024`, `16.15`, `116.5`)** | **`1/15` `.067` (`rec=.030`, `.0585`, `.2459`)** |

*(Note on `null_ar2_osc`: exact Yule–Walker autocorrelation gives $\rho(1) = 1.2 / 1.65 = 0.7273$ and exact long-run $\mathrm{VIF} = 1 + 2\sum_{\ell=1}^\infty \rho(\ell)^2 = 2.9395$; `flattop_pw_precision_bonf` tracks this accurately at `2.929`, whereas lag-1 Bartlett overestimates it at `3.242` vs. theoretical `(1 + 0.7273^2)/(1 - 0.7273^2) = 3.246` because it ignores the negative oscillatory lags.)*

---

## 2. Independent Verification — Checks A & B

### 2.1 Check A — Standalone Pure-NumPy/SciPy Replay (`14` Trials, Zero Imports from `run_exp001f.py`)
Without importing any function from [run_exp001f.py](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-001f/run_exp001f.py), I implemented the Politis–White flat-top multi-lag precision Bonferroni estimator directly from [SPECIFICATION.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/experiments/EXP-001f/SPECIFICATION.md) using **direct time-domain inner products** for the sample ACF (completely decoupled from both the FFT routine and the Numba kernel) and replayed `14` trials directly from `SeedSequence([106, regime_id, n, seed, slot])`:
- Regimes covered: `null_noisy_hmm` (seeds `0, 17`), `null_ar2_osc` (seeds `0, 11`), `null_ar1_phi70` (seed `0`, an FP event), `disjoint_4x_grid4x4` (seeds `0, 7`), `disjoint_2x_grid4x4` (seed `0`), `connected_ising_2d` (seed `0`), `connected_ising_tree` (seed `0`), and `connected_gauss_hmm_2d` (seeds `0, 3, 5`, including `seed = 3` with `tp = 1`).
- **Result**: **`0/14` discrepancies** on `tp`, `fp`, `fn`, and `exact_partition`; exact **`0.000e+00`** discrepancy on `mean_bandwidth`; max floating-point discrepancy on `mean_vif` **`4.97 × 10⁻¹⁴`** (machine epsilon between direct dot products and zero-padded FFT).

### 2.2 Check B — True Numeric-Order Vertex Permutation Equivariance (`X[:, perm]`)
Tested both **full vertex reversal** (`perm = [63, 62, ..., 0]`) and an independent **random permutation** (`X[:, perm]`) on `null_noisy_hmm` (`seed = 0`) and `connected_ising_2d` (`seed = 0`) using the standalone implementations:
- `flattop_pw_precision_bonf`: **exact edge-set equivalence** on 4/4 tests (`|E| = 0` on `null_noisy_hmm`, `|E| = 112` on `connected_ising_2d`; `|mean_vif_diff| <= 2.40 × 10⁻¹⁴`, `mean_bandwidth_diff = 0.0`).
- `bartlett_lag1_legacy`: **exact edge-set equivalence** on 4/4 tests (`|E| = 51` on `null_noisy_hmm`, `|E| = 112` on `connected_ising_2d`).

---

## 3. Diagnostic Forensics of Both `H043b` Negative Results (Check C)

### 3.1 Check C.1 — Why `circular_shift_precision_fwer` Collapsed on Disconnected Grids (`recall = 0.000` on `disjoint_4x_grid4x4`, `0.369` on `disjoint_2x_grid4x4`)

**Hypothesis ruled out**: Slow Wolff cluster mixing on disconnected components is **NOT** the cause. On `disjoint_4x_grid4x4`, per-vertex lag-1 autocorrelation is virtually zero (`mean |ACF(1)| = 0.0140`, `max = 0.0534`; `flattop_pw` estimates `mean_vif = 1.0000`, `mean_bandwidth = 0.00`).

**Causally proved root cause — Birthday-Paradox Shift-Collision Contamination**:
1. In `circular_shift_precision_fwer`, each replicate $b = 1, \dots, 199$ draws $N$ independent uniform integer shifts $\tau_1^{(b)}, \dots, \tau_N^{(b)} \sim \mathrm{Unif}\{0, \dots, T-1\}$ **with replacement** (`T = 4000`).
2. Whenever **any** pair of strongly correlated vertices $(u, v)$ within the same component accidentally receives the **exact same shift** ($\tau_u^{(b)} = \tau_v^{(b)}$), shifting both columns identically preserves their **simultaneous correlation** while shifting away all other neighbors **destroys all conditional-independence conditioning**.
3. Unconditioning inflates the pair's correlation from its conditional partial correlation (`0.166–0.275`, median `0.222`) up to its **unconditioned marginal correlation**, which on a periodic `4×4` $\beta = 0.30$ Ising torus is huge even across multi-hop pairs (`seed = 0` exact empirical means / maxima):
   - 1-hop (`128` pairs): mean **`0.4267`** (`max = 0.4659`),
   - 2-hop (`192` pairs): mean **`0.3051`** (`max = 0.3480`),
   - 3-hop (`128` pairs): mean **`0.2564`** (`max = 0.3044`),
   - 4-hop (`32` pairs): mean **`0.2326`** (`max = 0.2555`).
4. Because `disjoint_4x_grid4x4` packs `4` compact periodic `4×4` tori (`4 × C(16, 2) = 480` strongly correlated within-component pairs, including `320` 1+2-hop pairs with marginal $|r| \ge 0.30$), the per-replicate birthday-paradox collision probability is
   $$P(\exists \text{ within-component } (u, v): \tau_u = \tau_v) \approx 1 - \left(1 - \frac{1}{4000}\right)^{480} = \mathbf{11.3\%} \quad (\text{1+2-hop alone: } \mathbf{7.7\%}) > \alpha = 5\%.$$
   On `disjoint_4x_grid4x4` `seed = 0`, **`19/199` (`9.5%`)** of shift replicates had their global max statistic generated by an exact `|shift_u - shift_v| == 0` collision (top 5 events: `|r| = 0.4453, 0.4365, 0.4215, 0.4166, 0.4154`, all true edges with `|dsh| = 0`). Because `> 5%` of replicates collide, the `95th` percentile (`190th/199` order statistic) jumps from the true iid null value `0.0674` to **`q_crit = 0.3044`** (`0.2818–0.3243` across 15 seeds), exceeding **100%** of the true-edge partial correlations (`<= 0.275`) and collapsing recall to **`0.000`** (`0/128` edges in all 15 runs).
5. The same formula quantitatively explains every other topology in `EXP-001f`:
   - `disjoint_2x_grid4x4`: `160` 1+2-hop pairs give a `3.9%` collision rate straddling $\alpha = 5\%$, causing `q_crit` to swing wildly from `0.0635` (`< 10` collisions) to `0.2926` (`>= 10` collisions), yielding `mean q_crit = 0.2059` and `recall = 0.369`.
   - `connected_ising_2d` & `connected_ising_regular4`: `112–128` 1-hop edges (`2.8–3.2%` collision rate) plus weaker 2-hop marginal correlations place the `95th` percentile at `q_crit = 0.1624–0.1715`, trimming the weakest `6–8%` of true edges (`recall = 0.924, 0.940`).
   - `connected_ising_tree`: only `63` 1-hop edges (`1.57% << 5%`) and weak 2-hop marginal correlation ($\tanh^2(0.30) = 0.085$), so `q_crit` remains `0.0733` and `recall = 1.000`.
6. **Direct Causal Ablation Proof (`disjoint_4x_grid4x4`, seeds `0..4`)**: Replacing only `rng.integers(0, T)` (with replacement) by `rng.choice(T, size=N, replace=False)` (forbidding exact $\tau_u = \tau_v$ collisions) immediately collapses `q_crit` from `0.2818–0.3142` to **`0.0659–0.0690`** and restores recall and F1 from **`0.0000`** to **`1.0000`** (`0` FPs) on **5/5 seeds**.
7. **Fundamental Structural Limitation**: Sampling without replacement only removes exact $\Delta\tau = 0$ collisions on low-autocorrelation graphs. On temporally sticky coupled graphs (e.g., `connected_gauss_hmm_2d`, correlation time $\tau \sim 25$), even distinct shifts suffer pervasive **near-collisions** ($|\tau_u - \tau_v| \lesssim \tau$, since `N = 64` shifts in `T = 4000` have mean spacing only `62.5`), inflating `q_crit` to `0.2459` vs. `0.1433` on `null_noisy_hmm`. Thus global independent circular-shift max-stat testing suffers inherent **alternative-hypothesis null contamination** whenever $N \cdot \tau_{\mathrm{corr}} \not\ll T$.

### 3.2 Check C.2 — Why Both Estimators Failed on `connected_gauss_hmm_2d` (Exact Information-Theoretic $T_{\mathrm{eff}}$ Power Barrier)

For the latent `8×8` non-periodic Gaussian MRF $\Omega_Z = I - 0.18 A_{\mathrm{grid}}$ with AR(1) temporal evolution ($\rho = 0.96$) and additive observation noise $X_t = Z_t + 0.50 \xi_t$:

1. **Exact Population Marginal Partial Correlation Matrix $\Omega_X = (\Omega_Z^{-1} + 0.25 I)^{-1}$**:
   - **1-hop true edges (`112` pairs)**: attenuated by observation noise from latent `0.1800` to **`0.1469–0.1488`** (mean **`0.1483`**: degree pairs `(2,3) = 0.1469`, `(3,3) = 0.1474`, `(3,4) = 0.1482`, `(4,4) = 0.1488`).
   - **2-hop non-edges (`194` pairs)**: weak exponentially decaying leakage **`0.0053–0.0108`** (mean **`0.0081`**; 3-hop mean `0.00046`; 4-hop mean `0.00003`).
2. **Exact Theoretical Long-Run VIF & Minimum Detectable Effect $r_{\min}$**:
   - Latent nodal variances are $\sigma_{Z,i}^2 = (\Omega_Z^{-1})_{ii} \in [1.0786, 1.1904]$ (mean `1.1577`), giving signal-variance fraction $\gamma_i = \sigma_{Z,i}^2 / (\sigma_{Z,i}^2 + 0.25) \in [0.8118, 0.8264]$ (mean `0.8223`) and exact autocorrelation $\rho_{X,i}(\ell) = \gamma_i \rho^\ell$ (lag-1 ACF mean `0.7894`).
   - The exact long-run pairwise VIF is therefore:
     $$\mathrm{VIF}^{\mathrm{exact}}_{ij} = 1 + 2 \gamma_i \gamma_j \frac{\rho^2}{1 - \rho^2} \in [16.495, 17.058], \quad \text{mean} = \mathbf{16.897}.$$
   - `flattop_pw_precision_bonf` estimated `mean_vif = 16.149` (within `4.4%` of exact `16.897`), whereas `bartlett_lag1_legacy` severely underestimated it at `4.254` (theoretical lag-1 Bartlett `4.308`), causing `15/15` FWER (`22.0` FPs/run).
   - At `T = 4000`, exact effective sample size is $T_{\mathrm{eff}} = 4000 / 16.897 = \mathbf{236.73}$ ($\mathrm{dof} = T_{\mathrm{eff}} - 64 - 1 = \mathbf{171.73}$; empirical VIF gives $T_{\mathrm{eff}} = 247.69, \mathrm{dof} = 182.69$). With Bonferroni threshold $z_{\mathrm{crit}} = \Phi^{-1}(1 - 0.05 / 4032) = \mathbf{4.2166}$, the minimum detectable partial correlation is:
     $$r_{\min} = \tanh\!\left(\frac{4.2166}{\sqrt{171.73}}\right) = \mathbf{0.3111} \quad (\text{empirical VIF: } \mathbf{0.3022}).$$
   - Because the true signal **`r_X^{(1)} = 0.1483`** is **less than half** of $r_{\min} = 0.3111$ (expected per-edge $z$-score $= \mathbf{1.96} \ll 4.22$), achieving `90%` edge recall at `T = 4000, rho = 0.96, sigma_obs = 0.50` is **information-theoretically impossible** for any FWER-calibrated estimator (`50%` power requires $T \ge 14,556$; `90%` power requires **$T \ge 23,979$**).
3. **In-Memory Sensitivity Confirmation (`5` Fresh Seeds Each, `flattop_pw_precision_bonf`)**:

| Sensitivity Setting | Exact VIF | $r_{\min}$ vs. $r_X^{(1)} = 0.1483$ | Recall | Edge F1 | Mean FP (`2-hop FP`) | Geodesic $\rho_S$ | Est. VIF (`BW`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pre-registered (`rho = 0.96, T = 4,000`) | `16.90` | `0.3111` (underpowered) | `.0012` | `.0024` | `0.00` (`0.00`) | `.0000` | `16.15` (`116.5`) |
| Lower persistence (`rho = 0.80, T = 4,000`) | `3.40` | `0.1259` (above threshold) | `.7714` | `.8706` | `0.00` (`0.00`) | `.8889` | `3.39` (`19.0`) |
| Longer series (`rho = 0.96, T = 20,000`) | `16.90` | `0.1254` (above threshold) | `.7911` | `.8831` | `0.00` (`0.00`) | `.8854` | `16.84` (`150.6`) |
| Full power (`rho = 0.96, T = 30,000`) | `16.90` | `0.1016` (well above threshold) | **`.9839`** | **`.9919`** | **`0.00` (`0.00`)** | **`.9970`** | `16.82` (`162.8`) |

This cleanly confirms that `flattop_pw_precision_bonf` did **not** over-abstain: it calibrated the exact long-run VIF and recovers `connected_gauss_hmm_2d` at `F1 = 0.9919` (`0` FPs, `0` 2-hop FPs) once `T` clears the analytical power floor.

---

## 4. Adversarial Stress Tests & Operating Boundaries (Check D)

To map exact failure boundaries of `flattop_pw_precision_bonf` (`N = 64, T = 4000`, $c_T = 2\sqrt{\ln(4000)/4000} = 0.09107$), I ran six adversarial stress regimes in memory:

| Stress Test (`N = 64, T = 4000`) | Regime Mechanics | `flattop_pw_precision_bonf` | `bartlett_lag1_legacy` | `circular_shift_precision_fwer` |
|---|---|---|---|---|
| **D1**: Sticky noisy HMM (`p_flip = 0.005, obs = 0.30`, `10` seeds) | $\gamma = 0.160 > c_T$, $\rho = 0.99$, true VIF `3.52` | **`0/10` FWER** (`fp = 0.00`, `vif = 2.84`, `bw = 113.3`) | `10/10` (`fp = 8.3`) | `0/10` (`fp = 0.00`) |
| **D2a**: Sub-$c_T$ sticky-tail HMM (`p_flip = 0.002, obs = 0.35`, `20` seeds) | **$\gamma = 0.0900 < c_T = 0.0911$**, $\rho = 0.996$, true VIF `3.01` | **BREAK: `12/20` FWER (`60%`, $p = 2.1 \times 10^{-11}$)** (`fp = 0.80`, `vif = 1.29`, `bw = 20.1`) | `18/20`* (`9/10` pilot, `fp = 3.3`) | **`2/20` (`10%`)** (`fp = 0.10`) |
| **D2b**: Sub-$c_T$ sticky-tail HMM (`p_flip = 0.001, obs = 0.36`, `20` seeds) | **$\gamma = 0.0784 < c_T = 0.0911$**, $\rho = 0.998$, true VIF `4.06` | **BREAK: `16/20` FWER (`80%`, $p = 6.1 \times 10^{-18}$)** (`fp = 1.50`, `vif = 1.07`, `bw = 5.5`) | — | **`1/20` (`5%`)** (`fp = 0.05`) |
| **D3**: Ultra-sticky HMM (`p_flip = 0.001, obs = 0.20`, `10` seeds) | $\gamma = 0.360 > c_T$, $\rho = 0.998$, true VIF `65.7` (tail $> L_{\max}$) | `0/10` FWER (`vif = 24.49`, `bw = 361.1`, conservative saturation) | `10/10` (`fp = 84.0`) | `1/10` (`fp = 0.10`) |
| **D4**: Non-stationary 1-changepoint mean shift (`10` seeds) | Independent abrupt step `amp in [1.0, 2.5]` at random $t$ | `0/10` FWER (`vif = 59.74`, `bw = 398.1`, saturated at $L_{\max}$) | `10/10` (`fp = 77.2`) | `0/10` (`fp = 0.00`) |
| **D5**: Non-stationary Gaussian random walks (`10` seeds) | Independent $I(1)$ cumulative sums | `0/10` FWER (`vif = 361.50`, `bw = 399.8`, `dof -> 1.0` floor) | `10/10` (`fp = 7.3`) | `0/10` (`fp = 0.00`) |
| **D6a**: Coupled `8×8` Wolff Ising at $\beta = 0.44 \approx \beta_c$ (`10` seeds) | Criticality (`n_burn = 800`, `cps = 38`) | **`0/10` FWER, `F1 = 1.0000`** (`0` FP, `0` FN) | `0/10`, `F1 = 1.0000` | **COLLAPSE: `F1 = 0.0000`** (`112` FN, `q_crit = 0.4476`) |
| **D6b**: Coupled `8×8` Wolff Ising at $\beta = 0.55$ (`10` seeds) | Supercritical ordered phase (`n_burn = 800`, `cps = 38`) | **BREAK: `6/10` FWER** (`fp = 1.30`, `2-hop = 0.70`, `fn = 0.00`, `F1 = 0.9943`) | — | — |

*(Note: `bartlett_lag1_legacy` in D2a was tested on the `10`-seed pilot (`9/10`, `fp = 3.3`), while `flattop_pw` and `circular_shift` were confirmed on `20` fresh seeds in both D2a and D2b.)*

### Exact Operating Boundaries Established
1. **Sub-$c_T$ Sticky-Tail Blind Spot of Politis–White Cutoff (Check D2)**: Politis–White's adaptive rule truncates at the first run of $K_T = 5$ lags with $|\hat{\rho}_i(\ell)| < c_T = 2\sqrt{\ln(T)/T}$. Whenever heavy observation noise attenuates individual lags below $c_T$ ($\gamma < 0.0911$) while slow latent persistence keeps $2\sum_{\ell=1}^\infty \gamma^2 \rho^{2\ell}$ large (`true VIF = 3.0–4.1`), `flattop_pw_precision_bonf` truncates to `bw = 5.5–20.1`, underestimates VIF at `1.07–1.29`, and suffers **`60–80%` FWER** ($p \le 2.1 \times 10^{-11}$). By contrast, `circular_shift_precision_fwer` remains calibrated (`5–10%`) on these same global nulls because it never thresholds small individual lags.
2. **Non-Stationary Protection via Bandwidth Saturation (Checks D3–D5)**: On high-amplitude non-stationary shifts and random walks, `flattop_pw_precision_bonf` avoids false edges (`0/10`) only because its ACF saturates `bw -> L_max = 400`, pushing `vif` to `60–361` and collapsing `dof` to the `1.0` floor — a conservative safeguard rather than valid stationary inference.
3. **Nonlinear Precision Leakage in Ordered Binary Spins (Check D6b)**: Replacing lag-1 Bartlett with multi-lag HAC fixes temporal autocorrelation FWER on nulls and weakly coupled graphs (`0/10` at $\beta = 0.30$ and $\beta = 0.44$), but does **not** eliminate linear-precision misspecification of binary Ising interactions in the strongly ordered phase (`6/10` FWER, `0.70` 2-hop FPs/run at $\beta = 0.55$).

---

## 5. Stage 1 `METRIC` Conservative Ruling & Next-Step Requirements

**Binding Ruling**: **HOLD Stage 1 `METRIC` at `3/4` (`Total Credited Evidence Ledger = 10/28`, no promotion).**

Under the conservative Week 1 Astra senior referee rubric ([cross_model_audit_astra_week1.md](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/reports/negative_results/cross_model_audit_astra_week1.md), Section 6, and [progress.json](file:///C:/Users/AleksandrSafronov/BB-Transfer/BB-current/plugins/environment-personal-workspace/host-data/workspaces/thr_kps6h439u3/project-emergence/assets/progress.json)):
1. **`H043b` is `[REFUTED]`**: neither new estimator cleared the pre-registered structural conjunction. Promoting `METRIC` after a failed predeclared structural gate would violate Golden Library Rule #2 (Zero Definition Drift).
2. **Real Methodological Boundaries Remain Open**: `flattop_pw_precision_bonf` breaks FWER (`60–80%`) on sub-$c_T$ sticky-tail nulls (Check D2) and leaks 2-hop false edges (`6/10`) on supercritical $\beta = 0.55$ Ising lattices (Check D6b); `circular_shift_precision_fwer` breaks recall on coupled graphs via birthday-paradox shift collisions (Check C.1).
3. **Conceptual Gap Unchanged**: Even a perfectly calibrated multi-lag precision estimator recovers the undirected conditional-independence (moralized Markov) graph from supplied equilibrium histories; it does not settle a universal labeled-agent metric or coordinate-free emergent spacetime geometry.

**Concrete Technical Improvements Before Any Future Multi-Lag Graph-Recovery Gate**:
- Power any coupled sticky-HMM benchmark using the exact analytical floor $T \ge \mathrm{VIF}_{\mathrm{exact}} \cdot \big(N + 1 + ((z_{\mathrm{crit}} + z_{1-\beta}) / \operatorname{arctanh}(r_X^{(1)}))^2\big)$ (e.g., `T = 30,000` at $\rho = 0.96$ or $\rho = 0.80$ at `T = 4,000`).
- Replace pure hard-threshold Politis–White truncation with a **hybrid or fixed-rate Andrews/Bartlett-Newey-West floor** (preventing premature $M_i = 0$ collapse on sub-$c_T$ long-memory tails) or a **block-wise / separated-shift studentized bootstrap** that prevents shift collisions ($\min_{u \ne v} |\tau_u - \tau_v| > L_{\mathrm{sep}}$) while preserving exact multi-lag temporal dependence.
