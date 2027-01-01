# Flaws in open networks gather in a few large faces

1 January 2027 · [Protocol](SPECIFICATION.md) 8bcd3c6 · [Proof](PROOF.md) · [Measurements](measured.json) · [Independent review](../../../../reports/negative_results/adversarial_review_session98.md)

**Result.** The networks that the growth law leaves open can be read, from links alone, as closed surfaces with extra handles. All 140 eligible networks of EXP-073 and EXP-074 passed, none of their shuffled twins did. The number of extra handles h ran from 1 to 20, with two for a handle and one for a crosscap. Both registered criteria passed. The review showed that they are weaker than they look. A control added after the review gives the more specific finding. **At the same h, grown networks have 2.2 large faces on average and randomly damaged sheets 5.4.** Growth gathers its flaws.

## Registered criteria

| Criterion | Required | Found |
|---|---|---|
| Networks that can be read with at most 5% doubtful dots | 90% | 140 of 140 |
| Seven readings of h that differ by at most 2 | 90% | 140 of 140 |
| Shuffled twins that can be read | at most 10% | 0 of 140 |
| Rank correlation of h with mean distance, 144 dots | at most −.40, p < .01 | −.63, p = .0014, 20 networks |
| Rank correlation of h with mean distance, 100 dots | at most −.40, p < .01 | −.54, p = 3 × 10⁻⁶, 61 networks |

**What the first criterion shows.** The twins are an easy control. The reviewer took perfect sheets and swapped a few nearby links. These can be read too. A pass therefore means that a network is a lightly damaged square sheet. It says nothing special about growth.

**What the second criterion shows.** Little. The plain number of bent links, those not on exactly two squares, predicts the mean distance better, −.73 and −.70. With that number held fixed, the correlation of h with distance is +.05 at 144 dots and +.21 at 100. The 100-dot group also mixes two cooling schedules. Short cooling alone gives −.58, long cooling −.13 (two-sided p = .44).

**Who was left out.** Of 171 open networks outside the control arm, 30 have exactly two dots without four links and one is not two-colorable. This removes 16 of the 36 networks of 144 dots in EXP-073.

## A flaw can be small and still change the surface

The [proof](PROOF.md) says that a closed network with four links per dot and one face that is not a square has an Euler number below zero. The protocol called this "not a local tear". That wording was wrong. The reviewer swapped two nearby links of a perfect sheet. Eight links in one small patch changed, and the reading gave h = 1. A flaw may be confined to a small patch, but it always lowers the Euler number. Nothing here shows that the two ends of a handle lie far apart.

## Flaws gather

This comparison was made after the review. It is exploratory. Every open network of 100 dots got a [partner](swapped.py) with the same h, made from a closed sheet of EXP-075 by swaps of links two steps apart.

| Mean over 61 pairs | Grown | Swapped sheets | Grown lower in |
|---|---:|---:|---:|
| Large faces | 2.2 | 5.4 | 58 pairs, 3 ties |
| Bent links | 25.8 | 38.5 | 58 pairs, higher in 1 |
| Mean distance | 4.80 | 4.96 | 39 pairs |

The energy gives a reason. By Proposition 2 a link on the rim of one large face costs 5/8. The sides beyond four always add up to 4h. One face with 4 + 4h sides then costs 5(1 + h)/2, and h separate faces with eight sides cost 5h, if no link lies on two large faces and no square runs around a narrow neck. For large h merging saves about half. Grown networks also have shorter trips than their partners in spite of fewer bent links. This would fit longer handles, but the sheets used for the partners differ in shape, and we did not test it.

| Group | Networks | Mean h | Mean number of large faces |
|---|---:|---:|---:|
| EXP-073, 64 dots | 29 | 3.2 | 1.6 |
| EXP-073, 144 dots | 20 | 14.7 | 2.9 |
| EXP-074, 64 dots, short and long | 30 | 3.0 | 1.4 |
| EXP-074, 100 dots, short cooling | 25 | 8.5 | 2.6 |
| EXP-074, 100 dots, long cooling | 36 | 5.0 | 2.0 |

## No clear trend while a network waits

This part has no gate. The 36 fixed-sign runs of EXP-075 were [repeated from their seeds](along.py) and read [once per million steps](along.json). After the first ten million steps the mean h of the networks still open stayed between 4.9 and 6.0 in every stretch of ten million up to 120. Single runs move between 1 and 16. The reviewer allowed for differences between runs and found a slope of −.63 per 100 million steps with a 95% interval from −1.60 to +.29. A slow decline is not excluded. Runs that close leave the average, so the plateau is that of the survivors. Readings one million steps apart are correlated at .60, and 161 of 3,514 could not be read, all within the first 40 million steps.

Closure usually comes from a low count. Thirteen of the 15 runs that closed had h of at most 3 at the last reading before. It followed 9 of 120 readings with h = 1 and only 1 of about 1,940 with h of 5 or more.

## Checks

[check.py](check.py) reads the same networks with other means. Every face is a closed walk along links, every link is a side twice, and the four links of every dot form one circle. Elimination modulo two finds one closed surface and 2 + h independent closed walks each time. Branch and bound confirms that no larger set of squares satisfies the rules. The reviewer's own reader has no rule about squares. On 16 networks it agreed on h in 9, found one less in 3 and did not converge in 4. So **h is the result of a fixed rule and not the smallest possible value.** [Lean](Handles.lean) checks the arithmetic of the face count from two stated counting identities.

## Limits

One growth law with four preferred links per dot. Networks with other degrees were left out. Kelly, Trugenberger and Biancalana ([2019](https://arxiv.org/abs/1901.09870)) report square complexes with few defects from a related curvature energy on random regular graphs. No stage credit.

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\handles\measure.py
.\.venv\Scripts\python.exe -B research\astra\valence\handles\check.py
.\.venv\Scripts\python.exe -B research\astra\valence\handles\swapped.py
Push-Location mathematics\lean
lake env lean ..\..\research\astra\valence\handles\Handles.lean
Pop-Location
~~~
