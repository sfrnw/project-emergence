# EXP-078 | A reversible rule whose walkers need links and write links

1 January 2027 · H119a, H119b and H119c pass · [OBSERVED] · REALITY stays at 1/4

Protocol `c78e1da`, code and controls `c1500bd`, data `31f11b3`, independent checker `b1b0e72`, in that order.

**Result.** Under one chosen reversible rule a three-dot pattern moves by changing links, and the links it leaves turn later patterns. The registered gates pass on the 96 networks of EXP-075. The [review](../negative_results/adversarial_review_exp078.md) withholds a second REALITY check, because the influence is not mutual.

## The rule

States have second-order memory, next = F(now, live linked neighbors) XOR previous, with F(dead, 3) = F(live, 0) = 1 and F = 0 otherwise. Then every pair of dots of class dark-born, dark-gone or born-born toggles its link if the two have a common neighbor over links that join no such pair. The second half does not change what it reads. Each half is its own inverse up to the exchange of present and past, so the whole step is reversible. The run restored dots and links exactly in 480 of 480 tests over 320 ticks.

The full definitions, the search over 30 binary entries and the predictions are in the [protocol](../../experiments/EXP-078/SPECIFICATION.md).

## Results

| Gate | Measurement | Required | Found |
|---|---|---:|---:|
| H119a | Starts with at least 3 steps, 39 closed sheets | all | 15,776 of 15,776 (shortest run 4) |
| H119a | Dots lit with frozen links | 3 | 3 |
| H119a | One step with scattered link changes | ≤ 5% | 0 of 1,560 |
| H119b | Readers with a mark across go back on time | ≥ 99% | 49,102 of 49,102 |
| H119b | Free readers keep their history | ≥ 99% | 71,781 of 71,781 |
| H119b | Readers that melt | ≤ 1% | 0 |
| H119c | Three steps, 57 open networks | ≥ 20% | 52.6% |
| H119c | Three steps, 96 shuffled twins | ≤ 2% | 0 |
| H119c | Lone walkers that do not melt, open networks | ≥ 95% | all 25,320 |

The cross readers leave their course at tick 8k−2 (21,488 times) or 8k+6 (27,614 times). The free readers match their unmarked history up to tick 8L−2, where L is the length of the compared course. Later 6,883 of them leave it, mostly because of links beyond that stretch. We count them as free, as registered.

**Without gates.** Marks at random squares also turned all 40,494 readers that crossed one, 98.7% of them at a predicted tick. So the turn depends on the link and not on who wrote it. With two walkers present from the start 39.5% of 3,900 pairs melted and 17.1% never influenced each other. In 100 pairs the first influence came while all live dots were at least five links apart on the unmarked sheet.

## Why must links reach into the dark?

[DERIVED] Consider all rules of this family. F is any function with F(dead, 0) = 0, T is any set of pair classes that may toggle, and K is any set of numbers of common neighbors that permits it. A finite pattern starts on the infinite square grid. Call it a traveler if its nonempty dot pattern recurs with the same nonzero shift at all later multiples of some period.

**Statement.** If T contains no class with a dot that is dead at both ticks, there is no traveler.

*Proof.* A dot that has been dead so far is *fresh*. Its links have never toggled, so it has its four grid links and no other. Extra links join only dots that have been live.

Let F(dead, 1) = 0. A fresh dot outside the bounding rectangle of all dots that have been live has at most one live neighbor. It is not born, so the rectangle never grows and no pattern shifts forever.

Let F(dead, 1) = 1. Suppose the pattern recurs after p ticks with shift (r, s) and r > 0. Then new records in the first coordinate occur at arbitrarily late times. Above a live record dot lies a fresh dot with exactly one live neighbor. It is born at the next tick and is a record again. From then on the record rises by one per tick, so r = p. If s ≠ 0, the same argument gives |s| = p. Then a suitable sum or difference of the two coordinates grows by 2 per tick on average. Its records can only rise into fresh dots that are neighbors of live dots, hence by at most 1 per tick. This is a contradiction. If s = 0, take the largest second coordinate reached during the recurring phase. The dot beside it is fresh, has exactly one live neighbor and is born. This contradicts the choice. ∎

Frozen links are the case of an empty T, proved in EXP-076. The statement covers this family only. It says that links which merely react among active dots do not help a pattern to move. They have to reach dots that are still dark.

## Checks

The [checker](../verification/check_078.py) uses sets in place of arrays and imports nothing from the experiment. It repeats every lone walker with live and frozen links on 96 networks and their twins, 21,182 readers, and 1,455 runs backward. It does not repeat the random marks, the scattered changes or the pairs. The reviewer repeated 40 of the pairs.

The [film data](../verification/walkers_078.py) show one reader on the closed sheet of 144 dots, chosen by a fixed rule and outside all counts.

## Limits

* The rule was chosen by search on a grid and differs from the rule that grew the sheets.
* The writer's dots are removed by hand before readers start. Left in place, only 24% of the encounters are clean.
* Marks are extra links, and the original ones all return. An intact sheet with extra bits in its cells could carry the same dynamics. This rival has not been run.
* Written links bend the sheet. After 5,000 ticks a lone walker has added 5.7 links on average and up to 36. Dots reach degree 10.
* The 39 sheets have 18 distinct spectra. Readers on one sheet are not independent.
* The dot pattern is small and fragile. One flipped dot makes 11.5% of the walkers on closed sheets melt.

[Ilachinski and Halpern 1987](https://content.wolfram.com/sites/13/2018/02/01-3-7.pdf) let links react to cells and already described gliders that leave a deformed trail. [Alonso-Sanz 2007](https://www.wolframscience.com/conference/2006/presentations/materials/alonso-sanz-complex_systems-17-1-2.pdf) gave links memory. In the lattice gas of Hasslacher and Meyer, studied further by [Baur, Rabin and Meyer 2005](https://arxiv.org/abs/nlin/0506065), particles and geometry act on each other, which this experiment does not show. [Arrighi and colleagues](https://arxiv.org/abs/1502.04368) treat reversible rules on changing graphs. We found no earlier run on self-grown networks, no earlier prediction of every turn and no earlier version of the statement above.

## Next

Keep both walkers present and require that the second changes the later course of the first through links alone. Run the rival with bits in cells on a fixed grid. Look for a version that keeps the number of links at every dot.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
