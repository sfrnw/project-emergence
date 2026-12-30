# EXP-070i | Do the selected exchange links keep their advantage?

30 December 2026 · [Protocol](../../experiments/EXP-070i/SPECIFICATION.md) at e1cf1a1 · [Independent review](../negative_results/adversarial_review_exp070i.md)

## Design and sensitivity

This provisional post-hoc comparison reuses [EXP-070h](2026-12-30_exp070h_technical.md) at ed12ab8. Earlier work used these trajectories and link rates. The internal split was locked before inspecting the breakdown for this comparison. It is not a fresh replication. Each start contributes ten late offers per link under each of two dependent schedules. The sampling unit is the matched start, including both schedules.

For each size choose the highest and lowest acceptance totals over starts 48–51. The prediction H111a is that the high link beats the low link on more starts than it loses at **each** size on starts 52–63, with pooled one-sided fair-sign tail at most .05 after dropping ties. The label H111a was assigned to the frozen rule for indexing. Exact rank retention is descriptive.

Before freezing, we enumerated two independent sets of 12 trinomial trials. With common non-tie probability .90, the rule passes with probability .032655 under fair signs, .326911 at conditional win probability .65 and .871065 at .80. With non-tie probability .75 and conditional win probability .80 it passes with probability .797614. This assumes the selected contrast has the stated probabilities. It excludes selection error. The two sizes need not have common probabilities in practice.

## Accepted offers by link

Each column counts accepted offers per link. Selection has 80 offers and evaluation has 240. A dash denotes an absent slot. Indices start at zero.

| Slots | 36 selection | 36 evaluation | 48 selection | 48 evaluation |
|---|---:|---:|---:|---:|
| 0–1 | 21 | 39 | 16 | 67 |
| 1–2 | 26 | 56 | 14 | 51 |
| 2–3 | 17 | 77 | 24 | 84 |
| 3–4 | 12 | 75 | 28 | 48 |
| 4–5 | 20 | 70 | 25 | 61 |
| 5–6 | 18 | 35 | 20 | 54 |
| 6–7 | — | — | 4 | 20 |

| Sites | Selected high vs low | Wins | Losses | Ties | Exact 95% interval for a win given a non-tie |
|---|---|---:|---:|---:|---:|
| 36 | 1–2 vs 3–4 | 3 | 9 | 0 | .0549–.5719 |
| 48 | 3–4 vs 6–7 | 6 | 1 | 5 | .4213–.9964 |

**H111a failed.** At 36 sites the direction reversed. The pooled reference tail for 9 or more wins in 19 independent fair signs is .676197. It omits the additional direction requirements. The intervals condition on the chosen links and assume independent starts with a common conditional win probability within each size. The archive had already been studied, so the probabilities serve as calibration only.

Neither selected high link retained first place. The selected low link at 48 sites remained last, while its comparator fell to second last. This does not establish a transport mechanism. The 6–7 exchange is outside the direct route from 5 to 0. The comparison says nothing about equilibration, sign quality, a better spacing or size 64. No stage credit.

## Reproduction

From the repository root, run the following with the project environment. The first command prints the analysis. The second checks the saved [start counts](../verification/070h_links/summary.json) by reconstructing all decisions from the packed graphs, spins and uniforms.

```powershell
.\.venv\Scripts\python.exe -B reports\verification\070h_links\analyze.py
.\.venv\Scripts\python.exe -B reports\verification\070h_links\verify.py
```

[Analysis](../verification/070h_links/analyze.py) · [Comparator](../verification/070h_links/verify.py) · [Figure](../../docs/notebook/082.html)

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
