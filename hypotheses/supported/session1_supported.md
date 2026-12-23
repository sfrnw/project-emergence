# Session 1 Supported / Reproduced Claims (Strictly Scoped)

1. **H002 (`[REPRODUCED]` — scoped to classical MRF/Ising inverse recovery, NOT ex-nihilo geometry emergence)**:
   - On all 7 graph families at baseline ($N=36, \beta=0.30, T=1500$, 30 seeds), observer-computable distances recover hidden interaction edges (`AUROC = 0.868–1.000`) and pairwise geodesic rank order (`Spearman = 0.388–0.916`) significantly above shuffled-history and randomized-graph null controls ($p_{\mathrm{Bonf}} < 10^{-10}$).
   - **Mandatory caveats**: Classical 2D MDS Stress-1 is poor (`0.58–0.75`), unnormalized `d_VI` leaks hub degree via marginal entropy even on temporally shuffled `scale_free` histories (`AUROC = 0.627`), and direct pairwise geodesic recovery decays steadily with system size $N$ due to finite correlation length $\xi(\beta)$.
2. **Exact Metricity of Proven Information/Correlation Metrics (`[REPRODUCED]` within H001)**:
   - `d_VI`, `d_NVI`, `d_JSD_prof`, `d_corr_euclid`, and `d_corr_sine` passed 100% of exact metric-axiom checks (0 triangle violations across all runs, including the F1 frustrated $\pm J$ spin-glass test).
3. **Non-Preference for $d = 3$ in Sampled Rewriting Rules (`[OBSERVED]` narrowly within EXP-002)**:
   - Across 420 valid runs of 10 coordinate-free rewriting rules ($N = 180$), median $\hat{d}_S = 1.85$ (IQR `[1.44, 2.51]`), median $\hat{d}_V = 1.91$ (IQR `[1.68, 2.45]`); after size-scaling drift audit ($N = 80 \to 320$), 0/10 rules converge to a stable $d \ge 1.5$ Euclidean manifold.
