# A03 exploratory timing analysis

Defined after the main results at 53df1ee and before computing the timing
tables. No new gate, simulation, bootstrap claim or use of the all-port
probabilities. Reuse only the eight directly sampled trajectories per
row to keep the decomposition exact. Preserve the A03 weighting.

Question: Do the opposite signs on disk and shuffled at 240 and 480
persist when standardizing to the same graph class and first-split tick?
Show all eight sizes, including any disagreement. For I and B separately,
count sampled events and sum final excess bits (distance minus one)
in each (deck, positive first-split tick) cell. Unbranched toggles always
give zero excess. For each cell with counts x and y, retain the two
observed means with common count min(x,y). Decompose the overall mean
gap into the signed contribution of the overlap, and residual from
unmatched observations. Report coverage of all branched observations
in each arm. Do not extrapolate into empty cells. Verify independently
by reweighting individual toggles, and reconcile with the primary means.

This checks a descriptive explanation in terms of earlier onset. Conditioning
on an event influenced by the route can select different backgrounds.
Any remaining difference can include particle configurations, source,
route correlations, and recombination. It does not identify a causal effect.
