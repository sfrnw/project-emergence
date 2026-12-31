# EXP-074 | Cooling time and flat surfaces of 64 and 100 vertices

31 December 2026 · [OBSERVED] at 64 vertices, [REFUTED] at 100 · SPACE stays at 3/4 · 17/28 overall

Eight times more steps raised the yield of closed flat surfaces at 64 vertices from 1 of 24 to 17 of 24 on paired starts. The control without signs closed 0 of 24 with the same number of steps. At 100 vertices sixteen times more steps removed many defects but closed 0 of 36, so H115c failed. Exploratory runs by the reviewer trace the effect to the cold stages.

## What was locked

The [protocol](../../experiments/EXP-074/SPECIFICATION.md) froze at 395b7d7. The [runner](../../experiments/EXP-074/run_exp074.py), [tests](../../tests/test_exp074.py) and [comparator](../verification/check_074.py) followed at 3d8b6cd, before any evaluation network grew. The growth law of EXP-048 is unchanged. Every stage has m · N/64 times its original steps. Arms of one size share starting links and signs. All 144 networks were kept.

## Results

Brackets are exact 95% intervals.

| Arm | Vertices | m | Closed | Share | Links not flat, mean | Flat links |
|---|---:|---:|---:|---|---:|---:|
| short | 64 | 1 | 1/24 | .04 [.00, .21] | 12.9 | .899 |
| long | 64 | 8 | 17/24 | .71 [.49, .87] | 3.3 | .974 |
| control | 64 | 8 | 0/24 | .00 [.00, .14] | 50.0 | .609 |
| large short | 100 | 1 | 0/36 | .00 [.00, .10] | 35.7 | .822 |
| large long | 100 | 16 | 0/36 | .00 [.00, .10] | 20.2 | .899 |

* **H115a passed.** Long closed in 17 pairs where short did not, and the reverse happened once, p = 7.2 × 10⁻⁵.
* **H115b passed.** Long closed in 17 pairs where the control did not, never the reverse, p = 7.6 × 10⁻⁶.
* **H115c failed.** No network of 100 vertices closed. The second half of the criterion held: large long has fewer links that are not flat in 32 of 36 pairs, p = 9.7 × 10⁻⁷.

The 17 closed surfaces are 12 tori and 5 Klein bottles with 7 distinct graphs. All long and large long networks are two-colorable and have degree four everywhere. In the seven long runs that stayed open, between 10 and 14 links are not flat. Short runs also ended at 5 and 6, so this gap is no rule.

## What the review added

The [independent review](../negative_results/adversarial_review_exp074.md) ran variants after the outcome. They are exploratory ([script](../verification/variants_074.py), [numbers](../verification/variants_074.json)).

* At 64 vertices eight times longer hot stages closed 0 of 16. Eight times longer cold stages closed 12 of 16, and so did the same stages sorted into one falling sequence. The waves are not needed.
* With random balanced signs that never change 11 of 16 closed. H115b therefore does not show that changing signs are necessary. Without signs and without a reward for links 0 of 8 closed.
* The seven long networks that stayed open all closed when held at T = .46, after .5 to 24.3 million steps, and again at T = .52. Of 16 large networks one closed within 30 million steps at .46 and none at .52.
* A perfect torus of either size stays almost flat for 4 million steps up to T = .54 and disorders at .58.

Together these runs suggest slow nucleation of a stable sheet. A test of that idea needs fixed temperatures, disordered starts and censored closure times.

## Pilot against outcome

In the pilot 8 of 10 networks with 64 vertices closed at m = 8 and 6 of 10 at m = 16. The evaluation agrees. At 100 vertices the pilot had closed 1 of 10 at m = 16, and the predictive chance of at least one success in 36 was .95. The outcome 0 of 36 has an upper 95% limit of .097 on the share. The pilot network remains a valid example of a closed surface with 100 vertices, found outside the registered test.

## Separate check

The comparator uses its own surface test, its own orientation test and a linear program for curvature. It agrees on all 144 networks, all pairs and all gates. It repeated the growth of one short network per size bit for bit. The run took 2,954 seconds of a 90 minute budget.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests\test_exp074.py
.\.venv\Scripts\python.exe -B reports\verification\check_074.py
```

## Scope

The result covers one growth law, its eight-wave schedule and two sizes. Every stage was stretched, so the registered comparison does not say which stage needs the time. The law favors four links per vertex, forbids moves that disconnect the network and mixes local with global moves. These reservations of the [EXP-046 review](../negative_results/adversarial_review_exp046.md) still block SPACE 4/4.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
