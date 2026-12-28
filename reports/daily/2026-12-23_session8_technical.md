# Session 8 | Technical record

23 December 2026 · [Trial-level decisions and seed ranges](../../results/session8_gates.json) · [Independent review](../negative_results/adversarial_review_session8.md)

## H031 [REFUTED] for the registered conjunction

We restored the registered gains and six seeds before running [EXP-008g](../../experiments/EXP-008g/SPECIFICATION.md). The 108 primary runs use sizes 36, 64 and 100. Another 36 trials at size 144 are excluded from fits. Each learned system ran 120 epochs. The active graph uses weights above 8% of the mean row sum. The spectral gap includes all weights. Fixed controls supply their graphs. Weak-edge mass and cliques are distinct diagnostics.

| Arm | Mean active LCC at N=64 | Gap | Predictive gain (bits) | LCC diameter slope across primary sizes |
|---|---:|---:|---:|---:|
| Unmodified | .490 | .00122 | .03628 | .761 |
| Adaptive Fiedler | .513 | .01938 | .03261 | .550 |
| Constant Fiedler | .641 | .02426 | .03027 | .857 |
| Resistance | .589 | .00445 | .03433 | .525 |
| Random degree four | 1 | .15946 | .01415 | .210 |
| Supplied torus | 1 | .12448 | .01629 | .500 |

All three priors clear the slope criterion on surviving components while missing connectivity at size 64. Constant feedback reaches .980 at size 100 but predictive gain falls to .0114, below .015. No asymptotic law follows. At size 144 the two adaptive terms stay off throughout, as the independent replay verified. The baseline retains only 14% of weight at the 8% threshold. Cross-size RNG reuse and row residuals up to .01327 limit interpretation. Individual [weights](../../results/EXP-008g/weights), [trials](../../results/EXP-008g/exp008g_trials.csv) and [checkpoints](../../results/EXP-008g/exp008g_checkpoints.csv) are archived.

## H032 [REFUTED] for the joint detector criterion

The [initial run](../../results/EXP-007f/exp007f_trials.csv) used 24 elapsed steps. The [corrected census](../../results/EXP-007f/census28/exp007f_trials.csv) uses the same 180 trajectories and the registered 28 steps and four-frame window. This is a replay after inspection, not independent validation. The original two noise candidates fell to one (uniform seed 1, displacement 13.683, straightness .897). Random B/S gave zero active candidates in both regimes. Of 15 specified one-sided Mann–Whitney contrasts, all passed initially and 12 passed on replay. All three HighLife droplet comparisons gave p=.000295 against .0001. Same-seed inputs across arms limit the independent-sample interpretation.

Observed glider endpoint damage was 65/65 and IoU survival 0/65 after screening. Phase selection, completion order and endpoint exclusion use future frames. Patch activity does not establish a period. A component at one endpoint does not demonstrate scattering. Original 24-step Critters counts were 47 forward, 50 backward and zero after mass-matched shuffling. No intrinsic arrow follows.

## Decision record

The physics review separates supplied geometry and time orientation from inferred structure. The mathematics review limits H019 to fixed synchronous attachments and bounded width. Computation distinguishes the combinatorial gap from its normalized counterpart. Information theory retains held-out prediction as a separate outcome. The complex systems review compares thresholds and reversed dynamics. The independent skeptic vetoed both promotions. The historical review reconciled the registry with the [weekly report](../negative_results/cross_model_audit_astra_week1.md), including the missing H029 endpoint and the invalid familywise claim. The director adopted levels 3, 2, 2, 1, 1, 1, 0. No second weekly audit was run.

## Reproduction

Run in the project environment with a single BLAS thread.

```text
python experiments/EXP-008g/run_exp008g.py
python experiments/EXP-007f/run_exp007f.py
python experiments/EXP-007f/run_exp007f.py --census28
python src/emergence/session8_gates.py
python src/emergence/visualize_session8.py
python -m pytest -q tests
python src/emergence/build_kg.py
python assets/progress_bar.py
python src/emergence/build_public_dashboard.py
```

All 68 tests passed. The dashboard script passed a Node syntax check. The next test will separate threshold artifacts from weight concentration under matched retained mass.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
