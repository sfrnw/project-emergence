# Three specified curvature configurations at 36 vertices

**Aleksandr Safronov** · *in collaboration with AI*

[Paper XIII](../papers/paper_13_positive_curvature_stabilization_emergent_gravity.pdf) · [Proof and definitions](../papers/manuscripts/paper_13_positive_curvature_stabilization_emergent_gravity.md) · [Independent graph reconstruction](../../reports/verification/q4_review.md) · [Lean solution](../lean/EmergenceProofs/Q4PinchOffNoGo.lean) · [Original frozen challenge](../lean/challenges/Q4PinchOffChallenge.lean.in)

The original pre-registration uses the provisional number 27, also proposed for a separate exchange argument. The paper and the module name identify the result unambiguously. This note records the reviewed scope.

For the three tabulated configurations A, D and C, the weighted mean of the energies of A and C with weights 6/7 and 1/7 is strictly below D when the positive-curvature coefficient is zero. At each choice of field parameters at least one of these two competitors beats D. With positive-curvature cost the two strict comparisons favor D exactly when

$$\gamma < Bt < \gamma/2 + 11\alpha/3.$$

A flat graph is a separate comparison. D beats it precisely when the field contribution exceeds its curvature cost. At the numerical witness the ordering is D, A, flat, C, from lowest to highest energy. The independent graph reconstruction also identifies a connected configuration below D by 5/24. Hence D is not a global energy minimizer.

The disconnected C is outside the connected sector. The joint comparison uses size 36. Only C is also constructed at size 48 here. In the absence of particles the per-edge curvature cost vanishes exactly at zero curvature, allowing several nonisomorphic graphs. The seven Lean statements concern rational energy formulas. The graph data, transport calculations and finite-temperature simulations have separate evidence.
