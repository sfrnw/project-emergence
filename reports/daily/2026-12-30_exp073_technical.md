# EXP-073 | Growth of order against a three-dimensional rival at 64 and 144 vertices

30 December 2026 · [OBSERVED] · SCALE stays at 2/4 · 17/28 overall

All three registered gates passed. Between 64 and 144 vertices the growth exponent of order on 72 self-grown networks lies close to the flat reference and above twelve pairs of compact diamond blocks. The mean distance grows with slope .361, nearer to a solid (.332) than to a flat torus (.489). The review withheld credit because shortcuts can produce the same pair of numbers.

## What was locked

The [protocol](../../experiments/EXP-073/SPECIFICATION.md) froze at 3745797. The [runner](../../experiments/EXP-073/run_exp073.py), [tests](../../tests/test_exp073.py) and [comparator](../verification/check_073.py) followed at 2466d6f, before any evaluation network grew. The growth law of EXP-048 is unchanged. Every stage has N/64 times its original steps. All 36 networks per size were kept. The spin rules, the shuffled twins and the definitions of U, X, t* and y come from [EXP-072](2026-12-30_exp072_technical.md).

## Results against the gates

Brackets are 95% percentile intervals from 20,000 resamples of whole networks. None was lost.

| Rule | Grown, y | Torus 8² to 12², y | Hardest solid pair, y | Shuffled, y |
|---|---:|---:|---:|---:|
| Ising | .857 [.842, .870] | .866 | .801 | .705 |
| Noisy majority | .844 [.825, .861] | .855 | .805 | .646 |
| Three states | .837 [.823, .848] | .849 | .798 | .671 |

| Rule | Grown, U* | Torus, U* | Solid pair of equal size, U* | Hardest solid pair, U* | Shuffled, U* | Grown, t* |
|---|---:|---:|---:|---:|---:|---:|
| Ising | .587 [.571, .600] | .607 | .492 | .566 | .450 | .972 |
| Noisy majority | .580 [.562, .595] | .603 | .472 | .568 | .413 | .966 |
| Three states | .573 [.557, .587] | .598 | .471 | .565 | .426 | .972 |

* **H114a passed.** Every y lies within .06 of .875, and its lower limit exceeds every compact solid pair and the twins.
* **H114b passed.** Every U* lies within .05 of .611 and its lower limit exceeds the solid pair of equal size and the twins. The lower limits for two rules fall below the hardest solid pair. The protocol had announced that this stricter bar would often fail.
* **H114c passed.** Thirty-three graphs of 64 vertices and all 36 of 144 are new and distinct. They give y = .857, .844 and .838.

## What speaks against a flat large scale

These quantities were registered without gates, and they came out unfavorably. [Newman and Watts 1999](https://arxiv.org/abs/cond-mat/9904419) give the length beyond which shortcuts take over.

| Quantity | Grown | Flat torus | Solid, equal sizes | Shuffled |
|---|---:|---:|---:|---:|
| Mean distance, 64 | 3.92 | 4.06 | 3.37 | 3.16 |
| Mean distance, 144 | 5.26 | 6.04 | 4.41 | 3.88 |
| Slope of ln distance against ln N | .361 | .489 | .332 | .253 |
| Vertices within 2 and 3 steps, 144 | 13.4, 27.2 | 13, 25 | 17, 40 | not measured |

The share of flat links falls from .893 to .781. Three of 36 networks with 64 vertices are closed flat surfaces, and none of the larger ones is. The proportions of the samples therefore did not match, which the design had aimed for.

After the outcome we gave 8 × 8 and 12 × 12 tori two and four random swaps. They have mean distances 3.79 and 5.30, 13.4 and 27.4 vertices within 2 and 3 steps, and y = .858, .843 and .841. These numbers nearly coincide with the grown networks. A sheet with a few shortcuts is thus a sufficient description at these sizes. It is not the only possible one.

## What the review added

The [independent review](../negative_results/adversarial_review_exp073.md) ran further rivals and sizes ([script](../verification/stress_073.py), [networks](../verification/networks_073.npz)).

* A diamond slab of fixed thickness and a rod reach y between .84 and .87. Had they been registered, H114a and H114b would have failed. The claim covers compact blocks only.
* Tori with a fixed density of shortcuts keep y near .85 from 144 to 576 vertices, while their distance slope falls to .32. An exponent inside the band does not show a two-dimensional large scale.
* Ten networks of 256 vertices, grown with a quarter of the steps, give y = .766, .727 and .767 from 144 to 256. Their cooling was poor, and the cause of the drop is open.
* At equal steps per vertex the larger networks are less well cooled at every schedule tested. The factor N/64 did not equalize quality.

## Separate check

The comparator recomputed all estimates and geometry, repeated the growth of one network per size bit for bit and simulated all grown networks again. The simulations differ by at most 2.26 standard errors on the grown networks. Its first version halved the deviations for the crystal without saying so in the protocol. The halving is removed. The largest deviation for the crystal is then 3.15 standard errors, below the limit of 5.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests\test_exp073.py
.\.venv\Scripts\python.exe -B reports\verification\check_073.py
.\.venv\Scripts\python.exe -B reports\verification\stress_073.py sizes
```

## Scope

The result holds for 64 to 144 vertices, the registered cooling and twelve compact diamond pairs. It does not place the networks in a universality class, exclude three dimensions in general, exclude shortcuts, or say that the behavior persists beyond 144 vertices. The three rules ran on the same networks and are not independent evidence.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
