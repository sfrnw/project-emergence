# Exact replay of four two-particle runs

**All four replays matched the archived terminal arrays and all recoverable numeric fields.** Each run used a separate Python process. The comparison covered 20 arrays and 168 numeric CSV entries without any tolerance. Wall-clock time was the only excluded column.

## What was selected

The [first protocol](../../../experiments/EXP-062d/SPECIFICATION.md) calls for two replays and identifies the two arms. The [follow-up protocol](../../../experiments/EXP-062e/SPECIFICATION.md) requires two exact replays. The specific cases below come from the original [first verifier](../check_062d.py) and [follow-up verifier](../check_062e.py), both committed before their respective primary runs.

| Experiment | Arm | Vertices | Seed index | Target coupling | Neighbor fraction | Terminal bytes compared |
|---|---|---:|---:|---:|---:|---:|
| EXP-062d | coupled_2p | 36 | 0 | 16 | 2/3 | 1,944 |
| EXP-062d | ctrl_pt_B8_2p | 36 | 0 | 8 | 0 | 1,944 |
| EXP-062e | coupled_2p | 36 | 0 | 16 | 2/3 | 1,944 |
| EXP-062e | ctrl_pt_B16_2p | 48 | 0 | 16 | 0 | 3,168 |

The coupling in the table denotes the target slot of the exchange ladder. The preliminary cooling sequence uses zero coupling. All four cases have two particles. The seed family changed from (62064, 317) to (62065, 353). The [new checker](check.py) fixes the arm IDs, sizes, seed indices and parameter values independently of the CSV. It validates the 14 ladder fractions, preliminary schedule, simulation constants, slot seeds and swap generator state before calling the archived runner.

The inputs came from commit `ff87a79`. I checked that the frozen specifications were unchanged since `9f07027` and `aa7753f`, the respective runner and verifier pairs since `7626105` and `6a92533`, and the first archive since `104746d`. The two data sources are [EXP-062d](../../../results/EXP-062d/) and [EXP-062e](../../../results/EXP-062e/).

## What matched

For each case, the checker compared the shape, data type including byte order, and all bytes in row-major order for adjacency `A`, spins `S`, particle occupancy `phi`, curvature `R` and the mixed field `Rbar`. These comparisons cover 9,000 bytes of uncompressed array data.

The checker read decimal strings with `csv.DictReader` and compared 16 integers and the exact binary64 representations of 26 floating-point values in each row. Across the four rows, all 64 integers and 104 floating-point encodings matched. The four arm names also matched. Each row had three empty probe fields corresponding to missing values in the replay. The checker rejects an unexpected missing field and includes negative controls for a one-step floating-point change, signed zero, altered shape and altered type.

The original replay checks tested one integer for equality and three floats within 1e-12. This stricter post-hoc check uses the original simulation kernels and independent comparison code. It establishes deterministic reproduction of the saved endpoints and row summaries in this environment. Intermediate states were not archived. The other 236 trajectories were outside this replay sample. The check cannot by itself establish equilibrium, validate the physics, or resolve any disagreement about the experimental criteria.

## Reproduction

Run from the repository root with both experiments present.

```bash
python -B reports/verification/062de_replay/check.py
```

Use `--root` to specify another checkout containing the same experiment files. The checker emits a JSON line per replay and does not write into either results directory. The verification environment used Windows, Python 3.13.2, NumPy 2.5.5, SciPy 1.18.1, NetworkX 3.7 and Numba 0.68.1. BLAS and Numba used one thread and the compilation cache was under the temporary directory.
