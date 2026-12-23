# EXP-010 | H038a & H038b | Inverse Cauchy–Crofton half-perimeter, 3-body O-information, and coordinate-free cut-MI area-law geometry detection

23 December 2026 · Session 14 · RQ01, RQ02, RQ07, RQ15

## Frontier motivation (2024–2026)

Pairwise mutual information alone struggles to distinguish low-dimensional manifolds from expanders or clique gases (`EXP-008c–j`), and misses purely higher-order multi-party dependencies. Two recent 2024–2026 developments point directly beyond pairwise edges:
1. **Arithmetic Tensor Geometry (late-2026 `openai/math`)**: via the Cauchy–Crofton integral-geometry formula, the asymptotic cost of sharing information among three sites in a plane scales with **half the perimeter** of their triangle $\frac{1}{2}(d_{ij}+d_{jk}+d_{ki})$, evaluated by averaging cut-rank across spatial bipartitions.
2. **Higher-Order Information Geometry & O-Information (Rosas–Mediano 2019–2025; 2024–2026 higher-order ML/physics literature)**: triplet total correlation $\mathrm{TC}_3(i,j,k) = H_i + H_j + H_k - H_{ijk}$ and O-information $\Omega_3(i,j,k) = \mathrm{TC}_3 - \mathrm{DTC}_3 = I(i;j)+I(i;k)+I(j;k)-\mathrm{TC}_3$ quantify multi-party redundancy ($\Omega_3 > 0$) vs synergy ($\Omega_3 < 0$).

Can a **100% coordinate-free** observer given *only* raw binary spin histories $H \in \{0, 1\}^{T \times N}$:
1. Relate 3-body total correlation $\mathrm{TC}_3(i,j,k)$ to the induced information **half-perimeter** $\frac{1}{2}P_{ijk}^{\mathrm{info}}$ and separate synergistic 3-body parity (`xor_synergy_null`) from pairwise ferromagnetic substrates via O-information $\Omega_3$ (`H038a`), and
2. Separate **1D Euclidean (`ring_1d`)**, **2D Euclidean (`torus_2d`)**, **hierarchical ultrametric (`tree_binary`)**, and **infinite-dimensional expander (`expander_4reg`)** substrates at **matched size ($N = 64$) and matched nearest-neighbor correlation ($\rho_{\mathrm{nn}} \approx 0.45$)** via the **multivariate cut-MI area-law scaling exponent $\gamma_{\mathrm{cut}}$** along coordinate-free Fiedler sweep cuts (`H038b`)?

## Design frozen before the run

- **Seed schedule**: Collision-free `SeedSequence([1010, geom_id, seed, slot])`, verified `> 60000` and unique across all `60` runs (`6` geometries × `10` seeds).
- **Substrates (`N = 64`, `T = 5000` frames per run, zero coordinates given to observer)**:
  1. `ring_1d`: periodic 64-cycle, Wolff ferromagnetic Ising tuned to match $\rho_{\mathrm{nn}} \approx 0.45$ ($\beta = 0.485$).
  2. `torus_2d`: periodic $8 \times 8$ square torus, Wolff ferromagnetic Ising tuned to match $\rho_{\mathrm{nn}} \approx 0.45$ ($\beta = 0.340$).
  3. `tree_binary`: 64-vertex rooted balanced binary tree (63 edges, $p$-adic bulk), Wolff ferromagnetic Ising tuned to match $\rho_{\mathrm{nn}} \approx 0.45$ ($\beta = 0.485$).
  4. `expander_4reg`: random 4-regular graph (`N = 64`), Wolff ferromagnetic Ising tuned to match $\rho_{\mathrm{nn}} \approx 0.45$ ($\beta = 0.350$).
  5. `xor_synergy_null`: 21 disjoint 3-body parity triples `(A, B, C = A XOR B)` + 1 isolated fair bit (`N = 64`), where all pairwise correlations are identically `0` while each triple has exact $\mathrm{TC}_3 = 1$ bit and $\Omega_3 = -1$ bit!
  6. `iid_white_noise_null`: 64 independent fair bits (zero pairwise and zero 3-body information).
  *(Calibration check: record empirical mean $\rho_{\mathrm{nn}}$ on every ferromagnetic substrate to confirm matched coupling strength within `[0.38, 0.52]`.)*

