# Session 25 | Observation length and persistent links

24 December 2026 · RQ02 and RQ03 · [EXP-008n design](../../experiments/EXP-008n/SPECIFICATION.md) frozen at `25ab99f` · [Primary results](../../results/EXP-008n/summary.json) · [Role 6 review](../negative_results/adversarial_review_session25.md)

**H049a [REFUTED] and H049b [REFUTED].** Each registered joint test passed on 0/6 starts and required at least 5/6. LOCALITY stays at 2/4 and the total at 12/28.

## Paired design

Each pair began at epoch 80 of one archived [EXP-008m local trajectory](2026-12-24_session24_technical.md), retaining its 64 vertices, 320 candidate edges, tie priorities and weights. Both arms used the same mutual top-six selection, endpoint update and regularized curvature. Both continuations used fresh streams. Neither reused the original trajectory after epoch 80.

The first 32-bit word of `SeedSequence([825, 64, seed, slot])` defined each stream. All 288 words were distinct. After 50 burn-in steps and thinning by two, the short arm retained 350 samples and the long arm 3,500. Slots 41–48 supplied eight one-step probes at fixed weights. All 48 short probes matched the corresponding long prefixes. Slots 1–40 drove the separate continuations through epoch 120. Common streams do not ensure equal histories once weights diverge.

## Results at all six starts

Each entry shows **short → long** from [decisions.csv](../../results/EXP-008n/decisions.csv). D is mean Jaccard distance across the 28 pairs of one-step selections. Intersect the selected edges at epochs 80, 90, 100, 110 and 120. R divides that intersection's edge count by the final selected count. C divides its largest component by all 64 vertices. On the final selection, f is the share with absolute curvature K at most 0.15 and SD is the population standard deviation of K.

| Start | D | R | C | f | SD |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.2878 → 0.0210 | 0.2934 → 0.3452 | 0.2500 → 0.3125 | 0.0359 → 0.0536 | 0.2179 → 0.2282 |
| 1 | 0.3197 → 0.0300 | 0.2840 → 0.3095 | 0.2969 → 0.4688 | 0.0247 → 0.0357 | 0.2180 → 0.2375 |
| 2 | 0.3010 → 0.0320 | 0.2500 → 0.3253 | 0.1719 → 0.3125 | 0.0407 → 0.0361 | 0.2548 → 0.2240 |
| 3 | 0.2820 → 0.0296 | 0.2744 → 0.3114 | 0.3125 → 0.4062 | 0.0305 → 0.0240 | 0.2248 → 0.2320 |
| 4 | 0.3099 → 0.0469 | 0.2733 → 0.3373 | 0.1250 → 0.5000 | 0.0559 → 0.0422 | 0.2508 → 0.2213 |
| 5 | 0.3091 → 0.0258 | 0.2899 → 0.2959 | 0.2188 → 0.3906 | 0.0473 → 0.0355 | 0.2203 → 0.2100 |

| Long minus short | Mean | Sample SD |
|---|---:|---:|
| D | -0.27072 | 0.01367 |
| R | +0.04328 | 0.02561 |
| C | +0.16927 | 0.10978 |
| f | -0.00133 | 0.01276 |

* **H049a.** D started positive and fell by more than half in all six pairs. R increased in all six, with gains from 0.00592 to 0.07530. None reached 0.15, so no pair passed both conditions.
* **H049b.** All long runs missed C ≥ 0.90, R ≥ 0.50 and f ≥ 0.45. All met SD ≤ 0.35. The short reference also passed jointly on 0/6.
* **Uncertainty.** For H049a and H049b separately, the exact two-sided 95% binomial reference interval for 0/6 is [0, 0.4593] under independent identically sampled starts. These intervals are descriptive because the six supports and starting histories were fixed by EXP-008m. The 28 within-start distances share masks. The paired starts are the units for the reported changes.

## Checks and limitations

Identical and disjoint nonempty selections gave distances zero and one. Holding mutual information (MI) at 0.01 gave zero one-step variation. The [independent verifier](../verification/check_008n.py) reconstructed the probes and first trajectory draws using sparse neighbor sums and log-odds comparisons. It recomputed MI from relative entropy, checked 96 probe selections, 12 first updates and 60 saved masks, and recomputed curvature and outcomes. The [verification record](../verification/check_008n.json) gives maximum absolute differences of 8.01e-16 bits or less for candidate MI, 1.10e-14 or less for first-step weights and 2.15e-13 or less for K. Maximum marginal error was below 2.28e-15. The verifier did not replay every intermediate trajectory step.

**Post hoc diagnostics.** Every saved selection was connected. The five-checkpoint intersection held 43–49 edges in short runs and 50–58 in long runs. In every pair, longer histories lowered both mean probe MI across candidate edges and final mean weighted degree. The latter ranged from 0.328 to 0.366 in short runs and 0.236 to 0.249 in long runs. Changing history length can change bias and variability together. This experiment cannot attribute turnover solely to measurement noise or to deterministic dynamics.

## Fresh-directory replay

The [runner](../../experiments/EXP-008n/run_exp008n.py) recorded 48.49 seconds against 360 allowed. The primary summary lists the environment, including Python 3.13.2, NumPy 2.5.5 and NetworkX 3.7. From the repository root in PowerShell, run the tests against the archive. The script then copies the six input files into a fresh directory, redirects the runner and checks the new output there.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:PYTHONPATH = 'src'
python -m pytest -q tests/test_session25.py
@'
import json, runpy, shutil, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path("reports/verification").resolve()))
folder = Path(tempfile.mkdtemp(prefix="exp008n-", dir="reports/verification"))
source, dest = folder / "EXP-008m", folder / "EXP-008n"
source.mkdir()
for s in range(6):
    shutil.copy2(f"results/EXP-008m/L_{s}.npz", source)
print(dest, flush=True)
main = runpy.run_path("experiments/EXP-008n/run_exp008n.py")["main"]
main.__globals__["m"]["OUT"] = source
main.__globals__["OUT"] = dest
main()
verify = runpy.run_path("reports/verification/check_008n.py")["run"]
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
