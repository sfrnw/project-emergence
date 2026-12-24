# Session 29 skeptical review of EXP-008r

**Role 6 verdict.** Accept H053a and H053b as [OBSERVED] for the registered two-graph interventions. No promotion. The four active pulses are four ways to reach the same exchange from one starting network. The claim is conditional on fixed measurements, stored binary64 coefficients and subsequent exact arithmetic.

## Scope and controls

I compared the [frozen design](../../experiments/EXP-008r/SPECIFICATION.md) at 3c4d4f8 with the [runner](../../experiments/EXP-008r/run_exp008r.py) and all eight archived arm files. I separately joined 000 and 111 to EXP-008q and checked equality of all twelve graph paths, certificate ticks and pairs of rational terminal gaps. All eight sham paths certify graph 0 at tick 1. All eight directed-only controls certify graph 0 at tick 3. No third graph or unresolved path occurred. The runner explicitly guards a third-graph exit. It rebuilds hybrid drives before computing the two endpoint denominators and switches back to the original drives at graph 0. Strict positive state and target margins imply the directed memberships persist by convexity, so the mutual graph and corresponding target stay fixed.

## Independent sign challenge

I rebuilt the eight drive matrices from the [two archived arrays](../../results/EXP-008q/graphs.npz) by starting with the entire old or new matrix according to C and overwriting the two symmetric entries according to R and A. For each of the two edges I evaluated both normalized endpoint proposals and took their capped minimum. In all eight hybrids the endpoint opposite vertex 47 has the larger row sum and determines the lower proposal. While the switched graph applies, the target difference B(41,47) minus B(14,47) is negative for 000 and 001 (about -3.791e-7 and -1.263e-5), positive for all six other arms (4.399e-5 through 4.393e-4). The sign test checks the immediate incentive at the exchanged pair. Full certificates additionally require every directed cutoff to remain separated.

Each active case in 110 retains graph 1. Each in 001 returns to graph 0. The secondary arms show two alternative sufficient interventions. Either 010 or 100 alone maintains the exchange, so neither single drive is individually necessary. Within the eight tested permissions, persistence equals R OR A. The complement affects the dynamics. In 001 all four active cases return at tick 2, one tick earlier than in 000. The experiment toggles C as a block and cannot exclude an effect from individual members or a different subset of C.

## Precision and inference limits

The archive has 33 changed undirected coefficients by exact binary comparison. Only 30 differ by more than 1e-12. The absolute changes at (3,47), (23,55) and (51,52) are about 5.42e-20, 2.64e-13 and 4.72e-14. The frozen definition includes all three. Counting them does not establish a physically meaningful change for each. The interventions are on drive entries and downstream normalization. They do not prove that the curvature field has only two relevant components, or that a refreshed observation stream would preserve the switch.

The [separate integer replay](../verification/check_008r.json) confirms 48 paths and 96 exact terminal gaps. The smallest gap exceeds 7.50e-8.
