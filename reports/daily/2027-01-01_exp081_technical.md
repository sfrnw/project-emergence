# EXP-081 | Head-on collisions of lines are rewinds

1 January 2027 · [DERIVED] with a finite computer check · OBJECTS stays at 3/4

## Result

The rule of [EXP-076](2026-12-31_exp076_technical.md) moves straight lines of every length L ≥ 2, one dot per tick. Let two lines of lengths a and b run head-on into each other. Let l and r be the offsets of their left and right ends and f the number of free rows between them.

| Free rows | Ends that fit |
|---|---|
| even | l and r in {−2, −1, 1, 2} |
| odd | l and r in {−1, 0, 1} |

If both ends fit and a, b ≥ 3, the run meets a silent state and retraces its history. The one exception is a = b = 3 with f odd, where l must lie in {−2, −1, 1, 2}. The [note](../../mathematics/proofs/head_on_lines_rewind.md) proves this for all lengths from 515 checked pairs. Of 2,585 overlapping pairs with an end that does not fit, lengths 3 to 12, none rewinds within 14 ticks and all have grown.

On the 39 closed sheets of EXP-075 all 172,544 placements of lengths 3 and 4 with room rewind. Every sheet has such placements. This must be so, because a flat sheet looks like the grid inside such a region. The run tests code and argument.

## Consequence for EXP-076

EXP-076 counted encounters that return two dominoes and left their identity open. With unequal lengths identity is defined, and no line passes through another. In the encounter in which two dominoes leave sideways, the run also equals its own past, seen after a quarter turn ([check](../verification/check_081.py)). The clean head-on encounters are therefore reversals of history, as at bent links. They are weaker evidence for particles than the word collision suggests.

## How we came to it

We first looked at all 4,096 rules in which every line moves, namely those with births at 2 and 3, none at 0 and 1, and death of live dots at 1 and 2. This search was exploratory and sets no gate. Among unequal pairs of lengths 2 to 5 in five combinations, 16,256 runs ended with both lengths again. In 15,232 of them both lines went back along their own paths. The other 1,024, two in each of 512 rules, are crossings in which both lines turn. In half of the rules some collisions change lengths by one, for instance 2 and 4 into 3 and 3. We have not followed this up.

The [program](../../experiments/EXP-081/collisions.py) and the [checker](../verification/check_081.py) share no code.

## Limits

* Only head-on collisions are covered. Crossings are listed for the domino alone in the review of EXP-076.
* For ends that do not fit we know only the first 14 ticks.
* The rule is the one of EXP-076, chosen by us. The links do not change.
* The result removes an ambiguity. It does not show an interaction that transfers anything, so it does not support OBJECTS 4/4.

```powershell
.\.venv\Scripts\python.exe experiments\EXP-081\collisions.py
.\.venv\Scripts\python.exe -B reports\verification\check_081.py
```
