# Adversarial Audit (Role 6) — Hostile Referee Report on Proposed Discrete Einstein–Hilbert Back-Reaction Theorem & Independent Verification of EXP-062 (`H093a`, `H093b`, `H093c`) and Stage 7 `REALITY`

**Reviewer**: Role 6 (Hostile Independent Skeptical Referee & Proof Auditor)  
**Date**: 2026-12-28  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration & Proposed Proof**: `experiments/EXP-062/SPECIFICATION.md`, `mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md` (commit `f29576e`, `2026-12-28 23:04:03 UTC`)
- **Runner, Pre-Data Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-062/run_exp062.py`, `tests/test_exp062.py`, `reports/verification/check_062.py`, `src/emergence/visualize_exp062.py`, `assets/render_exp062_movie.py` (commit `2220a07`, `2026-12-28 23:09:28 UTC`)
- **Primary Data, Visuals & Figure Layout Adjustment**: `results/EXP-062/runs.csv`, `results/EXP-062/summary.json`, `results/EXP-062/final_graphs.npz`, `results/EXP-062/movie_trajectories.json`, `assets/exp062-emergent-gravity.png`, `assets/exp062-matter-curvature-backreaction.gif`, plus a 21-line label-placement/legend update in `src/emergence/visualize_exp062.py` (commit `9f55f87`, `2026-12-28 23:26:55 UTC`)

---

## 1. Executive Summary & Binding Verdicts

1. **Proposed Theorem Verdict — `ACCEPT WITH MINOR EXPOSITIONAL PATCHES` (`proved_theorems: 21 -> 22`, Theorem 22)**:
   - Every numbered statement in Parts 1–5 of `mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md` is **mathematically true and survives hostile adversarial stress-testing with zero counterexamples**:
     - **Part 1 (Kawasaki symmetry, conservation, joint detailed balance, & ergodicity on $\Omega_{N, M}$)**: Exact Kawasaki proposal symmetry $Q_{\mathrm{KM}}(\phi \to \phi' \mid G) = \frac{1}{N}(\frac{1}{d_u} + \frac{1}{d_v})$ with zero global $|E|$ counter holds identically. Exact transition-matrix checks on the full joint state space $\Omega_{3, M}$ ($M \in \{0, 1, 2, 3\}$) and star-hub $\mathcal{K}_{\mathrm{M}}^{k_m}$ matrices ($N \in \{3, 4, 5\}$, $M \in \{0, \dots, N\}$, $k_m \in \{1, 2, 6\}$) at the worst-case boundary $H \equiv 0, g = 0, p_2 = 1$ confirm irreducibility, aperiodicity, positive self-loops, and exact unique uniform equilibrium (while $N = 2, M = 1, g = 0$ is indeed period-2 for $k_m = 1$ and reducible for even $k_m$, confirming $N \ge 3$ is tight).
     - **Part 2 (Exact quadratic-completion identity)**: Algebraically exact. Honest physical distinction confirmed: $H_{\mathrm{EH}}$ has literally **zero** direct $\phi_u \phi_v$ term (and on frozen Ricci-flat space $R_v \equiv 0$, effective attraction is identically zero); when $G$ is dynamical, integrating out $\kappa(e)$ generates both the shared-edge contact binding channel and medium-range $r = 1$ halo/collar sharing at $d_G \in \{1, 2\}$.
     - **Part 3 (Frozen-flat zero-force & curved-well cumulant inequality)**: Every sign and integration limit is exact; numerical quadrature of $\int_0^{\beta g} \mathrm{Var}_{\pi_G(\alpha)}(R)\,d\alpha$ matches $\mathbb{E}_{\pi_G}[R_v] - \bar{R}(G)$ on all curved `EXP-062` graphs to `1.14e-07`.
     - **Part 4 (Universal sharp Ollivier–Ricci upper bounds & non-collapse stability)**: Independent exact SciPy HiGHS LP stress-testing across **`1,772` adversarial and random graphs (`22,845` edges, `9,775` triangle-free edges, `202` 4-regular triangle-free vertices)** — including $K_n$, $K_{a,b}$ (balanced and unbalanced up to $K_{1,10}, K_{2,10}, K_{3,7}$), $Q_3, Q_4$, crown graphs, prisms, wheels, multi-squares, trees with chords, Erdős–Rényi, random regular, random bipartite, and Barabási–Albert hubs — found **zero violations** (`max_gen_viol = +1.11e-16`, `max_tf_viol = +1.67e-16`, `max_Rv_viol = 0.0`, `max_R4tf_viol = 0.0`). The non-collapse stability lower bound is algebraically exact and sharp (`min_slack = +0.000000` across `112` adversarial `(graph, S, phi, params)` tests; `min_slack = +12.675` across all `78` archived `EXP-062` graphs).
     - **Part 5 (Coordinate-free permutation equivariance)**: Sound.
   - **Three minor non-blocking expositional patches** are recommended prior to archival promotion (Section 2.2): (i) explicitly spell out the $k_m \ge 2$ padding path for the "isolated center" state of `K_M^{k_m}` at $g = 0$ in Proof of Part 1, Step 2; (ii) note in Part 2 that $-\frac{g^2}{2\gamma}$ is the unconstrained Gaussian-completion benchmark whereas discrete 4-regular triangle-free graphs saturate $\kappa(e) \le 1/4$ whenever $g > \gamma/2$; and (iii) clarify $-f_v$ (or $W_1$ symmetry) in Proof of Part 4, line 125.

2. **EXP-062 Pre-Registered Gate Verdicts — `H093a [REFUTED]` (`3/4`), `H093b [REFUTED]` (`1/2`), `H093c [REFUTED]` (`1/3`) (`5/9` subchecks PASS, `0/3` gates PASS)**:
   - Pre-registration chronology (`f29576e < 2220a07 < 9f55f87`), post-code immutability, disjoint seed stream `SeedSequence([62062, 131])`, archive budget (`0.2803 MiB <= 15 MB`), `pytest -v tests/test_exp062.py` (`5/5 PASSED`), `reports/verification/check_062.py` (`78/78` HiGHS LP-ORC graphs + `2/2` bit-exact replays, `max_R_err = 8.882e-16`, `max_H_err = 0.0`, `replay_diff = 0.0`, `0` mismatches), and warm-paper visual luma (`247.1` PNG, `246.1` GIF across all 62 frames, zero Cyrillic) all verify cleanly. One soft budget overrun occurred (`237.42 s` vs `<= 210 s`, `+13.1%`), plus a minor 7-column omission in `check_062.py`'s arm-summary check that Role 6 independently closed (`102/102` entries, `max_err = 0.0`).
   - **Forensic physics audit confirms genuine non-collapsed dynamical back-reaction AND pinpoints the exact two mechanisms behind the strict gate failures**:
     - **Zero non-2D collapse**: Every `16/16` `coupled_2p` trajectory maintains `deg_matter == 4.000` (global degree strictly in `[4, 5]`), low triangle ratio (`0.0048` at $N=36$, `0.0087` at $N=48$; `9/16` have zero triangles), flat bulk (`bulk_rms_kappa = 0.080 / 0.118`), and 2D surface diagnostics matching `null_g0_2p` (`reeb_1width = 4.20 / 5.67` vs `4.80 / 5.50`; `d_s_loc_15 = 1.494 / 1.681` vs `1.577 / 1.805`).
     - **Root cause of `H093a s4` & `H093b s1` failure (Single-Particle Cap Metastability)**: Exact energy decomposition reveals that at $M = 1, g = 6.5, \gamma = 10.0$, an isolated $+1.0$ cap on a closed 4-regular torus (`s2`: `H = -465.75`, curvature cost `+8.75`, matter gain `-6.50`) is **metastable (`+2.25` higher in energy)** than the Ricci-flat torus (`s6`: `H = -468.00`), because Gauss–Bonnet balance forces a compensating negative-curvature collar (`+6.25`) on top of the `+2.50` cap edges. Consequently, `coupled_1p_halo` `s0`'s $+1.0$ well **evaporated between `eq_15` and `eq_18`**, leaving `3/10` final graphs (`s0, s1, s6`) completely flat-topped (`max_v R_v == 0.0`), where `fixed_curved_well_probe` mathematically cannot capture a positive well. On all **`7/7` (`100%`)** genuinely curved final graphs, Direction 2 capture succeeded cleanly (`R_probe = +0.467..+1.000`, `d_well = 0.00..1.03` vs `2.87..3.43`).
     - **Root cause of `H093c s1/s2` failure (`4/10` $N=36$ Polaron Self-Trapping)**: Whereas **`N = 48` crushed every attraction/binding bar (`6/6` wins, `mean_d12 = 1.450`, `mean_P1 = 0.806` = `9.06x` null & `11.15x` frozen, `mean_Ple2 = 0.917`)** and bound $M = 2$ dimers genuinely beat the flat torus (`H = -469.50` / `-469.00` vs `-468.00`), `4/10` $N = 36$ runs (`s1, s4, s8, s9`) self-trapped into separated private curvature wells (`+3.25` to `+6.50` single-hop escape barriers, Boltzmann hop rates `4.36e-4` to `1.90e-7` at $T_{\mathrm{eq}} = 0.42$), dragging pooled wins down to `12/16` (`p = 0.0768`).
     - **Halo extent (`r = 1` decomposition)**: The `R_r1 - R_bulk = +0.155` elevation (`+0.062` vs `-0.093`) is genuinely extended to $r = 1$ vertices (providing a real 1-hop attractive gradient), and edge-level decomposition proves it originates primarily from the positively curved matter–neighbor boundary edge $\kappa(p_0, w) \in [+0.125, +0.250]$ (Part 2 mechanism), while the remaining 3 outward edges of $r = 1$ vertices are already neutral-to-negative (`-0.244` to `+0.062`, negative on `5/7` curved seeds), transitioning immediately into the Gauss–Bonnet negative-curvature collar at $r = 2$ (`R_r2 = -0.104`).

3. **BINDING RUBRIC RULING ON STAGE 7 `REALITY` — HOLD STRICTLY AT `0/4` (Total Ledger unchanged at `14/28`)**:
   - `EXP-062` achieves an authentic milestone in architecture (one single coordinate-free strictly local law co-evolving spins, conserved matter, and graph topology with genuine bidirectional back-reaction and zero collapse), **but `0/3` pre-registered primary gates passed (`H093a/b/c [REFUTED]`)**. Under Project Emergence's non-negotiable gate discipline, Stage 7 `REALITY` MUST remain strictly at **`0/4`** (`14/28` total) until a clean pre-registered follow-up resolves both single-particle metastability and polaron self-trapping and passes its primary gates outright. Concrete, quantitatively derived follow-up parameters are provided in Section 5.

---

## 2. Check 1 — Hostile Line-by-Line Audit of the Proposed Theorem

Audited file: `mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md` (`159` lines, frozen in `f29576e`).

### 2.1 Part-by-Part Mathematical & Computational Stress-Test

#### Part 1 — Exact Kawasaki Proposal Symmetry, Conservation, Joint Detailed Balance, & Ergodicity on $\Omega_{N, M}$ (`SOUND`, 1 minor expositional patch)
- **Proposal symmetry (zero global $|E|$ counter)**: For any simple graph $G$ and distinct $\phi, \phi' = \tau_{u,v}(\phi)$ along $\{u, v\} \in E(G)$ with $\phi_u \neq \phi_v$, the unordered pair $\{u, v\}$ is sampled via $(u, v)$ with probability $\frac{1}{N d_u(G)}$ or via $(v, u)$ with probability $\frac{1}{N d_v(G)}$, giving $Q_{\mathrm{KM}}(\phi \to \phi' \mid G) = \frac{1}{N}\left(\frac{1}{d_u(G)} + \frac{1}{d_v(G)}\right)$. Because swapping $\phi_u \leftrightarrow \phi_v$ leaves $G$ and all vertex degrees invariant, $Q_{\mathrm{KM}}(\phi' \to \phi \mid G) = Q_{\mathrm{KM}}(\phi \to \phi' \mid G)$ identically, and $\Delta H_{\mathrm{KM}} = -g(\phi_v - \phi_u)(R_u - R_v)$ is exact.
- **Conservation**: By certified Theorem 20 (`strictly_local_topological_conservation_theorem.md`), `K_graph = K_loc(p_2, p_3, p_s)` strictly conserves the connected-component partition $\Pi(G)$ and satisfies exact detailed balance with Hastings ratio $\equiv 1$; `K_M` strictly conserves $\sum_{v \in V} \phi_v = M$ without altering $G$ or $S$; `K_spin` alters only $S$. Hence $\Omega_{N, M}$ is strictly invariant.
- **Hostile edge-case ergodicity audit ($M \in \{0, 1, N-1, N\}$, $g = 0$, $H \equiv 0$, $p_2 = 1$, deterministic sweeps vs. random mixtures)**:
  - Role 6 constructed the **exact full joint transition matrices** on $\Omega_{3, M}$ ($|\Omega_{3, 0}| = |\Omega_{3, 3}| = 32$, $|\Omega_{3, 1}| = |\Omega_{3, 2}| = 96$) at the hardest degeneracy boundary ($H \equiv 0$, $g = 0$, $p_2 = 1, p_3 = p_s = 0$), verifying exact factor-wise reversibility ($P_{\mathrm{spin}} = P_{\mathrm{spin}}^T$, $P_{\mathrm{M}} = P_{\mathrm{M}}^T$, $P_{\mathrm{G}} = P_{\mathrm{G}}^T$), stationary invariance ($\pi P = \pi$ for uniform $\pi$), positive self-loops, and strict primitivity ($|\lambda_2(P)| < 1$) for both random mixtures and deterministic sweeps $\mathcal{K}_{\mathrm{spin}} \mathcal{K}_{\mathrm{M}}^{k_m} \mathcal{K}_{\mathrm{graph}}$ across $k_m \in \{1, 2, 6\}$ (`16/16` matrix configurations PASS).
  - Role 6 also verified exact $\mathcal{K}_{\mathrm{M}}^{k_m}$ matrices on the star hub $K_{1, N-1}$ at $g = 0$ for all $N \in \{2, 3, 4, 5\}$, $M \in \{0, \dots, N\}$, $k_m \in \{1, 2, 6\}$:
    - All $N \in \{3, 4, 5\}$ passed (`0` failures: irreducible, positive self-loop, primitive).
    - $N = 2, M = 1, g = 0$ failed primitivity at $k_m = 1$ (period-2 oscillation $(1,0) \leftrightarrow (0,1)$ with zero self-loop) and became reducible at $k_m \in \{2, 6\}$, confirming that the hypothesis **$N \ge 3$ is mathematically tight**.
- **Subtle proof gap caught (minor expositional patch #1)**: In Proof of Part 1, Step 2 (line 97), the manuscript writes that while holding $G = K_{1, N-1}$ fixed, `K_M` can apply any star transposition $\tau_{0, i}$ (and remain fixed on $\phi^*$). For a **deterministic sweep** $\mathcal{K}_{\mathrm{spin}}^{k_s} \mathcal{K}_{\mathrm{M}}^{k_m} \mathcal{K}_{\mathrm{graph}}$ with $k_m \ge 2$ (such as $k_m = 6$ in `EXP-062`) at $g = 0$, if $\phi$ is in the "isolated center" state ($\phi_0 = 1, M = 1$ or $\phi_0 = 0, M = N - 1$), a single `K_M` substep has **zero** self-loop at $\phi$. The theorem remains 100% true because applying $\tau_{0, i}$ on substep 1 lands on a state with $N - 2 \ge 1$ matching leaves ($\phi_\ell = \phi_0$), which *does* possess a strictly positive self-loop for the remaining $k_m - 1$ substeps (and conversely, from any state that already has a matching leaf, self-looping $k_m - 1$ times then applying $\tau_{0, i}$ on substep $k_m$ realizes $\tau_{0, i}$ in one sweep). Adding this 2-sentence explanation makes Step 2 completely airtight for all $k_m \ge 1$.

#### Part 2 — Exact Variational Curvature Shift & Curvature-Mediated Binding Identity (`SOUND`, 1 minor expositional note)
- **Algebraic exactness**: $\sum_{v \in V} \phi_v R_v(G) = \sum_{e=\{u, v\} \in E(G)} (\phi_u + \phi_v)\kappa_{\mathrm{OR}}^{(1/2)}(e)$ and completing the square edge by edge yields
  $$\gamma \kappa(e)^2 - g(\phi_u + \phi_v)\kappa(e) = \gamma\!\left(\kappa(e) - \frac{g}{2\gamma}(\phi_u + \phi_v)\right)^2 - \frac{g^2}{4\gamma}(\phi_u + \phi_v)^2$$
  identically, with $(\phi_u + \phi_v)^2 = \phi_u + \phi_v + 2\phi_u\phi_v$ for $\phi_u, \phi_v \in \{0, 1\}$.
- **Physical honesty check ("zero direct $\phi_u \phi_v$" vs. "curvature-mediated effective attraction")**:
  - In the bare Hamiltonian $H_{\mathrm{EH}}$, there is literally **no** $\phi_u \phi_v$ term (verified in both the theorem and the locked Numba kernel `run_exp062.py`).
  - On frozen Ricci-flat space ($R_v \equiv 0$), the effective $\phi_u \phi_v$ interaction is **identically zero** for all $g \in \mathbb{R}$.
  - Only when $G$ is dynamical does curvature back-reaction mediate an effective attraction between particles: (a) a contact channel on shared edges $\{u, v\} \in E(G)$ where $\phi_u = \phi_v = 1$, and (b) a medium-range $d_G = 2$ channel where overlapping $r = 1$ positive-curvature halos share boundary edges and amortize the Gauss–Bonnet negative-curvature collar cost.
- **Minor expositional patch #2**: Part 2 should explicitly note alongside $-\frac{g^2}{2\gamma}\phi_u\phi_v$ that this coefficient is the **unconstrained Gaussian-completion** benchmark (attained only when $\kappa^*(e) = g/\gamma$ is geometrically realizable). By Part 4, on 4-regular triangle-free graphs every edge is capped at $\kappa(e) \le \frac{1}{4}$, so whenever $g > \gamma/2$ (as in `EXP-062`, where $g/(2\gamma) = 0.325 > 0.25$ and $g/\gamma = 0.650 > 0.25$), both boundary and shared edges saturate the $\frac{1}{4}$ cap and the realized binding energy is set by cap-saturated edge sharing plus Gauss–Bonnet collar economy.

#### Part 3 — Exact Frozen-Flat Zero-Force Theorem & Curved-Well Cumulant Inequality (`100% SOUND`)
- **Frozen-flat null**: $\kappa(e) = 0\;\forall e \implies R_v \equiv 0 \implies -g \sum_v \phi_v R_v \equiv 0 \implies \pi_{\mathrm{flat}}(\phi) = \binom{N}{M}^{-1}$ for all $g \in \mathbb{R}$. Exact.
- **Curved-well capture**: Setting $\alpha = \beta g > 0$, $Z(\alpha) = \sum_{v=1}^N e^{\alpha R_v}$, $\pi_G(\alpha)(v) = e^{\alpha R_v}/Z(\alpha)$:
  $$\frac{d}{d\alpha}\mathbb{E}_{\pi_G(\alpha)}[R_v] = \frac{d^2}{d\alpha^2}\log Z(\alpha) = \mathrm{Var}_{\pi_G(\alpha)}(R_v) > 0$$
  whenever $R_v$ is non-constant (since $\pi_G(\alpha)(v) > 0$ on all $v \in V$). Integrating from $\alpha = 0$ ($\mathbb{E}_0[R_v] = \bar{R}(G)$) to $\alpha = \beta g > 0$ gives $\mathbb{E}_{\pi_G}[R_v] - \bar{R}(G) = \int_0^{\beta g} \mathrm{Var}_{\pi_G(\alpha)}(R)\,d\alpha > 0$. Every sign is exact; verified numerically on all `7` curved `coupled_1p_halo` graphs (`max_quad_err = 1.144e-07`, 2,000-point trapezoid quadrature).

#### Part 4 — Universal Sharp Ollivier–Ricci Upper Bounds & Non-Collapse Stability (`SOUND`, 1 minor expositional patch)
- **Analytical verification**:
  - *General bound*: $f_u(w) = \mathbf{1}_{\{w=u\}}$ is 1-Lipschitz on $(V, d_G)$, yielding $W_1(\mu_u^{(1/2)}, \mu_v^{(1/2)}) \ge \mu_u(u) - \mu_v(u) = \frac{1}{2} - \frac{1}{2d_v} = \frac{d_v - 1}{2d_v}$. Applying $-f_v(w) = -\mathbf{1}_{\{w=v\}}$ (equivalently $W_1$ symmetry) yields $W_1 \ge \frac{d_u - 1}{2d_u}$. Since $x \mapsto \frac{x-1}{2x}$ is increasing, $W_1 \ge \frac{\max(d_u, d_v) - 1}{2\max(d_u, d_v)}$, hence $\kappa_{\mathrm{OR}}^{(1/2)}(u, v) \le \frac{1}{2} + \frac{1}{2\max(d_u, d_v)} \le 1$ and $R_v(G) \le d_v(\frac{1}{2} + \frac{1}{2d_v}) = \frac{d_v + 1}{2}$ (also valid for $d_v = 0$: $0 < \frac{1}{2}$), both attained with equality on $K_{d+1}$. *(Minor expositional patch #3: line 125 should write $-f_v$ or invoke $W_1(\mu_u, \mu_v) = W_1(\mu_v, \mu_u)$ explicitly.)*
  - *Triangle-free bound*: For any edge $\{u, v\}$ with $N_G(u) \cap N_G(v) = \emptyset$, $S_u = \{u\} \cup (N_G(u)\setminus\{v\})$ satisfies $\mu_u(S_u) = 1 - \frac{1}{2d_u}$ and $\mu_v(S_u) = \frac{1}{2d_v}$. Because $\mathbf{1}_{S_u}$ is 1-Lipschitz, $W_1 \ge 1 - \frac{1}{2d_u} - \frac{1}{2d_v}$ and $\kappa_{\mathrm{OR}}^{(1/2)}(u, v) \le \frac{1}{2d_u} + \frac{1}{2d_v}$. On 4-regular triangle-free graphs, $\kappa \le \frac{1}{4}$ and $R_v \le +1$ (attained on $Q_4$).
  - *Non-collapse stability*: With $\lambda > 0, \gamma \ge 0, \eta \ge 0, g \ge 0$, bounding $-J\sum S_u S_v \ge -\sum_v \frac{|J|}{2}d_v$ and $-g\phi_v R_v \ge -g\phi_v \frac{d_v+1}{2}$, minimizing $q(d) = \lambda(d-4)^2 - \alpha d - c$ yields $-4\alpha - \frac{\alpha^2}{4\lambda} - c$. Substituting $\alpha = \frac{|J| + g\phi_v}{2}$, $c = \frac{g\phi_v}{2}$, and $\phi_v^2 = \phi_v$ yields the exact stated bound $-N(2|J| + \frac{|J|^2}{16\lambda}) - M(\frac{5g}{2} + \frac{2|J|g + g^2}{16\lambda})$. Every sign and constant is exact.
- **Massive Independent SciPy HiGHS LP Stress-Test (Trying to Break Part 4)**:

| Test Suite (Exact SciPy HiGHS LP) | Graphs | Edges | TF Edges | 4-Reg TF Vertices | `max_gen_viol` | `max_tf_viol` | `max_Rv_viol` | `max_R4tf_viol` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Suite A (named adversarial + ER + Bip + Reg + BA, $n \le 18$) | `308` | `8,180` | `2,513` | `77` | `+1.110e-16` | `+1.665e-16` | `0.000e+00` | `0.000e+00` |
| Suite B (large adversarial + crown + prism + wheel + multi-squares + ER + Bip + Reg + tree+chords) | `1,464` | `14,665` | `7,262` | `125` | `0.000e+00` | `+1.665e-16` | `0.000e+00` | `0.000e+00` |
| **Combined Independent LP Stress-Test** | **`1,772`** | **`22,845`** | **`9,775`** | **`202`** | **`+1.110e-16`** | **`+1.665e-16`** | **`0.000e+00`** | **`0.000e+00`** |

- **Sharpness & unbalanced bipartite behavior**:
  - Exact equality (`gap = 0.0`) verified for the general bound on $K_2, K_3, K_4, K_5, K_8$, for the triangle-free edge bound on $K_2, C_4, Q_3, Q_4, K_{4,4}, K_{5,5}$, and for $R_v = +1$ on $Q_4$.
  - On unbalanced complete bipartite graphs $K_{a,b}$ ($a < b$), exact HiGHS LP gives $\kappa = 1/b < \frac{1}{2a} + \frac{1}{2b}$ (e.g., $K_{1,10}: \kappa = 0.100$ vs. bound $0.550$; $K_{2,10}: 0.100$ vs. $0.300$; $K_{3,7}: 0.1429$ vs. $0.2381$; $K_{4,6}: 0.1667$ vs. $0.2083$): zero violations, positive slack as expected.
- **Non-collapse stability numerical stress-test**: Tested across `112` adversarial `(graph, S, phi, params)` tuples ($K_5, K_8, K_{1,9}, K_{4,4}, Q_4$, ER, BA across 4 parameter regimes including $\gamma = \eta = 0, g = 20$) and all `78` archived `EXP-062` graphs: **`0` violations**, `min_slack = +0.000000` (proving the bound is sharp in the $\gamma = \eta = 0$ limit) and `min_slack = +12.675` on `EXP-062`.

#### Part 5 — Coordinate-Free Permutation Equivariance (`100% SOUND`)
- Every term in $H_{\mathrm{EH}}$ and every uniform vertex/neighbor draw in `K_spin`, `K_M`, and `K_graph = K_loc` is strictly invariant under vertex relabeling $P \in S_N$ with zero coordinate embedding or vertex-index tie-breaking.

### 2.2 Summary of Minor Expositional Patches (Non-Blocking)
1. **Proof of Part 1, Step 2 (line 97)**: Add 2 sentences explicitly handling the $k_m \ge 2$ padding path for the isolated-center state ($\phi_0 = 1, M = 1$ or $\phi_0 = 0, M = N - 1$) when $g = 0$ (apply $\tau_{0,i}$ on substep 1 to reach a state with $N - 2 \ge 1$ matching leaves, then self-loop $k_m - 1$ times).
2. **Part 2 (lines 45–50)**: Add a brief parenthetical clarifying that $-\frac{g^2}{2\gamma}\phi_u\phi_v$ is the unconstrained Gaussian-completion benchmark, whereas on 4-regular triangle-free graphs Part 4 caps $\kappa(e) \le 1/4$ (saturating whenever $g > \gamma/2$).
3. **Proof of Part 4 (line 125)**: Note $-f_v$ (or $W_1(\mu_u, \mu_v) = W_1(\mu_v, \mu_u)$) when deriving $W_1 \ge \frac{d_u - 1}{2d_u}$.

---

## 3. Check 2 — Forensic Audit of `EXP-062` (`SPECIFICATION.md`, Code, Verification & Visuals)

### 3.1 Pre-Registration Chronology, Immutability, Budgets & Visual Integrity

| Audit Check | Observed Evidence | Status |
|---|---|---|
| Pre-registration chronology | `f29576e` (`23:04:03Z`, SPEC + Theorem) `< 2220a07` (`23:09:28Z`, runner + tests + verifier + visualizers) `< 9f55f87` (`23:26:55Z`, data + visuals) | **PASS** |
| Post-code immutability (`2220a07..9f55f87`) | `0` diff in `SPECIFICATION.md`, `run_exp062.py`, `test_exp062.py`, `check_062.py`, `render_exp062_movie.py`, theorem file; `visualize_exp062.py` had a pure 21-line label-placement & truthful legend fix (replacing hardcoded `"10/10 wins"` with dynamic `"7/10; 7/7 curved"`) | **PASS** |
| Disjoint seed stream | `SeedSequence([62062, 131])` unique across all `experiments/*`; minor doc nit: SPEC §3 wrote `[62062, 131, n, seed_idx]` while `run_exp062.py` inserts `tag` (`100` for $M=2$, `200` for $M=1$) so $M=2$ pairing stays exact and $M=1$ is disjoint | **PASS (minor doc nit)** |
| Archive size budget | `results/EXP-062/` total = `293,922` bytes = **`0.2803 MiB <= 15 MB`** | **PASS** |
| Runtime soft budget | `wall_seconds = 237.42 s` vs. `<= 210 s` soft target (`+27.42 s`, `+13.1%`) | **MINOR OVERRUN (recorded)** |
| Pre-data unit tests | `pytest -v tests/test_exp062.py`: **`5/5 PASSED`** in `3.39 s` | **PASS** |
| Standalone zero-import verifier | `reports/verification/check_062.py`: `78/78` HiGHS LP-ORC graphs + `2/2` bit-exact replays (`max_R_err = 8.882e-16`, `max_H_err = 0.0`, `max_agg_err = 0.0`, `replay_diff = 0.0`, `mismatches = 0`) | **PASS** |
| Independent Numba vs. HiGHS LP ORC check | Cross-checked `_exact_orc_edge_lazy_ultra` & `_exact_orc_edge_int_mcf` against SciPy HiGHS LP across `703` adversarial edges (incl. $K_5, K_{1,10}, K_{3,7}, Q_4$, Karate, ER): `max_diff = 8.882e-16` | **PASS** |
| Verifier coverage audit | `check_062.py`'s `arm_summary` loop checked `8/15` columns (`R_bulk, R_r0, R_r1, R_r2, R_r3plus, bulk_rms_kappa, tri_ratio` omitted from loop, though used inside `recompute_gates`). Role 6 independently verified all `15` columns (`102/102` entries): `max_err = 0.000e+00` | **PASS (gap closed)** |
| Strictly local source-code lock | Zero Tarjan/BFS, zero Wolff, zero global pair sampling, zero global `|E|` counter, zero direct `phi_u * phi_v` term inside `_run_stage_eh_local_numba` | **PASS** |
| Warm-paper visual & language checks | PNG (`2112x1472`, `min_corner_luma = 247.1 >= 210`); GIF (`62` frames, `688x619`, `2.62 MB`, `min_corner_luma = 246.1 >= 210` across all frames); zero Cyrillic in all audited files. Minor visual nit: in PNG Panel C, bar text (`2.85`, `3.00`, `3.32`, `3.57`) slightly touches overlaid per-seed scatter dots | **PASS (minor layout nit)** |

### 3.2 Complete Pre-Registered Gate Ledger (`H093a`, `H093b`, `H093c`)

| Gate | Subcheck | Pre-Registered Bar | Observed Value (`EXP-062`) | Subcheck Verdict | Gate Verdict |
|---|---|---|---|---|---|
| **`H093a`** | `s1_integrity` | `42/42` conn & conserved, `max_inc_err < 1e-10`, zero Tarjan/Wolff | `42/42` conn, `42/42` cons, `max_inc_err = 2.27e-13` | **PASS** | **`REFUTED`** (`3/4`) |
| | `s2_bulk_flatness` | Both $N$: `frac_d4 >= 0.90`, `deg_m in [3.7,4.3]`, `bulk_rms <= 0.16`, `tri_ratio < 0.05` | `N=36`: `0.967, 4.000, 0.080, 0.0048`; `N=48`: `0.958, 4.000, 0.118, 0.0087` | **PASS** | |
| | `s3_dir1_well` | Both $N$: `R_m >= 0.50`, `R_m - R_b >= 0.55`, `>= 15/16` wins ($p < 0.001$) | `N=36`: `+0.631, +0.736`; `N=48`: `+0.644, +0.835`; `16/16` wins ($p = 3.05 \times 10^{-5}$) | **PASS** | |
| | `s4_single_mass_halo` | `R_r0 >= 0.55`, `R_r1 - R_bulk >= 0.10`, `>= 9/10` monotonic ($p < 0.025$) | `R_r0 = +0.498` (**FAIL** `< 0.55`); `R_r1 - R_bulk = +0.155`, `9/10` mono ($p = 0.0215$) | **FAIL** | |
| **`H093b`** | `s1_dir2_capture` | `R_probe >= 0.50`, `d_well <= 1.20` vs `>= 2.20`, `10/10` both ($p < 0.002$) | `R_probe = +0.455` (**FAIL**), `d_well = 1.09` vs `2.95`, `7/10` wins (**FAIL**, $p = 0.344$; `7/7` on curved graphs) | **FAIL** | **`REFUTED`** (`1/2`) |
| | `s2_frozen_flat_zero_force` | Both $N$: `|d12 - d_unif| <= 0.25`, `|P1 - P1_unif| <= 0.05` | `N=36`: `3.003` vs `3.086`, `0.133` vs `0.114`; `N=48`: `3.567` vs `3.574`, `0.072` vs `0.085` | **PASS** | |
| **`H093c`** | `s1_pair_attraction` | `N=36 <= 2.10`, `N=48 <= 2.30`, `>= 14/16` wins vs both ($p < 0.005$), disjoint CIs | `N=36`: `2.360` (**FAIL**, `6/10`); `N=48`: `1.450` (PASS, `6/6`); pooled `12/16` (**FAIL**, $p = 0.0768$); CIs disjoint (`[1.417, 2.685]` vs `[2.898, 3.160]` & `[3.029, 3.406]`) | **FAIL** | **`REFUTED`** (`1/3`) |
| | `s2_binding_enhancement` | Both $N$: `P1 >= 0.55`, `>= 4x` both ctrls, `Ple2 >= 0.65`, `>= 14/16` wins | `N=36`: `P1 = 0.503` (**FAIL**, `4.72x` null, `3.77x` frozen), `Ple2 = 0.587` (**FAIL**); `N=48`: `P1 = 0.806` (`9.06x` null, `11.15x` frozen), `Ple2 = 0.917`; pooled `12/16` (**FAIL**, $p = 0.0768$) | **FAIL** | |
| | `s3_active_coevolution` | `16/16` `eq_graph_acc > 0` AND `total_matter_acc > 0` | `16/16` (`eq_graph_acc` in `[7, 273]`, `total_matter_acc` in `[5190, 18102]`) | **PASS** | |

---

## 4. Independent Forensic Physics Audit — Back-Reaction, Collapse Exclusion, Halo Anatomy & Polaron Self-Trapping

### 4.1 Zero Collapse into Non-2D Clumps, Triangles, or High-Degree Hubs

Role 6 computed canonical 2D manifold diagnostics (`compute_reeb_1width`, `exact_local_spectral_dims` `d_s_loc_15`, global degree ranges, and triangle counts) directly on all archived final adjacency matrices (`results/EXP-062/final_graphs.npz`):

| Arm & Size | `frac_d4` | `deg_matter` | Global `deg` Range | `tri_ratio` (mean / max) | `bulk_rms_kappa` | `reeb_1width` (mean [range]) | `d_s_loc_15` (mean [range]) |
|---|---:|---:|---|---:|---:|---|---|
| `coupled_2p` ($N=36$, `10` seeds) | `0.967` | `4.000` | `[4, 5]` | `0.0048 / 0.0264` | `0.080` | `4.20 [4.0, 6.0]` | `1.494 [1.312, 1.625]` |
| `null_g0_2p` ($N=36$, `10` seeds) | `0.983` | `4.020` | `[4, 5]` | `0.0027 / 0.0134` | `0.075` | `4.80 [4.0, 6.0]` | `1.577 [1.401, 1.680]` |
| `frozen_flat_g65_2p` ($N=36$) | `1.000` | `4.000` | `[4, 4]` | `0.0000 / 0.0000` | `0.000` | `6.00 [6.0, 6.0]` | `1.639 [1.639, 1.639]` |
| `coupled_2p` ($N=48$, `6` seeds) | `0.958` | `4.000` | `[4, 5]` | `0.0087 / 0.0238` | `0.118` | `5.67 [5.0, 6.0]` | `1.681 [1.544, 1.761]` |
| `null_g0_2p` ($N=48$, `6` seeds) | `0.965` | `4.047` | `[4, 5]` | `0.0072 / 0.0172` | `0.106` | `5.50 [5.0, 6.0]` | `1.805 [1.613, 1.879]` |
| `frozen_flat_g65_2p` ($N=48$) | `1.000` | `4.000` | `[4, 4]` | `0.0000 / 0.0000` | `0.000` | `6.00 [6.0, 6.0]` | `1.811 [1.811, 1.811]` |
| `coupled_1p_halo` ($N=36$, `10` seeds) | `0.978` | `4.000` | `[4, 5]` | `0.0014 / 0.0120` | `0.081` | `4.40 [4.0, 6.0]` | `1.509 [1.413, 1.627]` |

**Conclusion**: Neither the `N = 48` `80.6%` contact attraction (`6/6` wins) nor the `N = 36` `4/10` polaron self-trapping is a graph-collapse artifact. Every single matter vertex across all `26` coupled dynamic trajectories has exact degree `4.000`; zero degree-$\ge 6$ hubs or degree-$\le 3$ defects appear anywhere in any final graph; non-edge congestion is identically `0` on all `26/26` coupled final graphs; and both `reeb_1width` and `d_s_loc_15` closely track the uncoupled dynamic 2D surfaces (`null_g0_2p`).

### 4.2 Forensic Discovery #1 — Exact Thermodynamic Root Cause of `H093a s4` and `H093b s1` Failures (Single-Particle Cap Metastability)

Exact term-by-term decomposition of `H_EH = e_spin + e_deg + e_k2 + e_cong + e_mat` across `coupled_1p_halo` ($N = 36, M = 1, g = 6.5, \gamma = 10.0$) exposes an unexpected thermodynamic instability of **single-particle** curvature wells at $g / \gamma = 0.65$:
- On a pure 4-regular bipartite flat torus ($N = 36, |E| = 72, J = -6.5$), the exact flat-vacuum energy is **`H_flat = -468.00`** (realized in `coupled_1p_halo` `s6`: `e_spin = -468.0, e_k2 = 0.0, e_mat = 0.0`).
- Creating an isolated $R_0 = +1.00$ spherical cap around $M = 1$ particle on a closed 4-regular bipartite surface (`s2`: `e_spin = -468.0, e_deg = 0.0, e_cong = 0.0`) pays **`e_k2 = +8.75`** (`+2.50` from the 4 cap edges with $\kappa = +1/4$, PLUS **`+6.25`** from the Gauss–Bonnet negative-curvature collar!) while gaining only **`e_mat = -6.50`**, yielding **`H = -465.75` — `+2.25` HIGHER in energy than the flat torus!**
- Likewise, an isolated $R_0 = +0.50$ cap (`s4`) pays `e_k2 = +6.25` against `e_mat = -3.25`, yielding **`H = -465.00` (`+3.00` above flat)**!
- **Direct confirmation in `movie_trajectories.json` (`coupled_1p_halo_N36_s0`)**: Seed `s0` held a full $R_0 = +1.000$ well from `p6` through `eq_15`, and then **spontaneously evaporated between `eq_15` and `eq_18`** into a flat-topped graph (`R_matter = 0.000`, `max_v R_v = 0.000`, `H = -463.00`). Together with `s1` (`R_r0 = 0.000`, which only passed the monotonicity check `0.000 > -0.075 > -0.119` by avoiding negative bulk defects — a subtle metric caveat!) and `s6` (pure flat torus `H = -468.00`), these 3 runs depressed `R_r0` to `+0.498 < +0.55` (`H093a s4` FAIL) and passed `3/10` **zero-peak (`max_v R_v = 0.0`)** final graphs into `fixed_curved_well_probe` (`H093b s1` FAIL: `7/10` overall, **`7/7 = 100%` on every graph that actually contained a positive well**).
- **Contrast with `M = 2` coalesced pairs (`coupled_2p`, $N = 36$)**: Sharing a single curvature well doubles the matter energy gain without doubling the Gauss–Bonnet collar cost, making bound dimers **genuine ground states strictly below the flat torus**: `s5` (`d12_f = 1, R = (+0.5, +0.5), e_k2 = +5.00, e_mat = -6.50, H = -469.50`, `-1.50` below flat) and `s2` (`d12_f = 1, R = (+0.5, +1.0), e_k2 = +8.75, e_mat = -9.75, H = -469.00`, `-1.00` below flat).

### 4.3 Forensic Discovery #2 — Edge-Level Decomposition of the Single-Mass `r = 1` Halo

To test whether the observed `coupled_1p_halo` `r = 1` elevation (`R_r1 = +0.062` vs. `R_bulk = -0.093`, $\Delta = +0.155$) is genuinely extended beyond $r = 0$, Role 6 decomposed $R_w = \kappa(p_0, w) + R_{\mathrm{other}}(w)$ for every 1-hop neighbor $w \in N_G(p_0)$ across all `7` curved final graphs (`s2, s3, s4, s5, s7, s8, s9`):

| Seed | `R(r=0)` | Mean `R(r=1)` | Contribution from Matter Edge $\kappa(p_0, w)$ | Sum of Other 3 Outward Edges $R_{\mathrm{other}}(w)$ | Mean `R_bulk` |
|---|---:|---:|---:|---:|---:|
| `s2` | `+1.000` | `+0.125` | `+0.250` | `-0.125` | `-0.113` |
| `s3` | `+0.500` | `-0.119` | `+0.125` | `-0.244` | `-0.164` |
| `s4` | `+0.500` | `+0.125` | `+0.125` | `+0.000` | `-0.097` |
| `s5` | `+1.000` | `+0.125` | `+0.250` | `-0.125` | `-0.113` |
| `s7` | `+0.625` | `+0.094` | `+0.156` | `-0.062` | `-0.008` |
| `s8` | `+0.500` | `+0.188` | `+0.125` | `+0.062` | `-0.094` |
| `s9` | `+0.500` | `+0.000` | `+0.125` | `-0.125` | `-0.016` |

**Diagnosis**: The positive scalar curvature halo is **genuinely extended to $r = 1$ vertices** (`R(r=1) > R_bulk` on all `7/7` curved final graphs, creating a real 1-hop attractive gradient that pulls probe particles from $r = 2 \to r = 1 \to r = 0$). However, its microscopic origin is almost entirely the **shared boundary edge $\kappa(p_0, w) \in [+0.125, +0.250]$** predicted by Proposed Theorem Part 2, whereas the outward edges $R_{\mathrm{other}}(w)$ connecting $r = 1$ to $r = 2$ are already negative on `5/7` seeds (`-0.244` to `-0.062`), immediately initiating the Gauss–Bonnet negative-curvature collar at $r = 2$ (`R_r2 = -0.104`). There is no long-range $1/r$ tail — fully consistent with Proposed Theorem Section 4 Caveat 2.

### 4.4 Forensic Discovery #3 — Exact Kinetic Barrier Anatomy of `4/10` $N = 36$ Polaron Self-Trapping (`s1, s4, s8, s9`)

Auditing the local scalar-curvature neighborhood of both particles in the `4/10` self-trapped $N = 36$ `coupled_2p` runs (plus the partially unbinding `N = 48 s5`) reveals the exact quantitative kinetic trap:
- **`s1, s4, s8` ($N = 36$)**: Each particle sits inside a **2-vertex $R = +0.50$ doublet pocket** (one neighbor at `+0.50`, three neighbors at `0.00`). Particles rattle freely between the two doublet vertices (`eq_matter_acc = 954, 2966, 357`), but escaping the pocket into the flat bulk requires $\Delta H_{\mathrm{KM}} = +6.5 \times 0.50 = +3.25$, suppressed at $T_{\mathrm{eq}} = 0.42$ by **`exp(-3.25 / 0.42) = 4.36e-4`** per attempt. Notably, `s4`'s two separated $R = +0.50$ pockets (`H = -468.25`, `e_k2 = +6.25`, `e_mat = -6.50`) sit only `+1.25` above the bound dimer `s5` (`H = -469.50`) yet behind a `+3.25` kinetic barrier; on `s8`, the particles did finally escape and coalesce on the last snapshot (`d12_final = 1`), too late to rescue the 30-snapshot equilibrium mean (`mean_d12 = 3.30`).
- **`s9` ($N = 36$)**: The two particles froze into **two separate maximal $R = +1.00$ caps** at $d_{12} = 4$ (`H = -466.00`, `e_k2 = +15.00`, `e_mat = -13.00`, `eq_matter_acc = 4`), `+3.50` higher in energy than the bound dimer `s5`, behind escape barriers of `+6.50` (`exp(-6.50 / 0.42) = 1.90e-7`) and `+3.25` (`4.36e-4`).
- **`s5` ($N = 48$)**: Bound for `43%` of equilibrium (`mean_P1 = 0.433`, `mean_Ple2 = 0.533`, still beating both controls) before splitting into separated `+0.50` and `+1.00` wells (`d12_final = 5`).

---

## 5. Stage 7 `REALITY` Ruling & Concrete Design Guidance for Follow-Up

### 5.1 Binding Rubric Ruling
- **Stage 7 `REALITY`**: **HELD STRICTLY AT `0/4`** (Total Progress Ledger unchanged at **`14/28`**; `proved_theorems` advances `21 -> 22` once the 3 minor expositional patches to Theorem 22 are applied).
- **Rationale**: `EXP-062` demonstrates genuine single-law strictly local bidirectional back-reaction without graph collapse (`16/16` Direction 1 wells, `7/7` curved Direction 2 captures, `N = 48` `6/6` wins at `80.6%` contact binding, exact frozen-flat zero-force control), clearing the architectural objection raised against `EXP-058`. However, because `0/3` pre-registered primary gates passed (`H093a/b/c [REFUTED]`), promoting `REALITY: 0/4 -> 1/4` is strictly prohibited under the project's pre-registration discipline.

### 5.2 Quantitative Design Blueprint for a Clean Follow-Up (Curing BOTH Failure Modes Simultaneously)

The forensic energy & barrier audit above shows that a single follow-up experiment must simultaneously cure **two** distinct physical regimes:
1. **Cure single-particle cap metastability (`H093a s4` & `H093b s1`) by raising $g / \gamma$ from `0.65` to `~1.0–1.1`** (e.g., reducing $\gamma$ from `10.0` to **`4.5–5.5`** while softening $g$ from `6.5` to **`5.0–5.5`**):
   - At $\gamma = 4.5, g = 5.0$ ($g/\gamma = 1.11$): an isolated $M = 1$ cap ($R_0 = +1.0, \sum \kappa^2 = 0.875$) has $\Delta H = 4.5(0.875) - 5.0(1.0) = \mathbf{-1.06 < 0}$ (a **true thermodynamic ground state** below the flat torus, eliminating spontaneous well evaporation in `coupled_1p_halo`!), while a bound $M = 2$ dimer ($R = (+0.5, +1.0), \sum \kappa^2 = 0.875$) has $\Delta H = -3.56$ vs. `-2.19` for two separate $R = +0.5$ pockets (preserving a `-1.37` dimer binding advantage) and degree confinement remains strict ($d^*_{\mathrm{matter}} = 4 + (6.5 + 5.0)/30 = 4.38$). *(Verify in pre-registration scratch calibration that bulk flatness `bulk_rms_kappa <= 0.16` holds cleanly at $\gamma = 4.5$–$5.5$.)*
2. **Cure polaron self-trapping (`H093c s1/s2`) via Strictly Local Parallel Tempering (PT) and/or a warmer $T_{\mathrm{eq}}$**:
   - **Recommended gold-standard fix**: Add **Parallel Tempering replica exchange in temperature** across 4 replicas $T \in \{0.42, 0.58, 0.80, 1.15\}$ (exact Metropolis swap probability $\min(1, e^{(\beta_i - \beta_{i+1})(H_i - H_{i+1})})$ preserves exact detailed balance on the product measure with zero non-local graph/matter moves and fits naturally on `max_workers=4`), allowing trapped polarons to visit $T = 0.80$–$1.15$, coalesce into the lower-energy bound dimer, and cool back into the $T = 0.42$ equilibrium replica.
   - **Simpler single-trajectory alternative**: Combine softened $g = 5.0$ ($\gamma = 4.5$–$5.0$) with a slightly warmer equilibrium temperature **$T_{\mathrm{eq}} \approx 0.52$–$0.58$** (plus a longer mid-$T$ annealing dwell at $T \in [0.65, 0.90]$ before cooling). This lowers the single-hop polaron escape exponent $g \Delta R / T_{\mathrm{eq}}$ from `6.5 * 0.5 / 0.42 = 7.74` (`p_hop = 4.36e-4`) to `5.0 * 0.5 / 0.54 = 4.63` (**`p_hop = 9.76e-3`, `22x` faster thermal escape**) while retaining strong equilibrium dimer binding.
3. **Tighten the `H093a s4` monotonicity definition**: Require `R(r=0) > max(0, R(r=1)) > R(r>=2)` (or `R(r=0) > 0` per seed) so that an uncurved seed like `s1` (`0.000 > -0.075 > -0.119`) cannot pass monotonicity without an actual positive curvature well.
