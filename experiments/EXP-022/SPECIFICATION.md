# EXP-022 Specification — Unified Coordinate-Free Emergence: Blind Metric Recovery, 2D Ising vs Bethe Criticality & Bijective Geodesic Light Cones on Archived `EXP-017` Crystallized Surfaces

**Status**: PRE-REGISTERED (Frozen strictly before code or results; Golden Library Rule #1)  
**Date**: 2026-12-27  
**Track**: Parallel Neon track (`branch: neon/exp022-reality`, isolated worktree `project-emergence-neon`)  
**Primary RQs**: `RQ01` (Metric from correlations), `RQ04`/`RQ06` (Reversible time & causal cones), `RQ09` (Critical universality), `RQ15` (Coordinate-free unification without supplied lattices)  
**Hypotheses**: `H070a` (Blind spin-correlation adjacency & metric recovery separating emergent surfaces, RRGs, and chains), `H070b` (Double critical crossover: 2D Ising criticality at $\beta_c^{2D}$ vs Bethe/Mean-Field criticality at $\beta_c^{\text{RRG-4}}$ on coordinate-free crystallized surfaces vs degree-matched RRGs), `H070c` (Coordinate-free bijective bipartite graph CA: exact `0`-error reversibility, exact geodesic light cones, 1-bit Loschmidt echo irreversibility, and slower 2D causal spreading vs exponential RRG scrambling)  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([22022, 45])`  
**Archived Coordinate-Free Substrates**: All `59` defect-free flat closed surfaces crystallized from random 4-regular bipartite graphs in `results/EXP-017/paths.npz` (`two-square` rule, `reached == True`: `24` at `N = 36`, `23` at `N = 48`, `9` at `N = 64`, `3` at `N = 80`), all `15` archived `N = 48` `curvature`-rule `chain` graphs, plus `59` freshly generated degree-matched, bipartition-matched random 4-regular bipartite controls (`N = 36, 48, 64, 80`) — **ZERO supplied coordinates, ZERO face lists, ZERO supplied lattices**.

---

## 1. Scientific Motivation — Testing Multiple Emergent Pillars on One Coordinate-Free Substrate

Stages 4 (`TIME = 2/4`), 5 (`OBJECTS = 2/4`), and 6 (`SCALE = 2/4`) are all hard-capped at `2/4` because their benchmarks ran on **supplied periodic 2D lattices** ($\mathbb{Z}_L^2$). Meanwhile, Sessions 38–41 (`EXP-017`) demonstrated that a local two-square rule crystallizes coordinate-free random 4-regular bipartite graphs into defect-free flat tori and Klein bottles up to `N = 80`.

`EXP-022` tests whether **three distinct emergent physical pillars** (`METRIC`, `SCALE`, and `TIME / CAUSALITY`) simultaneously hold on those **exact archived coordinate-free crystallized graphs** (`results/EXP-017/paths.npz`, given ONLY as unlabelled adjacency lists with vertex labels randomly permuted before observation!) and cleanly separate from degree-matched, bipartition-matched random 4-regular graphs (RRG-4) and 1D-like emergent chains:

- **Scope Honesty (No Overclaiming)**: The crystallized substrates inherit `EXP-017`'s explicit caveats — degree 4, bipartition, and the two-squares-per-edge interaction are inputs to the graph-crystallization rule, `N <= 80` lies below the fixed-$\beta$ sphere-foam crossover proved in `EXP-019`, and spin/CA dynamics run on the frozen crystallized graphs rather than co-evolving simultaneously with edge rewrites. `EXP-022` therefore tests a **staged coordinate-free unification benchmark**, NOT a single unified rule for all of `REALITY`.

---

## 2. Exact Protocols & Observables

### Part A — Blind Spin-Correlation Metric & Adjacency Recovery (`H070a`, `METRIC` on Emergent Space)
For all `59` crystallized surfaces (`N = 36 [24], 48 [23], 64 [9], 80 [3]`), `59` matched random 4-regular bipartite graphs (RRG-4, same sizes/counts), and `15` archived `N = 48` chains (`133` graphs total):
1. Apply an independent random vertex permutation $\pi$ to the graph before generating data (so vertex indices carry zero structural hint).
2. Generate `T = 12,000` Wolff-cluster Ising spin samples (`2` Wolff cluster updates between recorded samples after `200` burn-in updates) at subcritical coupling $\beta = 0.26 < \beta_c^{\text{RRG-4}} = 0.3466 < \beta_c^{2D} = 0.4407$.
3. Feed **ONLY** the raw spin matrix $S \in \{\pm 1\}^{T \times N}$ to a blind, permutation-equivariant inverse-covariance (precision) Bonferroni edge estimator: compute sample correlation $R$, regularized precision $\hat{\Theta} = R^{-1}$, partial correlations $\hat{\rho}_{ij} = -\hat{\Theta}_{ij} / \sqrt{\hat{\Theta}_{ii}\hat{\Theta}_{jj}}$, Fisher-$z$ statistic $z_{ij} = \sqrt{T - N - 1}\operatorname{arctanh}(\hat{\rho}_{ij})$ (with Bartlett lag-1 effective sample correction $\hat{T}_{\mathrm{eff}}$), and retain edge $(i, j)$ iff two-sided $p_{ij} < 0.05 / \binom{N}{2}$.
4. Undo $\pi$ strictly for evaluation: record edge-recovery `F1` against ground truth, geodesic shortest-path Spearman correlation `rho_S` between the blindly inferred graph $\hat{G}$ and true $G$, and the **blindly inferred** mean shortest-path distance $\bar{d}(\hat{G})$ and diameter $\mathrm{diam}(\hat{G})$.

### Part B — Double Critical Crossover: 2D Ising vs Bethe/Mean-Field RRG-4 (`H070b`, `SCALE` Without a Supplied Lattice)
Across all `59` crystallized surfaces and `59` matched RRG-4 controls (`N = 36, 48, 64, 80`), run Wolff cluster Ising MCMC (`300` burn-in cluster updates + `8,000` recorded samples separated by `3` Wolff updates) at TWO exact analytical critical couplings:
- **2D Ising critical point**: $\beta_c^{2D} = \frac{1}{2}\ln(1 + \sqrt{2}) \approx 0.440687$;
- **4-regular Bethe/RRG critical point**: $\beta_c^{\text{RRG-4}} = \operatorname{arctanh}(1/3) \approx 0.346574$.

For every chain, verify first-zero Sokal effective sample size $T_{\mathrm{eff}}(|m|) \ge 100$ (`0` under-equilibrated chains allowed!) and measure:
- Binder cumulant $U_4 = 1 - \frac{\langle m^4 \rangle}{3 \langle m^2 \rangle^2}$,
- Connected magnetic susceptibility $\chi_{\mathrm{conn}} = N \beta (\langle m^2 \rangle - \langle |m| \rangle^2)$,
- Full susceptibility $\chi_{\mathrm{full}} = N \beta \langle m^2 \rangle$, and magnetization $\langle |m| \rangle$.

### Part C — Coordinate-Free Bijective Bipartite Graph Automaton (`H070c`, `TIME / CAUSALITY` Without a Supplied Lattice)
For every bipartite graph $G = (A \sqcup B, E)$ (2-coloring computed purely from BFS — zero coordinates!), define the **strictly local, coordinate-free, bijective alternating-sublattice graph automaton**:
- Even tick $t$: for every $v \in A$, $s_v(t+1) = s_v(t) \oplus f\big(\sum_{u \in N(v)} s_u(t)\big) \pmod 2$; $s_w(t+1) = s_w(t)$ for $w \in B$.
- Odd tick $t$: for every $v \in B$, $s_v(t+1) = s_v(t) \oplus f\big(\sum_{u \in N(v)} s_u(t)\big) \pmod 2$; $s_w(t+1) = s_w(t)$ for $w \in A$.
- Nonlinear update function: $f(k) = \mathbf{1}[k \in \{1, 2\}]$ (each half-step is an exact self-inverse involution, so forward $T$ steps and backward $T$ steps invert each other bit-for-bit with **`0` errors** on ANY bipartite graph!).

On all `59` crystallized surfaces, `59` matched RRG-4 controls, and `15` `N = 48` chains (`16` fresh random bit seeds per graph):
1. **Exact Reversibility (`T = 40`)**: Verify `0` bit errors on BOTH `F^{-40}(F^{+40}(s_0)) == s_0` AND `F^{+40}(F^{-40}(s_0)) == s_0`.
2. **Exact Geodesic Light Cone & Spreading Speed (`T = 16`)**: Starting from a uniform random `p = 0.50` state $s_0$, flip a single random vertex $x_0$ and evolve both copies for `T = 16` ticks. Verify strict geodesic light-cone bound $\max \{ d_G(x, x_0) : \Delta(x, t) = 1 \} \le t$ (`0` superluminal violations!), and measure:
   - Early damage fraction at fixed causal radius **`t = 3`**: $f_{\mathrm{dmg}}(t = 3) = M(3) / N$ (at `t = 3`, a 2D surface ball covers far fewer vertices than an RRG-4 tree ball!).
   - **Half-scrambling arrival time $t_{25}$**: first tick $t$ where damaged fraction $M(t) / N \ge 0.25$ (strictly longer on 2D crystallized surfaces than on exponential small-world RRGs, and shorter than on 1D chains!).
3. **1-Bit Geodesic-Ball Loschmidt Echo (`T = 24`)**: Initialize a localized geodesic-ball droplet $B_G(x_0, r_0)$ (choosing smallest $r_0$ with $|B_G(x_0, r_0)| \ge N/4$, filled with `1`s inside and `0`s outside — 100% coordinate-free!). Evolve forward `24` ticks, flip 1 random bit at $t = 24$, rewind `24` ticks; compare exact unperturbed rewind (`0` bit errors) against 1-bit perturbed echo Hamming distance $H_{\mathrm{echo}}$ and exterior escape fraction $f_{\mathrm{out}}$.

### Part D — Real-Data 3D Rotating Causal-Wave Animation (`Show It Moving` Rule)
Using `src/emergence/layout3d.py`, compute coordinate-free 3D spring embeddings of an archived `N = 80` crystallized torus (`two-square_80_6001`) and its matched `N = 80` RRG-4 control, and record exact bit-verified 1-bit reversible causal-wave frames (`t = 0..14`) into `results/EXP-022/causal_wave_3d_data.json` for a 3D rotating animated GIF (`assets/exp022-3d-causal-wave.gif`) and interactive HTML5 viewer (`visualizations/interactive/exp022_3d_causal_wave.html`).

---

## 3. Pre-Registered Hypotheses & Pass/Fail Gates

All 95% CIs use `2,000` deterministic bootstrap resamples over graphs.

### `H070a` — Blind Spin-Correlation Metric & Emergent Geometry Recovery
- **`H070a_g1_blind_graph_and_geodesic_recovery`**: Across all `59` crystallized surfaces, blind spin-correlation inference achieves per-size mean `F1 >= 0.97` AND per-size mean geodesic Spearman `rho_S >= 0.96` at every `N in {36, 48, 64, 80}` (and overall mean `F1 >= 0.98`, `rho_S >= 0.97`).
- **`H070a_g2_blind_geometric_hierarchy`**: Purely from the blindly inferred graphs $\hat{G}$, crystallized surfaces have strictly larger mean shortest-path distance $\bar{d}(\hat{G})$ than matched RRG-4 controls at EVERY size `N in {36, 48, 64, 80}` (non-overlapping 95% CIs at `N = 36, 48, 64`, and `min(surf) > max(rrg)` at `N = 80`), AND at `N = 48` satisfy strict three-way ordering $\bar{d}(\text{RRG-4}) < \bar{d}(\text{Surface}) < \bar{d}(\text{Chain})$ with non-overlapping 95% CIs.

### `H070b` — Double Critical Crossover (2D Ising vs Bethe/Mean-Field RRG-4 Without a Supplied Lattice)
- **`H070b_g3_equilibration_certificate`**: `100%` of all `236` Wolff Ising chains (`118` graphs × `2` couplings) clear first-zero Sokal $T_{\mathrm{eff}}(|m|) \ge 100$.
- **`H070b_g4_double_critical_crossover`**:
  - At $\beta_c^{2D} = 0.4407$: crystallized surfaces (`N = 64, 80`) sit in the 2D Ising critical Binder window $\overline{U_4} \in [0.55, 0.645]$ (strictly below ordered RRG-4 $\overline{U_4} \ge 0.650$ with non-overlapping 95% CIs at `N = 36, 48, 64`), AND crystallized surface connected susceptibility $\overline{\chi_{\mathrm{conn}}}$ grows monotonically from `N = 36` to `N = 80` and exceeds frozen RRG-4 by at least **`2.5×`** at `N = 64` (non-overlapping 95% CI) and at `N = 80` (`min(surf) > max(rrg)`).
  - At $\beta_c^{\text{RRG-4}} = 0.3466$: crystallized surfaces are disordered ($\overline{U_4}$ strictly lower than at $\beta_c^{2D}$ by `>= 0.25` at `N = 64, 80` and strictly below RRG-4 $\overline{U_4}$ at `N = 36, 48, 64` with non-overlapping 95% CIs), while RRG-4 sits in the Bethe/Mean-Field critical regime ($\overline{U_4} \in [0.22, 0.46]$ at `N = 64, 80`).

### `H070c` — Coordinate-Free Reversible Dynamics, Geodesic Light Cones & Polynomial vs Exponential Spreading
- **`H070c_g5_exact_graph_reversibility_and_lightcone`**: Across all `133` graphs × `16` seeds (`2,128` runs), strictly **`0`** bit reversal errors (`F^{-40}F^{+40}` and `F^{+40}F^{-40}`) and strictly **`0`** geodesic superluminal light-cone violations (`max d_G <= t` for all `t in 0..16`).
- **`H070c_g6_surface_slower_causal_cone_than_rrg`**: On `N = 64` (non-overlapping 95% CIs) and `N = 80` (`max(surf) < min(rrg)` on `f_dmg(t=3)`), coordinate-free crystallized surfaces exhibit strictly smaller early damage fraction $f_{\mathrm{dmg}}(t = 3)$ AND strictly longer half-scrambling arrival time $t_{25}$ than matched RRG-4 controls, AND at `N = 48` follow the geometric hierarchy $f_{\mathrm{dmg}}(\text{Chain}) < f_{\mathrm{dmg}}(\text{Surface}) < f_{\mathrm{dmg}}(\text{RRG-4})$ with non-overlapping 95% CIs.
- **`H070c_g7_coordinate_free_loschmidt_echo`**: Across all `59` crystallized surfaces, exact unperturbed rewind has `0` bit errors while a 1-bit center flip at `t = 24` shatters geodesic-ball return ($\overline{H_{\mathrm{echo}}} \ge 0.25$ and exterior escape $\overline{f_{\mathrm{out}}} \ge 0.40$ at every `N in {36, 48, 64, 80}`).

---

## 4. Compute Budget & Stage-Credit Policy

- **Compute Budget**: `<= 240 s` total CPU runtime (`emergence.compute.full_speed()`, Numba JIT), `<= 15 MB` generated outputs.
- **Stage-Credit Policy**: Independent Role 6 reviews `EXP-022` and rules conservatively on whether passing `H070a–c` warrants a `REALITY: 0/4 -> 1/4` (`found`: multi-pillar coordinate-free emergence demonstrated on record on one substrate, with explicit caveats that degree-4/bipartition were inputs and dynamics did not co-evolve with graph rewrites) or stays `0/4` until co-evolving unified dynamics are demonstrated.
