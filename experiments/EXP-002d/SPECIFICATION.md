# EXP-002d Specification: Strictly Non-Circular Pure-Graph Confluent & Multi-Edge Rewriting (GPU $N \le 4096$)

**Status**: PRE-REGISTERED (Session 4 Remediation of EXP-002c / H019)  
**Research Questions**: RQ02 (Dimensionality Emergence), RQ15 (Failure Modes & Non-Circularity)  
**Hypothesis Tested**: `H019b` (Pure 1-Edge Confluent No-Go Theorem vs. Multi-Edge Overlapping Rewriting)

## 1. Motivation & Anti-Circularity Remediation
Session 3 Role 6 vetoed `EXP-002c` rules `C02_confluent_quad_refine` and `C03_confluent_tri_loop` for **100% geometric circularity**: their internal state stored explicit 2D CW-complex face lists initialized to $S^2$ polyhedra (cube / octahedron). In `EXP-002d`, **2D face lists and pre-encoded manifold seeds are strictly banned**. Every rule operates purely on a 1D graph $G = (V, E)$.

### Theoretical Prediction (Pure 1-Edge Confluent No-Go)
For any synchronous/confluent 1-edge substitution rule replacing every edge $(u, v)$ by a fixed 2-terminal motif $H(u,v)$ with terminal degree $d_H \ge 1$:
- If $d_H = 1$, existing vertex degrees remain constant and the graph stays 1-dimensional ($d_S = 1$).
- If $d_H \ge 2$, the degree of every existing vertex grows exponentially as $d_0 \cdot d_H^g$, driving $\mathrm{CV}_{\deg} \to \infty$ (singular fractal hubs, zero bounded-degree manifold emergence).
Therefore, **pure 1-edge confluent graph rewriting cannot produce a bounded-degree $d \ge 2$ manifold**. Obtaining $d \ge 2$ bounded-degree geometry from a pure graph requires **overlapping multi-edge pattern matching** (which in turn risks breaking confluence / schedule invariance).

## 2. Experimental Protocol
1. **Pure 1-Edge Confluent Rules** (zero face lists; starting from $C_4$):
   - `C01_pure_edge_bisect` ($d_H = 1$): $(u,v) \to (u,w),(w,v)$ up to $N = 4096$.
   - `C04_pure_diamond` ($d_H = 2$, Berker–Ostlund): $(u,v) \to (u,w_1),(w_1,v),(u,w_2),(w_2,v)$ up to $N = 2732$.
   - `C05_pure_edge_triangle` ($d_H = 2$, pseudofractal Apollonian-like): $(u,v) \to (u,v),(u,w),(w,v)$ up to $N = 2188$.
   - **Topological Isomorphism Proof**: Verify exact `nx.is_isomorphic` across all 3 schedules (`random_async`, `oldest_first`, `newest_first`) at small generation $g_{\mathrm{iso}}$ (eliminating Hutchinson Monte Carlo noise as a confounder).
2. **Pure Multi-Edge Overlapping Graph Rules** (zero face lists; head-to-head comparison omitted from `EXP-002c`):
   - `R05_wedge_closure` (from `EXP-002`): local 2-edge wedge closure + growth, up to $N = 1024$ across all 3 schedules.
   - `R07_tri_barycentric` (from `EXP-002`): pure graph triangle-pattern barycentric subdivision, up to $N = 1024$ across all 3 schedules.
   - `W01_wolfram_2edge`: pure 2-edge Wolfram-style rewriting rule `{(x,y),(x,z)} -> {(x,y),(x,w),(y,w),(z,w)}` up to $N = 1024$ across all 3 schedules.
3. **High-Precision RTX A500 GPU Spectral Estimator**:
   - `hutchinson_lazy_rw_spectral_dim` with `n_probes = 512` (5.3$\times$ more probes than `EXP-002c`, cutting Monte Carlo variance by $>5\times$) and `CUPY_ACCELERATORS=""`.

## 3. Pre-Registered Falsification Criteria
- **Confirm No-Go for Pure 1-Edge Confluent Rules** if `C01`, `C04`, `C05` are all 100% `nx.is_isomorphic` across schedules AND `C01` gives $d_S \approx 1.0$, while BOTH `C04` and `C05` show monotonically growing $\mathrm{CV}_{\deg} > 1.0$ and $\max k \ge 2^g \cdot 2$ (hub blowup).
- **Support Non-Circular Multi-Edge Emergent Manifold** ONLY if any of `R05`, `R07`, `W01` achieves: (i) $d_S \in [1.7, 3.3]$ with $R^2 \ge 0.95$, (ii) schedule stability $|\Delta d_S| \le 0.20$ across all 3 schedules, AND (iii) bounded degree heterogeneity $\mathrm{CV}_{\deg} \le 0.35$ at $N = 1024$.
