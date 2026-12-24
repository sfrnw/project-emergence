# EXP-008o | Separating changing measurements from curvature feedback

Session 26, RQ02 and RQ03. Predeclare before coding. No stage credit.

## Question

When observations are held fixed, does the curvature term itself make neighbors change? EXP-008n greatly reduced first-step variability with longer histories but failed to recover persistent geometry. Hold empirical information fixed over time. Contrast recomputed curvature with constant curvature and zero curvature. Remove the initial relaxation from the primary comparison. This conditional intervention cannot estimate the causal effect in the coupled spin system.

## Matched deterministic intervention

For each of the six long archives from EXP-008n load W[0], priority, K80, MI[8] (actual first step, slot 1) and W81. Time t=0 means original epoch 80. Preserve the same local mutual top-six selector and endpoint update as EXP-008m. For each of 100 updates use the same MI[8]. D uses the regularized curvature recomputed on the current selected graph, F always uses K80, Z uses zeros. The only difference between D and F is refreshing the curvature matrix, including its selected support. There are no new stochastic draws.

For all states t=0,...,100 save the selected masks and weights. Check the original weight, degree and symmetry constraints every step. For each arm report the count of distinct late masks, mean Jaccard distance over 40 adjacent transitions from t=60 through t=100, and retained fraction, persistent largest component, final near-flat fraction and SD as in EXP-008m over states 60,70,80,90,100. Measure final curvature on the actual graph for every arm. Report the maximum absolute difference in weights from t=60 to 100 relative to the arm's t=60 weights (absolute units). Report count of vertices whose sixth-to-seventh incident weight gap at t=100 is <=1e-10. Do not equate rank flips near floating-point ties with robust turnover.

## Tests

- H050a. Recompute K80 within 1e-10 and reproduce archived W81 in D and F within 1e-12. For F and Z compute the constant target B (minimum of the two normalized endpoint proposals and cap) independently and verify W(t)=B+0.65^t(W(0)-B) at every t within 1e-12. No late changes in F or Z that involve an incident ranking with gap >1e-10 at both times are permitted. Failed controls invalidate interpretation.
- H050b. A strong curvature-only turnover prediction requires at least five seeds where D has mean adjacent Jaccard distance >=0.05, exceeds F by >=0.05, and has >=5 robust late transitions. A transition is robust if at least one changed mutual edge has **both** endpoints' sixth-to-seventh gaps >1e-10 at both times. The null is failure of this conjunction. Any failure refutes this numerical prediction only. Record all changed and robust transitions. A repeated mask does not imply a dynamical cycle.

Report every seed and arm. Give paired D minus F mean and sample SD of distance and retention, exact binomial 95% interval for H050b successes (descriptive conditional on earlier starts). Independent verification by direct endpoint ranks, update replay, and a distinct transport solver on a sample of D states including all final graphs. Preserve failures, no replacements. Single-thread BLAS, 240 seconds wall for primary, 65 MB storage. Use packed symmetric arrays or compression.
