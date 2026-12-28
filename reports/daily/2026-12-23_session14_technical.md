# Session 14 | Inverse Cauchy–Crofton half-perimeter, 3-body O-information and cut-MI area law

23 December 2026 · [Protocol](../../experiments/EXP-010/SPECIFICATION.md) · [Trials](../../results/EXP-010/trials.csv) · [Cut curves](../../results/EXP-010/cut_curves.csv) · [Summary](../../results/EXP-010/summary.json) · [Figure](../../visualizations/figures/exp010_crofton_oinfo_arealaw.png)

**H038a `partial [OBSERVED]` (pairwise algebraic tautology + oracle-indexed XOR check; no blind synergy detector). H038b `[REFUTED]`. No stage promotion (ledger stays 10/28).** Protocol frozen at `b5a2449` prior to execution (`24.75 s`, `0.055 MB`, `240` unique seeds, `N = 64`, `T = 5000`, `10` seeds per geometry).

| Geometry | Mean $\rho_{\mathrm{nn}}$ | Recon. edges | $\rho_S(-\ln\mathrm{TC}_3, P/2)$ | Local $\bar{\Omega}_3$ | Planted $\bar{\Omega}_3$ | Raw $\gamma_{\mathrm{cut}}$ | Raw $\eta_{32}$ | Debiased $\eta_{32}$ (Role 6) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `tree_binary` | `0.449` | `63.3` | `+0.969` | `+0.0123` | `+0.0015` | `+0.074` | `0.070` | `0.038` |
| `ring_1d` | `0.451` | `64.1` | `+0.964` | `+0.0067` | `+0.0297` | `+0.131` | `0.095` | `0.067` |
| `torus_2d` | `0.436` | `128.1` | `+0.954` | `+0.0309` | `+0.0345` | `+0.303` | `0.354` | `0.334` |
| `expander_4reg` | `0.454` | `128.1` | `+0.984` | `+0.0386` | `+0.0141` | `+0.460` | `0.459` | `0.442` |
| `xor_synergy_null` | `0.011` | `0.0` | `+0.798` | `-0.0006` | `-0.9996` | `+0.738` | `1.025` | — |
| `iid_white_noise_null` | `0.011` | `0.2` | `+0.786` | `-0.0001` | `-0.0002` | `+0.706` | `1.004` | — |

**Key findings from the [independent Role 6 audit](../negative_results/adversarial_review_session14.md):**
1. **Pairwise algebraic tautology (`H038a`):** Because $\mathrm{TC}_3 = S_{\mathrm{pair}} - \Omega_3$, $-\ln\mathrm{TC}_3$ tracks pairwise $-\ln S_{\mathrm{pair}}$ at $\rho_S = 0.989\text{–}0.998$ (`0.960` on white noise); pure pairwise sums strictly beat $-\ln\mathrm{TC}_3$ against half-perimeter on every geometry, and partial rank correlation given $-\ln S_{\mathrm{pair}}$ is strictly negative (`-0.188` to `-0.741`). Moreover, pairwise-guided sampling hit only `1/210` XOR triples blindly (`0/21` on `9/10` seeds), confirming `-0.9996` was an oracle index lookup.
2. **Wishart cut-MI bias & finite-size bending (`H038b`):** Uncorrected finite-sample Wishart bias $\Delta I \approx \frac{k(N-k)}{2T\ln 2}$ (`0.035 -> 0.148` bits at `N = 64, T = 5000`) caused both edgeless nulls to clear the expander gates and accounted for all of `ring_1d`'s raw `+0.131` slope (debiased `-0.013`). On `expander_4reg`, $k(N-k)$ saturation plus Fiedler bisection efficiency (`39.4%` of random cut edges) capped `gamma_cut = 0.460 < 0.70` and `eta_32 = 0.459 < 0.55` on `10/10` seeds (and remained below both thresholds at exploratory `N = 144`).
3. **Degenerate 4D Fiedler eigenspace on `torus_2d`:** Unweighted Laplacian permutations swing `gamma_cut` across `[0.321, 0.540]` and `eta_32` across `[0.414, 0.526]`; weighted `G_hat` inadvertently split degeneracy along random sampling noise.
4. **Surviving signal:** Wishart-debiased half-system boundary compression $\eta_{\mathrm{area}}(N/2)$ cleanly separates the four matched-$\rho_{\mathrm{nn}}$ ferromagnetic topologies at both `N = 64` (`0.038 < 0.067 < 0.334 < 0.442`) and exploratory `N = 144` (`ring 0.032 < tree 0.136 < torus 0.228 < expander 0.475`).

Run with single-threaded BLAS: `.\.venv\Scripts\python.exe experiments\EXP-010\run_exp010.py`, `.\.venv\Scripts\python.exe -m pytest -q tests`, and `node tests\check_dashboard.cjs`. All 90 Python tests and 20 dashboard selector checks passed.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
