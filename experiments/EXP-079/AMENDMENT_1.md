# EXP-079 | Continuation after the registered pause

1 January 2027, before complete rates or any evaluation growth.

Production paused with 174 complete blocks and two unresolved excursions,
both from torus-100-7-1, in blocks 1 and 5. Their original incomplete rows
are preserved in pauses.json. Neither has a terminal outcome at two million
steps. Reuse exactly the same proposals and seeds. Continue the identical
paths in the same one-million-step chunks, to the original first boundary.
For all production excursions that reach two million without a boundary
record the crossing and continue to a new pause at 100 million steps.
Do not score unresolved paths. No change to D, S, estimator, sample size,
growth budget or tests. Retain the same worker limit, allow 20 extra
worker-hours if necessary. Report all paths exceeding the first pause and
their final outcomes. Independently replay at least the first delayed exit.
