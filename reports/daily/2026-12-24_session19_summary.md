# Session 19 Summary — Multi-Lag Autocorrelation-Robust FWER Graph Recovery (`EXP-001f`)

**Date**: 2026-12-24  
**Credited Evidence Ledger**: `10/28` (unchanged; `Metric 3/4, Space 2/4, Locality 2/4, Time 1/4, Objects 1/4, Scale 1/4, Reality 0/4`)  
**Automated Verification**: `109/109` pytest tests passed; `19` independent Role 6 reviews completed.

## Key Outcomes

1. **Multi-Lag Null FWER Calibration Achieved (`H043a [OBSERVED]`, Scoped)**:
   - Reproduced Session 13 Role 6's killer positive control: legacy lag-1 Bartlett (`bartlett_lag1_legacy`) collapsed to **`30/30 = 1.000` FWER (`54.5` false edges/run)** on independent sticky noisy-HMM nulls (`N = 64, T = 4000`).
   - Both new zero-forced-edge multi-lag estimators passed **every** pre-registered `H043a` null gate across `120` fresh global null runs (`30` each of `iid`, `AR(1) phi=0.70`, oscillatory `AR(2)`, and sticky `noisy_hmm`):
     - **`flattop_pw_precision_bonf`** (Politis–White adaptive flat-top HAC): **`0/30` (`0.000`)** on `null_noisy_hmm`, **`3/120` (`0.025`)** pooled, exact full-rebuild vertex-permutation equivariance verified.
     - **`circular_shift_precision_fwer`** (parameter-free Westfall–Young circular-shift max-stat, `B = 199`): **`1/30` (`0.033`)** on `null_noisy_hmm`, **`4/120` (`0.033`)** pooled.

2. **Two Sharp Structural & Statistical Mechanisms Uncovered (`H043b [REFUTED]`)**:
   - **Strong Ising & Disconnected Recovery for `flattop_pw_precision_bonf`**: Achieved **`30/30` exact disconnected vertex partitions** (`0` cross-component bridges, `F1 = 0.9995–1.0000`) and **`F1 = 0.9995–1.0000`** ($\rho_S = 0.9984\text{–}1.0000$, `1/45` strong FWER) across all three $\beta = 0.30$ connected Ising topologies (`lattice_2d`, `tree`, `regular4`).
   - **Birthday-Paradox Shift-Collision Contamination (`circular_shift_precision_fwer`)**: Role 6 ruled out slow Wolff mixing (`mean |ACF(1)| = 0.014`) and proved that sampling circular shifts *with replacement* (`T = 4000`) across `480` strongly correlated within-component pairs on `disjoint_4x_grid4x4` creates exact shift collisions ($\tau_u = \tau_v$) at rate `11.3% > alpha = 5%`, inflating `q_crit` from `0.067` to `0.304` and killing recall (`0.000`). Switching to `replace=False` immediately restored `F1 = 1.000` on `5/5` seeds.
   - **Exact Information-Theoretic $T_{\mathrm{eff}}$ Power Barrier (`connected_gauss_hmm_2d`)**: Role 6 analytically derived the exact attenuated marginal partial correlation (`r_X = 0.1483`) and true long-run `VIF = 16.897` (accurately estimated by `flattop_pw` at `16.149`), showing $T_{\mathrm{eff}} = 236.7$ yields Bonferroni $r_{\min} = 0.3111 > 2 r_X$ (`0.1%` recall at `T = 4000`; confirmed `F1 = 0.9919`, `0` FPs at `T = 30,000` and `F1 = 0.8706` at $\rho = 0.80, T = 4000$).
   - **Adversarial Sub-$c_T$ Sticky-Tail Duality**: Role 6 broke `flattop_pw`'s FWER (`60%–80%`) on heavy-noise sticky HMMs (`obs = 0.35–0.36`, `p_flip = 0.001–0.002`) whose individual lag autocorrelations fall below $c_T = 0.091$ while integrated VIF remains `3.0–4.1` — where `circular_shift` remained calibrated (`1/20–2/20`).
   - **Stage 1 `METRIC` remains `3/4` (`10/28` total)** per Role 6's conservative audit.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
