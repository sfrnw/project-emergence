# EXP-076 | A moving pattern on sheets that wired themselves

31 December 2026 · [OBSERVED] · OBJECTS 3/4 · 18/28 overall

One reversible rule that reads links only carries a two-dot pattern in a straight line over all 39 closed sheets of EXP-075. In nine interacting kinds of encounter two such patterns come out again, some at right angles. On 57 networks with bent links 1.9% keep a straight path for 40 ticks. Most of the others are thrown back and retrace their way.

## The rule

Two dots are close if they are linked, or if they are not linked and share at least two neighbors. With c live close dots, next = (dead now and c in {2, 3, 5, 6, 7}) XOR previous. Swapping the last two states runs the rule backward. The pattern, called a domino, has two linked live dots now and two linked dots that were live one tick ago, on opposite sides of a square. The [protocol](../../experiments/EXP-076/SPECIFICATION.md) froze at 8631d9a, the [runner](../../experiments/EXP-076/run_exp076.py), [tests](../../tests/test_exp076.py) and [comparator](../verification/check_076.py) at 7899f53. The rule had not run on the networks of EXP-075 before. It was chosen on a square grid from a search of 65,536 rules and tried on older networks and pilot sheets. Sixteen of the 39 sheets share a shape with one of those pilot sheets.

## Results

* **H117a passed.** All 15,776 dominoes on the 39 closed sheets keep their straight path for 200 ticks, from every place and in every direction, on tori and on Klein bottles.
* **H117b passed.** All 226,136 placements with room follow the course on the grid. Twenty-six sheets have room for all thirteen registered classes. Averaged over all sheets, 85.5% of the head-on placements are right even where the sheet is narrow, and 69.0% of the crossings.
* **H117c passed.** On the open networks 1.9% of the dominoes keep a straight path for 40 ticks, with a median of 2 ticks. On the shuffled twins none does. All 24,870 departures happen next to a bent link in the registered sense.

The first two results can be proved. A flat sheet looks like the grid as long as nothing meets itself around a loop. The run shows that the argument and two separate programs agree, and that the grown sheets offer the room.

## Corrections after the outcome

**Leaving the path is not dying.** The protocol speaks of life and death. A [count made afterwards](../verification/lost_076.py) shows that 12,776 of the 24,870 dominoes (51%) retrace their path exactly within 20 ticks. The review finds 70% within 80 ticks. The mechanism is simple. When a state is empty for one tick, the next state equals the one before, and the reversible rule runs the film backward. About a quarter spreads over the network within 100 ticks.

**The nearness test was generous.** It holds for 90% of all starting positions. The review's tighter version, a bent link at a current or next dot, holds for 99.9% of the departures and for 18% of the surviving steps.

**Nine kinds of collision.** Four of the thirteen registered classes are no collisions, because at offset ±2 the dominoes pass in exact superposition. In a census of the grid 21 encounters interact and 9 return two dominoes. Head-on at offset ±3 and crossings at offset ±3 to ±5 grow without visible end. Of randomly placed pairs on the sheets 34% are two dominoes after 200 ticks.

## Why the rule looks across the square

**No finite pattern moves under neighbor counts alone.** Take next = F(now, n) XOR previous on the infinite square grid, where n counts live linked neighbors and F(0, 0) = 0.

1. Suppose F(0, 1) = 0. A dot outside the bounding rectangle of both states has at most one live neighbor, so it stays dead. The rectangle never grows, and by reversibility it never did. A pattern that repeats with a shift would leave it.
2. Suppose F(0, 1) = 1. Let T be the top row of the live dots. Above a top dot n equals 1, so that place becomes live unless it was live one tick ago. If the previous top was not higher, the top rises by one row, and then it does so in every later tick. A repeating pattern must therefore have a top that falls by at least one row in every tick, or a top that rises in every tick. If one state is empty, the next equals the one before it and its top then rises for good.
3. The same holds for the bottom, the left and the right side. A repeating pattern thus shifts by at least one row and one column per tick. Influence crosses only one link per tick, so this is impossible.

The [review](../negative_results/adversarial_review_exp076.md) checked the argument and found no exception among 20,201 random starts over all 512 rules.

## Credit and scope

The review credits the third OBJECTS check. EXP-007l had moving patterns with surviving collisions on supplied grids. Here the grid is replaced by networks that grew without coordinates. The network does not change while the patterns move, and they do not act on it. The rule was chosen by us and differs from the rule that grew the sheets. Dominoes are identical, so the experiment cannot say which one leaves a collision. They are fragile in many encounters. Flatness is not necessary, since dominoes also run along ladders. These limits block OBJECTS 4/4.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests\test_exp076.py
.\.venv\Scripts\python.exe -B reports\verification\check_076.py
.\.venv\Scripts\python.exe -B reports\verification\lost_076.py
```

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
