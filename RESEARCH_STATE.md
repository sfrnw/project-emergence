# RESEARCH_STATE — Project Emergence (Post-Session 4)

**Last Updated**: 2026-12-23 (End of Session 4 — Independent Role 6 Audit Completed & Accepted)  
**GitHub Repository**: `https://github.com/sfrnw/project-emergence` (`PUBLIC`, branch `main` — synced after every session per user directive)  
**Compute Environment**: Windows 11, Intel Core Ultra 7 165H (16C/22T), 31.4 GB RAM, **NVIDIA RTX A500 Laptop GPU (4 GB VRAM, CUDA 12.8)** verified active with CuPy (`CUPY_ACCELERATORS=""`), Python 3.13.2 isolated `.venv`, ~146 GB free disk space.

---

## 1. Cumulative Scientific Progress (Sessions 1–4)

### Formal Mathematical Results (`[DERIVED]`)
1. **Symmetric-Binary Metric Theorem** (`mathematics\proofs\symmetric_binary_correlation_metric_theorem.md` — Claim 1 & Claim 2 complete): For any binary variables with exact symmetric marginals $P(X_i=1)=1/2$, both $d_{\mathrm{naive}} = 1 - |\rho|$ and $d_{\mathrm{TV\text{-}ind}} = 1 - 2\,\mathrm{TV}(p_{ij}, p_i \otimes p_j)$ coincide with the quotient Hamming metric $2 \min_{\sigma=\pm 1} P(S_i \neq \sigma S_j)$ on $\{\pm 1\}/\mathbb{Z}_2$ (no Griffiths' inequality required). Symmetry is strictly necessary: Role 6's `Bern(2/3)` asymmetric AND-collider breaks $d_{\mathrm{TV\text{-}ind}}$ by exact $5/27 = 18.52\%$ (verified empirically in `EXP-001d`: `18.45%`).
2. **Pure 1-Edge Confluent No-Go Theorem** (`mathematics\proofs\pure_edge_confluent_nogo_theorem.md` — patched with Role 6's exact Robertson–Seymour 2-sum treewidth & resistance bounds): No pure 1-edge synchronous/confluent graph substitution rule $\mathcal{R}_H$ can generate a bounded-degree $d \ge 2$ manifold:
   - If $d_H = 1$: $\mathrm{tw}(G_g) \le \max(\mathrm{tw}(G_0), \mathrm{tw}(H + ab)) \le \max(\mathrm{tw}(G_0), \mathrm{tw}(H)+1) = O(1)$ and $d_S = \frac{2\ln m}{\ln(mr)} < 2$ strictly.
   - If $d_H \ge 2$: $\deg_{G_g}(v) = \deg_{G_0}(v)\cdot d_H^g \to \infty$ exponentially (singular fractal hub blowup).

### Verified Experimental Suites (18 Completed Suites, 4 Adversarial Audits)
- **Information Geometry (`EXP-001`, `001b`, `001c`, `001d`)**:
  - `H009b` **`[DERIVED]`/`[OBSERVED]`**: `Bern(2/3)` collider breaks `d_TV_ind` (`18.45%`) and `1-|rho|` (`26.69%`) in 20/20 seeds while all 5 proven metrics have `0.000%` violations.
  - `H015` **`[REPRODUCED]`**: Fixing Session 3's $O(1/N)$ Wolff thinning bug (`cps = max(6, round(0.45*N))`) + 3-shuffle FWER max-null ridge precision stitching restores exact recovery at $N = 256$ across all 4 graph families: `lattice_2d` (`F1=1.000, rho_S=1.000`), `regular` (`F1=1.000, rho_S=1.000`), `tree` (`F1=0.9996, rho_S=0.996`), `erdos_renyi` (`F1=0.9985, rho_S=0.994`), beating marginal `d_NVI` collapse (`0.081–0.614`). Strictly scoped as classical linear-response paramagnetic Ising recovery (fails pure 3-body XOR).
- **Dimensionality & Rewriting (`EXP-002`, `002b`, `002c`, `002d`)**:
  - `H019` **`[DERIVED]`/`[OBSERVED]`**: RTX A500 GPU (`n_probes=512`) verifies exact `nx.is_isomorphic = True` across all 3 schedules and exact `max_deg = 2 * 2^g` blowup on pure confluent `C04` ($N=2732, d_S=1.924, \mathrm{CV}=1.155$) and `C05` ($N=1460, d_S=2.764, \mathrm{CV}=2.031$). Meanwhile non-circular multi-edge overlapping rules (`R05`, `R07`, `W01`) swing `1.80` to `6.40` dimensions across schedules at $N=1024$ (`0/3` pass).
- **Arrow of Time, Observers, Curvature (`EXP-003`, `004`, `005`)**:
  - `EXP-003` (`margolus_gas`): exact 0-error reversibility & strong Boltzmann entropy growth (`[REPRODUCED]`). **CRITICAL ROLE 6 CATCH**: `simulations\cellular_automata\reversible_ca.py` had a bug flipping `k==2` blocks in `margolus_critters` instead of Toffoli–Margolus's `k==2` identity rule (must fix and re-test in Session 5 `EXP-003b`!).
  - `EXP-004` (`[OBSERVED]`): Bounded observers see different apparent randomness (`0.0002` vs `1.29–2.15` bits) and RG predictability (`65.0%` vs `52.5%`).
  - `EXP-005` (`[OBSERVED]`): Plain Forman-Ricci is 100% degree artifact; exact Ollivier-Ricci tracks short-cycle path redundancy (`r_part = +0.702` SBM, `-0.908` $R_{\mathrm{eff}}$).
- **Universality (`EXP-006`, `006b`)**:
  - `2D Wolff Ising` ($L=16..48$): **`[REPRODUCED]`** exact $\widehat{\gamma/\nu} = 1.776 \pm 0.050$ ($R^2 = 0.9984$, theory `1.750`), $U_4 = 0.608\text{–}0.611$ (theory `0.6107`), disordered LLR `-0.0269`, discrete Hurwitz-zeta FK `KS = 0.0058`.
  - `Kauffman RBN K=2`: **`[REPRODUCED]`** ($\lambda_D=0.987, \tau=1.502$). `Conway Life SOC`: **`[REFUTED]`**.
  - `2D Noisy Majority`: **VETOED (`[UNKNOWN]`)** due to Model-A critical slowing down (`T_eff = 4.9` at 1000 sweeps, $L=48$). Role 6 verified $L^2$-scaled sweeps (`16k–40k`) recover $U_4 \approx 0.61$ & $\gamma/\nu \approx 1.89$; formal full run scheduled for Session 5 (`EXP-006c`).
- **Persistent Objects (`EXP-007`, `007b`)**:
  - White-noise immunity **`[OBSERVED]`**: `0.000` gliders across 120 null trials (`iid_white_noise_null`, `margolus_gas`, `random_bs_null`) vs `conway_life` (`0.55–0.60`/soup, conditional straightness `0.865–0.924`) and `highlife` (`0.40–0.55`/soup).
  - **VETOED (`[UNKNOWN]`)**: `perturbation_survival_rate` radius-8 check had `80%–100%` random-empty-point baseline, and `margolus_critters` used buggy `k==2` inversion. Both scheduled for exact fix in Session 5 (`EXP-007c`).
- **Spontaneous Locality (`EXP-008`, `008b`, `008c`)**:
  - `H014b`, `H016`, `H020` ALL **`[REFUTED]`**: In the clean subcritical regime (`capacity = 0.85`), ALL 4 coordinate-free plasticity rules (including partial-correlation plasticity) pass `0/60` trials and undergo a sharp first-order Birkhoff–Sinkhorn + L1 **dimerization collapse** (`k_eff = 1.05..2.09`, `lcc = 0.081..0.085`), beaten in both connectivity and out-of-sample cross-entropy gain (`+0.0116` vs `+0.0045..+0.0087` bits) by `random_rewiring_ctrl`!

---

## 2. Active Session 5 Research Priorities
1. **Fix `reversible_ca.py` `margolus_critters` (`k == 2` identity)** and run **`EXP-003b`** (true chaotic Loschmidt echo) + **`EXP-007c`** (true Critters gliders + strict $\ge 50\%$ overlap perturbation survival vs empty-point null).
2. **`EXP-006c`**: $L^2$-equilibrated 2D Noisy Majority (`16k–40k` sweeps) + exact discrete Hurwitz-zeta FK cluster MLE to close `H017a` cleanly.
3. **`EXP-009` (Novel Frontier — RQ07 Hierarchical / $p$-adic Bruhat–Tits Geometry)**: Test whether hierarchical tree / $p$-adic Bruhat–Tits spin networks induce Gromov $\delta$-hyperbolic ultrametric boundary information geometry distinct from Euclidean lattices.
4. **`EXP-008d` (Novel Mechanism — `H024`)**: Test whether **concave-return / Shannon-entropy-regularized coordinate-free plasticity** (penalizing extreme concentration $\sum_j W_{ij}\ln W_{ij}$ instead of L1 shrinkage) breaks the Birkhoff–Sinkhorn dimerization trap and achieves connected sparse locality!
