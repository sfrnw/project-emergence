# Session 13 | Abstention-capable FWER-calibrated precision and Ising logistic graph recovery

23 December 2026 · [Protocol](../../experiments/EXP-001e/SPECIFICATION.md) · [Trials](../../results/EXP-001e/trials.csv) · [Summary](../../results/EXP-001e/summary.json) · [Figure](../../visualizations/figures/exp001e_calibrated_fwer_recovery.png)

**H037a [OBSERVED]. H037b [OBSERVED] within pre-registered iid/AR(1) and $\beta = 0.30$ ferromagnetic Ising scope. No stage promotion (Metric stays 3/4; credited ledger stays 10/28).** The protocol was frozen before execution (`cd5f377`) on `204` runs (`612` unique seeds, `T = 4000`, single-threaded BLAS), replacing `EXP-001d`'s mandatory maximum spanning tree with zero-forced-edge Bonferroni calibration at nominal $\alpha = 0.05$.

| Method | IID null FWER (`60`) | AR(1) $\phi=.70$ FWER (`60`) | Disjoint 2×(6×6) F1 / comps | Disjoint 4×(4×4) F1 / comps | Connected min-cell F1 / $\rho_S$ (`64`) | Strong FWER (mean FP) | `H037a` / `H037b` |
|---|---:|---:|---:|---:|---:|---:|---|
| `bartlett_precision_bonf` | `0.050` (`3/60`) | `0.033` (`2/60`) | `0.9997` / `10/10` | `1.0000` / `10/10` | `0.9991` / `0.9961` | `0.094` (`0.11`) | `PASS` / `PASS` |
| `ising_logistic_wald_bonf` | `0.050` (`3/60`) | `0.033` (`2/60`) | `1.0000` / `10/10` | `1.0000` / `10/10` | `0.9919` / `0.9733` | `0.062` (`0.06`) | `PASS` / `PASS` |
| `exp001d_mst_legacy` | `1.000` (`60/60`) | `1.000` (`60/60`) | `0.9962` / `0/10` | `0.9884` / `0/10` | `0.9952` / `0.9897` | `0.156` (`0.25`) | `FAIL` / `FAIL` |

All 20 disconnected grid runs for `ising_logistic_wald_bonf` recovered exact edge sets (`F1 = 1.0000`, zero false bridges, exact component counts). On connected $\beta = 0.30$ Ising graphs, all four excess false positives of `bartlett_precision_bonf` over `ising_logistic_wald_bonf` were 2-hop pairs removed by logistic regression, while `ising_logistic_wald_bonf` missed 29 true edges on high-degree Erdős–Rényi hubs (`deg = 7–13`) due to Fisher-weight shrinkage + symmetric AND-rule.

**Independent Role 6 audit and boundary conditions ([review](../negative_results/adversarial_review_session13.md)):**
1. **Budget & minor drift:** Actual runtime was `500.1 s` (`> 300 s` pre-registered target); output was `0.12 MB`. Standalone replay across 16 raw trials matched `trials.csv` to `0.0`.
2. **Critical coupling stress test ($\beta = 0.44, 0.55$ on `8×8` grids):** Linear `bartlett_precision_bonf` leaked `2/5` FWER (`2-hop` diagonals), whereas `ising_logistic_wald_bonf` held `0/5` FPs (at the cost of `0.20` mean FN at $\beta = 0.55$).
3. **Non-AR(1) temporal failure:** On an edgeless independent noisy hidden-Markov null (`N = 64`, sticky latent $\rho = 0.98$ with `20%` observation noise, lag-1 $\hat{\phi} = 0.346$, lag-1 Bartlett `VIF ≈ 1.28` vs true `7.28`), **both** estimators failed `10/10` FWER (`55–56` false edges). Multi-lag spectral/long-run variance estimation is required beyond AR(1).
4. **Stage decision:** Keep `METRIC` at `3/4` (conditioned ferromagnetic graph inference does not settle a broader labeled-agent metric or emergent geometry).

Run with single-threaded BLAS: `.\.venv\Scripts\python.exe experiments\EXP-001e\run_exp001e.py`, `.\.venv\Scripts\python.exe -m pytest -q tests`, and `node tests\check_dashboard.cjs`. All 87 Python tests and 20 dashboard selector checks passed.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
