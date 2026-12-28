# Session 10 | Independent streams and a fixed edge budget

23 December 2026 · [Protocol](../../experiments/EXP-008i/SPECIFICATION.md) · [Per-seed decisions](../../results/EXP-008i/decisions.csv) · [Snapshots](../../results/EXP-008i/snapshots.csv) · [Rewires](../../results/EXP-008i/rewires.csv)

**H034a [OBSERVED]. H034b [REFUTED] across the specified sizes.** The previous retrospective result motivated a fresh test on six paired seeds per size, using 2,394 distinct seed slots. A constant .25 Fiedler term explicitly rewards connectivity. The strongest 3N edges impose a mean-degree ceiling of six, excluding ties that cross the boundary. The original weights are not redistributed. The two endpoints are epochs 80 and 120.

| Arm | N | Full LCC twice | Coverage + budget | All criteria | Mean lower mass | Mean edge Jaccard | Predictive gain (bits) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unmodified |36|2|1|1|.9999|.688|.0322|
| Unmodified |64|4|2|2|.9985|.650|.0369|
| Unmodified |100|1|1|1|.9541|.597|.0341|
| Constant |36|6|5|5|.9890|.621|.0226|
| Constant |64|6|6|6|.9655|.578|.0297|
| Constant |100|6|6|0|.5984|.270|.0132|

Each count is out of six. Coverage requires LCC fraction at least .98 and original row residual at most .0085 twice. At 36 vertices the constant arm's seed 4 exceeds tolerance (.01008 and .01864). The stronger test also requires at least .90 mass twice, Jaccard at least .50 and predictive gain at least .015. At N=100 constant feedback gives lower mass .558–.636, Jaccard .230–.299 and gain .0101–.0158. Gain scores four strong neighbors on held-out full-system histories. It does not evaluate a process simulated on the extracted topology.

All 360 degree-preserving rewires across both arms were connected, so coverage is not distinctive. At N=100 the constant arm's clustering exceeded mean rewired clustering by .079 at epoch 80 and .269 at 120. Finite swaps do not guarantee uniform sampling. No asymptotic or manifold conclusion is justified. The [independent review](../negative_results/adversarial_review_session10.md) also examines the intersection graph as an exploratory diagnostic.

The physics and mathematical reviews distinguish imposed priors and budgeted extraction. Computational and information checks cover independent stream assignment, threshold ties and full-process prediction. Complex systems analysis separates edge turnover from topology. The historical comparison with [Session 9](2026-12-23_session9_technical.md) retains H033's miss. The director accepts the narrow replication and keeps the ledger unchanged.

Run with single-threaded BLAS using `python experiments/EXP-008i/simulate.py`, then `python experiments/EXP-008i/analyze.py`, `python -m pytest -q tests` and `node tests/check_dashboard.cjs`. All 78 Python tests and 20 selector combinations passed.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
