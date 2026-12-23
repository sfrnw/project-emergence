# EXP-002c Specification — Confluent (Causal-Invariant) Rewriting & Large-N (N=4096) Spectral Scaling

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running EXP-002c)
**Linked Hypothesis & RQs**: H019 | RQ02, RQ10, RQ15
**Trigger**: EXP-002b revealed (a) massive `1.5–5.7` dimension swings across update schedules in non-confluent rules and (b) silent drop of `ctrl_erdos_renyi_1024`.

---

## 1. Research Questions

1. **ER Control Remediation**: Confirm connected `ctrl_erdos_renyi_1024` ($\langle k \rangle = 8.0$) separates cleanly from `ctrl_3d_torus_1728` in $\hat{d}_{S,\mathrm{rw}}$, diameter scaling, and $\mathrm{CV}(\deg)$.
2. **Confluence / Causal-Invariance Stabilization (H019)**: Compare **3 explicitly confluent / structurally causal-invariant local rewriting rules** against non-confluent `R05_wedge_closure` and `R07_tri_barycentric` across all 3 update schedules (`random_async`, `oldest_first`, `newest_first`) and up to **$N = 4096$** (using sparse Hutchinson trace estimator for lazy RW spectral dimension $\hat{d}_{S,\mathrm{rw}}$!):
   - `C01_confluent_edge_bisect`: Subdivide every edge into a 2-path (generation-synchronous / locally commutative — exact 1D confluence!).
   - `C02_confluent_quad_refine`: Local 4-cycle (quad) midpoint subdivision — each quad $(a,b,c,d)$ splits into 4 sub-quads by inserting 4 edge-midpoints (shared across adjacent quads!) and 1 center vertex (strictly confluent 2D topological refinement!).
   - `C03_confluent_tri_loop`: Local Loop-subdivision triangle refinement — each triangle $(u,v,w)$ splits into 4 sub-triangles via shared edge midpoints (strictly confluent 2D simplicial refinement!).
   - `C04_confluent_diamond_sync`: Generation-synchronous Berker-Ostlund diamond subdivision (confluent fractal control: tests whether confluence alone guarantees manifold-likeness or can also stabilize a *fractal*!).
3. **Falsification Criteria (H019)**:
   - Verify whether confluent rules (`C01`–`C04`) eliminate update-order dimension swing ($|\Delta d_S| < 0.15$ across schedules vs `1.5–5.7` for non-confluent `R05`/`R07`).
   - Test whether `C02`/`C03` achieve stable $d \approx 2.0$, low $\mathrm{CV}(\deg)$, and $S^1$ vertex links up to $N = 4096$—while **explicitly auditing how much 2D topological structure was implicitly encoded in the 2-cell/quad/triangle rewrite pattern itself** (critical Role 6 anti-circularity check!).
