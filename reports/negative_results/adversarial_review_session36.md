# Session 36 skeptical review of EXP-013

**Role 6 verdicts** under the [registered protocol](../../experiments/EXP-013/SPECIFICATION.md). H060a, H060b [OBSERVED]. H060c, H060d [REFUTED] as registered. Both [propositions](../../mathematics/proofs/bits_count_squares.md) are correct [DERIVED]. **"Bits do not make sheets" is too broad, and the main graph phases were already published.** No stage credit.

**Proof.** Every step holds. The triangle remark needs J > 0. Uniqueness of both pieces is true but not argued. Enumeration found one allowed graph at N = 14 (Q = 21), only the 4-cube at Q = 24 for N = 16, and at most Q = 22 at N = 18, where the bound is 27.

**H060c.** The leading error is beta t^2 times the hexagon difference. Graphs with 21 and 24 squares have 152 and 128 hexagons, giving 48 t^2 = 0.480 at t = 0.1. The exact value is 0.4757. The 0.25 bound was unreachable. The limit stands.

**H060d.** At N = 16 there are 254.0, 271.0, 101.6 and 8.5 million labelled graphs with 20, 21, 22 and 24 squares. At the last beta the exact equilibrium share of the cube is 0.800. The registered schedule gives 0.695, so 10 of 12 had probability 0.24, or 0.56 in equilibrium. At t = 0.3 the gap between 21 and 24 squares is 35% of its limiting value, so this arm does not test the limit.

**S against T.** Normalization, betas and starts match. At N = 112 every S graph has *lower curvature action* (7 to 11) than every T graph (12 to 18.5). T graphs are not curvature minimizers. Why they look sheet-like is [UNKNOWN].

**Chains [OBSERVED].** Two of eight S runs at N = 112 match a ring of seven cubes (Q = 147). None at N = 64 reached the four-cube ring (Q = 84), but my one run with 500 sweeps did. Distance exponents from two sizes are 0.74 [0.60, 0.87] for S and 0.39 [0.26, 0.53] for T. The connected minimizer is unproven.

**Outside the limit [DERIVED]**

- At eleven t from 0.05 to 0.99, both closed pieces and the cube ring outweigh an infinite sheet per vertex. The 14-vertex piece beats the cube.
- At fixed beta and large N, random graphs win. The leading crossing estimate grows as (17/24) ln N, about 2.0 at N = 112.

**Prior art.** [Gorsky and Valba (2021)](https://arxiv.org/abs/2101.04072) used the untruncated square count with this short-cycle condition. They report isolated hypercubes, and a closed chain of hypercubes under connection. The Ising derivation and the 14-vertex piece are absent there. My search was short.

**What this does not show.** Interacting copies, fields, other degrees and bits out of equilibrium are untested. The limit needs 20,000 copies at beta = 2, t = 0.1.

**Wording to avoid.** "Bits do not make sheets", "curvature gives sheets", "the runs were stuck", "new phase", "proved chains".
