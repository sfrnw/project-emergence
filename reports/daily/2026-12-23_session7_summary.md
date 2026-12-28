# Session 7 Summary Report — Project Emergence

**Date**: 2026-12-23  
**Repository**: `https://github.com/sfrnw/project-emergence` · **Live Dashboard**: `https://sfrnw.github.io/project-emergence/` (`68% · 19/28` checks settled incl. no-gos, `58/58` tests passing)

---

## Executive Highlights

1. **Discovery of the 4-Corner Locality Plasticity Quadrillema (`EXP-008f` + Role 6 Long-Epoch Audit)**:
   - `H028` (Trugenberger 4-cycle plaquette plasticity minus 3-cycle inhibition) is **`[REFUTED]`**: `plaquette_4cycle_strong` collapsed into disconnected complete bipartite $K_{a,b}$ blocks (`sq/e = 30.8–69.2`, `clust = 0.000`, `lcc = 0.08–0.30`).
   - Extending scale-invariant `birkhoff_box_cap_mi` ($W_{ij} \le \mathrm{cap}/4$) from `ep = 40` to `ep = 120` revealed that its apparent $\alpha_{\mathrm{diam}} = 0.506$ at `ep = 40` was a **non-converged coarsening transient**: by `ep = 120`, `lcc` shatters from `0.967` to `0.237`, clustering spikes to `0.934`, $\lambda_2(W) \to 0.0006$, and **`17.7` out of `20` possible $K_5$ cliques detach**.
   - **General Law (`[DERIVED]` / `[OBSERVED]`)**: An $\ell_\infty$ edge cap $W_{ij} \le \mathrm{cap}/k$ only shifts Hebbian fragmentation from $K_2$ dimers to a **disconnected $K_{k+1}$-clique gas** ($k = 4 \implies K_5$). Without explicit global connectivity pressure (tested in Session 8 `EXP-008g`), purely local coordinate-free plasticity falls into one of four corners: $K_2$ dimers, $K_{k+1}$ cliques, bipartite $K_{a,b}$ blocks, or random 4-regular small-world expanders.

2. **Exact Asymptotic Kesten–Stigum Phase Transition Reproduced Across Depth $h = 2..30$ (`EXP-009c`, `H029` `[REPRODUCED]` / `[DERIVED]`)**:
   - Exact Boltzmann broadcast sampling + bottom-up tree Belief Propagation cleanly separated ternary $p = 3$ ($\beta_c^{\mathrm{KS}} = 0.6585$) from binary $p = 2$ ($\beta_c^{\mathrm{KS}} = 0.8814$) at matched $\beta = 0.78$: $p = 2$ decays exponentially `0.345 -> 0.108 (h=6) -> 0.0467 (h=10) -> 0.00160 (h=30)` bits, while $p = 3$ plateaus strictly above **`0.308` bits** (`acc = 0.772`, $> 10^{10}\times$ single-leaf pairwise MI at $h = 30$).

3. **Stage 5 `OBJECTS` Held at `3/4` After Honest Causal-Cone Veto (`EXP-007e`)**:
   - Explicit `(b_mask, s_mask)` replay, `fg <= 0.25`, `0.000` false gliders across `90/90` null runs, `0.000` empty-point IoU null, and the Liouville Past-Hypothesis Law (`3.67` gliders/droplet vs `0.00` uniform soup in reversible Critters) all verified clean.
   - Role 6 vetoed `4/4` after proving `near_field_r3` at `(y+3, x+3)` failed to causally interact with gliders in `84–92%` of trials (and birthless freezing `random_bs_null` beat Critters on static 1-bit survival). Session 8 (`EXP-007f`) addresses this via active `period >= 2` oscillators + verified causal-cone collisions.

4. **Weekly Cross-Model Verification Protocol Added (`GPT-6.3-Astra High`, <= 1x / 7 days)**:
   - Codified in `AGENTS.md` + `logs\astra_weekly_audit_ledger.json`; Week 1 cross-model audit (`@thread:thr_d42gpg3u2w`) is currently running independently on all core proofs and results from Sessions 1–7.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
