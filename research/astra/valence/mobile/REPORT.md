# Moving other edges did not lower the peak in the searched neighborhood

30 December 2026 · [Protocol](SPECIFICATION.md) 9934745 · [Search](search.py) · [Archive](search.json) · [Independent enumeration](verify.py)

**No better reversal was found, and none is excluded beyond the neighborhoods listed here.** From the best reversal state on the torus of side eight, all 6,985 graphs reachable by one slide of an edge end or one exchange between two edges kept H at or above 13559/180. From one representative of each of the other nine energy classes, slides only were searched, between 463 and 465 graphs each. The class at 1551/20 contains ten placements inequivalent under symmetry, and only (1,−3) was searched here. The reviewer scanned the slides of the other nine and found nothing lower. Their lowest value was the same state or a symmetric copy, reached by moving an edge of site 0. The descent stopped at its first step because no neighbor improved.

The wedge and spin part needs no search. The [single-flip bound](../flip/PROOF.md) shows that 72 is the least possible level for a reversal from magnetization two to zero on any connected graph with 64 sites. W is a multiple of 4, so any other reversal costs at least 76. Hence the open range for the full peak runs from 72 to 13559/180.

## Checks

* A second program built the graph with other data structures and listed the admissible moves from the definition. It found 6,985. The first version of the search had found 6,873 because it tried only one orientation of the edges at site 0 in an exchange. The search was corrected and rerun in full before archiving. The best value did not change.
* The second program recomputed H with a minimum-cost flow for 422 of these graphs. The sample contains all 272 moves within three steps of site 0 and 150 others chosen with a fixed random seed. None fell below 13559/180. The symmetric optimum was checked separately.
* Removing an unrelated edge violated the equality conditions, as intended.

## Limits

This is a local search on one size. Two or more simultaneous changes were not searched and might lower the peak. Reversed numbering was not used, and the flow check covered the start, one symmetric optimum and the 422 sampled graphs, which is less than the protocol required.

A separate skeptical review then recomputed H for all 6,985 graphs with its own code. None was lower, two symmetric copies tied, and the next value was 6031/80. The review accepted the result after corrections to the wording of this report. No stage credit.
