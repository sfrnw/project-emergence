# EXP-077 | Shapes of first perfect sheets against a census

31 December 2026 · [OBSERVED] for loop lengths · counting [REFUTED] for single shapes · 18/28 overall

We grew 433 closed flat sheets and compared their shapes with weights 1/|Aut| from the census A01, without a fitted number. The shares of the shortest loop come close, and two simple rivals are far worse. The shares of single shapes do not follow the weights. The registered gates passed and were too weak to show this.

## What was locked

The [protocol](../../experiments/EXP-077/SPECIFICATION.md) froze at 0dc89d3. The [runner](../../experiments/EXP-077/run_exp077.py), [tests](../../tests/test_exp077.py) and [comparator](../verification/check_077.py) followed at d014a0c. The growth law has fixed balanced signs, a hot start and T = 0.43. The faster program [fast_growth.py](../../src/emergence/fast_growth.py) follows the original along the identical random path, which a [test](../../tests/test_fast_growth.py) confirms on an archived sheet. A run ends at the first closed flat surface.

## Results

All 240 runs with 64 vertices closed, and 193 of 200 with 100. The rates are .140 and .0069 closures per million steps.

| Shortest loop | 64 vertices, grown / predicted | 100 vertices, grown / predicted |
|---:|---:|---:|
| 6 | 18 / 24.3 | 31 / 39.4 |
| 8 | 183 / 191.4 | 30 / 22.5 |
| 10 | 39 / 24.3 | 102 / 105.7 |
| 12 | not possible | 25 / 22.5 |
| 14 | not possible | 5 / 2.8 |

| Quantity | 64 vertices | 100 vertices |
|---|---:|---:|
| Distance over loops, limit .15 and .12 | .061 | .063 |
| Lead over equal shapes | 125.5 | 79.6 |
| Lead over equal kinds | 75.8 | 27.6 |
| Distance over single shapes | .31 | .24 |
| The same, expected from chance alone | .10 | .13 |
| Exact test of counting | p < 10⁻⁵ | p ≈ 10⁻⁵ |

**H118a and H118b passed** by their registered criteria. **Pure counting is rejected** at both sizes by the exact test, which the protocol had asked to report without a gate. The twisted square appears 107 times at 64 vertices, where 48.6 were predicted, and 54 times against 28.2 at 100. The plain ring never appears.

## Why the pass means little

The [review](../negative_results/adversarial_review_exp077.md) simulated laws that are clearly not counting. A law that allows only the commonest shape of each loop length passes our gate at 64 vertices every time and at 100 in 75% of the cases. The two rivals were easy to beat. A fair gate would have used the exact test over shapes.

## A kinetic reading

The weight is the symmetry number known from clusters of spheres ([Meng et al. 2010](https://people.seas.harvard.edu/~vnm/pdf/Meng-Science-2010-postprint.pdf), [Perry et al. 2015](https://link.aps.org/accepted/10.1103/PhysRevLett.114.228301)). In equilibrium at fixed temperature a perfect sheet has shape G with probability proportional to 1/|Aut G|, because all two-colorable flat surfaces have the same energy and the moves obey detailed balance. A first closure is no equilibrium sample. Entries into a shape are as frequent as exits from it, so first closures follow weight times exit rate. In exploratory runs at T = 0.50 the reviewer found that shapes with a slanted loop are left about five times more slowly than others and are also rarely entered. Using the measured exit rates lowers the distance over shapes at 64 vertices from .31 to .22. This supports a kinetic cause. It has not been tested at T = 0.43 or at 100 vertices.

## Deviations and checks

* The run was stopped twice by a two-hour limit of the tool that starts background commands. Each time the same command continued from the finished part files. Nobody had looked at the outcomes.
* The archived value 0.0 for the exact test at 64 vertices is a Monte Carlo estimate from 100,000 draws.
* The groups of shapes that deviate were chosen after seeing the data.
* The comparator builds the census a second time by gluing the square grid and counts automorphisms directly. It agrees with A01 at both sizes, and repeats eight runs with the original program.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests\test_exp077.py tests\test_fast_growth.py
.\.venv\Scripts\python.exe -B reports\verification\check_077.py
```

## Scope

The result covers one law, one temperature and two sizes. It says nothing about the shape of large sheets. The census itself has no simple trend at accessible sizes, since the list of shapes depends on the divisors of N.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
