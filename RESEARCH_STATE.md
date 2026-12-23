# Research state after Session 13

23 December 2026 · 36 suites · 87 tests passed · [Dashboard](https://sfrnw.github.io/project-emergence/)

The [Week 1 referee report](reports/negative_results/cross_model_audit_astra_week1.md) supersedes previous scientific completion claims. Credited checks by stage are Metric 3, Space 2, Locality 2, Time 1, Objects 1, Scale 1, Reality 0 (`10/28`). The fair-bit pseudometric and the synchronous bounded-treewidth result survive with explicit scope. Formal familywise error control, a directional law, universality and asymptotic scaling claims are withdrawn. H025 and H029 retain finite observations only.

**Session 13.** [EXP-001e](reports/daily/2026-12-23_session13_technical.md) (`H037a [OBSERVED]`, `H037b [OBSERVED]`) replaced `EXP-001d`'s forced spanning tree with two abstention-capable Bonferroni estimators (`bartlett_precision_bonf` and `ising_logistic_wald_bonf`). Both passed all pre-registered gates (`iid FWER = 0.050`, `AR(1) FWER = 0.033`, `20/20` exact disconnected Ising grids, connected min-cell `F1 >= 0.992`, strong FWER `0.062–0.094` at $\beta = 0.30$), while legacy MST failed `100%` of global nulls and disconnected grids. Role 6 confirmed exact reproducibility, logged the `500.1 s` vs `300 s` runtime overrun, and exposed catastrophic FWER failure (`10/10`) under multi-lag noisy HMM nulls where lag-1 Bartlett underestimates variance. Stage 1 `METRIC` stays `3/4`. [Independent review](reports/negative_results/adversarial_review_session13.md)

**Session 12.** [EXP-008j](reports/daily/2026-12-23_session12_technical.md) (`H036a [REFUTED]`, `H036b [REFUTED]`) tested 5-checkpoint edge persistence (`ep = 80..120`, 36 fresh trajectories). At `N = 100`, constant Fiedler feedback cut edge retention to `34.3%` (`LCC = 0.547`, `0/6`), halved persistent weight mass (`45.0%`), and failed predictive gain in `4/6` runs, while Role 6 showed persistent-vs-transient MI/CE excess tracks static `W120` weight magnitude. [Independent review](reports/negative_results/adversarial_review_session12.md)

**Session 11.** [EXP-007g](reports/daily/2026-12-23_session11_technical.md) (`H035 [OBSERVED]`) calibrated prospective contact and recovery windows on a supplied Conway Life glider across 80 deterministic assignments. Independent replay showed all 16 block rows reduce to one impact geometry and 23 non-interacting bystander placements falsely fail `recovered`. [Independent review](reports/negative_results/adversarial_review_session11.md)

[Technical report](reports/daily/2026-12-23_session13_technical.md) · [Independent critique](reports/negative_results/adversarial_review_session13.md) · [Next session](NEXT_SESSION.md)

Weekly referee audit completed. Next eligible 2026-12-30 17:32 UTC. See [ledger](logs/astra_weekly_audit_ledger.json).
