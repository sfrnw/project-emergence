# EXP-008j | H036a & H036b | Multi-time edge persistence and predictive discrimination under fixed-budget locality plasticity

23 December 2026 · Session 12 · RQ02, RQ03, RQ15

## Motivation

Session 10 (`EXP-008i`) showed that adding constant Fiedler connectivity feedback (`.25`) and extracting the strongest `3N` links connects all 18 fresh trajectories at epochs 80 and 120 (`H034a [OBSERVED]`), while failing retained mass and two-snapshot overlap at `N = 100` (`H034b [REFUTED]`). Independent review also found that intersecting just two snapshots (`ep 80 ∩ ep 120`) dropped largest-component coverage at `N = 100` to mean `0.825` (`0/6` reaching `0.98`).

Two distinct questions remain unresolved:
1. Over a 5-checkpoint late window (`ep = 80, 90, 100, 110, 120`), do persistent links survive well above probability-matched and degree-preserving independent snapshot nulls, and do persistent links carry strictly stronger held-out mutual information and next-step predictive power than transient links?
2. Does the 5-epoch persistent intersection graph $G_\cap$ itself stay globally connected across system sizes, or are the global bridges keeping single snapshots connected merely transient?

## Design frozen before the run

- **Sizes & seeds**: `N in {36, 64, 100}`, `6` fresh paired runs per size (`seed = 0..5`), using a collision-free `SeedSequence([812, n, seed, slot])` stream verified strictly disjoint from `EXP-008g` and `EXP-008i` (`810`).
- **Arms**:
  1. `const_fiedler_mi` (explicitly declared imposed global connectivity prior `.25`, identical update rule to `EXP-008g`/`EXP-008i`),
  2. `birkhoff_box_cap_mi_ep120` (unmodified box-capped MI ablation baseline, paired on identical training seeds).
- **Checkpoints & extraction**: Run every trajectory to `ep = 120` (`capacity = 0.85`, `max_edge_frac = 0.25`, `lam_shrink = 0.28 * 0.85 / (N - 1)`, `n_burn = 50, n_samples = 350, thin = 2` per epoch). Archive full weight matrices at `T = (80, 90, 100, 110, 120)` and extract each checkpoint's top-`3N` undirected edge set $E_t$ using `EXP-008i`'s tie-excluding `extract(W)` rule.
- **Persistent vs transient partition**:
  - 5-epoch persistent core: $E_\cap = \bigcap_{t \in T} E_t$, graph $G_\cap = (V, E_\cap)$.
  - Transient `ep=120` links: $E_{\mathrm{trans}} = E_{120} \setminus E_\cap$.
  - Record full persistence spectrum $|E_{\ge k}|$ for $k = 1..5$ and `lcc(G_cap)`, `retained_edge_frac = |E_cap| / |E_120|`, `mass_cap_at_120` (fraction of $W_{120}$ total weight carried by $E_\cap$).
- **Null controls (paired per `(mode, N, seed)`)**:
  1. **Probability-matched independent snapshots (`20` replicates/run)**: draw 5 independent uniform random graphs $G(N, |E_t|)$ matching exact per-checkpoint edge counts and compute their 5-way intersection size `null_er_cap_edges` and `null_er_cap_lcc`.
  2. **Degree-preserving independent rewires (`5` replicates/run)**: apply `10 * |E_t|` double-edge swaps independently to each $G_t$ ($t \in T$) and compute their 5-way intersection `null_rewire_cap_edges` and `null_rewire_cap_lcc`.
- **Held-out predictive discrimination (fresh evaluation stream)**:
  Simulate one fresh Glauber trajectory on $W_{120}$ (`n_burn = 250, n_samples = 3000, thin = 2`, independent evaluation seed), split `1000` train / `2000` test frames:
  - Compute mean held-out pairwise mutual information on $E_\cap$ (`mi_pers`), on $E_{\mathrm{trans}}$ (`mi_trans`), and on non-edges (`mi_out`).
  - Compute next-step conditional cross-entropy gain (bits) vs same-cardinality random neighbor sets (evaluated per vertex over its up to 4 strongest neighbors in $E_\cap$ for `ce_gain_pers`, and its up to 4 strongest neighbors in $E_{\mathrm{trans}}$ for `ce_gain_trans`, reporting exact eligible vertex counts without dropping vertices silently — vertices with 0 edges in a subset contribute `0.0` bits so denominators stay equal to `N`).

## Pre-registered hypotheses & gates (evaluated on `const_fiedler_mi`)

- **`H036a` (Non-trivial persistent core & predictive dominance over transient links)**:
  Passes if at EVERY size `N in {36, 64, 100}`, at least `5/6` runs of `const_fiedler_mi` satisfy all four conditions:
  1. `|E_cap| > max(null_er_cap_edges)` and `|E_cap| >= 5 * mean(null_er_cap_edges)`,
  2. `|E_cap| > max(null_rewire_cap_edges)`,
  3. `mi_pers >= 1.5 * mi_trans` (strictly higher held-out MI on persistent links than transient links),
  4. `ce_gain_pers >= 0.010` bits and `ce_gain_pers > ce_gain_trans`.
- **`H036b` (Connected persistent 5-epoch backbone)**:
  Passes if at EVERY size `N in {36, 64, 100}`, at least `5/6` runs of `const_fiedler_mi` satisfy:
  1. `lcc(G_cap) >= 0.90`, AND
  2. `|E_cap| / |E_120| >= 0.50`.

## Scope & budget
- Single CPU, single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`), under 5 minutes, under 50 MB archived matrices/CSV.
- Remember: `const_fiedler_mi` imposes an explicit global connectivity prior and top-`3N` imposes a sparsity budget; neither `H036a` nor `H036b` by itself establishes emergent manifold geometry or warrants automatic stage promotion without routine independent Role 6 review.
