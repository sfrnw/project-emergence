# EXP-001d Specification — Scaled-Wolff Conditional-Independence Stitching & Biased-AND `d_TV_ind` Counterexample

**Pre-registration Timestamp**: 2026-12-23
**Linked Hypotheses**: H015 (remediated), H009b (asymmetric `d_TV_ind` counterexample)

## Protocol Fixes (from Role 6 Session 3 Audit)
1. Scale Wolff `clusters_per_sample = max(6, int(round(0.45 * N)))` so per-spin lag-1 autocorrelation satisfies `mean_spin_ac1 < 0.12` across ALL $N \in \{16, 36, 64, 144, 256\}$.
2. Use strict FWER permutation threshold (`max` over 3 shuffled realizations $\times 1.05$) on precision-matrix partial correlations (`ridge = 0.02`) + Chow-Liu/MST backbone, eliminating false-positive wormhole edges while requiring ZERO knowledge of $|E|$.
3. Empirically verify Role 6's exact `Bern(2/3)` biased-AND counterexample ($X_1, X_3 \sim \mathrm{Bern}(2/3)$, $X_2 = X_1 \wedge X_3$) over 20 seeds: assert BOTH `d_corr_naive` AND `d_TV_ind` fail the triangle inequality (~`18.5%` excess) while all 5 proven metrics retain `0.00000` violations!

## Falsification Criterion
- **Confirm H015** if `cmi_edge_f1 >= 0.90` AND `d_cmi_stitch_spearman >= 0.85` at $N=144$ and $N=256$ on `lattice_2d`, `tree`, `regular`, and `erdos_renyi` (while direct `d_NVI` degrades below `0.35` on `lattice_2d` and `tree`).
