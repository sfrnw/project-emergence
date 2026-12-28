# Session 13 | Abstention-capable FWER graph recovery passes iid/AR(1) nulls and exposes multi-lag limits

23 December 2026

Following the Week 1 independent referee veto of `EXP-001d`'s forced spanning tree (`100%` false-positive rate on edgeless noise), we tested two strictly abstention-capable estimators — Bartlett-adjusted Fisher-$z$ precision (`bartlett_precision_bonf`) and nodewise Ising logistic Wald with symmetric AND-rule (`ising_logistic_wald_bonf`) — across 204 runs spanning edgeless iid nulls, autocorrelated AR(1) nulls ($\phi = 0.70$), disconnected multi-component Ising grids, and connected Ising families (`N = 64, 100`, $\beta = 0.30$).

Both abstention-capable estimators cleared all pre-registered `H037a` and `H037b` gates (`iid FWER = 0.050`, `AR(1) FWER = 0.033`, `20/20` exact disconnected component recovery with zero false bridges, connected worst-cell `F1 >= 0.992`, and strong FWER `0.062–0.094`), while the legacy MST failed `100%` of global nulls and disconnected grids. Independent Role 6 stress testing confirmed exact reproducibility, logged a runtime budget overrun (`500.1 s` vs `300 s`), and proved that lag-1 Bartlett calibration breaks down under multi-lag noisy hidden-Markov nulls (`10/10` FWER). Stage 1 `METRIC` remains at `3/4` and the credited evidence ledger stays at `10/28`.

[Technical report](2026-12-23_session13_technical.md) · [Review](../negative_results/adversarial_review_session13.md)

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
