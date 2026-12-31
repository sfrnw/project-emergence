# EXP-077 · Which shape does a perfect sheet take?

31 December 2026 · Aleksandr Safronov, in collaboration with AI

Frozen before any evaluation network is grown. [EXP-075](../../reports/daily/2026-12-31_exp075_technical.md) grew closed flat sheets of many shapes, wide rings and thin tubes, with and without a twist. The [census A01](../../research/astra/A01/REPORT.md) of 27 December lists every closed flat square surface. This experiment asks whether growth picks among them by counting.

## The prediction

A shape G of N dots can be written on labelled dots in N!/|Aut G| ways, where Aut G is its symmetry group. The energy of the growth law is the same for all closed flat two-colorable surfaces, and its moves obey detailed balance on labelled networks. **In equilibrium at one temperature a perfect sheet therefore has shape G with probability proportional to 1/|Aut G|.** A shape with few symmetries is common. With balanced signs that never change the same holds, because every such shape has two equal color classes and the colorings add the same factor for all.

The first perfect sheet that appears in a run is not drawn from equilibrium. A shape may be easier or harder to reach. The experiment measures how far counting carries.

No number is fitted. The list and the weights come from `research/astra/A01/census.py` for two-colorable surfaces. At 64 dots there are 17 shapes, at 100 dots 25.

## Design

The law has fixed random balanced signs, the hot start and T = 0.43 of EXP-075. The faster program `src/emergence/fast_growth.py` follows the identical random path. The links are tested every 50,000 steps. A run ends at the first closed flat surface or at its limit.

| Dots | Runs | Limit at T = 0.43 |
|---:|---:|---:|
| 64 | 240 | 200 million steps |
| 100 | 200 | 400 million steps |

Seeds come from SeedSequence([77077, 353]). Every run counts. Open runs give no shape. Their number is reported.

The shape of a sheet is found by the classifier of A01, which reads links only. The **loop** is the shortest closed walk that no sequence of squares can shrink.

## Rivals

* **Equal shapes.** Each shape on the list is equally likely.
* **Equal kinds.** Rings, and the two kinds of Klein bottle, are equally likely, and so are the shapes within a kind.

## Criteria

Let the distance be half the sum of absolute differences between observed and predicted shares over loop lengths. Let the lead over a rival be the natural logarithm of the likelihood ratio over all shapes.

* **H118a, 100 dots.** At least 100 sheets close. The distance is at most 0.12. Counting leads each rival by at least 5.
* **H118b, 64 dots.** At least 100 sheets close. The distance is at most 0.15. Counting leads each rival by at least 5.

Report without gates the exact multinomial p-value of counting, estimated from 100,000 draws, the share of each shape, the closure times by loop, and the comparison with the 12 sheets of 144 dots known so far.

## What is known in advance

The idea arose from 97 closed sheets of earlier runs. At 100 dots 41 sheets agree with counting (p = 0.55) and at 144 dots 12 do (p = 0.93). At 64 dots 44 sheets lean toward wide rings and against thin ones (p = 0.008, distance 0.10). This is why the second band is wider, and a deviation at 64 dots is expected. The lead over equal shapes was 13.5, 18.1 and 10.8.

With 150 sheets of 100 dots a true counting law passes in 98.9% of simulated tests. Either rival passes in none of 20,000. With 220 sheets of 64 dots it always passes a band of 0.12, and either rival never does.

## Limits fixed in advance

A pass supports counting as the main influence on shape for this law, this temperature and these two sizes. It does not prove equilibrium. The census predicts thin tubes in a growing share at larger sizes, and at least a third of the weight in the limit under its own definitions. If growth follows the census, a typical large sheet of this law is no wide plane. The experiment itself reaches 100 dots. No stage credit is at stake. Budget 4 hours and 5 MB.
