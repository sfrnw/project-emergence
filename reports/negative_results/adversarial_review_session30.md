# Session 30 skeptical review of EXP-008s

**Role 6 verdict.** H054a [OBSERVED], H054b [REFUTED] for immediate paired discrimination under the [registered protocol](../../experiments/EXP-008s/SPECIFICATION.md). No stage credit.

The [runner](../../experiments/EXP-008s/run_exp008s.py) applies cases 0 and 4, reverses both graph and curvature arrays into pulse/sham order, and checks cast and frozen-MI controls. The [independent replay](../verification/check_008s.json) confirms 64 histories and 128 updates, with maximum MI and weight deviations below 9e-16 and 7e-15 respectively. Both lengths have one joint success in 32 pairs, with exact conditional 95% interval approximately [0.00079, 0.16217]. The long arm required 24 successes.

I inspected the archived binary histories and independently encoded the two links at each update. All 32 short pulse/sham history pairs are identical. In 22 of 32 long pairs every bit matches, with only 18 unequal bits among 7,168,000 paired entries overall. The largest initial weight difference is about 5.32e-5. Identical histories can still produce different masks because weights and curvature differ. The unique short success is stream index 5 and the long success index 14. The mean paired difference of zero hides these opposite changes. Each short history is nested in its long counterpart.

The long pulse and sham individually retained the desired exclusive patterns in 10 and 12 streams respectively. Multiplying these marginal rates would assume independent noise and estimate a different quantity. No full mask survived. This limits transfer of the earlier fixed-information example to this observation protocol. It does not refute the conditional certificate, measure spontaneous switching, or establish long-run memory loss.
