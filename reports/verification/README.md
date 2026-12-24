# Numerical corrections and Session 17 verification

23 December 2026 · Local post hoc reanalysis · Baseline commit `79bbd4e` plus the in-progress EXP-007h files

**Keep 10/28.** The curvature correction preserves all four negative decisions. The detector correction changes the interpretation of H041b substantially. The archived run lacks a reversible comparator. The repaired run clears the numerical gates for Critters. Treat this as a provisional observation pending independent review. H041a fails the specified screen. No new weekly referee audit or stage credit is claimed.

The [original result directories](../../results/) and the frozen specifications are preserved. The three current runners write their corrected outputs under this directory. The preliminary supplementary results directly in [objects](objects/) precede the detector repair.

## EXP-007h — what survives contact?

I replayed the initial runner against the five archived CSVs and the scientific summary before changing the detector. They agreed. The original Phase 1 found three raw Critters tracks and zero verified tracks. Life had four verified tracks. Consequently the original H041b false flag combined a missing comparison with a negative decision. That run supplies **no Critters collision rate**.

### Error and repair

A moving four-cell Critters pattern alternates between a connected phase and a phase where only the middle pair forms a connected candidate. That smaller candidate recurs periodically in the full trajectory but fails to travel in isolation. Claiming its trajectory before the vacuum check suppressed the genuine four-cell track. A single isolated pattern on a 96 × 96 grid with rows 59–60 and columns 47–50 set to `0110 / 1001` reproduces the failure after a two-tick phase shift. It also explains why 11/32 noncontact cases in the supplementary Critters sweep lost one intact partner. All eleven used the two-tick shift.

The [runner](../../experiments/EXP-007h/run_exp007h.py) now verifies isolated propagation before reserving a track. The raw rule-blind pass and the verified pass count candidates separately. Counts from the two passes need not be nested. Missing templates explicitly disable comparison. [Regressions](../../tests/test_session17.py) cover four rotations, both phases, exact noncontact pairs and agreement with a separate orbit check.

| Main protocol | Archived run | Corrected replay |
|---|---:|---:|
| C4 rules with discovery hits out of 128 | 0 | 0 |
| Phase 1 verified tracks, Critters / Life | 0 / 4 | 2 / 4 |
| Phase 2 verified tracks, 20 droplets per rule, Critters / Life | 13 / 11 | 40 / 11 |
| Phase 2 tracks, 20 matched uniform starts per rule | 0 / 0 | 0 / 0 |
| Life bystanders, false contacts and intact targets | 0 and 23 of 23 | 0 and 23 of 23 |
| H041b | Reversible arm unavailable | Numerical pass after correction |

The [corrected summary](objects/corrected/summary.json) gives droplet detection frequencies of 15/20 and 9/20. Track totals do not count independent trials. H041a [REFUTED] concerns the four shared droplets, 160 ticks and the specified connected-component detector. Disconnected objects and other initial states remain open. No universal exclusion of C4 motion follows.

**Noise.** White noise yielded 0/60 raw detections. Its vacuum column is a placeholder because no rule is supplied. The 60 original shuffles use only 20 source histories, ten per benchmark repeated three times. The [supplementary protocol](objects/PROTOCOL.md) used 60 distinct initial states with one shuffle each. The [corrected census](objects/corrected/independent_sources/census.csv) again gives 0/60 shuffled detections. Under an iid common-rate model, zero in 60 would still allow a one-sided 95% upper bound of 4.87%. The two benchmark families can have different rates. The same 30 fresh droplets per family gave 26 then 73 verified Critters tracks after repair, and 17 Life tracks both times. These paired analyses reuse the same data.

### Full-orbit challenge

[check_outgoing.py](../../experiments/EXP-007h/check_outgoing.py) regenerates the Phase 1 input templates and replays all 96 placements. It shares the simulator and initialization with the runner. Its outgoing classifier uses no connected-component tracker. It aligns all allowed translations, quarter turns and phases of an isolated orbit to occupied sites, preserving partition parity. An orbit must match its entire support at **every tick from 56 through 96**. An exact pair must partition the full occupied spacetime support into two disjoint copies. An individual match permits other debris.

| Rule and angle | Early contacts | At least one full orbit | Exact full pair |
|---|---:|---:|---:|
| Critters 90° | 9 | 9 | 5 |
| Critters 180° | 7 | 7 | 4 |
| Life 90° | 15 | 0 | 0 |
| Life 180° | 12 | 2 | 0 |

All 43 early contacts show a real departure from independent superposition within ticks 1–48. The ordered last-precontact configurations give 16 and 27 distinct translation-normalized signatures. All 32 Critters and 21 Life noncontacts recover both exact orbits. Two head-on Critters cases (offset 0 or 2, shift 0) deviate for four ticks and later exactly recover the unperturbed superposition. Seven other Critters contacts have one matched orbit without a full pair. The [per-case table](objects/corrected/full_orbits.csv) agrees with the corrected tracker on both endpoints. Critters mass error on even ticks is zero.

