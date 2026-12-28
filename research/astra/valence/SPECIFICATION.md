# Soft degree, short cycles and the labelled equilibrium measure

28 December 2026. A separate theory track for SPACE and LOCALITY. This is a proposed mathematical result. It changes no shared ledger, experiment number, proof count or archived sample.

## Frozen setting

Use the Hamiltonian in [the flat surface theorem](../../../mathematics/proofs/cn2_ricci_flat_surface_theorem.md) with one spin per vertex and half-lazy edge transport. Take all labelled simple connected graphs on n vertices with all spin assignments, one vote per labelled state before weighting by exp(-βH). Assume fixed λ>0, γ,η≥0 and fixed real J. All logs are natural. No graph proposal, finite annealing trajectory or stationary sampler is assumed.

## Questions in order

1. Does a quadratic degree penalty keep mean degree bounded? For β bounded below by a positive constant with β=o(log n), predict concentration of mean degree at log(n)/(4βλ) with vanishing relative RMS degree error across vertices. Predict log Z asymptotic to n log²(n)/(16βλ). A wrong constant or failure for growing β refutes the corresponding claim.
2. Can a chemical potential or even fixing the edge count repair locality at that temperature? For any fixed D≥2 and k≥3, uniformly over feasible edge counts m≤Dn/2, predict that any fixed positive density of vertex-disjoint cycles of lengths 3 to k has conditional probability ≤exp(-c n log n) for some c>0. Resolve the implication for degree-four square surfaces and disclose the limits of the packing event. Include arbitrary n-dependent positive weights depending only on m.
3. Give a finite, computable bound with explicit constants for the square case. For n divisible by four use m=2n, k=4, at least ceil(n/13) disjoint 4-cycles, |J|=3, λ=7.5, γ=16, η=0.5. Check whether the bound is useful at 36 and 48 before discussing extrapolation. Report at powers n=2^b, b=6,10,20,50,100,500,1000,5000,10000 for β=1. Controls at β=0 and β=25. No inference from simulation frequency.

## Verification

Freeze before proof and code. Use a Hamilton path with uniformly chosen extra chords for counting lower bounds. Account for repeated paths, forced chords, spin multiplicity, congestion, short cycles of all allowed lengths and connectedness. Check the first two moments and multiplicities independently by enumerating every connected labelled graph through n=6 and counting spanning paths. Cross-check the square packing inequality against all these small graphs, including the trivial/empty tail. Use a second numerical implementation or integer comparisons, document precision. Independent skeptical review required before mathematical credit. Deterministic calculations, no seed estimates. Single CPU, under 5 minutes and 10 MB per check.

Prior work checked at abstract level. [Konopka](https://arxiv.org/abs/0805.2283) discusses thermodynamics of graphity Hamiltonians. [Annibale and Courtney](https://arxiv.org/abs/1504.06458) treat the sparse two-star model. The project already has a [fixed degree result](../../../mathematics/proofs/flat_sheets_need_growing_beta.md) for a different action. No priority claim. Do not equate any fixed-temperature conclusion with the status of EXP-040.
