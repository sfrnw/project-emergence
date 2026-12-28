# Next Session Plan — Project Emergence (Post-EXP-054 & Theorem #19, Ledger = 14/28, 19 Certified Theorems)

**Current Audited Ledger**: **`14/28`** (`METRIC 3, SPACE 3, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`; **`19`** certified theorems, **`68`** independent audits)

## Active Scientific Frontiers

### 1. Strictly Local Single-Rule Dynamics Without Global Moves or Wolff Clusters (`EXP-056`)
With coordinates, 2D face lists, square counting, hard bipartition, hard connectivity (`EXP-050`/`052`), and the explicit target-degree integer `4` (`EXP-054` + Theorem #19) all eliminated or rigorously characterized, the next decisive structural obstacle blocking `SPACE: 4/4` / `LOCALITY: 3/4` is **strictly local dynamics**:
1. Eliminate BOTH global 2-switches (`p_global_sw = 0.0`) AND non-local Wolff cluster flips (`wolff_every = 0`), leaving **ONLY** single-spin heat-bath updates + local 1-hop/2-hop edge rewiring (`local z-switch` + local 2-hop edge add/delete, where two vertices can form a link ONLY if they share a common neighbor or via a tiny strictly-local thermal creation rate, with exact detailed balance verified on `N = 5`!).
2. Test whether purely local spin + local edge dynamics under the frozen constant Hamiltonian (with zero target integer `4` or Theorem 1 baseline) still escapes $|M| \neq 0$ magnetization locks, achieves spontaneous bipartition, and crystallizes exact flat 2D manifolds at `N = 36, 48` (paired against `wolff + global_sw` matched-budget control).
3. Also test whether **purely local 3-hop / 2-switch degree-rebalancing** cures the `(3, 5)` defect pairs and independent-set degree-4 metastability observed in `EXP-054` (fixing `os.cpu_count()` worker count and `(primal_ub, dual_lb)` MILP unpacking!).

### 2. True 3D Flat Cubical Manifold Selection (Beyond 2-Hop Octahedral Links)
`EXP-054` Role 6 forensics proved that local 2-hop Ricci flatness + $(A^2) \le 2$ produces octahedral $K_{2,2,2}$ links (`6/38` on `s3`) that **do not close 3-cubes ($Q_3$)** (`1` cube total vs `38` on $\mathrm{Cay}(\mathbb{Z}_{38}, \{\pm 1, \pm 7, \pm 11\})$). Investigate analytically whether a purely local 3-hop curvature / 3-cube closure criterion or higher-order transport metric is required to separate true 3D Euclidean cubical manifolds from non-cubical octahedral-link graphs.
