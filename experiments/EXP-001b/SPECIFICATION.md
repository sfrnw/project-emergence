# EXP-001b Specification — Resolving Session 1 Confounders & Falsification Follow-Ups

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running EXP-001b)
**Linked Hypotheses & RQs**: H006, H007, H008, H009 | RQ01, RQ10, RQ14, RQ15
**Trigger**: Direct response to Role 6 Adversarial Review (`reports/negative_results/adversarial_review_session1.md`)

---

## 1. Research Questions

1. **H006 (Wolff Cluster vs. Glauber Non-Ergodicity)**: Once critical slowing down and single-spin MCMC trapping are eliminated using Wolff single-cluster updates (with measured integrated autocorrelation time $\tau_{\mathrm{int}}$ and $T_{\mathrm{eff}}$), do cyclic graphs STILL exhibit high-$\beta$ geometric collapse (via global magnetization correlation saturation rather than $H \to 0$ freezing), while trees continue rising monotonically?
2. **H007 (Matched Correlation Length Collapse)**: When $\beta$ is tuned per topology to match mean nearest-neighbor correlation $\bar{\rho}_{\mathrm{nn}} \in \{0.25, 0.50, 0.75\}$ (eliminating $\beta_c(G)$ mismatch across `lattice_2d`, `tree`, `regular`, `scale_free`, `erdos_renyi`), does global geodesic recovery $\rho_S(d_{\mathrm{NVI}}, d_G)$ collapse onto a single decreasing function of the dimensionless horizon ratio $\mathrm{diam}(G)/\xi$?
3. **H008 (Local-Edge Geodesic Stitching vs. Correlation Horizon)**: Can an internal observer who stitches shortest-path distances $d_{\hat{G}}$ on a locally inferred mutual-information graph (thresholded / top-$k$ / kNN MI graph) overcome the $N$-scaling correlation-length horizon where direct pairwise `d_NVI` fails across $N \in \{16, 36, 64, 144\}$?
4. **H009 (Breaking Griffiths' Inequality + Miller-Madow + Degree-Conditioned Null)**:
   - Under a non-Ising **3-parent noisy-XOR / collider binary network** (which breaks Griffiths' Second Inequality), do $d_{\mathrm{corr\text{-}naive}} = 1 - |\rho|$ and $d_{\mathrm{TV\text{-}ind}}$ exhibit $>1\%$ triangle-inequality violations while all 5 proven metrics remain at $0\%$?
   - Does **Miller-Madow empirical bias correction** applied to $H$ and $I$ break the triangle inequality of $d_{\mathrm{NVI}}$ in finite samples ($T = 150, 500$)?
   - Does a **degree/entropy-matched null** expose and remove the `d_VI` hub-entropy leakage (`scale_free` shuffled AUROC $= 0.627 \to 0.500$)?
5. **Dynamic Rewiring Ground-Truth Fix**: Evaluate `dynamic_rewiring` separately against $G_{\mathrm{init}}$, $G_{\mathrm{final}}$, $D_{\mathrm{mean}}$, AND sliding-window observation (last 300 samples vs full 1500 samples).

---

## 2. Falsification Criteria

- **Falsify H006** if Wolff cluster sampling ($T_{\mathrm{eff}} > 400$) keeps `lattice_2d` and `regular` $\rho_S(d_{\mathrm{NVI}}, d_G) > 0.85$ at $\beta = 1.00$ without collapsing.
- **Falsify H007** if at matched $\bar{\rho}_{\mathrm{nn}} = 0.50$, `tree` still lags behind `erdos_renyi` even after controlling for $\mathrm{diam}(G)/\xi$ (i.e., $R^2$ of $\rho_S$ vs $\mathrm{diam}/\xi$ is $< 0.50$).
- **Falsify H008** if stitched graph geodesic distance $d_{\hat{G}}$ fails to maintain $\rho_S > 0.85$ on `lattice_2d` and `tree` at $N = 144$ (where direct `d_NVI` falls below $0.55$).
- **Falsify H009** if noisy-XOR/collider dynamics fail to trigger $>1\%$ triangle violations in $1 - |\rho|$ and $d_{\mathrm{TV\text{-}ind}}$.

---

## 3. Compute Budget & Statistical Plan

- $R = 15$ independent seeds per condition (Wolff $\beta$-sweep, matched-$\bar{\rho}_{\mathrm{nn}}$ sweep, $N$-scaling stitching sweep up to $N=144$, collider test, Miller-Madow audit, dynamic rewiring breakdown).
- Target runtime: < 90 seconds on CPU via Numba Wolff & Glauber kernels; RAM < 500 MB.
