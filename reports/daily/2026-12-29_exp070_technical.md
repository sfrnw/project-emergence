# Replica exchange with joint spin and wedge scaling

29 December 2026 · [Summary](2026-12-29_exp070_summary.md) · [Specification](../../experiments/EXP-070/SPECIFICATION.md) · [Raw rows](../../results/EXP-070/runs.csv) · [Gate values](../../results/EXP-070/summary.json) · [Independent review](../negative_results/adversarial_review_exp070.md)

**One of three pre-registered hypotheses passed.** Exchange did not establish superiority over ordinary cooling. The contrast with a spinless control survived. The energy comparison in [Paper XII](../../mathematics/papers/manuscripts/paper_12_replica_exchange.md) is conditional on the energies of the two states presented for exchange.

## Provenance and controls

The prior [frustration-only protocol](../../experiments/EXP-068/SPECIFICATION.md) made swaps indifferent between states with no frustrated edges. The new intervention scales both the degree cost and the spin interaction. We kept the frozen specification and proposed theorem at `de42805`. The hypotheses were set before the primary run. Implementation and pre-data checks are at `a77f788`. All seven pre-data tests passed, including a comparison with exact expectations across 728 connected five-vertex graphs, the gap on 32,768 graph–spin pairs, permutation checks and Lean compilation. Agreement of simulated moments does not establish full detailed balance. We also checked the archival code before sampling for spurious half-trip counts, premature rounding of swap rates and a bipartiteness filter in the surface classifier.

The single pass used four workers, seed family [70070, 149], 20 exchange runs, 16 single-replica runs and 10 spinless controls. The 53,984-byte archive took 685.42 seconds, 265.42 seconds over the 420-second target. No runs were omitted or added. The primary runner refuses to overwrite an existing output directory.

## Decisions

| Size | Balanced | Flat, systole at least six | Degree four | Mean RMS curvature | Spectral dimension at 15 | Mean Reeb width |
|---|---:|---:|---:|---:|---:|---:|
| 36 | 8/10 | 3/10 | 0.9500 | 0.0531 | — | — |
| 48 | 4/6 | 0/6 | 0.9028 | 0.0892 | 1.7662 | 5.67 |
| 64 | 3/4 | 0/4 | 0.9375 | 0.0959 | 1.9014 | 6.00 |

The table shows exchange runs. Dashes mark metrics outside the size-specific criteria. The fixed systole cutoff is a shortest noncontractible loop of six edges. It need not agree with an aspect classification relative to size.

- **H099a [REFUTED].** All 46 final graphs were connected. All 36 spin runs met the magnetic bound and all ten controls met the spinless degree bound. All 16 core exchange runs finished without frustrated edges. Mean adjacent acceptance exceeded 10% at both core sizes. Balance reached 12/16 against 13 required. At 36 vertices the balance, crystal and curvature criteria all failed. At 48 the fraction of degree-four vertices fell below 0.92 despite six optimal cuts averaging 14. At 64 one of four graphs was nonbipartite despite zero net spin.
- **H099b [REFUTED].** Exact one-sided paired tests omit ties. Balance improved in six pairs and regressed in one (nine ties, p = 0.0625). The fraction of degree-four vertices improved in seven and regressed in three (six ties, p = 0.171875). Crystal counts tied at 3/16. Mean RMS curvature was 0.06665 with exchange and 0.06449 with single-copy cooling. The two schedules share initial states and the final cooling procedure. Their spin update budgets differ, so this comparison cannot isolate the effect of swaps alone.
- **H099c [OBSERVED].** Against the matched spinless control, the spin model won 10/10 on bipartition (p = 0.0009765625) and 9/10 on lower curvature (p = 0.0107421875). No control formed a flat surface. This is a protocol-specific contrast.

## Verification and scope

The [verifier](../verification/check_070.py) checked all final arrays and two bit-exact replays of the 36-vertex seed-zero exchange and reference trajectories, comparing their final arrays. There were zero mismatches, with a maximum numerical discrepancy of 6.661e-16. The checker uses independent transport LPs, lazy random-walk matrix powers and graph-square components. Surface decoding, cut optimization and gate aggregation share routines with the primary implementation. The [archive tests](../../tests/test_exp070_archive.py) recompute paired tails by direct binomial summation. The independent review adds integer-cost transport and torus reconstruction.

The [original proposal](../../mathematics/proofs/lambda_scale_hremd_pumping_theorem.md) overstates the implications of the degree minimum. Paper XII gives the accepted narrower statement and a counterexample to unconditional swap bias. A finite geometric cost leaves every state with positive weight at positive temperature. Even a common cost growing faster than linearly cancels in a swap. In particular, squared common-neighbor congestion grows as the fourth power of size on complete graphs. Component preservation uses Part 2 of the [local theorem](../../mathematics/proofs/strictly_local_topological_conservation_theorem.md). Seven new Lean results concern integer algebra. The periodic-chain argument is a separate proof. No new numbered theorem or stage is certified here.

## Exploratory observation and next test

Only two full cold–warm–cold trips occurred across the 20 spin exchange runs, both at 36 vertices. Absolute magnetization matched at the end of the exchange stage and after final cooling in 20/20 cases. Endpoint agreement leaves intermediate crossings unknown. Before further sampling, pre-register an equal-work exchange versus disabled-swap control, recording label positions, signed magnetization and wedge excess at each proposed swap. Distinguish supply of low-excess balanced states from their transport to the cold slot. Keep these exploratory diagnostics separate from the three primary decisions.

## Reproduction

The complete suite collected and passed 339 tests in 351.43 seconds on this checkout. We use this measured count for the dashboard. The previous banner reported 431 checks without a matching collection in this worktree. The registry contains 100 entries tagged REFUTED after this update. The first test run had 17 Windows file errors from long temporary Numba cache names. Moving the test cache to a short temporary directory fixed all of them. The 14 focused checks for the experiment, archive, papers, Lean and dashboard also passed.

Run `python reports/verification/check_070.py` and `python -m pytest -q tests/test_exp070.py tests/test_exp070_archive.py tests/test_lean_proofs.py tests/test_theorem_pdfs.py` from the repository root. The [source review of gln](../verification/constantterm_gln.md) explains the additional check on named Lean statements.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
