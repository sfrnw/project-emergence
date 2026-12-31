# Review of the temporary cut on the eight by eight grid

31 December 2026 · [Protocol](../../research/astra/valence/paired/SPECIFICATION.md) · [Calculation](../../research/astra/valence/paired/REPORT.md)

**Pass within the enlarged move set.** An independent degree-moment sweep checked 107,756,000 combinations. Expansion of the eight symmetries reproduced every labelled state exactly once. The reviewer used minimum-cost flow on the full directed graph to verify all 16,041 representative prices and all eleven route states. This third check agrees with the archived [assignment](../../research/astra/valence/paired/scan.py) and [dual](../../research/astra/valence/paired/check.py) implementations.

Only one symmetry class of eight labelled reversals improved on 13559/180. At both ends of the flip W equals 72, K equals 19/72 and C vanishes. The ten moves are legal in both directions. In particular removing 1–9 has support through 1–2–0–9, and restoring it through 1–0–9.

**Scope matters.** The previous fixed-core result stands. This route permits toggling 1–9, and the earlier slide and exchange search conserved the edge count. The new peak of 2687/36 is exact for the specified start, with only site 0 reversing and the specified restrictions on the core at reversal. This says nothing about the exact optimum with unrestricted changes, all 56 starts or the probability of observing the path. No stage change.
