# Executable Continuation Plan — Session 3

Follow `AGENTS.md` startup checklist (`AGENTS.md` -> `RESEARCH_STATE.md` -> `NEXT_SESSION.md` -> `reports/negative_results/adversarial_review_session2.md`).

**GPU Acceleration Note (Authorized by User)**: Hardware includes **NVIDIA RTX A500 Laptop GPU (4 GB VRAM, CUDA 12.8)**. For Session 3 large-scale workloads ($N \ge 4096$ spectral/Hutchinson trace, parallel 2D/3D spin/CA ensembles in EXP-006 & EXP-007, batched GPU tensor contractions), install CUDA-enabled PyTorch (`uv pip install torch --index-url https://download.pytorch.org/whl/cu128`) inside `.venv` when GPU speedup clearly exceeds transfer overhead, while keeping deterministic CPU fallbacks in `tests/`.

## Priority 1: EXP-008b — What Mechanism Produces Genuine Sparse Extended Locality? (H016)
1. Fix EXP-008 in-sample MI circularity: freeze final $W$ and measure held-out `mi_locality_ratio` on a fresh independent spin trajectory.
2. Test coordinate-free sparsity/lateral-inhibition mechanisms (L1 weight decay, softmax temperature annealing, anti-Hebbian 2-hop repulsion, or information-bottleneck predictive plasticity) starting from all-to-all symmetric couplings—strictly auditing whether ANY coordinate-free rule yields connected, low-$k_{\mathrm{eff}}$, large-diameter extended geometry without collapsing into disconnected cliques!

## Priority 2: EXP-001c — Conditional-MI / Graphical-Lasso Geodesic Stitching (H015)
1. Replace permutation-thresholded marginal MI with sparse inverse-covariance (Graphical Lasso / partial correlation) and greedy CMI pruning (Bresler 2015) to test whether conditional independence restores $\rho_S > 0.90$ across $N \in \{16, 36, 64, 144, 256\}$.
2. Fix Wolff even-cluster flip parity at $\beta=1.0$ (`clusters_per_sample` odd/randomized) and test symmetric 3-spin XOR/collider for `d_TV_ind` triangle violations.

## Priority 3: EXP-002c — Confluent (Causal-Invariant) Rewriting & GPU Large-$N$ Scaling (H019)
1. Fix silent drop of `ctrl_erdos_renyi_1024` (use $\langle k \rangle = 8$ or giant component with explicit error assertion).
2. Test **explicitly confluent / causal-invariant** local rewriting rules (including commutative edge/face subdivisions and Wolfram-style confluent string/hypergraph rules) up to $N = 4096$ (GPU-accelerated Hutchinson trace) to test whether causal invariance removes the `1.5–5.7` dimension schedule swing!

## Priority 4: EXP-006 (Universality) & EXP-007 (Persistent Objects) (H017, H018)
1. **EXP-006**: Cross-substrate scaling comparison (2D Ising, reversible Margolus CA, Random Boolean Networks, local graph rewriting) on GPU/Numba.
2. **EXP-007**: Spontaneous mobile persistent structures (automated glider/object tracker measuring lifetime, mobility, collision retention, and perturbation stability) comparing `margolus_critters` (which already showed emergent droplet cohesion in EXP-003!) against Game of Life controls and random CA ensembles.

## GitHub Multi-Agent Publication (Pending User Public/Private Confirmation)
Once user confirms visibility (`public` vs `private`), create `sfrnw/project-emergence` via `gh repo create` and push `main` with `CONTRIBUTING_AGENTS.md` ready for other agents to join.
