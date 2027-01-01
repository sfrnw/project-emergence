# EXP-079 | Allocation before complete rates

Use [budget.json](budget.json) as runs and per-run cold step limit. The earlier
EXP-077 rates .140 and .0069 per million suggest about 100 and 18 closures
under a rough exponential approximation. This intentionally concentrates
power at 64 because the larger size costs about twenty times as much per
closure. At 100 the experiment may detect only large departures. Worst case
7.84 billion cold steps, expected about 3.3 billion, checkpointing within
each growth run. Reserve 80 worker-hours for growth and 500 MB scratch.

This refines the [analysis plan](ANALYSIS_PLAN.md) after the independent
reviewer warned about allocation dependence. Lock the counts here based on
old timings and available compute instead of choosing from production power.
The production logs have already displayed partial hits during timing checks,
so report the synthetic permutation comparison as exploratory. No data from
fresh growth yet. Publish power and fixed predictions in the final lock,
without resizing the experiment. Report the exact test even if underpowered.

Positive evidence for a fixed predictive law requires at least 80 and 8 fresh
closures, respectively, no rejection of that law across the four gates, both
rivals rejected as laws and positive log leads over each at both sizes.
Otherwise report rejection or lack of support separately. A sparse arm with
no closures gets no test and blocks positive evidence. An exact rejection at
a tested size still counts even if fewer than the indicated numbers close.
