# Are the cheapest square counts mutually consistent?

31 December 2026. Preserve the [previous domain and cost](../shell/PROOF.md). Fix a new target of H at least **72.5**. In particular ask if any of the six patterns at 486 units can realize their stated cost. This is a follow-up prompted by the review, not a held-out prediction.

Power before freeze. The archived histograms have exactly 816 labelled local records under 720 units, including the six cheapest. The previous proof covers every other graph. A deterministic compatibility test on every one of these records has complete coverage within the reduction, conditional on correct logic and implementation. No stochastic power estimate applies.

Enumerate necessary consistency conditions for shared square counts. For each vertex, the squares through it form a simple graph on its incident links. Impose common square counts across endpoints and retain the mandatory squares from known neighbors. Charge all exterior costs conservatively. Any exterior edge paying more than its degree minimum adds at least 288 units over the relaxed total, already at least 486. Below 720 only the minimizing exterior counts are possible. Use this to filter cases. A surviving assignment is not evidence of an actual graph. Report failures and retain the old bound unless a stronger one is justified.

Require independently implemented checks, including positive controls with compatible square counts and comparison of the candidate set with the archive. Seek skeptical review. No claim of an exact optimum, path, rate or stage advance.
