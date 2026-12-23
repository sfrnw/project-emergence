# NEXT_SESSION — Session 13 Plan (Project Emergence)

**Prepared**: 2026-12-23 (Post-Session 12 Role 6 Audit; Credited Evidence Ledger `10/28`)  
**Policy**: No additional weekly `GPT-6.3-Astra High` cross-model audit before `2026-12-30 17:32 UTC` (`logs/astra_weekly_audit_ledger.json`). Keep all public repository files 100% English. Publish each completed session to `origin/main` after routine independent Role 6 review and full verification.

## Highest-Information-Gain Session 13 Priority

**`EXP-001e` (`H037` — Abstention-Capable Calibrated Precision Graph Recovery on Edgeless Nulls, Disconnected Multi-Component Graphs & Connected Ferromagnetic Ising Families)**:
- Directly addresses Action #3 of the Week 1 `GPT-6.3-Astra High` Referee Report (*"calibrate stitching on disconnected and independent nulls"*, which capped Stage 1 `METRIC` at `3/4` because `EXP-001d`'s mandatory MST forced `N - 1 = 35` spurious edges on `10/10` independent-bit global nulls!).
- Pre-register `experiments/EXP-001e/SPECIFICATION.md` BEFORE implementing:
  1. Replace the forced-MST heuristic with a **strictly abstention-capable, exact Bonferroni / Fisher-$z$ (and permutation-verified) FWER-calibrated ridge/exact-precision edge test** at nominal familywise level $\alpha = 0.05$ across all $\binom{N}{2}$ pairs (ZERO forced spanning-tree edges; disconnected components remain cleanly disconnected, and edgeless global nulls return the empty graph!).
  2. Test across **four distinct regimes** with fresh disjoint seeds:
     - **Edgeless independent-bit global nulls** (`N = 36, 64, 100`, `20` runs/size, plus serially correlated AR(1) independent-Markov-chain nulls to verify temporal autocorrelation does not inflate FWER!): empirical familywise false-positive rate (fraction of runs with `>= 1` spurious edge) MUST satisfy $\widehat{\mathrm{FWER}} \le 0.10$ (nominal `0.05`, vs `1.00` for `EXP-001d` MST!).
     - **Disconnected multi-component ferromagnetic Ising graphs** (`2` disjoint $6\times 6$ periodic grids at `N = 72`, and `4` disjoint $4\times 4$ grids at `N = 64`, `10` runs each): MUST recover exact component count (`2` and `4`) with `0` spurious cross-component bridges and edge `F1 >= 0.98`!
     - **Connected ferromagnetic Ising families** (`lattice_2d`, `tree`, `regular_4`, `erdos_renyi` at `N = 64, 144`, `8` runs each): verify high edge `F1 >= 0.95` and within-component geodesic Spearman $\rho_S \ge 0.95$ WITHOUT forcing any MST!
  3. Include `tests/test_session13.py`, independent Role 6 audit (`reports/negative_results/adversarial_review_session13.md`), update KG/dashboard/reports, and evaluate strictly whether Stage 1 `METRIC` qualifies for promotion (`3/4 -> 4/4` ONLY if Role 6 confirms every gate cleanly without loopholes!).
