# How large a perfect sheet can be at one temperature

1 January 2027 · [Protocol](SPECIFICATION.md) 33da0ad · [Amendment](AMENDMENT.md) 7400f26 · [Forecast](FORECAST.md) · [Proof](PROOF.md) · [Numbers](judged.json) · Independent review pending

**Result.** At one temperature the growth law prefers perfect sheets only up to a certain size. Above it, networks with flaws outweigh them. The temperature T\* at which both weigh the same falls with size.

| Dots | T\* | 1/(T\* ln N) | ln(flawed / perfect) at T = 0.43 |
|---:|---|---:|---:|
| 64 | 0.5065 ± 0.0007 | .475 | −3.4 |
| 100 | 0.4506 ± 0.0004 | .482 | −1.6 |
| 144 | 0.4215 ± 0.0009 | .477 | +1.4 |
| 256 | 0.3767 ± 0.0009 | .479 | +21.6 |
| 400, forecast test | 0.3532 ± 0.0036 | .473 | +61 |

T = 0.43 is the temperature at which EXP-075 and EXP-077 grew their sheets. There, 100 dots prefer a sheet. At 144 dots the flawed networks already weigh about four times as much, so the sheets that formed at that size were lucky and will not last forever. At 256 dots the odds are about e²² to one. **Waiting longer at this temperature cannot give a lasting sheet of 256 dots.**

## How it was measured

Nothing was fitted. The number of labelled networks with four links per dot and two colors is known exactly, and so is the number of labelled perfect sheets from the census [A01](../../A01/REPORT.md). Starting from infinite temperature, we followed flawed networks down and added up the change of ln Z by Bennett's method ([1976](https://doi.org/10.1016/0021-9991(76)90078-4)). No sheet has to form or dissolve for this. Errors are standard errors over four runs, and over three at 400 dots.

## Criteria

| | Required | Found |
|---|---|---|
| L1, method at 64 dots | replica exchange from two starts within .02 of each other and .015 of T\* | .5075 and .5122 against .5065, passed |
| L2, T\* falls | each step above three standard errors | 72, 31 and 37 standard errors, passed |
| L3, at T = 0.43 | sheets win at 100 dots, flaws at 256 | passed |
| L4, direct runs at T = 0.50 | see below | passed |

**L1 to L3 rest on an amendment.** The frozen rule ended a run at the first temperature where a perfect sheet appeared. At 64 and 100 dots this happened too early in all eight runs, and they gave no T\*. The [amendment](AMENDMENT.md) replaced them by runs that refuse every move into a perfect sheet. It was written when the values at 144 and 256 dots were known. Both methods agree at 144 dots, 0.4215 and 0.4210.

## The same temperature, opposite fates

The project's own growth law ran at T = 0.50 from perfect sheets and from disorder, with fixed signs. [All runs](fates.json).

| Dots | Start | Runs | Outcome |
|---:|---|---:|---|
| 48 | perfect sheet | 8 | 92% of the second half spent as a perfect sheet |
| 48 | disorder | 8 | 92% |
| 144 | perfect sheet | 12 | all dissolved, after 9 to 255 million steps, none closed again within 400 million |
| 144 | disorder | 12 | none closed |

Six of the eight small sheets also fell apart for at least a million steps. All six closed again. Counting predicts a share of 91.5% at 48 dots. This number was worked out after the runs, without fitting.

## Why size matters

A link can be joined to many places, and their number grows with the size. In equilibrium at T = 0.50 the mean number of missing squares in flawed networks is 4.3, 9.7, 19 and 44 at 64, 100, 144 and 256 dots ([counts](flaws_64.json)). Four times as many dots carry ten times the damage. The energy of a flaw stays the same, but the number of ways to be flawed grows faster than the size.

The [proof](PROOF.md) turns this into a statement about large sizes. At any fixed temperature the share of perfect sheets goes to zero, and so does the share of all networks that fit on a surface with a bounded number of handles. This project had [shown the first part](../EXTENSION.md) for earlier coefficients, and [the opposite](../defects/PROOF.md) for temperatures far below 1/ln N. Chen and Plotkin and Conrady describe the effect in other graph models. **New here is the size of the effect.** The proofs leave the constant in 1/T ≈ c ln N open between 0.2 and 130,010. The measurement gives 0.47 to 0.48 over sizes from 64 to 400.

The constancy of this product was noticed after the first four sizes. The [forecast](FORECAST.md) for 400 dots, frozen before those runs, asked for T\* between 0.344 and 0.354. The mean of 0.353 lies just inside. The three runs scatter from 0.347 to 0.360, more than at any smaller size, so they were probably not long enough. A law with a positive limit near 0.24 would have passed as well. Only the proof excludes it.

## Checks

[check.py](check.py) counts the matrices by columns with Python integers and the sheets class by class, compares 300 energies with the exact transport code of the growth law, tests the sampler at 16 dots against random matrices drawn by rejection, finds T\* again from a plain integral of the mean energy, compares mean energies at 100 dots with the project's own law, and judges the 40 direct runs again.

## Limits

* The comparison is about equilibrium. It does not say how fast a sheet forms or dissolves. A sheet can outlive any run far above its T\*.
* The sampler keeps four links at every dot and two colors. The growth law may break both at a cost of at least 12. Only the direct runs include such moves.
* A perfect sheet here means no flaw at all. A large sheet with a few flaws counts as flawed. The proof says that the number of handles grows without limit at fixed temperature. It does not say that local patches disappear.
* One energy and sizes up to 400. No stage credit.

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\limit\judge.py
.\.venv\Scripts\python.exe -B research\astra\valence\limit\check.py
~~~
