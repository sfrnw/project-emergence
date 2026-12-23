# Independent Adversarial Review — Session 1 (EXP-001 & EXP-002)

**Reviewers**: ROLE 6 — SKEPTICAL REVIEWER (lead audit & veto authority), assisted by ROLE 7 — RESEARCH HISTORIAN (prior-art mapping)  
**Audit Date**: 2026-12-23  
**Scope Audited**:
- EXP-001: `experiments/EXP-001/SPECIFICATION.md`, `experiments/EXP-001/run_exp001.py`, `simulations/information_geometry/{agent_network.py, distances.py}`, `tests/test_exp001.py`, `results/EXP-001/{summary.json, main_summary.csv, main_trials.csv, beta_sweep.csv, T_sweep.csv, N_sweep.csv, rule_sensitivity.csv}`
- EXP-002: `experiments/EXP-002/SPECIFICATION.md`, `experiments/EXP-002/run_exp002.py`, `simulations/graph_rewriting/{dimension.py, rewriting.py}`, `tests/test_exp002.py`, `results/EXP-002/{summary.json, controls.csv, rule_summary.csv, main_trials.csv, size_scaling.csv}`
- Theory & Literature: `literature/index.md`, `literature/contradictions/key_tensions.md`, `knowledge/established_results.md`, `mathematics/definitions/metric_and_information_distances.md`, `mathematics/counterexamples/non_metric_information_proxies.md`, `mathematics/derivations/ising_tree_distance_theorem.md`, `hypotheses/hypothesis_registry.json`

---

## Executive Verdict

Neither EXP-001 nor EXP-002 establishes "emergent geometry" or "emergent spatial dimensionality" in any physically non-circular sense. Both experiments contain **direct refutations of their own pre-registered hypotheses**, **severe finite-size and estimator artifacts**, **hidden confounders**, **silent deviations between pre-registration and code**, and **results already established in classical graphical-model and complex-network literature**:

