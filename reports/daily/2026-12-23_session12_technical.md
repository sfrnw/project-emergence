# Session 12 | Multi-time 5-checkpoint edge persistence and core-vs-transient prediction

23 December 2026 · [Protocol](../../experiments/EXP-008j/SPECIFICATION.md) · [Decisions](../../results/EXP-008j/decisions.csv) · [Snapshots](../../results/EXP-008j/snapshots.csv) · [Summary](../../results/EXP-008j/summary.json) · [Figure](../../visualizations/figures/exp008j_persistence_vs_transient.png)

**H036a [REFUTED]. H036b [REFUTED]. No stage promotion (Locality stays 2/4; credited ledger stays 10/28).** The protocol was committed prior to implementation (`19a76b0`) on 36 fresh paired trajectories (`N = 36, 64, 100 × 6 seeds × 2 arms`, 4,482 distinct seeds disjoint from `EXP-008g/i`), archiving weight matrices at five late checkpoints `ep = 80, 90, 100, 110, 120` and extracting top-`3N` tie-excluded undirected graphs.

| Arm | N | `|E_cap| / 3N` | ER / Rewire null | `LCC(ep120)` | `LCC(G_cap)` | `Mass(E_cap)` | `CE_pers` vs `CE_trans` (bits) | `H036a` | `H036b` |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| `birkhoff_box_cap_mi_ep120` | 36 | `82.0 / 108` (`75.9%`) | `0.08 / 0.13` | `0.880` | `0.810` | `98.0%` | `+0.0317` vs `+0.0007` | `6/6` | `2/6` |
| `birkhoff_box_cap_mi_ep120` | 64 | `138.5 / 192` (`72.1%`) | `0.03 / 0.00` | `1.000` | `0.354` | `96.9%` | `+0.0363` vs `+0.0007` | `6/6` | `0/6` |
| `birkhoff_box_cap_mi_ep120` | 100 | `213.7 / 300` (`71.2%`) | `0.00 / 0.00` | `0.975` | `0.562` | `91.0%` | `+0.0331` vs `+0.0033` | `6/6` | `0/6` |
| `const_fiedler_mi` | 36 | `75.2 / 108` (`69.6%`) | `0.08 / 0.03` | `1.000` | `0.977` | `95.2%` | `+0.0226` vs `+0.0002` | `6/6` | `5/6` |
| `const_fiedler_mi` | 64 | `136.3 / 192` (`71.0%`) | `0.03 / 0.03` | `0.974` | `0.760` | `92.4%` | `+0.0293` vs `+0.0016` | `6/6` | `1/6` |
| `const_fiedler_mi` | 100 | `102.8 / 300` (`34.3%`) | `0.00 / 0.00` | `1.000` | `0.547` | `45.0%` | `+0.0087` vs `+0.0042` | `2/6` | `0/6` |

All 36 runs in both arms vastly exceeded the probability-matched ER and degree-preserving rewire 5-snapshot intersection nulls (`0.00` at `N = 100`). However, constant Fiedler feedback produced a clear **churning trade-off** at `N = 100`: while holding single-snapshot `ep = 120` connectivity at `1.000`, it cut 5-epoch edge retention in half relative to the unmodified baseline (`34.3%` vs `71.2%`), fractured the persistent intersection to `LCC = 0.547` (`0/6` passing `H036b`), halved persistent weight mass (`45.0%` vs `91.0%`), and dropped `CE_pers` below `0.010` bits in `4/6` runs (`H036a: 2/6`). In addition, `const_fiedler_mi` `N = 64` seed 4 lost single-snapshot connectivity (`ep = 120` `LCC = 0.8438`), and `11/180` snapshots (`3` in Fiedler, `8` in baseline, `0` at `N = 100`) exceeded the `.0085` row-sum residual bound.

**Weight-magnitude confound identified by Role 6 ([independent review](../negative_results/adversarial_review_session12.md)):** Because `eval_subset_prediction` samples Glauber dynamics from `W120` alone, and persistent edges carry much higher `W120` weights (`2.9×–12.4×` in Fiedler; `4.6×–52.7×` in baseline) and full vertex coverage (`100%` vs `57%–85%`), a purely static `W120` weight-rank split (zero temporal information) achieves an even larger MI and CE gap at every `(mode, N)`. On 1-to-1 weight-matched edge pairs (`<= 10%` relative weight difference), `MI_pers - MI_trans` turns slightly negative at `N = 64` (`-0.0033` Fiedler) and `N = 100` (`-0.0025` Fiedler, `-0.0036` baseline). Thus temporal edge persistence does not add predictive power beyond final-epoch weight magnitude on `W120`.

Run with single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`): `.\.venv\Scripts\python.exe experiments\EXP-008j\run_exp008j.py`, `.\.venv\Scripts\python.exe -m pytest -q tests`, and `node tests\check_dashboard.cjs`. All 84 Python tests and 20 dashboard selector checks passed.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
