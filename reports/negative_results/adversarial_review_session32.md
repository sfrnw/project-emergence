# Session 32 skeptical review of EXP-008u

**Role 6 verdict.** H056a [OBSERVED], H056b [OBSERVED] but nearly guaranteed by construction, H056c [OBSERVED], under the [registered protocol](../../experiments/EXP-008u/SPECIFICATION.md). No stage credit.

**Replay.** Separate code matched the decision table. Counts are 12/12 in every required arm, interval [0.735, 1]. Minimum saturated retention is 0.950 (L) and 0.958 (E). Largest components are 9 (L) and 12 (E). All 19,203 arm L changes were vanished on both sides. Rerunning nine runs (seeds 6, 11, 17) reproduced them exactly. Specification and runner commits precede the data file times. The data were uncommitted at review.

**Severity: low**

- Archived EXP-008n long runs share arm L's rule and sample size. All six already had saturated retention above 0.94 and components of at most 8.
- The [pilot script](../../experiments/EXP-008u/pilot.py) prints top-six retention only and its output is not archived, so its saturated-edge claims cannot be traced.
- H056b could not fail once weights became sparse. No arm L vertex has more than three edges at or above 0.01, so these always rank in the top six. Only edges crossing 0.01 could count against it, at most 1.1% of changes per support. The vanished base rate is 86.8%.

**Exploratory, not registered**

- Mixing and cap do not force H056a: arm S passes 0/12 (0.525 to 0.737). In arm L 92% of final saturated edges were saturated by epoch 5. L and E share starts but saturate different edges (Jaccard 0.22 to 0.38).
- "Saturated" means half the cap. At 0.9q arm L passes 7/12.
- Random sets of equally many candidate edges satisfy H056c in 25% (L) and 9% (E) of draws. Rewiring with fixed saturated degrees gives at least 96%. Fragmentation mostly restates that final saturated degree is at most two.
- Vanished against saturated weight per vertex: 0.0033 to 0.268 (L), 0.0003 to 0.293 (E), 0.024 to 0.236 (S). Arm S adds 0.088 in intermediate edges.
- Pairs in different saturated fragments carry 1.9% (L), under 0.01% (E) and 43% (S) of summed pair correlation. Linking pairs correlated above 0.034 joins at most 9, 13 and 62 vertices.

**The 350-sample regime differs.** In arm S 53.5% of changes are vanished on both sides, against a 50.5% base rate. Of edges vanished at epoch 80, 97% later reached 0.01. The vanished-edge explanation does not cover Session 24 or Session 25's short arm.

**What this does not show.** Vanished edges enter the rule through curvature and are not shown to be inert. Their selection is not random: five-way retention is 0.35 in arm E against 0.03 for independent redraws. Other sizes, caps and exponents remain [UNKNOWN].

**Wording to avoid.** "We now know why" for Sessions 24 to 31, "in random order", "the old measure was wrong", "every change involved faded links" without the 3,500-sample condition, and H056b as independent confirmation.
