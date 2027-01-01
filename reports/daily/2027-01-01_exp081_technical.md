# EXP-081 | Head-on collisions of lines whose ends fit are rewinds

1 January 2027 · [DERIVED] with a finite computer check · OBJECTS stays at 3/4

## Result

The rule of [EXP-076](2026-12-31_exp076_technical.md) moves straight lines of every length L ≥ 2, one dot per tick. Let two lines of lengths a and b run head-on into each other. Let l and r be the offsets of their left and right ends and f the number of free rows between them.

| Free rows | Ends that fit |
|---|---|
| even | l and r in {−2, −1, 1, 2} |
| odd | l and r in {−1, 0, 1} |

If both ends fit and a, b ≥ 3, the run meets a silent state and retraces its history. The one exception is a = b = 3 with f odd, where l must lie in {−2, −1, 1, 2}. The [note](../../mathematics/proofs/head_on_lines_rewind.md) proves this for all lengths from 515 checked pairs. Of 2,585 overlapping pairs with an end that does not fit, lengths 3 to 12, none rewinds within 14 ticks and all have grown.

On the 39 closed sheets of EXP-075 all 172,544 placements of lengths 3 and 4 with room rewind. They count each of 43,136 different starts four times, because a start can be read from four sides. Every sheet has such placements. This must be so, because a flat sheet looks like the grid inside such a region. The run tests code and argument.

## Consequence for EXP-076

EXP-076 counted encounters that return two dominoes and left their identity open. With unequal lengths identity is defined. No overlapping line of length 3 or more passes through another when the ends fit. Dominoes behave differently. Of their six overlapping head-on encounters one is a rewind, three leave sideways, and two continue in their old columns two ticks late. Of the nine clean encounters counted in EXP-076 four are rewinds and five are not. In the five the outcome is the reversed entry seen through a turn or a reflection ([one case](../verification/check_081.py)), without a silent state.

## How we came to it

We first looked at all 4,096 rules in which every line moves, namely those with births at 2 and 3, none at 0 and 1, and death of live dots at 1 and 2. This search was exploratory and sets no gate. We took the unequal pairs 2 and 3, 2 and 4, 2 and 5, 3 and 4, and 3 and 5. In 16,256 runs the lines turned around or aside and kept both lengths. In 15,232 of them both lines went back along their own paths. The other 1,024, two in each of 512 rules, are crossings in which both lines turn. In another 6,144 head-on runs, found by the review, overlapping lines pass through each other without delay. In half of the rules some collisions change lengths by one, for instance 2 and 4 into 3 and 3. We have not followed this up.

The [program](../../experiments/EXP-081/collisions.py) and the [checker](../verification/check_081.py) share no code.

## Limits

* Only head-on collisions are covered. Crossings are listed for the domino alone in the review of EXP-076.
* For ends that do not fit we ran 14 ticks. The review followed them for 100, and none came apart.
* The rule is the one of EXP-076, chosen by us. The links do not change.
* The result removes an ambiguity. It does not show that the lines exchange anything, and the rule has no defined momentum. It does not support OBJECTS 4/4.

```powershell
.\.venv\Scripts\python.exe experiments\EXP-081\collisions.py
.\.venv\Scripts\python.exe -B reports\verification\check_081.py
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
