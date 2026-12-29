# EXP-070: Curvature-Canceling $\lambda$-Scale H-REMD — Asymmetric Magnetization Pumping & Emergent 2D Flat Space Across $N = 36, 48, 64$ Without Target-4, Tarjan/BFS, Global Moves, or Wolff Clusters

**Status**: `PRE-REGISTERED (FROZEN BEFORE CODE AND PRIMARY DATA)`  
**Date**: 2026-12-29  
**Companion Proof**: [Proposed Theorem #27 (`lambda_scale_hremd_pumping_theorem.md`)](../../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md)  
**Lean 4.37.1 Formal Verification**: [`mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean`](../../mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean) (`7` new core theorems verified via `lake build` + `CheckAxioms.lean`, zero `sorry`, zero `native_decide`, zero custom axioms; `51` total verified Lean 4 theorems across `10` modules)  
**Predecessors**: `EXP-054` (Theorem #19 zero target-4), `EXP-056` (Theorem #20 strictly local radius-3 dynamics), `EXP-064` (Theorem #24 unified wedge-local dynamics & bipartite magnetization-defect law), `EXP-068` (Theorem #25 universal non-bipartite magnetization energy gap & symmetric-swap deadlock diagnosis)

---

## 1. Scientific Question & Exact Cure of `EXP-068`'s Symmetric-Swap Deadlock

In `EXP-068`, combining pure 1-hop wedge cost ($\alpha\binom{d_v}{2}$, zero target degree `4`) with 100% strictly local radius-3 dynamics (`L2 + L3 + LS` + single-spin heat-bath, zero Wolff clusters, zero Tarjan/BFS) achieved `42/42` exact single-component conservation and the first-ever zero-target-4, zero-Wolff, zero-Tarjan $N = 48$ flat 2D crystal (`diagonal-6-8-0`, certified MILP `12`), **yet refuted `H097a/b/c`** (`|M| = 0` recovery only `10/16` vs `8/16` single-replica, `p = 0.363`).

Adversarial forensic analysis (`reports/negative_results/adversarial_review_exp068.md`) and our companion Lean-4-verified **Proposed Theorem #27** (`LambdaScaleHremdPumping.lean`) identify the exact mathematical root cause and its exact cure:
- **Root cause (`EXP-068` Frustration-H-REMD zero-bias deadlock)**: Keeping $H_{\mathrm{base}}(G)$ identical across all replicas cancelled the $2\Delta|M|$ magnetization energy gap identically out of the swap exponent. Between any two bipartite states ($E_{\mathrm{frust}} = 0$), $\Delta_{\mathrm{swap}}^{\mathrm{frust}} = 0$ identically — forward and reverse swaps both accepted with probability $1$, exerting **strictly zero downward pumping bias** toward $|M| = 0$.
- **Exact cure (Curvature-Canceling $\lambda$-Scale H-REMD)**: Scale **both** antiferromagnetic spin coupling and wedge cost jointly as $(J_k, \alpha_k) = \lambda_k (J_0, \alpha_0)$ with fixed ratio $|J_k|/\alpha_k = |J_0|/\alpha_0 = 7.0 \in (6, 8)$ across $1 = \lambda_0 > \lambda_1 > \dots > \lambda_{K-1} > 0$, while keeping the geometric curvature and congestion terms **identical** across all replicas at common inverse temperature $\beta_0 = 1/T_0$:
  $$H_k(G, S) := \lambda_k H_{\mathrm{ws}}(G, S) + \gamma_0 H_{\mathrm{curv}}(G) + \eta_0 H_{\mathrm{cong}}(G).$$
  Proposed Theorem #27 proves in Lean 4.37.1 that:
  1. **Exact $O(N)$ curvature & congestion cancellation**: Both $\gamma_0 H_{\mathrm{curv}}$ and $\eta_0 H_{\mathrm{cong}}$ cancel identically from the adjacent-replica swap log-weight:
     $$\Delta_{\mathrm{swap}}^{(\lambda)}(X_k, X_{k+1}) = \beta_0(\lambda_k - \lambda_{k+1})\bigl(H_{\mathrm{ws}}(X_k) - H_{\mathrm{ws}}(X_{k+1})\bigr).$$
  2. **Strict asymmetric downward $|M| \to 0$ pumping**: For any cold imbalanced state $X_k$ ($|M_k| > 0$) and warm balanced degree-4 bipartite state $X_{k+1}$ ($H_{\mathrm{ws}}(X_{k+1}) = N f(4)$),
     $$\Delta_{\mathrm{swap}}^{(\lambda)}(X_k, X_{k+1}) \ge 2\beta_0(\lambda_k - \lambda_{k+1})\Delta|M_k| > 0 \quad (\text{acceptance prob } = 1),$$
     while the reverse swap moving $|M_k| > 0$ back into the colder replica is exponentially suppressed by $\le \exp\bigl(-2\beta_0(\lambda_k - \lambda_{k+1})\Delta|M_k|\bigr)$. More generally, strict downward pumping persists whenever the warm balanced state's thermal wedge excess satisfies $\varepsilon := H_{\mathrm{ws}}(X_{k+1}) - N f(4) < 2\Delta|M_k|$.
  3. **Scale-invariant non-melting degree-4 preservation**: Every replica $\lambda_k > 0$ maintains unique vertexwise degree minimizer $d = 4$ and full geometric regularization $\gamma_0 H_{\mathrm{curv}} + \eta_0 H_{\mathrm{cong}}$ (preventing high-degree star/clique collapse), while lowering single-spin flip barriers linearly in $\lambda_k$.

`EXP-070` directly tests whether Curvature-Canceling $\lambda$-Scale H-REMD cures `EXP-068`'s deadlock head-to-head against paired single-replica annealing and matched spinless controls across $N = 36, 48$ and scales prospectively to $N = 64$.

---

## 2. Frozen Hamiltonian, Dynamics, and Paired Arms

### 2.1 Zero-Target-4 Target Hamiltonian ($k = 0$, $\lambda_0 = 1.0$)
$$H(G, S) = \underbrace{|J_0|\sum_{\{u, v\} \in E(G)} S_u S_v + \alpha_0\sum_{v \in V}\binom{d_v}{2}}_{H_{\mathrm{ws}}(G, S)} + \underbrace{\gamma_0\sum_{e \in E(G)} \kappa_{\mathrm{OR}}^{(1/2)}(e)^2}_{H_{\mathrm{curv}}(G)} + \underbrace{\eta_0\sum_{u < v}\max\bigl(0, (A^2)_{uv} - 2\bigr)^2}_{H_{\mathrm{cong}}(G)},$$
with $|J_0| = 28.0$ ($J_0 = -28.0$), $\alpha_0 = 4.0$ ($r = |J_0|/\alpha_0 = 7.0$, $\Delta = 4.0$, $f(4) = -32.0$), $\gamma_0 = 10.0$, $\eta_0 = 2.0$, and `lam4 == 0.0` (zero target-4) on all `46/46` runs.

### 2.2 100% Strictly Local Radius-3 Kernel $\mathcal{K}_{\mathrm{loc}}$
Identical to Theorem #20 & `EXP-064`/`EXP-068`: `L2` + `L3` + `LS` + radius-1 single-spin heat-bath (**zero Wolff clusters**, **zero Tarjan/BFS**, **zero global pair picks**, **zero global 2-switches**, **zero global $|E|$ Hastings ratios**, **zero target-4**).

### 2.3 Frozen Protocol, Fresh Seed Stream & Paired Arms (`46` Primary Runs)
- **Master RNG**: `numpy.random.SeedSequence([70070, 149])` (strictly disjoint from all prior experiments and scratch calibration seeds `[70999, *]`).
- **Paired Initial States**: Connected ER($N, 4.5 / (N - 1)$) + random $S_0 \in \{-1, +1\}^N$ shared identically across arms at each $(N, \text{seed})$.
- **Arm 1 — `lambda_hremd_local_2d`** (`20` runs: $N = 36, s = 0..9$; $N = 48, s = 0..5$; prospective $N = 64, s = 0..3$):
  - **Stage A (Curvature-Canceling $\lambda$-Scale H-REMD)**:
    * Replica ladders (fixed common $T_0 = 0.65$ during main mixing rounds, $J_k = -\lambda_k |J_0|$, $\mu_k = 0.0$, $\alpha_k = \lambda_k \alpha_0$, $\gamma_0 = 10.0, \eta_0 = 2.0$):
      - $N = 36$ ($K = 7$): $\lambda = (1.00, 0.65, 0.42, 0.27, 0.175, 0.115, 0.072)$, `65` main rounds $\times$ `95` local steps (`p2 = 0.20, p3 = 0.35`, `48` spin picks/step, $T_0 = 0.65$) + `10` deep-relaxation rounds $\times$ `220` local steps (`p2 = 0.14, p3 = 0.26`, `48` spin picks/step, $T = 0.65$ for first `5`, $T = 0.55$ for final `5`).
      - $N = 48$ ($K = 8$): $\lambda = (1.00, 0.70, 0.48, 0.33, 0.22, 0.148, 0.098, 0.066)$, `65` main rounds $\times$ `100` local steps (`p2 = 0.20, p3 = 0.35`, `64` spin picks/step, $T_0 = 0.65$) + `10` deep-relaxation rounds $\times$ `300` local steps (`p2 = 0.14, p3 = 0.26`, `64` spin picks/step, $T = 0.65$ for first `5`, $T = 0.55$ for final `5`).
      - $N = 64$ ($K = 9$): $\lambda = (1.00, 0.73, 0.53, 0.38, 0.27, 0.190, 0.135, 0.096, 0.068)$, `70` main rounds $\times$ `100` local steps (`p2 = 0.20, p3 = 0.35`, `80` spin picks/step, $T_0 = 0.65$) + `10` deep-relaxation rounds $\times$ `320` local steps (`p2 = 0.14, p3 = 0.26`, `80` spin picks/step, $T = 0.65$ for first `5`, $T = 0.55$ for final `5`).
    * After every round, execute one even + one odd exact Metropolis adjacent swap sweep (alternating `(even, odd)` / `(odd, even)` order by round parity for time-reversibility) using $\Delta_{\mathrm{swap}}^{(\lambda)} = \beta_{\mathrm{cur}}(\lambda_k - \lambda_{k+1})(H_{\mathrm{ws}}(X_k) - H_{\mathrm{ws}}(X_{k+1}))$. Mean swap rates are logged over the constant-$T_0 = 0.65$ main rounds.
  - **Stage B (Cold Target Replica $k = 0$ ONLY, unmodified $J = -28.0, \mu = 0.0, \alpha = 4.0, \gamma = 10.0, \eta = 2.0$)**:
    * Frustration cleanup: `(0.70, 6000, 6, 0.08, 0.25)`, `(0.55, 6000, 6, 0.04, 0.15)`.
    * Local annealing waves: $W = 6$ waves at $N = 36$ ($T_{\mathrm{hi}}$ linearly spaced `0.64 -> 0.40`); $W = 7$ waves at $N = 48$ and $N = 64$ ($T_{\mathrm{hi}}$ linearly spaced `0.66 -> 0.38`). Each wave: `(T_hi, 7000, 4, 0.008, 0.050)` + `(0.44, 12000, 4, 0.002, 0.025)`, `(0.36, 12000, 4, 0.001, 0.020)`, `(0.28, 12000, 4, 0.001, 0.015)`, `(0.22, 12000, 4, 0.001, 0.010)`.
    * Quench: `(0.12, 8000, 4, 0.001, 0.010)`, `(0.04, 8000, 4, 0.001, 0.010)`.
- **Arm 2 — `single_replica_local_ref`** (`16` paired runs: $N = 36, s = 0..9$; $N = 48, s = 0..5$):
  - Identical `EXP-064`/`EXP-068` single-replica Phase 0 (`76,000` steps from $T = 16.0 \to 0.70$) followed by the **exact same** Stage B schedule as Arm 1 (`6` waves at $N = 36$, `7` waves at $N = 48$, $J = -28.0, \mu = 0.0, \alpha = 4.0$) so Stage A ($\lambda$-Scale H-REMD vs single-replica cooling) is the sole controlled variable.
- **Arm 3 — `lambda_hremd_spinless_ctrl`** (`10` paired runs: $N = 36, s = 0..5$; $N = 48, s = 0..3$):
  - Matched spinless wedge-local control ($J_k = 0.0, \mu_k = \lambda_k |J_0|, \alpha_k = \lambda_k \alpha_0, \gamma_0 = 10.0, \eta_0 = 2.0$, identical $N f(4) = -32N$ flat ground-state energy, zero spins) running the exact same Stage A (scaling $H_{\mathrm{ws}}^{\mathrm{spinless}} = -|J_0||E| + \alpha_0 \sum_v \binom{d_v}{2}$ by $\lambda_k$) + Stage B schedule as Arm 1.

---

## 3. Pre-Registered Hypotheses and Pass/Fail Gates

### `H099a`: Curvature-Canceling $\lambda$-Scale H-REMD Cures the Magnetization Bottleneck & Grows Zero-Target-4 Flat 2D Crystals Across $N = 36, 48, 64$
1. **Structural, Locality & Theorem #27 Integrity**: `46/46` (`100%`) runs conserve exact single-component connectivity (`n_components == 1`) with zero Tarjan/BFS, zero Wolff, zero target-4 (`lam4 == 0.0`), and zero global moves; `46/46` (`100%`) satisfy the Lean-4-verified Universal Non-Bipartite Magnetization Energy Gap bound (`0` violations).
2. **Asymmetric $|M| \to 0$ Pumping & Swap Flow**:
   - Across the `16` core `lambda_hremd_local_2d` runs ($N = 36, 48$): **`>= 13/16` (`>= 81.25%`)** pooled runs reach exact **`|M| == 0`** (including **`>= 9/10` (`>= 90%`)** at $N = 36$), **`16/16` (`100%`)** achieve exact bipartition (`frust == 0`), and **100% of adjacent replica swap pairs** at both $N = 36$ (`6` pairs) and $N = 48$ (`7` pairs) exhibit mean acceptance rate **`>= 0.10`** (`>= 10%`).
3. **2D Crystallization, Intrinsic Geometry & Prospective $N = 64$ Scaling**:
   - At $N = 36$ (`10` runs): **`>= 5/10` (`>= 50%`)** exact non-thin `A01` flat 2D crystals (all with `|M| == 0`, `systole >= 6`) AND mean `frac_d4 >= 0.95` AND mean `rms_kappa <= 0.05`.
   - At $N = 48$ (`6` runs): mean `frac_d4 >= 0.92`, mean `rms_kappa <= 0.095`, mean `d_s_loc_15 >= 1.65`, mean `reeb_1width >= 5.50`, **`6/6` (`100%`) certified-optimal HiGHS MILP (`mip_rel_gap = 0.0`, `time_limit = 120s`, `opt == True`)**, mean certified balanced cut **`>= 10.5`**, AND `100%` of `|M| == 0` $N = 48$ graphs satisfy certified balanced cut **`>= 10`**.
   - At $N = 64$ (`4` prospective scaling runs): **`4/4`** connected & bipartite (`frust == 0`), **`>= 2/4` (`>= 50%`)** exact `|M| == 0`, mean `frac_d4 >= 0.90`, mean `d_s_loc_15 >= 1.70`, and mean `reeb_1width >= 6.00`.

### `H099b`: Direct Paired Superiority Over Single-Replica Strictly Local Annealing (`16` Paired Runs)
On the `16` identically paired runs (`10` at $N = 36$, `6` at $N = 48$), `lambda_hremd_local_2d` strictly outperforms `single_replica_local_ref`:
1. **Pooled `|M| == 0` recovery**: exact one-sided paired sign test **`p < 0.05`** (strictly more `|M| == 0` wins than losses).
2. **Pooled `frac_d4`**: exact one-sided paired sign test **`p < 0.05`** AND strictly higher mean `frac_d4` at **both** $N = 36$ and $N = 48$.
3. **Pooled crystallization & curvature**: strictly more exact non-thin `A01` flat 2D crystals pooled across $N = 36 + 48$ AND strictly lower pooled mean `rms_kappa`.

### `H099c`: Causal Necessity of Antiferromagnetic Spins Under $\lambda$-Scale H-REMD (`10` Paired Control Runs)
1. `lambda_hremd_spinless_ctrl` produces **`0/10`** exact flat 2D crystals and **`0/10`** bipartite graphs.
2. On the `10` paired seeds ($N = 36, s = 0..5$; $N = 48, s = 0..3$), `lambda_hremd_local_2d` beats `lambda_hremd_spinless_ctrl` **`10/10`** on exact bipartition (exact one-sided sign test **`p < 0.002`**, exact `p = 0.000977`) AND achieves strictly lower `rms_kappa` (exact one-sided paired sign test **`p < 0.05`**).

---

## 4. Verification, Artifacts, Resource Budgets & Evidence Ledger Policy
- **Pre-data unit tests** (`tests/test_exp070.py` + `tests/test_lean_proofs.py`): must pass `100%` before primary data, including:
  1. Exact $N = 5$ `728`-connected-graph joint 2-replica $\lambda$-Scale H-REMD Boltzmann detailed-balance test (`z < 3.5` on both replicas simultaneously, `0` disconnections);
  2. Exact curvature & congestion cancellation identity + asymmetric $|M| \to 0$ pumping vs Frustration-H-REMD zero-bias numerical check;
  3. Exact graph-permutation equivariance of $H_{\mathrm{ws}}$, $\Delta_{\mathrm{swap}}^{(\lambda)}$, and `exact_min_bisection_optimal`;
  4. Strictly local / zero-target-4 / zero-Wolff / zero-Tarjan source-code lock.
- **Standalone verifier** (`reports/verification/check_070.py`): independently recomputes all `46/46` archived graphs (exact HiGHS LP curvatures, congestion, energies, bipartition, magnetization, Lean 4 gap bounds, `A01` surface classifications, local spectral dimensions, Reeb 1-widths, `6/6` certified-optimal $N = 48$ MILPs) + `>= 2` bit-exact full replays with `0` mismatches.
- **Warm-paper visual**: `assets/exp070-lambda-hremd-space.png` (`#FAF7F0`, `min_corner_luma >= 210`).
- **Resource budgets**: `max_workers = 4`, target wall time `<= 420 s` (`46` runs on shared host), archived `results/EXP-070/` `<= 15 MB`.
- **Evidence ledger policy**: Conservative hold pending independent Role 6 audit; if all `3/3` gates (`H099a/b/c`) pass with `0` verifier mismatches and Proposed Theorem #27 is certified, supports advancing **`SPACE: 3/4 -> 4/4`**, certified theorems (`+1`), and Lean 4 formalizations (`44 -> 51`).
