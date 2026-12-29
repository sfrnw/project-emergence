# EXP-068 Technical Report — Frustration-Interpolating Strictly Local H-REMD, Certified Theorem #25 & First Zero-Target-4 Zero-Wolff `N = 48` Flat 2D Crystal (`0/3` Strict Gates; `31` Lean 4 Proofs)

**Date**: 2026-12-29  
**Pre-Registration**: [`experiments/EXP-068/SPECIFICATION.md`](../../experiments/EXP-068/SPECIFICATION.md) (`b3fa27b`)  
**Certified Companion Proof**: [Theorem #25 (`universal_magnetization_gap_pt_theorem.md`)](../../mathematics/proofs/universal_magnetization_gap_pt_theorem.md) + **Lean 4.37.1** [`MagnetizationEnergyGap.lean`](../../mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean) (`7` new core theorems; `31` total verified theorems, zero `sorry`, zero custom axioms)  
**Code & Pre-Data Tests**: [`experiments/EXP-068/run_exp068.py`](../../experiments/EXP-068/run_exp068.py), [`tests/test_exp068.py`](../../tests/test_exp068.py) (`4e22260`, `6/6 PASSED` with `test_lean_proofs.py`)  
**Primary Data & Visuals**: [`results/EXP-068/`](../../results/EXP-068/) (`bf4f37c`), [`assets/exp068-hremd-wedge-local.png`](../../assets/exp068-hremd-wedge-local.png), [`assets/exp068-hremd-crystallization.gif`](../../assets/exp068-hremd-crystallization.gif)  
**Independent Verification**: [`reports/verification/check_068.py`](../../reports/verification/check_068.py) (`42/42` graphs + `2/2` bit-exact replays, `max_raw_diff = 7.772e-16`, `0` mismatches)  
**Independent Audit**: [`reports/negative_results/adversarial_review_exp068.md`](../negative_results/adversarial_review_exp068.md) (`d7186c5`)

---

## 1. Executive Summary

`EXP-068` tested whether an 8-replica constant-temperature Frustration-Interpolating Strictly Local H-REMD ladder ($\lambda \in [0.012, 1.00], T_{\mathrm{pt}} = 0.65$, zero Tarjan/BFS, zero Wolff, zero target-4, zero global moves) breaks `EXP-064`'s $|M| \ge 2$ magnetization-defect bottleneck head-to-head against single-replica annealing and matched spinless controls (`42` runs, `SeedSequence([68068, 139])`).

- **Theorem #25 Certified (`[DERIVED]`, `proved_theorems: 24 -> 25`; Lean 4 core `24 -> 31`)**: Proves the **Universal Non-Bipartite Magnetization Energy Gap** $H_{\mathrm{wedge+spin}}(G, S) - N f(4) \ge 2\Delta|M| + (2|J| - \Delta)E_{\mathrm{frust}} \ge 2\Delta|M|$ across all finite simple graphs (showing frustrated edges strictly *increase* the energy gap; brute-force verified across all `32,768` $N=5$ states with `0` violations and exact `min_slack = 0.0`, and machine-verified in Lean 4.37.1) together with exact base-energy swap cancellation $\Delta_{\mathrm{swap}} = 2\beta|J|(\lambda_r - \lambda_{r+1})(E_{\mathrm{frust}}(X_r) - E_{\mathrm{frust}}(X_{r+1}))$. Also incorporated and verified the approved sharpness clarification to Theorem #18.
- **Landmark Structural Confirmations**:
  - `42/42` (`100%`) zero-Tarjan single-component connectivity and `42/42` (`100%`) compliance with the Lean 4 energy gap (`14/14` imbalanced runs saturated $2\Delta|M|$ with exact zero slack).
  - **First-ever exact `N = 48` flat 2D crystal with zero target-4, zero Wolff, zero Tarjan/BFS, and zero global moves**: `hremd_wedge_local_2d_N48_s5` crystallized cleanly into **`diagonal-6-8-0`** (`48/48` deg 4, `|M| = 0`, `max|kappa| = 0.0`, exact certified MILP cut `12`), alongside `6/6` standalone exact `N = 48` MILP optima `12–13 >= 10` (`4/6` archived under 30s timeout).
  - Upgrading Stage B (`7` waves + `p3 = 0.025`) lifted single-replica zero-target-4 zero-Wolff `N = 36` crystallization from `3/10` (`EXP-064`) to **`5/10`** (`5/6 = 83.3%` of balanced `|M| = 0` starts).
- **Honest Negative Result (`0/3` Strict Pre-Registered Gates: `H097a/b/c [REFUTED]`)**:
  - Despite healthy `17.2%–46.3%` replica swap rates across all `7` adjacent pairs, `hremd_wedge_local_2d` achieved `10/16` `|M| = 0` vs `8/16` in `single_replica_wedge_local_ref` (`p = 0.363`, `H097a/b [REFUTED]`), and `H097c` missed by 1 seed on paired `rms_kappa` (`8/10`, `p = 0.0547` vs `0.05`, despite `0/10` control crystals/bipartite and `10/10` bip wins `p = 0.000977`).
  - **Root cause**: Because constant-$\beta$ Frustration-H-REMD cancels $H_{\mathrm{base}}$ identically from $\Delta_{\mathrm{swap}}$, swaps between bipartite states occur symmetrically with probability `1` and apply **zero pumping bias** favoring `|M| = 0` over `|M| = 2`, leaving `65` rounds (`~1` diffusive round-trip) diffusively mixed across `|M| = 0` and `|M| = 2`.

**Binding Ledger Ruling**: `SPACE` stays **`3/4`**, total **`14/28`**; `proved_theorems: 24 -> 25`; Lean 4 kernel-verified core proofs: **`24 -> 31`**.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