1. **EXP-001** must be **downgraded** from "emergent geometry from information" to a **`[REPRODUCED]` classical Ising graphical-model inverse-estimation and metric-distortion benchmark**. Pre-registered **H1** is **partially `[REFUTED]`** ($d_{\mathrm{corr\text{-}naive}}$ and $d_{\mathrm{TV\text{-}ind}}$ had 0 triangle violations across 5,670 main trials because **Griffiths' Second Inequality** mathematically forces $1 - \rho_{ij}$ to satisfy the triangle inequality on any zero-field ferromagnetic Ising model!). **H3** is **`[REFUTED]`** (`small_world` beat `lattice_2d`, `regular` matched `lattice_2d` and beat it at $N=64$ and under noisy-majority dynamics, and the positive control `tree` ranked **dead last** across all 7 families!). **H4** is **partially `[REFUTED]`** as a universal law (`tree` exhibits zero high-$\beta$ collapse at $\beta = 1.00$, rising to $\rho_S = 0.919$–$0.935$). Severe **MCMC autocorrelation** ($T_{\mathrm{eff}} \approx 80$ on `scale_free` at $\beta = 0.30$; $T_{\mathrm{eff}} \approx 9$–$15$ near/above $\beta_c$), **marginal-entropy leakage** in shuffled `d_VI` controls (`scale_free` shuffled AUROC $= 0.627$, $\rho_S = 0.226$), **ground-truth mismatch** in `dynamic_rewiring`, and **uninterpretable MDS stress** ($0.58$–$0.75$ for all proven metrics on `lattice_2d`) invalidate any claim of clean low-dimensional geometric emergence.
2. **EXP-002** suffers a **calibration breakdown**: pre-registered **H5a** is **`[REFUTED]`** by its own falsification criterion (`ctrl_3d_torus` gives $\hat{d}_S = 3.576$, violating the pre-registered $\pm 0.35$ bound by $+0.576$ due to UV lattice overshoot on $6^3$). Worse, the implemented `manifold_like_d_ge_1_5` classifier **rejects both the 2D torus and the 3D torus** (and under strict pre-registered thresholds rejects **0/5 Euclidean positive controls**), while **accepting 100% of hierarchical diamond fractals** (`R02_edge_diamond`, known Berker–Ostlund lattice) and **57%–69% of small-world Random Apollonian-type graphs** (`R07_tri_barycentric`, `R09_local_triad_attach`) whose $\hat{d}_V$ explodes by $+0.79$ to $+0.91$ from $N=80$ to $320$. The exponential-growth detector (`is_exponential_growth`) has **0% sensitivity** on both binary trees and Erdős–Rényi graphs; ER random graphs at $N=180$ mimic 3D tori ($\hat{d}_S = 3.54$ vs. $3.58$); and `box_covering_dimension` (`d_B_est`) contains an **indexing bug** (`rad = max(1, (lb - 1) // 2)`) that corrupts every single $d_B$ number in the dataset and must be **completely rejected**.

---

## 1. Epistemic Status Verdicts Table (EXP-001 & EXP-002)

| ID | Target Claim (from Specifications / Registry / Summaries) | Pre-Registered Status | Adversarial Verdict | Required Action |
| :--- | :--- | :--- | :--- | :--- |
| **EXP-001 / Core Framing** | Pairwise statistical dependencies produce *emergent geometry* from a coordinate-free substrate. | `[HYPOTHESIS]` | **`[ANALOGY]` / `[REPRODUCED]`** (as inverse Ising estimation; **NOT** emergent geometry) | **DOWNGRADE** framing strictly to *hidden-graph metric identifiability & distortion*. |
| **EXP-001 / H1 (Proven Metrics)** | $d_{\mathrm{VI}}, d_{\mathrm{NVI}}, d_{\mathrm{JSD\text{-}prof}}, d_{\mathrm{corr}}, d_{|\mathrm{corr}|}$ exhibit $f_\triangle = 0$ empirically. | `[HYPOTHESIS]` | **`[REPRODUCED]`** (of `[ESTABLISHED]` theorems) | Keep as sanity check; do not claim novelty. |
| **EXP-001 / H1 (Non-Metric Failure)** | $d_{\mathrm{naive}} = 1-|\rho|$, $d_{\mathrm{TV\text{-}ind}}$, and $d_{-\log I}$ exhibit $f_\triangle > 0$ on finite-sample Ising histories. | `[HYPOTHESIS]` | **`[REFUTED]`** for $d_{\mathrm{naive}}, d_{\mathrm{TV\text{-}ind}}$; **`[OBSERVED]`** for $d_{-\log I}, d_{-\log|\rho|}$ | **PARTIALLY REFUTE H1**; document Griffiths-II / GKS theorem explaining $f_\triangle = 0$ for $1-|\rho|$. |
| **EXP-001 / H2 (Edge & Distance vs. Nulls)** | Observer distances beat `shuffled_histories` and `randomized_graph` nulls ($p_{\mathrm{bonf}} < 0.001$), strongest on `lattice_2d` and `tree`. | `[HYPOTHESIS]` | **`[REPRODUCED]`** (vs. nulls overall), **`[REFUTED]`** (that `tree` is among the strongest in global $\rho_S$) | **DOWNGRADE**; flag `d_VI` hub-entropy leakage in shuffled null (`scale_free` AUROC $= 0.627$) and `tree` $\rho_S = 0.388$ failure. |
| **EXP-001 / H2 (MDS Embedding)** | Observer metrics reconstruct a low-dimensional Euclidean embedding via classical MDS. | `[HYPOTHESIS]` | **`[REFUTED]`** for all proven metrics (Stress-1 $= 0.58$–$0.79$) | **REJECT** embedding fidelity claims for proven metrics; only non-metric $d_{-\log I}$ reaches $0.306$ (still poor). |
| **EXP-001 / H3 (Topology Degradation)** | Non-Euclidean graphs (`regular`, `erdos_renyi`, `scale_free`, `small_world`) degrade substantially in global $\rho_S(D_{\mathrm{obs}}, d_G)$ relative to `lattice_2d` and `tree`. | `[HYPOTHESIS]` | **`[REFUTED]`** | **REJECT H3** (topology ranking); reframe as diameter-to-correlation-length ($\mathrm{diam}(G)/\xi(\beta)$) artifact. |
| **EXP-001 / H3 (Metric–Linearity Tradeoff)** | Log proxies ($d_{-\log I}, d_{-\log|\rho|}$) show higher linear Pearson $r$ with $d_G$ than bounded metrics at the cost of triangle violations. | `[HYPOTHESIS]` | **`[OBSERVED]`** for $d_{-\log I}$ vs. $d_{\mathrm{NVI}}$; **`[REFUTED]`** for $d_{-\log|\rho|}$ and against true metric $d_{\mathrm{JSD\text{-}prof}}$ | **DOWNGRADE**; $d_{\mathrm{JSD\text{-}prof}}$ (true metric) beats both log proxies in Pearson $r$ on `lattice_2d` ($0.804$) and `tree` ($0.525$). |
| **EXP-001 / H4 (Two-Sided Phase Collapse)** | Geometric reconstruction fails at both $\beta \to 0$ and $\beta \gg \beta_c$ universally. | `[HYPOTHESIS]` | **`[OBSERVED]`** on cyclic graphs (`lattice_2d`, `regular`, `scale_free`); **`[REFUTED]`** on acyclic `tree` ($\rho_S = 0.919$ at $\beta = 1.00$) | **QUALIFY** to cyclic graphs with finite $\beta_c$, and separate thermodynamic locking from single-spin Glauber MCMC non-ergodicity. |
| **EXP-001 / Rule Sensitivity** | Conclusions hold beyond Boltzmann-Ising equilibrium (noisy-majority dynamics). | `[HYPOTHESIS]` | **`[OBSERVED]`** for edge recovery; **`[REFUTED]`** for topology ordering (`scale_free` & `regular` beat `lattice_2d`) | **QUALIFY**; note that noisy majority on degree-heterogeneous graphs changes effective local coupling non-uniformly. |
| **EXP-002 / H5a (Positive Control Calibration)** | $d_S$ and $d_V$ rank 1D < 2D < 3D, periodic tori stay within $\pm 0.35$ in $\hat{d}_S$, and $\Delta R^2_{\mathrm{exp}-\mathrm{pow}} > 0$ separates trees/ER. | `[HYPOTHESIS]` | **`[REFUTED]`** (`ctrl_3d_torus` $\hat{d}_S = 3.576$, dev $+0.576 > 0.35$; `is_exponential_growth` = `False` for 100% of trees & ER) | **REJECT H5a calibration** at $N \approx 180$–$216$; require $N \ge 10^3$–$4096$ and fix exponential detector. |
| **EXP-002 / Box-Covering Estimator ($d_B$)** | Greedy box-covering provides an independent 3rd dimension estimator $\hat{d}_B$. | `[HYPOTHESIS]` | **`[REFUTED]`** (implementation bug in `dimension.py` lines 198–215) | **REJECT** all $\hat{d}_B$ values in EXP-002 (`ctrl_1d_ring` gives $0.693$ instead of $1.0$). |
| **EXP-002 / H5b (Scarcity of Manifold-Like Plateaus)** | Generic rewriting rules rarely yield stable manifold-like plateaus ($|d_V - d_S| < 0.25$, $R^2_{\mathrm{pow}} > R^2_{\mathrm{exp}}$, $\mathrm{SD}(d_S) < 0.20$). | `[HYPOTHESIS]` | **`[OBSERVED]`** only after enforcing size-drift audit (0/10 rules converge at $d \ge 1.5$); **`[UNKNOWN]`** / **UNRELIABLE** via static `manifold_like_d_ge_1_5` flag | **REJECT** the static `manifold_like_d_ge_1_5` score (which fails on 2D/3D tori and passes fractals/RANs); disclose silent threshold loosening; re-evaluate with size-scaling & curvature/homology checks. |
| **EXP-002 / H5c (No Spontaneous $d=3$ Preference)** | Unbiased rule distribution shows no concentration around $d = 3.0 \pm 0.3$. | `[HYPOTHESIS]` | **`[OBSERVED]`** (for this specific 10-rule sample only; **`[UNKNOWN]`** for general rule space) | **DOWNGRADE**; 10 hand-authored small-rewrite rules are not an unbiased measure over rule space, and ER random graphs mimic $d_S \approx 3.54$ at $N=180$. |

---

## 2. Detailed Forensic Audit of EXP-001

### 2.1 Circular Reasoning & Hidden Spatial/Topological Assumptions

The foundational conceptual vulnerability of EXP-001 is **circularity disguised as coordinate-freedom**. While agents and observers are not fed Cartesian coordinates $(x_i, y_i)$, the simulation (`simulations/information_geometry/agent_network.py`, lines 107–140) explicitly injects a **fixed interaction graph $G = (V, E)$** into the Boltzmann-Glauber Hamiltonian $\mathcal{H}(s) = -\sum_{(u,v)\in E} s_u s_v$. Every edge of $G$ directly dictates conditional dependence $P(s_i \mid s_{-i}) = P(s_i \mid s_{\mathcal{N}_G(i)})$.

Consequently, reconstructing $d_G$ or $E$ from empirical spin histories $\{X_i(t)\}$ does **not** demonstrate that metric geometry *emerges* from abstract information; it demonstrates **statistical identifiability of a pre-specified Markov Random Field (MRF)**. If a correlation matrix generated by a 2D nearest-neighbor Ising model recovers 2D nearest neighbors, geometry was *input* into the adjacency list and *recovered* via inverse statistics. Although `knowledge/established_results.md` (Item 4) and `literature/contradictions/key_tensions.md` (§2) note this caveat, `experiments/EXP-001/SPECIFICATION.md` and `hypotheses/hypothesis_registry.json` (`H004`) repeatedly frame the phenomenon as *"emergent information geometry."* That language must be excised.

### 2.2 Partial Refutation of H1 & The Griffiths–Kelly–Sherman (GKS) Confounder

**Pre-registered Falsification Criterion** (`EXP-001/SPECIFICATION.md` §7):
> *"Falsify H1 if ... non-metric controls ($d_{\mathrm{naive}}$, $d_{\mathrm{TV\text{-}ind}}$) consistently achieve $f_{\triangle} = 0$."*

**Empirical Evidence**: Across all 12,060 rows spanning all five EXP-001 CSVs (`main_trials.csv`, `beta_sweep.csv`, `T_sweep.csv`, `N_sweep.csv`, `rule_sensitivity.csv`):
- $d_{\mathrm{TV\text{-}ind}}$ achieved **0 triangle violations** across 100% of all runs (every topology, $\beta$, $T$, $N$, and update rule).
- $d_{\mathrm{corr\text{-}naive}} = 1 - |\rho|$ achieved **0 triangle violations** across 100% of `main_trials.csv` (5,670 rows), `T_sweep.csv`, `N_sweep.csv`, and `rule_sensitivity.csv`, and only **6 violating triples out of >10 million** in `beta_sweep.csv` (confined to a single frozen `lattice_2d` run at $\beta = 1.00$ with `frozen_fraction = 0.25`, `mean_entropy = 0.045`, `triangle_violation_rate = 0.00014`).

**Exact Mathematical Explanation (`[DERIVED]` from `[ESTABLISHED]` GKS Inequalities)**:  
Why did two proven non-metrics ($d_{\mathrm{naive}}$ and $d_{\mathrm{TV\text{-}ind}}$) pass the triangle inequality 99.9999% of the time? Because EXP-001 tested them exclusively on a **zero-field ferromagnetic Ising model** ($J_{ij} \ge 0$, $h_i = 0$)! By **Griffiths' First and Second Inequalities** (Griffiths 1967, *J. Math. Phys.* 8, 478; Kelly & Sherman 1968, *J. Math. Phys.* 9, 466), for any subsets $A, B \subseteq V$:
$$\langle s_A \rangle \ge 0 \quad \text{and} \quad \langle s_A s_B \rangle - \langle s_A \rangle \langle s_B \rangle \ge 0.$$
Setting $A = \{i, j\}$ and $B = \{j, k\}$, and using $s_j^2 = 1$ together with zero-field symmetry $\langle s_u \rangle = 0$ (so $\rho_{uv} = \langle s_u s_v \rangle \ge 0$):
$$\rho_{ik} = \langle s_i s_k \rangle = \langle s_i s_j s_j s_k \rangle \ge \langle s_i s_j \rangle \langle s_j s_k \rangle = \rho_{ij}\rho_{jk}.$$
Therefore, for **any** triple $(i, j, k)$ on **any** undirected graph $G$ in ferromagnetic zero-field Ising equilibrium:
$$d_{\mathrm{naive}}(i,j) + d_{\mathrm{naive}}(j,k) - d_{\mathrm{naive}}(i,k) = 1 - \rho_{ij} - \rho_{jk} + \rho_{ik} \ge 1 - \rho_{ij} - \rho_{jk} + \rho_{ij}\rho_{jk} = (1 - \rho_{ij})(1 - \rho_{jk}) \ge 0.$$
And as `mathematics/counterexamples/non_metric_information_proxies.md` itself derived, for symmetric binary spins $d_{\mathrm{TV\text{-}ind}} = 1 - |\rho| = d_{\mathrm{naive}}$. Thus, **GKS positivity mathematically prevents $d_{\mathrm{naive}}$ and $d_{\mathrm{TV\text{-}ind}}$ from violating the triangle inequality in ferromagnetic Ising equilibrium!** The sole 6 empirical violations occurred at $\beta = 1.00$ only because spontaneous symmetry breaking created nonzero empirical magnetizations $\hat{m}_i \neq 0$, so Pearson $\hat{\rho}_{ij} \neq \langle s_i s_j \rangle$. Designing an experiment to catch non-metricity of $1-|\rho|$ using a ferromagnetic Ising model is a textbook **model-class confounder**.

### 2.3 Refutation of H3 (Topology Ordering) & Failure of the `tree` Positive Control

**Pre-registered Falsification Criterion** (`EXP-001/SPECIFICATION.md` §7):
> *"Falsify H3 if non-Euclidean graphs (`erdos_renyi`, `scale_free`, `regular`) match or exceed `lattice_2d` and `tree` in global geodesic recovery $\rho_S(D_{\mathrm{obs}}, d_G)$."*

**Empirical Evidence** (`results/EXP-001/main_summary.csv`, baseline $N=36, \beta=0.30, T=1500$):

| Graph Family | Mean Diam ($N=36$) | `d_NVI` $\rho_S$ (95% CI) | `d_JSD_prof` $\rho_S$ | `d_NVI` Pearson $r$ | `d_neglog_MI` Pearson $r$ | `d_neglog_corr` Pearson $r$ | `d_NVI` Edge AUROC | `d_NVI` 2D MDS Stress-1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `small_world` | ~4.6 | **0.842** [0.833, 0.852] | 0.850 | 0.717 | 0.826 | 0.770 | 0.998 | 0.732 |
| `lattice_2d` *(pos. ctrl)* | 10.0 | **0.821** [0.815, 0.827] | **0.916** | 0.633 | 0.792 | 0.717 | 1.000 | 0.753 |
| `regular` *(non-Eucl. ctrl)* | 5.0 | **0.803** [0.797, 0.810] | 0.779 | 0.764 | 0.816 | 0.809 | 1.000 | 0.754 |
| `dynamic_rewiring` | ~5.0* | **0.780** [0.772, 0.788] | 0.822 | 0.743 | 0.780 | 0.699 | 0.868* | 0.781 |
| `scale_free` | 4.3 | **0.731** [0.718, 0.743] | 0.658 | 0.618 | 0.736 | 0.729 | 0.961 | 0.747 |
| `erdos_renyi` | 5.4 | **0.723** [0.692, 0.751] | 0.653 | 0.658 | 0.717 | 0.699 | 0.924 | 0.723 |
| `tree` *(pos. ctrl!)* | **16.1** | **0.388** [0.374, 0.400] | **0.612** | 0.414 | 0.465 | **0.367** | **1.000** | 0.787 |

**Four Distinct Refutations of H3**:
1. **Positive control `tree` is dead last**: Every non-Euclidean family (`small_world`, `regular`, `scale_free`, `erdos_renyi`, `dynamic_rewiring`) beat `tree` by $+0.335$ to $+0.455$ in `d_NVI` $\rho_S$ (and beat `tree` on `d_JSD_prof` as well). Why? On uniform Prüfer trees ($N=36$, mean diameter $16.13$), $86.5\%$ of all node pairs lie at $d_T \ge 3$ and $76.9\%$ at $d_T \ge 4$. At $\beta = 0.30$, the exact correlation is $\rho(d) = (\tanh 0.30)^d = 0.2913^d$: at $d = 3$, $\rho = 0.0247$ is already **below** the i.i.d. sampling noise floor $1/\sqrt{1500} = 0.0258$ (and half the autocorrelated noise floor $1/\sqrt{T_{\mathrm{eff}}} = 0.0471$!). Global rank correlation over all $\binom{36}{2}$ pairs is therefore dominated by noise across $d \ge 3$.
2. **`small_world` exceeds `lattice_2d` and `regular` matches/beats `lattice_2d`**: On `d_NVI`, `small_world` ($0.842$) beats `lattice_2d` ($0.821$); `regular` ($0.803$) nearly ties `lattice_2d`; in `N_sweep.csv` at $N=64$, `regular` ($0.701$) **exceeds** `lattice_2d` ($0.695$) and `erdos_renyi` ($0.688$) ties it; and in `rule_sensitivity.csv` (noisy majority), **both `scale_free` ($0.750$) and `regular` ($0.659$) beat `lattice_2d` ($0.617$)**!
3. **Confounder — Diameter vs. Correlation Length ($\mathrm{diam}(G)/\xi(\beta)$)**: In `N_sweep.csv`, as $N$ grows $16 \to 36 \to 64$ at fixed $\beta = 0.30$, `lattice_2d` diameter grows $6 \to 10 \to 14$ and `d_NVI` $\rho_S$ drops sharply ($0.907 \to 0.811 \to 0.695$); `tree` diameter grows $8.3 \to 14.6 \to 19.9$ and `d_NVI` $\rho_S$ collapses ($0.697 \to 0.398 \to 0.250$). Meanwhile `regular` diameter barely moves ($3.3 \to 5.0 \to 5.2$), keeping pairs within $d \le \xi \ln\sqrt{T_{\mathrm{eff}}}$. Thus global $\rho_S(D_{\mathrm{obs}}, d_G)$ at fixed $(\beta, T)$ measures **whether the graph fits inside the finite-sample correlation horizon**, NOT whether the graph is Euclidean!
4. **Metric–Linearity Tradeoff partially fails**: On `tree` ($r = 0.367$) and `lattice_2d` ($r = 0.717$), `d_neglog_corr` has *worse* Pearson linearity than the true metric `d_JSD_prof` ($0.525$ and $0.804$) because clipping noisy correlations at $\delta = 10^{-4}$ creates artificial $-\ln(10^{-4}) = 9.21$ outliers. Furthermore, classical 2D MDS Stress-1 for **all proven metrics** on `lattice_2d` is $0.584$–$0.753$ (far above Kruskal's $0.20$ "poor" threshold), refuting the claim of accurate low-dimensional metric embedding from proven metrics.

### 2.4 Partial Refutation of H4 & Thermodynamic vs. MCMC Non-Ergodicity Confounding

1. **`tree` refutes universal high-$\beta$ collapse** (`beta_sweep.csv`): At $\beta = 1.00$, `tree` achieves its **highest** recovery across the entire sweep (`d_NVI` $\rho_S = 0.919$, `d_JSD_prof` $= 0.935$, `frozen_fraction = 0.0`, `mean_entropy = 0.989`). Because trees have $\beta_c = \infty$ (no finite-temperature phase transition), raising $\beta$ simply increases correlation length $\xi(\beta)$ without freezing!
2. **Incommensurate Thermodynamic Regimes Across Topologies**: Comparing all graphs at $\beta = 0.30$ mixes radically different reduced temperatures $\beta/\beta_c(G)$: `tree` ($\beta_c = \infty$), `lattice_2d` ($\beta_c \approx 0.4407$), 4-`regular` Bethe-like ($\beta_c \approx \mathrm{arctanh}(1/3) = 0.3466$), and `scale_free` ($\beta_c(N) \sim 1/\ln N \to 0$, **Dorogovtsev, Goltsev & Mendes 2002**). Indeed, in `beta_sweep.csv`, `scale_free` already begins freezing at $\beta = 0.44$ (`mean_entropy = 0.739`, $\rho_S = 0.501$) and goes **negatively correlated** at $\beta = 0.65$–$1.00$ (`d_NVI` $\rho_S = -0.186$, `d_TV_ind` $-0.366$) because high-degree hubs lock into one sign while low-degree leaves continue fluctuating!
3. **Severe Temporal Autocorrelation & Non-Ergodic Glauber Sampling (`thin = 2`, `n_burn = 200`)**: Independent forensic simulation of `simulate_glauber_ising` (seed 0, $N=36, T=1500, \text{thin}=2$) yields:
   - `lattice_2d`: $\beta = 0.30 \implies M\text{-acf}(1) = 0.708, \tau_{\mathrm{int}} = 2.78, T_{\mathrm{eff}} = 269$; $\beta = 0.44 \implies \tau_{\mathrm{int}} = 11.46, T_{\mathrm{eff}} = 65$; $\beta = 0.65 \implies \tau_{\mathrm{int}} = 83.23, T_{\mathrm{eff}} = 9.0$.
   - `regular`: $\beta = 0.30 \implies \tau_{\mathrm{int}} = 6.74, T_{\mathrm{eff}} = 111$; $\beta = 0.44 \implies \tau_{\mathrm{int}} = 51.45, T_{\mathrm{eff}} = 14.6$; $\beta = 0.65 \implies$ trapped in single magnetized basin ($\langle|M|\rangle = 0.982$, zero global sign flips).
   - `scale_free`: $\beta = 0.30 \implies \tau_{\mathrm{int}} = 9.43, T_{\mathrm{eff}} = 80$ (nominal $T=1500$ overstates effective sample size by **18.8$\times$**!).
   Thus the observed high-$\beta$ collapse conflates **finite-size symmetry breaking** with **local Glauber MCMC ergodicity failure** (a Wolff cluster sampler would still flip the global domain and maintain $H(X_i) = 1$, though pairwise MI would saturate at 1 bit—a completely different collapse mechanism from $H \to 0$!).

### 2.5 Confounders & Implementation Discrepancies in EXP-001

1. **Marginal-Entropy Leakage in Shuffled `d_VI` Controls (Degree Heterogeneity Confounder)**: In `main_summary.csv`, `d_VI` on **temporally shuffled** (zero-interaction!) histories produces:
   - `scale_free`: `shuffled_spearman_geo_mean = +0.226`, **`shuffled_edge_auroc_mean = 0.627`** (vs. $0.500$ null!).
   - `erdos_renyi`: `shuffled_spearman_geo_mean = +0.151`, `shuffled_edge_auroc_mean = 0.556`.
   **Mechanism**: On heterogeneous graphs, high-degree hubs experience stronger local fields $\implies$ slower flipping and asymmetric empirical marginals ($\mathrm{corr}(\deg_i, H(X_i)) = -0.500$ at $\beta = 0.30$ and $-0.930$ at $\beta = 0.44$ on `scale_free`). Because `shuffle_histories` preserves $H(X_i)$ and $d_{\mathrm{VI}}(i,j) = H(X_i) + H(X_j) - 2 I(X_i; X_j) \approx H(X_i) + H(X_j)$ when $I \approx 0$, **hub pairs automatically receive the smallest $d_{\mathrm{VI}}$ even with zero temporal correlation**, spuriously recovering BA hub proximity and edges! Unnormalized $d_{\mathrm{VI}}$ is therefore confounded by degree-dependent marginal entropy whenever degrees vary.
2. **`dynamic_rewiring` Ground-Truth Mismatch & Unfulfilled Pre-Registration**: `EXP-001/SPECIFICATION.md` §4 specified evaluating `dynamic_rewiring` against *"initial, final, and time-averaged graph distances."* Instead, `run_exp001.py` (lines 65–78, 127) evaluates `spearman_geo` against **time-averaged** $d_G$ (`d_mean`), while evaluating `spearman_diff`, `edge_auroc`, `edge_topE_f1`, and `chow_liu_f1` against the **final graph** $G_{\mathrm{final}}$ (whose mean edge Jaccard with $G_{\mathrm{init}}$ is only **$0.138$**, range $[0.081, 0.200]$!), and **never evaluates $G_{\mathrm{init}}$ at all**. This creates an internal contradiction in `main_summary.csv` (`dynamic_rewiring` `d_NVI`: `spearman_geo = 0.780` vs. `spearman_diff = 0.480`!).
3. **Uncorrected Plug-in Mutual Information Bias**: `distances.py` uses raw plug-in $I(X_i; X_j)$ without Miller-Madow or jackknife bias correction, despite `metric_and_information_distances.md` flagging this bias explicitly.

---

## 3. Detailed Forensic Audit of EXP-002

### 3.1 Refutation of H5a (Positive Control Calibration Breakdown)

**Pre-registered Falsification Criterion** (`EXP-002/SPECIFICATION.md` §5):
> *"Falsify H5a if positive controls fail to rank $d(\text{1D}) < d(\text{2D}) < d(\text{3D})$ on both $\hat{d}_S$ and $\hat{d}_V$, **or if periodic tori deviate by $> 0.35$ from their true integer dimension in $\hat{d}_S$.**"*

**Empirical Evidence** (`results/EXP-002/controls.csv`):

| Control Graph | True $d$ | $N$ | Diam | $\hat{d}_V$ | $\hat{d}_S$ | $\hat{d}_{S,\mathrm{rw}}$ | $\hat{d}_B$ (BUG) | $|d_V - d_S|$ | $\Delta R^2_{\mathrm{exp}-\mathrm{pow}}$ | `is_exp` | `manifold_like` (code) | Strict Pre-Reg H5b |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `ctrl_1d_ring` | 1 | 180 | 90 | 0.935 | 1.006 | 0.993 | **0.693** | 0.070 | -0.147 | False | False | False *(d<1.5)* |
| `ctrl_2d_torus` | 2 | 196 | 14 | **1.585** | 2.146 | 2.014 | 1.474 | **0.560** | -0.035 | False | **False** | **False** |
| `ctrl_2d_grid_open` | 2 | 196 | 26 | **1.442** | 1.705 | 1.628 | 1.306 | 0.263 | -0.079 | False | True | **False** |
| `ctrl_3d_torus` | 3 | 216 | 9 | **1.977** | **3.576** | 3.139 | 1.960 | **1.599** | -0.026 | False | **False** | **False** |
| `ctrl_3d_grid_open` | 3 | 216 | 15 | **1.763** | 2.509 | 2.262 | 1.645 | **0.746** | -0.039 | False | **False** | **False** |
| `ctrl_binary_tree` | $\infty$ | 255 | 14 | 1.620 | 1.386 | 1.342 | 1.033 | 0.234 | +0.015 | **False!** | False | False |
| `ctrl_erdos_renyi` (10 seeds) | $\infty$ | 180 | 7.8 | 2.313 | **3.535** | **3.286** | 1.291 | 1.221 | +0.006 | **False!** | False | False |

**Four Fatal Calibration Failures**:
1. **Direct H5a Falsification (UV Lattice Overshoot on $6^3$ Torus)**: `ctrl_3d_torus` yields $\hat{d}_S = 3.5763$, deviating from $d = 3.0$ by **$+0.5763 > 0.35$**. On a $6^3$ torus, the spectral gap $\lambda_2 = 1/6$ is so large that the IR zero-mode cutoff ($P(t) - 1/N \ge 2/N$) forces the estimation window into short diffusion times $t \sim 2$–$4$ where the discrete-lattice Bessel return kernel $P(t) = (e^{-t} I_0(t))^d$ overshoots $d$ (UV discreteness peak). Tellingly, `tests/test_exp002.py` (line 23) silently loosened the unit test to `2.70 <= r3["d_S_est"] <= 3.70` rather than reporting the pre-registered H5a failure!
2. **Severe Downward Bias in $\hat{d}_V$ on All $d \ge 2$ Controls**: At $N \approx 200$, `ctrl_2d_torus` gives $\hat{d}_V = 1.585$ ($-21\%$) and `ctrl_3d_torus` gives $\hat{d}_V = 1.977$ ($-34\%$, mistaking a 3D torus for 2D!). Because geodesic balls on $L = 6$ saturate after $r = 3$, OLS over $r \in \{1, 2, 3\}$ includes the $r = 1$ shell ($V(1) = 1 + 2d = 7$) whose discrete log-slope is systematically far below $d$.
3. **ER Random Graph Mimics a 3D Torus**: At $N=180$, `ctrl_erdos_renyi` ($\langle k \rangle \approx 4.2$, infinite dimension!) produces **$\hat{d}_S = 3.535 \pm 0.065$** and **$\hat{d}_{S,\mathrm{rw}} = 3.286 \pm 0.061$** with a tighter "plateau" (`d_S_plateau_sd = 0.161`) than `ctrl_2d_grid_open` ($0.208$) and `ctrl_3d_grid_open` ($0.291$). An estimator that assigns nearly identical spectral dimensions to a 3D torus ($3.58$) and an Erdős–Rényi random graph ($3.54$) has **zero discriminative power for $d \approx 3$ at $N \sim 180$**.
4. **The `manifold_like` Classifier Rejects Actual Manifolds**: Because of the simultaneous upward bias in $\hat{d}_S$ and downward bias in $\hat{d}_V$, `dv_ds_gap` is $0.560$ on `ctrl_2d_torus` and $1.599$ on `ctrl_3d_torus`. Consequently, **both periodic Euclidean tori fail `manifold_like_d_ge_1_5`** (and under strict pre-registered thresholds $|d_V - d_S| < 0.25$, **0 out of 5 Euclidean positive controls pass!**).

### 3.2 Broken Exponential-Growth Detector & `box_covering_dimension` Bug

1. **Zero-Sensitivity Exponential Detector** (`simulations/graph_rewriting/dimension.py`, line 77):  
   `is_exp = bool(exp_minus_pow > 0.02 and d_v_slope > 2.5)`  
   Neither `ctrl_binary_tree` ($\Delta R^2 = +0.015$, $\hat{d}_V = 1.62$) nor `ctrl_erdos_renyi` ($\Delta R^2 = +0.006$, $\hat{d}_V = 2.31$) triggers this condition! Across all 420 valid rewriting runs, `frac_exponential_overall = 0.0` — **not because none of the rules grow exponentially/small-world, but because the threshold is completely miscalibrated for $N = 180$!**
2. **Code Bug in `box_covering_dimension`** (`simulations/graph_rewriting/dimension.py`, lines 198–215):  
   `SPECIFICATION.md` §3 requires boxes of diameter $< \ell_B$ for $\ell_B \in \{2, 3, \dots, 10\}$. The code implements `rad = max(1, (lb - 1) // 2)`, which maps:
   - $\ell_B = 2 \mapsto \text{rad} = 1$ (box diameter $\le 2$, violating $< 2$!),
   - $\ell_B \in \{2, 3, 4\} \mapsto \text{rad} = 1$ (three distinct $\ell_B$ values produce **identical** box counts!),
   - $\ell_B \in \{5, 6\} \mapsto \text{rad} = 2$; $\ell_B \in \{7, 8\} \mapsto \text{rad} = 3$; $\ell_B \in \{9, 10\} \mapsto \text{rad} = 4$.
   Regressing $\ln N_B(\ell_B)$ against $\ln \ell_B$ over step-constant plateaus artificially flattens the slope, yielding $\hat{d}_B = 0.693$ on a 1D ring (true $d_B = 1.0$) and $1.474$ on a 2D torus. **Every $\hat{d}_B$ result in EXP-002 must be rejected.**

### 3.3 Runaway $d_V$ Drift, Fractal False Positives, & Silent Threshold Loosening (H5b)

Comparing `results/EXP-002/rule_summary.csv` ($N=180$) against `results/EXP-002/size_scaling.csv` ($N = 80 \to 180 \to 320$) exposes that **every high-scoring "manifold-like" rule at $N=180$ is either a known fractal or a small-world runaway**:

| Rule | `manifold_like` (code, $N=180$) | Strict Pre-Reg H5b ($d\ge 1.5$) | $\hat{d}_V$: $80 \to 180 \to 320$ (Drift) | $\hat{d}_S$: $80 \to 180 \to 320$ (Drift) | Diam ($80 \to 320$) | `manifold_like` ($80 \to 180 \to 320$) | Forensic Classification |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `R02_edge_diamond` | **1.000** | **1.000** | $1.67 \to 1.84 \to 1.95$ (**+0.28**) | $1.75 \to 1.78 \to 1.79$ (+0.04) | $10.0 \to 15.6$ | $1.0 \to 1.0 \to 1.0$ | **Random Berker–Ostlund diamond fractal** (series-parallel non-manifold; `dv_ds_gap` widens $0.06 \to 0.16$) |
| `R05_wedge_closure` | **1.000** | **1.000** | $1.68 \to 2.00 \to 2.19$ (**+0.50**) | $1.90 \to 2.01 \to 2.06$ (+0.16) | $9.8 \to 14.2$ | $0.8 \to 1.0 \to 1.0$ | **Unconverged** (+0.50 $d_V$ drift; diameter grows slowly) |
| `R06_wedge_mesh` | **0.978** | **0.978** | $1.66 \to 1.86 \to 2.01$ (**+0.34**) | $1.81 \to 1.77 \to 1.79$ (-0.02) | $8.2 \to 13.6$ | $1.0 \to 1.0 \to 1.0$ | **Diverging $d_V$ vs. $d_S$** (`dv_ds_gap` doubles $0.10 \to 0.22$) |
| `R07_tri_barycentric` | **0.567** | 0.200 | $2.16 \to 2.71 \to 3.07$ (**+0.91!**) | $2.54 \to 2.58 \to 2.56$ (+0.02) | **$5.2 \to 6.6$** | $0.4 \to 0.6 \to \mathbf{0.0}$ | **Random Apollonian Network (RAN)**; small-world $d_V \to \infty$; accidental crossing at $N=180$! |
| `R09_local_triad_attach` | **0.689** | 0.222 | $2.07 \to 2.55 \to 2.86$ (**+0.79!**) | $2.51 \to 2.58 \to 2.67$ (+0.15) | **$5.6 \to 7.4$** | $0.2 \to 0.6 \to 0.4$ | **Small-world runaway** ($d_V \to \infty$); accidental crossing at $N=180$! |
| `R03_edge_tri_split` | 0.089 | 0.044 | $2.17 \to 2.61 \to 2.85$ (**+0.68!**) | $2.07 \to 2.17 \to 2.16$ (+0.09) | $6.2 \to 9.0$ | $1.0 \to 0.0 \to 0.0$ | **Outerplanar/2-tree runaway** ($d_V$ diverges from $d_S$) |

**Three Additional Protocol Violations in EXP-002**:
1. **Silent Threshold Loosening**: `EXP-002/SPECIFICATION.md` §5 pre-registered $|d_V - d_S| < 0.25$, $R^2_{\mathrm{pow}} > R^2_{\mathrm{exp}}$, and $\mathrm{SD}(d_S) < 0.20$. `dimension.py` (lines 233–238) silently relaxed these to $|d_V - d_S| < 0.35$, broken `not is_exponential_growth`, and $\mathrm{SD}(d_S) < 0.25$ (while adding $d_S \ge 1.5$). This single silent change inflated `R07` from $20.0\% \to 56.7\%$ and `R09` from $22.2\% \to 68.9\%$ (overall $36.4\% \to 45.0\%$)! Conversely, removing the post-hoc $d_S \ge 1.5$ filter causes **60.5% of valid runs** (including 1D chains `R01` and forked chains `R04`) to pass the literal §5 formula.
2. **Update-Order Sensitivity Never Tested**: `SPECIFICATION.md` H5b claimed sensitivity to *"update order"*, yet `rewriting.py` exclusively ran random asynchronous updates — zero synchronous parallel, BFS-layered, or canonical-order runs were executed.
3. **Biased Motif Samplers**: `_pick_random_wedge` (`rewriting.py` lines 48–56) samples center node $y$ uniformly and then two neighbors (weighting wedges by $1/\binom{\deg(y)}{2}$, not uniformly over wedges), and `_pick_random_triangle` (lines 59–74) samples an edge first and then a common neighbor (biasing away from edges shared by many triangles).

---

## 4. Prior Art Audit (ROLE 7 — Research Historian)

Every major positive or negative empirical pattern in EXP-001 and EXP-002 is already anticipated or proven in published literature. Moreover, **all 33 entries in `literature/index.md` are marked abstract/metadata-only via API (zero full-text reviews)**, and several decisive references are missing:

| Phenomenon Observed in Session 1 | Decisive Prior Art | Status in `literature/index.md` | Implication |
| :--- | :--- | :--- | :--- |
| Exact tree edge recovery via MI MST (`tree` F1 = 1.0) | **Chow & Liu (1968)**, *IEEE Trans. Inf. Theory* 14(3):462 | Present (metadata only) | `[ESTABLISHED]` textbook result; zero novelty. |
| Edge/graph recovery from Ising samples & hub/strong-coupling breakdown | **Santhanam & Wainwright (2012)**; **Bresler (2015)** | Present (abstract only) | EXP-001 is graphical-model learning, not emergent spacetime. |
| Global MI-profile metric ($d_{\mathrm{JSD\text{-}prof}}$) outperforming pairwise MI on $d_{\mathrm{diff}}$ & $d_G$ | **Coifman & Lafon (2006)**, *ACHA* 21:5 (Diffusion Maps); **Endres & Schindelin (2003)** | Present (metadata only) | $d_{\mathrm{JSD\text{-}prof}}$ is a 1-step Markov-affinity profile metric closely related to diffusion distance. |
| Zero triangle violations for $1-|\rho|$ and $d_{\mathrm{TV\text{-}ind}}$ on ferromagnetic Ising | **Griffiths (1967)**, *J. Math. Phys.* 8:478; **Kelly & Sherman (1968)**, *J. Math. Phys.* 9:466 | **MISSING** | Proves EXP-001's test of $1-|\rho|$ non-metricity was structurally confounded by GKS positivity. |
| Early freezing & hub-driven entropy collapse on BA `scale_free` ($\beta = 0.44$) | **Dorogovtsev, Goltsev & Mendes (2002)**, *Phys. Rev. E* 66:016104; **Leone et al. (2002)** | **MISSING** | $\beta_c(N) \sim 1/\ln N \to 0$ on BA networks explains early collapse vs. 2D lattice. |
| Non-metricity & MDS distortion of $-\log(I/I_0)$ | **Cao, Carroll & Michalakis (2017)**, *Phys. Rev. D* 95:024031 | Present (abstract only) | EXP-001 confirms CCM's known limitations on non-lattice topologies. |
| Scale-dependent $d_S(t)$ & UV lattice overshoot requiring large $N$ | **Ambjørn, Jurkiewicz & Loll (2005)**, *Phys. Rev. Lett.* 95:171301 (CDT) | Present (abstract only) | CDT required $N \sim 10^4$–$10^5$ simplices to escape UV/IR crossover; $N \approx 180$ is 2 orders of magnitude too small. |
| `R02_edge_diamond` giving $d_V \approx 1.8$–$2.0, d_S \approx 1.7$–$1.8$ | **Berker & Ostlund (1979)**, *J. Phys. C* 12:4961 (Hierarchical Diamond Lattice) | **MISSING** | Known series-parallel fractal, NOT a 2D manifold. |
| `R07_tri_barycentric` small-world diameter & runaway $d_V \to \infty$ | **Andrade et al. (2005)**, *Phys. Rev. Lett.* 94:018702; **Zhou, Yan & Wang (2005)**, *Phys. Rev. E* 71:046141 (Random Apollonian Networks) | **MISSING** | Exact mathematical model of `R07`: planar 3-tree with power-law degrees and $O(\ln N)$ diameter ($d_V = \infty$). |
| Box-covering fractality vs. small-world exponential decay | **Song, Havlin & Makse (2005, 2006)**, *Nature* 433:392; *Nat. Phys.* 2:275 | **MISSING** | Exact $\mathrm{diam} < \ell_B$ algorithm required; small-world graphs decay exponentially, not as power laws. |

---

## 5. Required Downgrades, Rejections & Remediation List

1. **MANDATORY REJECTION — EXP-002 `d_B_est`**: Remove or strike all box-covering dimension values from summaries, plots, and dashboards until `box_covering_dimension` is rewritten using exact dual-graph greedy coloring (enforcing $\max_{u,v \in B} d_G(u,v) < \ell_B$) and verified to recover $d_B = 1.00 \pm 0.05$ on `ctrl_1d_ring`.
2. **MANDATORY REJECTION — EXP-002 `manifold_like_d_ge_1_5` & `is_exponential_growth` flags**: Reject both classifiers as miscalibrated (0% sensitivity on exponential controls; rejects 2D and 3D tori while passing fractals/RANs). Restore strict pre-registered thresholds or pre-register a revised multi-scale criterion that passes 2D/3D tori first.
3. **MANDATORY DOWNGRADE — EXP-001 Framing**: Reclassify EXP-001 from "Emergent Geometry from Information" to *"Statistical Identifiability & Metric Distortion of Hidden Interaction Graphs"*. Tag H1 as **partially `[REFUTED]`**, H3 as **`[REFUTED]`**, H4 as **partially `[REFUTED]`** (cyclic-only), and MDS embedding recovery as **`[REFUTED]`** for proven metrics.
4. **MANDATORY CORRECTION — EXP-001 `dynamic_rewiring`**: Separate and report all three pre-registered ground truths ($G_{\mathrm{init}}$, $G_{\mathrm{final}}$, and time-averaged $d_G$) consistently across all metrics, and note non-stationary mixing bias.
5. **MANDATORY LITERATURE EXPANSION**: Add verified entries (and conduct full-text audits of key derivations) for Griffiths (1967) / Kelly–Sherman (1968), Dorogovtsev–Goltsev–Mendes (2002), Berker–Ostlund (1979), Andrade et al. (2005) / Zhou–Yan–Wang (2005), and Song–Havlin–Makse (2005).

---

## 6. Sharpest Falsification Follow-Up Tests

To convert Session 1's negative and confounded observations into decisive science, execute these six targeted falsification tests before claiming any positive geometric emergence:

1. **Test F1 — Breaking GKS Positivity (EXP-001b, H1 Rescue Test)**: Run EXP-001 on a **frustrated $\pm J$ Edwards–Anderson spin glass** and an **antiferromagnetic Ising model on non-bipartite graphs** (or XOR-gate causal networks). *Falsification prediction*: $d_{\mathrm{naive}} = 1 - |\rho|$ and $d_{\mathrm{TV\text{-}ind}}$ must immediately exhibit massive $f_\triangle > 0$ once Griffiths' Second Inequality is broken, while $d_{\mathrm{VI}}$, $d_{\mathrm{NVI}}$, $d_{\mathrm{JSD\text{-}prof}}$, $d_{\mathrm{corr}}$, and $d_{|\mathrm{corr}|}$ remain strictly at $f_\triangle = 0$.
2. **Test F2 — Matched Reduced Temperature $\beta/\beta_c(G)$ & Wolff Cluster Sampling (EXP-001c)**: Replace single-spin Glauber at fixed $\beta = 0.30$ with **Wolff cluster updates** (eliminating critical slowing down and MCMC non-ergodicity, guaranteeing $T_{\mathrm{eff}} \approx T$) and compare topologies at matched **nearest-neighbor correlation** $\bar{\rho}_{\mathrm{nn}} = 0.35$ (or matched $\xi/\mathrm{diam}(G)$) rather than raw $\beta$. *Falsification prediction*: Disentangles genuine topological distortion from $\mathrm{diam}(G)/\xi(\beta)$ and MCMC freezing; tests whether `lattice_2d` actually beats `regular` once $\mathrm{diam}/\xi$ is controlled.
3. **Test F3 — Degree-Matched Entropy Control for `d_VI` (EXP-001d)**: Verify whether normalizing by joint entropy (`d_NVI`) or conditioning on degree eliminates the spurious shuffled-history signal (`scale_free` AUROC $= 0.627 \to 0.500$), and add **Miller-Madow / jackknife bias correction** to test whether empirical bias correction breaks triangle-inequality metricity of $d_{\mathrm{NVI}}$ (a genuine open question!).
4. **Test F4 — Large-$N$ Asymptotic Calibration & Scaling Test (EXP-002b)**: Scale EXP-002 controls and candidate rules (`R02`, `R05`, `R06`, `R07`, `R09`, plus 2D torus $32^2 = 1024$ and 3D torus $12^3 = 1728$ / $16^3 = 4096$ using sparse Lanczos / Hutchinson trace estimator for $P(t)$ instead of dense `eigh`). *Falsification prediction*:
   - On $12^3$–$16^3$ 3D tori, UV overshoot must subside so $\hat{d}_S \to 3.0 \pm 0.15$ and $\hat{d}_V \to 3.0$ (if not, the estimator itself is flawed).
   - On `R07` and `R09`, $\hat{d}_V(N)$ must continue diverging logarithmically/unboundedly as $N \to 2000$ (confirming small-world $d_V = \infty$).
   - On `R05_wedge_closure` and `R06_wedge_mesh`, check whether $\hat{d}_V(N)$ plateaus or diverges from $\hat{d}_S(N)$ at $N \in \{640, 1280, 2560\}$.
5. **Test F5 — Manifold vs. Fractal Discrimination (EXP-002c)**: Scalar $d_V \approx d_S$ cannot separate manifolds from hierarchical fractals like `R02_edge_diamond`. Add three topological/geometric discriminators: (a) **local vertex-link topology / 1-ball Euler characteristic** (on a 2D manifold, the link of every interior vertex is $S^1$, a single cycle; on `R02_edge_diamond`, vertex links are disconnected independent sets!), (b) **spatial homogeneity** (variance of local ball growth $V_u(r)$ across vertices $u$), and (c) **update-order invariance** (synchronous vs. random asynchronous vs. oldest-first rewriting) to test causal invariance directly.
6. **Test F6 — Non-Circular Geometry Emergence Prerequisite (Bridge to EXP-008)**: To move beyond inverse graphical-model estimation, abolish fixed hidden graphs entirely: initialize all-to-all symmetric couplings $J_{ij}(0) = \text{const}$ (zero topological prior) and test whether local information-driven plasticity rules spontaneously break permutation symmetry into a sparse, finite-dimensional, positive-curvature/manifold-like graph without hand-coded degree caps or short-loop penalties.
