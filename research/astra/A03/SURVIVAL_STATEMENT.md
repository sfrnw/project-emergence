# A03 mathematical follow-up | Statement frozen before proof and checks

Setting: the fully paired A02 gas on a finite simple four-regular graph
with L=4N ports and arbitrary fixed local matchings. Consider one fixed
toggle and k >= 1 inverse collisions, 2k <= L. Trace its free route even
after a hypothetical split. Assume the k visited collision sites in order
form a unique shortest path of length k-1 in the graph.

Proposed result: In a clean stationary product background of density p,
the k local potential split indicators on this route are independent
Bernoulli(p(1-p)). Under uniform fixed mass m the exact probability of
no split through k is

    [z^m] (1+z)^(L-2k) (1+z+z^2)^k / binomial(L,m).

Derive the resulting intrinsic horizon in terms of A01 systole. Verify the
coefficient formula against full state counts at k=2 on K5 and an independent
enumeration of all relevant bits at k=3 on C6 x C6 for a straight route.
Test whether removing uniqueness fails for a right-angle path on the same
graph with just its middle routing changed. Give the exact discrepancy if
one exists. Do not infer independence conditional on mass or extrapolate
to the full A03 horizon, disk starts or final damage. This is a separate
analytical follow-up, with no ledger credit requested.
