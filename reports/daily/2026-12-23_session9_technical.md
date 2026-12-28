# Session 9 | Retained-mass filtration

23 December 2026 · [Protocol](../../experiments/EXP-008h/SPECIFICATION.md) · [Six-seed ranges](../../results/EXP-008h/summary_table.csv) · [Independent replay](../negative_results/adversarial_review_session9.md)

**H033 [REFUTED] within the archived ensemble.** We evaluated 432 matrix checkpoints, 2,160 mass selections and 2,880 weight shuffles. Retain all edges in a tied group. At 90% of total weight, require largest component coverage of at least .98, degree at most six on average and maximum absolute original row error at most .0085 at epochs 80 and 120 for the same seed. At least five of six seeds must pass at each primary size.

| Mode | N=36 | N=64 | N=100 | Stress N=144 |
|---|---:|---:|---:|---:|
| Unmodified | 0 | 0 | 0 | 0 |
| Adaptive Fiedler | 0 | 0 | 0 | 0 |
| Constant Fiedler | 3 | 0 | 0 | 0 |
| Resistance | 0 | 0 | 0 | 0 |
| Supplied torus | 6 | 6 | 6 | 6 |
| Random regular | 6 | 6 | 6 | 6 |

Counts stay unchanged without the row residual check. At N=100 and epoch 120 the baseline LCC ranges from .08 to .44 (mean .3317, shuffled .9767), degree 3.66–4.04. At N=144, coverage is 1 and degrees range from 43.40 to 46.14. A 98% component first appears at a mean 25.22% weight in the latter case, compared with 99.19% at N=100. These thresholds describe the ranked prefixes only.

The physics question is whether a sparse network carries substantial interaction weight. Mathematically, adding whole tie groups makes coverage nondecreasing. Binary search locates the first qualifying prefix. Computational validation includes a brute-force reference, a uniform graph and linked and disconnected clique controls. The weight shuffle preserves the weight multiset and edge counts. It changes degrees and budgets, so it cannot identify a causal mechanism or predictive advantage. The complex systems comparison tests coverage at two times without assuming stable edge identities.

The independent reviewer reproduced all primary outputs and suggested a post hoc 3N-edge budget. For constant Fiedler this gives connected graphs on all 36 primary late snapshots, while retaining just 25–27% weight at the stress size. This exploratory observation does not revise the registered decision. The historical comparison uses the [Session 8 thresholds](2026-12-23_session8_technical.md). The director retains 10/28 evidence checks.

Reproduce with one BLAS thread using `python experiments/EXP-008h/run_exp008h.py`, then `python -m pytest -q tests` and `node tests/check_dashboard.cjs`. All 73 Python tests and all 20 web selector combinations passed. The browser check uses a simulated document and omits the external Plotly library.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
