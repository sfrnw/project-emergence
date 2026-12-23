# EXP-008c Specification: Subcritical Out-of-Sample Conditional Cross-Entropy & Partial-Correlation Plasticity

**Status**: PRE-REGISTERED (Session 4 Remediation of EXP-008b & Test of H020)  
**Research Questions**: RQ03 (Spontaneous Locality), RQ15 (Sparsity–Connectivity–Clustering Dilemma)  
**Hypothesis Tested**: `H020` (Can coordinate-free **partial-correlation / conditional-MI plasticity** break the Sparsity–Connectivity–Clustering Dilemma in the clean subcritical regime?)

## 1. Motivation & Remediation of Session 3 Evaluation Bugs
Session 3 Role 6 confirmed H016 `[REFUTED]` in `EXP-008b`, while uncovering three concrete evaluation bugs fixed here:
1. **Subcritical capacity (`capacity = 0.85 < \beta_c^{\mathrm{MF}} = 1.0`)**: Eliminates ferromagnetic phase freezing on dense controls (`fixed_uniform_ctrl`) that previously caused `0.333` test accuracy under magnetization flips.
2. **Out-of-sample conditional cross-entropy gain (bits/step)** with `thin = 2`: Measures $H_{\mathrm{CE}}(X_i(t+1)\mid X_i(t), \text{rand4}) - H_{\mathrm{CE}}(X_i(t+1)\mid X_i(t), \text{top4})$ in bits/step, eliminating the 0-1 accuracy persistence ceiling that masked `fixed_2d_lattice_ref`'s true local predictive advantage.
3. **Strict `W > 1e-9` edge filtering + periodic 2D torus reference**: Prevents `top_k_edge_set` from grabbing zero-weight non-edges, ensuring `fixed_2d_torus_ref` ($N = 36, |E| = 72$) has exact `avg_clustering = 0.000`, `lcc = 1.000`, `diam = 6`.

## 2. New Coordinate-Free Plasticity Rule (`H020`)
In `EXP-008b`, raw marginal-MI Hebbian learning reinforced transitive 2-hop cliques, while algebraic $P^2$ lateral inhibition killed triangles (`clustering = 0.000`) yet still fragmented the graph into `4.2` disconnected pieces. Here we introduce **`pcorr_cond_plasticity`** (purely statistical, zero coordinates, zero ad-hoc $P^2$ penalty): at each epoch, edge reinforcement is driven by **ridge partial correlation** $|\mathrm{pcorr}(X_i, X_j \mid X_{-\{i,j\}})|$, which naturally zeroes out indirect 2-hop correlations via statistical conditioning—paired with `pcorr_cond_bridge` (adding a weak Sinkhorn entropy floor $\epsilon = 0.004$ to preserve algebraic connectivity).

## 3. Modes ($N = 36$, `capacity = 0.85`, 15 seeds, 35 epochs, Out-of-Sample Evaluation)
1. `hebbian_l1_sparse` (marginal MI + L1)
2. `lateral_inhib_strong` (marginal MI - 0.85 $P^2$ + L1)
3. `pcorr_cond_plasticity` (partial-correlation Hebbian + L1)
4. `pcorr_cond_floor` (partial-correlation Hebbian + soft floor against fragmentation)
5. `random_rewiring_ctrl` (weight-shuffled null)
6. `fixed_uniform_ctrl` (subcritical mean-field null)
7. `fixed_2d_torus_ref` (periodic $6 \times 6$ 2D torus reference, exact 72 edges)

## 4. Pre-Registered Falsification Criteria
- **Support `H020`** ONLY if `pcorr_cond_plasticity` or `pcorr_cond_floor` achieves across $\ge 80\%$ of seeds:
  1. Connected: `lcc_fraction_active >= 0.95` and `weighted_spectral_gap >= 0.01`,
  2. Sparse & extended: `k_eff <= 8.0` and `lcc_diameter_active >= 5.0`,
  3. Stable: `edge_jaccard_stability >= 0.70`,
  4. Out-of-sample local predictive power: `oos_mi_locality_ratio >= 2.5` AND `oos_ce_gain_bits >= 0.015` bits/step (approaching `fixed_2d_torus_ref`).
- **Falsify `H020`** if partial-correlation plasticity either stays diffuse (`k_eff > 12`), shatters (`lcc < 0.90` or `gap < 0.005`), or fails to beat `fixed_uniform_ctrl` on out-of-sample cross-entropy gain.