- **Observables (strictly coordinate-free, computed from $H$ alone)**:
  1. **Part 1 — Inverse Half-Perimeter & 3-Body O-Information (`H038a`)**:
     - Define induced pairwise information distance $d_{uv}^{\mathrm{info}} = -\ln\max(|\hat{\rho}_{uv}|, 10^{-4})$ and triangle half-perimeter $P_{ijk}^{\mathrm{info}}/2 = \frac{1}{2}(d_{ij}^{\mathrm{info}} + d_{jk}^{\mathrm{info}} + d_{ki}^{\mathrm{info}})$.
     - Sample `400` distinct connected/local + random triples per run (specifically: `200` wedges/triples centered on top-2 strongest pairwise partners of sampled vertices to capture non-trivial 3-body signal + `200` uniform random triples; for `xor_synergy_null` and `iid_white_noise_null`, include the exact planted/sequential 21 disjoint triples plus `200` random triples for transparent comparison!).
     - Compute exact plug-in 3-body $\mathrm{TC}_3(i,j,k)$, $\Omega_3(i,j,k)$, Spearman correlation $\rho_S(-\ln \max(\mathrm{TC}_3, 10^{-6}),\, P_{ijk}^{\mathrm{info}}/2)$ on the 200 local triples, and mean O-information $\bar{\Omega}_3$.
  2. **Part 2 — Coordinate-Free Multivariate Cut-MI Area-Law Scaling (`H038b`)**:
     - Reconstruct the sparse interaction graph $\hat{G}$ from $H$ using Session 13's abstention-capable `bartlett_precision_bonf` ($\alpha = 0.05$, zero forced MST edges!).
     - Order vertices strictly by the Fiedler eigenvector $v_2$ of $\hat{G}$'s largest connected component (or unweighted Laplacian when disconnected; strictly permutation-equivariant up to sign reversal $v_2 \mapsto -v_2$, averaging both cut orientations $A_k$ and $V \setminus A_k$ for exact sign invariance!).
     - For balanced cut sizes $k \in \{4, 6, 8, 12, 16, 20, 24, 32\}$, compute the exact regularized multivariate Gaussian mutual information across bipartition $(A_k, V \setminus A_k)$ from the empirical spin correlation matrix $R$ ($\epsilon = 10^{-3}$):
       $$I_{\mathrm{Gauss}}(A_k : V \setminus A_k) = \frac{1}{2}\log_2 \frac{\det(R_{A_k})\det(R_{V \setminus A_k})}{\det(R)}$$
       (Wait: also compute the **random-partition baseline** $I_{\mathrm{Gauss}}^{\mathrm{rand}}(k)$ averaged over 20 random size-$k$ vertex subsets so we measure the **Area-Law Compression Ratio** $\eta_{\mathrm{area}}(k) = I_{\mathrm{Gauss}}(A_k : V\setminus A_k) / I_{\mathrm{Gauss}}^{\mathrm{rand}}(k)$ — testing directly whether Fiedler sweep cuts find dramatically lower-entropy boundaries than random cuts!).
     - Fit the **cut-MI scaling exponent** $\gamma_{\mathrm{cut}}$ by log-log linear regression of $I_{\mathrm{Gauss}}(A_k : V\setminus A_k)$ against $k \in \{4, 8, 12, 16, 24, 32\}$.

## Pre-registered hypotheses & gates

- **`H038a` (Inverse half-perimeter correlation & 3-body synergy discrimination)**:
  Passes if across all `10` seeds per geometry:
  1. On all four ferromagnetic substrates (`ring_1d`, `torus_2d`, `tree_binary`, `expander_4reg`), Spearman correlation between $-\ln \mathrm{TC}_3$ and induced triangle half-perimeter $P_{ijk}^{\mathrm{info}}/2$ on local triples has mean $\ge 0.85$ (confirming monotonic inverse half-perimeter scaling of 3-body information cost!), AND mean $\bar{\Omega}_3 > 0$ (redundancy-dominated),
  2. On `xor_synergy_null`, mean pairwise $|\hat{\rho}| < 0.02$ (invisible to all pairwise metrics) while planted-triple mean $\mathrm{TC}_3 \ge 0.95$ bits and $\bar{\Omega}_3 \le -0.90$ bits (synergy-dominated), strictly separated from `iid_white_noise_null` ($\mathrm{TC}_3 < 0.01$ bits, $|\bar{\Omega}_3| < 0.005$ bits) in `10/10` runs.
- **`H038b` (Coordinate-free cut-MI area-law exponent separates 1D, 2D, tree, and expander at matched $\rho_{\mathrm{nn}}$)**:
  Passes if across all `10` seeds per geometry (at matched $\rho_{\mathrm{nn}} \in [0.38, 0.52]$):
  1. Strict monotonic ordering of mean cut-MI scaling exponent $\gamma_{\mathrm{cut}}$:
     $$\gamma_{\mathrm{cut}}(\text{ring\_1d}) < \gamma_{\mathrm{cut}}(\text{torus\_2d}) < \gamma_{\mathrm{cut}}(\text{expander\_4reg}),$$
     with `torus_2d` in `[0.30, 0.65]` (2D area law $\sim 0.50$), `ring_1d <= 0.15` (1D constant boundary), and `expander_4reg >= 0.70` (volume-law growth), AND Mann-Whitney $p < 10^{-3}$ separating every adjacent pair (`ring_1d < torus_2d`, `torus_2d < expander_4reg`, `tree_binary < torus_2d`),
  2. Half-system area-law compression ratio $\eta_{\mathrm{area}}(32) = I_{\mathrm{Gauss}}(A_{32}) / I_{\mathrm{Gauss}}^{\mathrm{rand}}(32)$ is strictly below `0.20` for `ring_1d` and `tree_binary`, below `0.45` for `torus_2d`, and strictly higher (`>= 0.55`) for `expander_4reg`!

## Scope & budget
- Single CPU, single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`), under 3 minutes, under 10 MB output.
- Like `EXP-001e`, this evaluates coordinate-free **geometry inference from spin histories** (testing 2026 ATG / higher-order information concepts as non-pairwise observables); it does not claim spontaneous dynamical emergence of space without a subsequent plasticity experiment (`EXP-008k` in Session 15).
