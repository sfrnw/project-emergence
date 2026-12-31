# Open networks are closed surfaces with extra handles

31 December 2026 · [Protocol](SPECIFICATION.md) 8bcd3c6 · [Proof](PROOF.md) · [Measurements](measured.json) · Independent review pending

**Result.** Networks that the growth law leaves open are not sheets with holes. All 140 eligible networks of EXP-073 and EXP-074 can be read, from links alone, as closed surfaces with between 1 and 20 extra handles, counting a crosscap as one and a handle as two. None of their shuffled twins can. A flaw is never local. If a face with more than four sides exists, the surface has at least one extra crosscap. Both registered criteria passed.

## What was measured

| Criterion | Required | Found |
|---|---|---|
| Networks that can be read with at most 5% doubtful dots | 90% | 140 of 140 |
| Seven readings of h that differ by at most 2 | 90% | 140 of 140 |
| Shuffled twins that can be read | at most 10% | 0 of 140 |
| Correlation of h with mean distance, 144 dots | at most −.40, p < .01 | −.63, p = .0014, 20 networks |
| Correlation of h with mean distance, 100 dots | at most −.40, p < .01 | −.54, p = 3 × 10⁻⁶, 61 networks |

**Bent links do better.** The number of links that do not lie on exactly two squares predicts the mean distance more closely than h does, −.73 and −.70. The two counts are closely related. The comparison shows that flawed networks have shorter trips. It does not show that handles cause this.

**Not every network was eligible.** Of 156 open networks without the control arm, 30 have a dot without four links and one is not two-colorable by dots. Sixteen of the 36 networks of 144 dots in EXP-073 fell out this way.

| Group | Networks | Mean h | Mean number of large faces |
|---|---:|---:|---:|
| EXP-073, 64 dots | 29 | 3.2 | 1.6 |
| EXP-073, 144 dots | 20 | 14.7 | 2.9 |
| EXP-074, 64 dots, short and long | 30 | 3.0 | 1.4 |
| EXP-074, 100 dots, short cooling | 25 | 8.5 | 2.6 |
| EXP-074, 100 dots, long cooling | 36 | 5.0 | 2.0 |

The missing corners gather in few large faces. Two to three such faces carry all the handles even at 144 dots.

## Open networks do not heal slowly

This part has no gate. The 36 fixed-sign runs of EXP-075 were [repeated from their seeds](along.py) and read [once per million steps](along.json). After the first ten million steps h rose 1,085 times, fell 1,098 times and stayed equal 878 times. Its mean over open networks was 6.0 between 10 and 20 million steps and between 4.9 and 5.7 in every later stretch of ten million up to 120. The number of handles goes up and down around a steady level. In 9 of the 15 runs that closed, the last reading before closure showed h = 1. The others showed 2 to 6 within a million steps before the end. A sheet closes when all handles happen to vanish at once.

## Checks

[check.py](check.py) reads the same networks with other means. Every face is a closed walk along links, every link is a side twice, and the four links of every dot form one circle. Elimination modulo two finds one closed surface and 2 + h independent closed walks each time. Branch and bound confirms that no larger set of squares satisfies the rules. Distances and correlations were computed again. [Lean](Handles.lean) checks the face count.

## Limits

Any network can be drawn on some surface, so χ below zero is no finding by itself. The finding is that squares dictate the drawing at almost every dot. The choice of squares and of gaps is a rule and not a law of nature. Other choices change h by one or two in networks with many handles. The result covers one growth law with four preferred links per dot. Networks with other degrees were left out. No stage credit.

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\handles\measure.py
.\.venv\Scripts\python.exe -B research\astra\valence\handles\check.py
Push-Location mathematics\lean
lake env lean ..\..\research\astra\valence\handles\Handles.lean
Pop-Location
~~~
