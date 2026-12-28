# Session 23 | Collision-relative tracking and full-window verification

24 December 2026 · RQ05 and RQ11 · [EXP-007l specification](../../experiments/EXP-007l/SPECIFICATION.md) frozen at `df5d4f9` · [Primary results](../../results/EXP-007l/summary.json)

**Primary run.** The runner returned true for all seven gates. H047a and H047b are [OBSERVED] after [independent review](../negative_results/adversarial_review_session23.md). OBJECTS advances to 2/4, capped on supplied lattices. This run does not revise the [EXP-007k failure](../negative_results/adversarial_review_session22.md).

## H047a | Calibration

Twelve shared 64 by 64 initial boards each contained a 20 by 20 Bernoulli droplet with density 0.35. The detector searched periods 2, 4, 6 and 8. In table order below it found 26, 4, 8, 6 and 3 vacuum-verified tracks. The selected templates had phase-preserving periods 4, 2, 2, 4 and 4. The C4 foreground alone translates every tick, with period 1. Track counts can include several objects from one droplet. The shared initial states also induce dependence across rules.

* **Nulls.** The [120 histories](../../results/EXP-007l/phase1_nulls.csv) yielded zero raw tracks. These included 30 white-noise histories at each density 0.05 and 0.15, plus 12 separately generated droplet histories per rule with even frames permuted. For the latter 60, rule-specific verification also returned zero. For white noise the runner wrote zero directly in `vac_tracks`. An empty raw search leaves no candidate to verify under the same search settings. The [supplemental run](../verification/replay_007l_noise.csv) executed all five filters on each IID history, yielding zero hits in 300 checks on the same 60 histories.
* **Uncertainty.** With independent histories and a constant false-positive probability within a stratum, zero events give a one-sided 95% upper limit of `1 - 0.05**(1/n)`. This is 9.50% per noise density and 22.09% per shuffled rule. These descriptive limits apply separately to each stratum. Pooling would hide the weak precision for individual rules.
* **Bystanders.** All [58 controls](../../results/EXP-007l/phase1_bystanders.csv) retained exact unperturbed motion with zero false contacts. Life and HighLife each contributed 23 on 96 by 96 boards, Critters 12 on 192 by 192 boards.

## H047b | Ordered placements and collision classes

The runner evolved each placement for 144 ticks on a periodic 192 by 192 grid. First contact was the first overlap of independently evolved objects or first departure from their union in ticks 1 through 48. For Life and HighLife the window began 40 ticks after first contact. The three Margolus rules rounded that start up to an even tick. The inclusive end was 40 ticks after the start, giving 41 frames. Noncontacts and off-path controls used ticks 56 through 96.

The component tracker sampled every second tick. For each candidate orbit it checked every frame against isolated vacuum evolution, including the one-cell Moore halo. For earlier phases it translated a later phase back by one period's displacement. This handles split components without requiring reversible dynamics. The comparator aligned full orbits from a template library. The methods share the simulated trajectory and can share errors.

| Rule | Ordered contacts / sweep | Classes 90° + 180° | Any orbit | Exact pair | Free single cell |
|---|---:|---:|---:|---:|---:|
| Critters | 16 / 84 | 5 + 4 | 9 / 9 | 5 / 9 | 0 / 9 |
| `c4comp_1_0_0_3` | 8 / 84 | 4 + 0 | 2 / 4 | 0 / 4 | 4 / 4 |
| `c4comp_1_1_0_3` | 10 / 84 | 4 + 2 | 2 / 6 | 0 / 6 | 6 / 6 |
| Conway's Life | 126 / 296 | 38 + 33 | 2 / 71 | 0 / 71 | 0 / 71 |
| HighLife | 126 / 296 | 38 + 33 | 2 / 71 | 0 / 71 | 0 / 71 |

The last three columns count classes and may overlap. The [900 placements](../../results/EXP-007l/phase2_assignments.csv) comprise 286 contacts, 558 sweep noncontacts and 56 off-path controls. All controls passed both classifiers and exact superposition. No sweep reported boundary truncation. No placement differed on either binary orbit outcome. Within each class all four orbit indicators, free-cell presence and channel agreed. Mass deviation on the three reversible sweeps was zero at the sampled times. The off-path mass field is a constant in the primary file and was verified separately in the independent replay.

Only the two `c4comp` rules supported ballistic single cells on all four tested parities. The other rules had zero such parities. The first open rule had zero ordered head-on contacts and the second had two. These deterministic sweeps give finite counts, with no sampling distribution over new rules, incoming families or offsets. Agreement excludes a discrepancy on the measured labels, while identity through collision and a universal radiation mechanism remain open.

## Historical comparison

Joining [EXP-007k](../../results/EXP-007k/phase2_unique_classes.csv) to [EXP-007l](../../results/EXP-007l/phase2_unique_classes.csv) by rule, angle and symmetry key recovers all 161 classes in both directions. The fields `full_orbit_any`, `full_orbit_pair`, `has_free_1cell_photons` and `channel` have zero changes. This compares the same finite collision classes under new calibration and measurement settings.

The previous Life discrepancy at zero-based row 412, coordinates `(angle, dl, offset_b) = (90, 3, 1)`, must be followed by symmetry key. In the new sweep its members are `(90, 1, 0)` and `(90, 3, -1)`, with first contacts at ticks 16 and 19. Both have a late flag and neither has an aligned orbit. Two more Life rows in a separate head-on class also carry the flag. The flag includes candidates failing the full-window check and cannot by itself date a birth. Both timing and verification changed together, so this comparison cannot isolate their individual effects.

## Reproduction

The [provenance](../../results/EXP-007l/provenance.json) records Python 3.13.2, NumPy 2.5.5, `SeedSequence([723, 22])` and 108.73 seconds elapsed. Elapsed time alone does not certify CPU time. From the repository root with project dependencies installed, run the following in PowerShell. The replay writes into a fresh verification directory to preserve the primary results.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONPATH = 'src'
python -m pytest -q tests/test_session23.py
@'
from pathlib import Path
import runpy
from tempfile import mkdtemp
main = runpy.run_path("experiments/EXP-007l/run_exp007l.py")["main"]
dest = Path(mkdtemp(prefix="exp007l-", dir="reports/verification"))
print(dest)
main.__globals__["OUT_DIR"] = dest
main()
'@ | python -
```

Compare the four CSV tables, template metadata and gate flags against the archive. Five targeted tests passed. They cover a split Critters glider, a synthetic newborn Life glider, odd-window tracking, halo and trailing damage, and the historical comparison with placement coverage and symmetry checks.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
