# Session 26 | Curvature feedback with fixed empirical information

24 December 2026 · RQ02 and RQ03 · [EXP-008o design](../../experiments/EXP-008o/SPECIFICATION.md) frozen at `2b27914` · [Primary results](../../results/EXP-008o/summary.json) · [Role 6 review](../negative_results/adversarial_review_session26.md)

**H050a [OBSERVED]** for the controls. **H050b [REFUTED]** for the registered turnover prediction. LOCALITY remains 2/4 and the ledger remains 12/28.

## Conditional intervention

For each [EXP-008n](2026-12-24_session25_technical.md) long run, step 0 used the archived epoch-80 weights and priorities. The first trajectory measurement of empirical mutual information, `MI[8]` after the eight probes, remained fixed for 100 updates. No new histories were generated. Each arm used the same mutual top-six rule on 64 vertices. Only the curvature input to the weight update differed.

* **D** refreshed regularized curvature K on the current selected graph, including changes in its support.
* **F** reused the entire initial matrix K80.
* **Z** supplied a zero matrix.

All three arms measured final K on their own final selected graph. The selected graph alone determines this unweighted curvature functional, so D could reuse K for identical selections.

## Finite-window observations

For **every seed in every arm** the 41 states from 60 through 100 had one distinct selected edge set. All 40 adjacent Jaccard distances were zero. There were zero changed transitions, zero robust transitions and zero vertices with a final sixth-to-seventh weight gap at most 1e-10. The intersection at steps 60, 70, 80, 90 and 100 retained fraction 1 and largest component fraction 1. D minus F was zero on all six starts for both distance and retention, giving mean 0 and sample SD 0 for each.

The [seed measurements](../../results/EXP-008o/decisions.csv) below show f, the fraction of final selected edges with absolute K at most 0.15, and the population SD of final K. Drift is maximum absolute weight displacement from step 60 through step 100 relative to step 60. The last column gives the runner's maximum absolute closed-form error over steps 0–100 for the two constant-target arms.

| Seed | Arm | f | SD | Drift | Closed-form error |
|---:|:---:|---:|---:|---:|---:|
| 0 | D | 0.06358 | 0.23821 | 4.5983e-09 | N/A |
| 0 | F | 0.05233 | 0.24132 | 5.8166e-13 | 5.55e-17 |
| 0 | Z | 0.06395 | 0.25203 | 4.4783e-13 | 8.33e-17 |
| 1 | D | 0.04706 | 0.22387 | 4.5137e-09 | N/A |
| 1 | F | 0.04217 | 0.24416 | 6.0615e-13 | 1.11e-16 |
| 1 | Z | 0.05455 | 0.24160 | 6.0615e-13 | 8.33e-17 |
| 2 | D | 0.08721 | 0.24420 | 4.8479e-10 | N/A |
| 2 | F | 0.09412 | 0.24340 | 5.5844e-13 | 5.55e-17 |
| 2 | Z | 0.10405 | 0.25882 | 5.5844e-13 | 1.11e-16 |
| 3 | D | 0.07784 | 0.25073 | 5.7401e-10 | N/A |
| 3 | F | 0.05556 | 0.24443 | 3.3426e-13 | 5.55e-17 |
| 3 | Z | 0.06667 | 0.24880 | 3.8152e-13 | 2.78e-17 |
| 4 | D | 0.04118 | 0.24864 | 3.0551e-10 | N/A |
| 4 | F | 0.06024 | 0.24110 | 5.1070e-13 | 8.33e-17 |
| 4 | Z | 0.06024 | 0.23043 | 4.9806e-13 | 5.55e-17 |
| 5 | D | 0.04118 | 0.21195 | 2.6239e-09 | N/A |
| 5 | F | 0.04762 | 0.22857 | 4.5858e-13 | 6.94e-17 |
| 5 | Z | 0.06024 | 0.22097 | 5.5109e-13 | 5.55e-17 |

**H050b** required at least five starts with D mean adjacent distance ≥ 0.05, D minus F distance ≥ 0.05 and at least five robust D transitions. A robust change required a changed mutual edge whose two endpoints had selection gaps above 1e-10 before and after the change. **0/6** passed. The exact two-sided 95% binomial reference interval is [0, 0.4593] under independent identically sampled starts. It is descriptive here because the six prior states and measurements were fixed. The 40 transitions are repeated observations within a run.

## Controls and independent verification

**H050a.** Recomputed K80 agreed within 1e-10. D and F reproduced W81 exactly. With fixed endpoint target B in F and Z, the identity `W(t) = B + 0.65^t (W(0) - B)` held within 1e-12 throughout. The [independent verifier](../verification/check_008o.py) counted superior candidates directly and reconstructed updates from the larger incident normalization sum. It checked all 1,818 masks and 1,800 updates. The [verification record](../verification/check_008o.json) gives maximum one-step error 1.12e-16 or less and maximum closed-form error below 2.78e-16. A separate shortest-path and log-dual transport calculation checked 30 graph states, including all 18 final graphs. Maximum K difference was below 2.33e-13 and maximum marginal residual below 1.95e-15. Other update checks relied on saved K.

**Post hoc diagnostics.** In seed order the first D versus F differences appeared at steps 3, 5, 4, 5, 2 and 3. Their final edge sets differed by 13, 14, 12, 15, 12 and 16 edges in symmetric difference. D's last observed changes entered steps 23, 24, 21, 19, 22 and 24. Within the late window, some nearly equal weights exchanged first and second rank at the cap. No vertex changed its top-six membership. The D weight drift reached 4.60e-9, so stable membership coexisted with measurable weight changes.

The observations end at step 100. They provide no guarantee about later states. The maximum final f was 0.10405, below the earlier 0.45 target. Fixed inputs also remove the feedback between evolving weights and sampled histories, so the cause of turnover in the coupled system remains unresolved.

## Fresh-directory replay

The [runner](../../experiments/EXP-008o/run_exp008o.py) recorded 26.22 seconds against 240 allowed. Its summary lists Python 3.13.2, NumPy 2.5.5 and the remaining package versions. Use PowerShell from the repository root with those dependencies. Both programs read the original EXP-008n inputs. The simulation writes to a new directory and the verifier reads those new outputs.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:PYTHONPATH = 'src'
python -m pytest -q tests/test_session26.py
@'
import json, runpy, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path("reports/verification").resolve()))
dest = Path(tempfile.mkdtemp(prefix="exp008o-", dir="reports/verification")) / "EXP-008o"
print(dest, flush=True)
main = runpy.run_path("experiments/EXP-008o/run_exp008o.py")["main"]
main.__globals__["OUT"] = dest
main()
verify = runpy.run_path("reports/verification/check_008o.py")["run"]
verify.__globals__["DATA"] = dest
print(json.dumps(verify(), indent=2))
'@ | python -
```

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
