# Session 35 skeptical review of EXP-012

**Role 6 verdicts** under the [registered protocol](../../experiments/EXP-012/SPECIFICATION.md). H059a [OBSERVED], 6, 5, 6, 6 of 6. H059b [OBSERVED], T 0.476 [0.446, 0.507], R 0.268 [0.264, 0.271]. H059c [OBSERVED], 24/24. H059d [OBSERVED], 0.165 and 1.049. The reading "two-dimensional" is [REFUTED] as an inference from these gates. **SPACE stays at 2/4. Promotion vetoed.**

**Severity is low.** Tubes of fixed circumference 8 (cycle Z_N with steps 1 and 7) are one-dimensional and pass all four gates: ratios 1.25 to 2.05, slope 0.613, index ratio 0.200 [DERIVED]. Rerun pilot seeds already exceed the N = 64 and 100 floors.

**The slope rests on N = 36.** Without that size it is 0.329 [0.249, 0.406], below the registered window. From N = 100 it is 0.206 [-0.017, 0.435], against 0.225 in R. Random cubic networks of 4-tubes give 0.46 to 0.54 at these sizes and 0.26 to 0.28 at larger ones.

**Ball sizes**

- Radius 2 is an identity: mean size is 17 minus twice the mean squares per edge [DERIVED]. The value 13.0 restates that one-square and three-square edges (14% each) cancel. R gives 16.6, so the constraints do not force it.
- At N = 196 only 54 of 1,176 vertices match the lattice through radius 4. Radius-4 balls range from 19 to 67.
- At N = 100, radii 3 to 5 give 23.4, 35.8 and 49.8 (torus 25, 41, 59).

**Structure [OBSERVED].** No T graph is a closed surface. At N = 196, 41% of vertices are flat. The largest flat patches hold 24 to 55 vertices, one of six wraps around, and none has a vertex more than 3 steps from a defect. At N = 100 they hold 7 to 56, and three wrap. The square complex has 8 to 13 independent loops (torus 2). Cutting off at least a quarter of the vertices takes at most 4 to 14 edges (torus 28). These are small patches joined by tubes and handles.

**Annealing is not converged.** Action per vertex rises from 0.076 to 0.164 with N. Four of six N = 196 runs were still falling at the last step. My own sampler gives at N = 196, six seeds:

| Sweeps | Action | Distance | Balls, radius 3 to 5 |
|---:|---:|---:|---|
| 150 | 30.9 | 7.01 | 24.7, 40.1, 59.8 |
| 1,500 | 17.5 | 8.38 | 23.2, 35.3, 49.8 |

Two runs with 6,000 sweeps reach 9.72 and 10.24. The lattice match does not survive slower annealing. The gates still pass at 1,500, with slope 0.581. Without required connection, five of six such runs at N = 64 split.

**Defects**

- [Specification line 7](../../experiments/EXP-012/SPECIFICATION.md#L7) credits separate pieces to the curvature action. The paper reports them for the mean-field action only.
- Line 22 gives 0.43 for the torus, the controls 0.462.
- [Runner line 37](../../experiments/EXP-012/run_exp012.py#L37) merges edges with zero and one square. Lines 104 and 105 never test controls against the gates, though they pass.
- The verifier skips the intervals, which I reproduced.

**Fidelity.** This is an extension. The paper's transition runs forbid three-square edges. It already reports square density near one and leaves Hausdorff dimension open.

**What this does not show.** Degree four, bipartition, short-cycle condition and connection are imposed. No manifold, dimension or limit is shown, and this is not a 1D rewriting rule. Equilibrium behavior and N above 196 are [UNKNOWN].

**Wording to avoid.** "Sheet-like growth", "two-dimensional", "matches the square lattice", "N^0.48 scaling", "replicates the paper".
