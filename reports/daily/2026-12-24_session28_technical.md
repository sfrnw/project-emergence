# Session 28 | Pulse withdrawal and a conditional switch

24 December 2026 | [Design frozen at 26b0063](../../experiments/EXP-008q/SPECIFICATION.md) | [Primary results](../../results/EXP-008q/decisions.csv) | [Role 6](../negative_results/adversarial_review_session28.md)

**H052a and H052b [OBSERVED]** under the specified conditional recurrence. No stage promotion. The intervention panel was deliberately selected from [Session 27](2026-12-24_session27_technical.md). There is one starting graph and one mutual switch, so a binomial interval across pulses would be misleading.

## Experiment

The six cases use seed 4 at D step 100 in EXP-008o. Only the first update scales one drive by 101/100 or 99/100 for active interventions. All later updates use the original information array. F always uses the original coefficients after withdrawal. D derives its coefficients from the current mutual graph, including both the curvature on selected edges and zero curvature on unselected candidates. The original D coefficients exactly match the earlier binary64 archive.

Let A denote the initial graph and B the graph obtained by deleting (14,47) and adding (41,47). The table shows every computed graph including the initial state, ending at the first positive certificate. No other changes occurred.

| Case | One-step drive | Fixed (F) | Refreshed (D) |
|---|---|---|---|
| 0 | (14,27) +1% | A B B A | A B |
| 1 | (14,47) -1% | A B B A | A B |
| 2 | (22,41) -1% | A B B A | A B |
| 3 | (41,47) +1% | A B B A | A B |
| 4 | Sham | A A | A A |
| 5 | (41,47) -1%, directed change only | A A A A | A A A A |

## Why the last graph persists

For each candidate edge the target T is the smaller of the two incident normalized proposals and 17/80. Both the current weights W and the target T strictly separate the same six selected neighbors at every vertex from its four excluded neighbors. Thus every selected-minus-excluded difference stays positive under the update (13 W + 7 T)/20. The next directed choices and their mutual graph are unchanged. The post-pulse rule then gives the same target, so induction applies indefinitely. The weight error relative to that target shrinks by 13/20 per step. Only the link sets are immediately constant.

The smallest terminal state separation exceeds 7.50e-8. The smallest target separation exceeds 3.45e-7. The refreshed target favors (41,47) over (14,47) by about 0.0003665, while the original target favors (14,47) by about 0.000000379. The refresh changes 33 candidate drives. A claim that these two edges alone are responsible requires a new intervention.

The [independent integer replay](../verification/check_008q.json) verified twelve paths and 24 exact terminal gaps. An independent shortest-path transport solver agreed on both distinct graphs within 1.81e-13 in curvature, with marginal error below 1.61e-15. The exact proof starts from the saved binary64 coefficients. It excludes ongoing MI sampling, errors in the real-valued transport approximation and unconstrained floating-point iteration.

## Reproduction

From the repository root in PowerShell, with the project environment active, verify the archive first. Replay to a new folder to keep primary data immutable.

~~~powershell
$env:PYTHONPATH = "src"
$env:OPENBLAS_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"
python reports/verification/check_008q.py
python -m pytest -q tests/test_session28.py
python -c "import runpy,tempfile,pathlib; f=runpy.run_path('experiments/EXP-008q/run_exp008q.py')['main']; dest=pathlib.Path(tempfile.mkdtemp(dir='reports/verification'))/'EXP-008q'; f.__globals__['OUT']=dest; print(dest); f()"
~~~

Compare decisions.csv, paths.json, the exact gaps in summary.json and arrays in graphs.npz. The different path lengths reflect the first certificate time. No unobserved trajectory is counted as a simulated step.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