The original sweep assigns 44 non-control placements per rule. Counting each assignment, 16/44 Critters and 2/44 Life placements produce contact followed by a moving orbit. Conditioning on contact gives 16/16 and 2/27, with pairs in 9/16 and 0/27. The reported two-sided Fisher calculation for any orbit gives 5.77 × 10⁻¹⁰. Its exchangeability assumptions lack a sampling design here. The sweeps are deterministic, velocities and offset units differ, and contact itself depends on the rule. The supplementary exemplars yield 16/16 and 3/30, revealing sensitivity to placement. These comparisons cannot isolate a causal effect of reversibility or establish persistence of individual identity.

**H041b partial [OBSERVED].** Keep Objects at 1/4. Freeze the repaired detector, template orientation and phase sampling, matched impact parameters and assignment-level endpoint before fresh confirmation. Require independent Session 17 review.

## EXP-008k and EXP-008l — transport failure

The archived computation used 120 Sinkhorn iterations without checking both marginals. EXP-008k specified 25 iterations and EXP-008l specified 120. Reversing vertex order and rebuilding the top-3N graph changed the original curvature by more than 10⁻¹⁰ on each of 90 Ricci-arm final graphs. Of 18,000 edges, 327 changed by over 0.01 and 27 crossed the absolute-curvature 0.15 boundary. Relabeling an existing graph can retain endpoint iteration order and miss the defect.

For example, use the archived EXP-008l `ricci_quad_flat_asym_100_4.npz` at epoch 120. The original edge (52,68) and its reversed counterpart (47,31) give 0.3996937443 and 0.3427887381. The original code is available in the baseline commit. Increasing the iteration count alone supplies no convergence certificate.

The [shared solver](../../experiments/EXP-008k/run_exp008k.py) still scales the entropic kernel with epsilon 0.05. It accelerates after eight scaling steps using damped Newton updates on the log column factors and checks both uniform marginals to absolute tolerance 10⁻¹³. Failure by iteration 256 raises an error. This controls numerical feasibility. Entropic cost can still differ from the unregularized transport optimum. Global selection of 3N links also precludes claiming a strictly local update.

| Arm | Archived passes at N=36,64,100 | Corrected passes | Corrected diameter exponent | Corrected eta at 100 |
|---|---|---|---:|---:|
| 008k mild | 1, 0, 0 | 1, 1, 0 | 0.447 | 0.291 |
| 008k strong | 5, 1, 1 | 3, 2, 1 | 0.208 | 0.471 |
| 008l symmetric quadratic | 0, 0, 0 | 0, 0, 0 | 0.474 | 0.805 |
| 008l asymmetric quadratic | 0, 0, 0 | 0, 0, 0 | 1.008 | 0.222 |
| 008l intermediate monotonic | 0, 0, 0 | 0, 0, 0 | 0.315 | 0.372 |

Each cell uses six seeds per size and the corresponding suite's own conjunction. See [008k](ricci/EXP-008k/summary.json) and [008l](ricci/EXP-008l/summary.json). At N=100 strong flow retains a connected intersection and mean weight fraction 0.9115, with mean full prediction gain 0.01355 against a 0.015 run threshold. The two quadratic arms give mean persistent largest-component fractions 0.0183 and 0.1450. A diameter slope on a changing largest component alone cannot rescue failed persistence. Neither hyperbolicity nor a general obstruction follows. H039a/b and H040a/b remain [REFUTED] within these gates. Locality stays 2/4.

[check_replay.py](ricci/check_replay.py) checks unique run keys, all five weight snapshots for each of the 54 control runs (identical arrays), decision predicates and per-size counts for the archived and corrected tables. With the new solver the maximum reversal discrepancy is 5.97 × 10⁻¹³ or less on the original 90 graphs and 4.56 × 10⁻¹³ or less on the 90 corrected final graphs. This checks one reversal per graph. Ties in global selection and complete training equivariance require separate tests.

The paired replays ran concurrently with single-thread BLAS. EXP-008k took 543.7 s and EXP-008l 578.2 s, both above the registered 480 s target. Outputs total about 10.3 MB per suite. EXP-007h took 135.1 s. The changes and added checks are post hoc. The timing overrun and solver change prevent claiming exact protocol compliance.

## Reproduction from the project root

Use Windows PowerShell with the project environment. The first six commands after setup regenerate or check the corrected data. The archived files remain in place.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONPATH = 'src;.'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
.\.venv\Scripts\python.exe -B experiments\EXP-008k\run_exp008k.py
.\.venv\Scripts\python.exe -B experiments\EXP-008l\run_exp008l.py
.\.venv\Scripts\python.exe -B reports\verification\ricci\check_replay.py
.\.venv\Scripts\python.exe -B experiments\EXP-007h\run_exp007h.py
.\.venv\Scripts\python.exe -B experiments\EXP-007h\verify_exp007h.py
.\.venv\Scripts\python.exe -B experiments\EXP-007h\check_outgoing.py
.\.venv\Scripts\python.exe -B src\emergence\visualize_session17.py
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --capture=sys tests
```

[Figure](../../visualizations/figures/exp007h_c4_soliton_scattering.png) · [Research state](../../RESEARCH_STATE.md) · [Review handoff](../../NEXT_SESSION.md)
