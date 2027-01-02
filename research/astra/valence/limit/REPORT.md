# How large a perfect sheet can be at one temperature

2 January 2027 · [Protocol](SPECIFICATION.md) 33da0ad · [Amendment](AMENDMENT.md) 7400f26 · [Forecast](FORECAST.md) · [Proof](PROOF.md) · [Numbers](judged.json) · [Independent review](../../../../reports/negative_results/adversarial_review_session105.md)

**Result.** In equilibrium the growth law prefers perfect sheets only up to a certain size. Above it, networks with flaws outweigh them. The temperature T\* at which both weigh the same falls with size.

| Dots | T\* | 1/(T\* ln N) | ln(flawed / perfect) at T = 0.43 |
|---:|---|---:|---:|
| 64 | 0.5065 ± 0.0007 | .475 | −3.4 |
| 100 | 0.4506 ± 0.0004 | .482 | −1.6 |
| 144 | 0.4215 ± 0.0009 | .477 | +1.4 |
| 256 | 0.377 ± 0.003 | .479 | +21.6 |

T = 0.43 is the temperature at which EXP-075 and EXP-077 grew their sheets. There, a perfect sheet is the more likely state at 100 dots. At 144 dots flawed networks weigh about four times as much, and sheets keep a share of about 20%. **In equilibrium at T = 0.43, perfect sheets of 256 dots have a share of about e⁻²².** This does not say how long a sheet lasts once it has formed, nor how long one would wait for it.

## How it was measured

Nothing was fitted. The number of labelled networks with four links per dot and two colors is known exactly, and so is the number of labelled perfect sheets from the census [A01](../../A01/REPORT.md). Starting from infinite temperature, we followed flawed networks down and added up the change of ln Z by Bennett's method ([1976](https://doi.org/10.1016/0021-9991(76)90078-4)). No sheet has to form or dissolve for this. At 64, 100 and 144 dots the errors are standard errors over four runs.

**The error at 256 dots is wider than the runs suggest.** The four registered runs give 0.3767 ± 0.0009. Cooling [three times slower](slow.py), done during the review, gives 0.3751 ± 0.0012. One replica exchange by the reviewer gives 0.3813. We quote 0.377 ± 0.003. The ratio at T = 0.43 is the same in all three, 21.6 to 21.7.

## Criteria

All four passed, **after an amendment and with two values and several pilots known**. They are no blind confirmation.

| | Required | Found |
|---|---|---|
| L1, method at 64 dots | replica exchange from two starts within .02 of each other and .015 of T\* | .5075 and .5122 against .5065 |
| L2, T\* falls | each step above three standard errors | steps of .056, .029 and .045 |
| L3, at T = 0.43 | sheets win at 100 dots, flaws at 256 | −1.6 and +21.6 |
| L4, direct runs at T = 0.50 | see below | passed |

The frozen rule ended a run at the first temperature where a perfect sheet appeared. At 64 and 100 dots this happened too early in all eight runs, and they gave no T\*. The [amendment](AMENDMENT.md) replaced them by runs that refuse every move into a perfect sheet. It was written when the values at 144 and 256 dots were known. Both methods agree at 144 dots, 0.4215 and 0.4210. The reviewer's own program gives 0.4233.

## The same temperature, opposite fates

The project's own growth law ran at T = 0.50 from perfect sheets and from disorder, with fixed signs. [All runs](fates.json).

| Dots | Start | Runs | Outcome |
|---:|---|---:|---|
| 48 | perfect sheet | 8 | 92% of the second half spent as a perfect sheet |
| 48 | disorder | 8 | 92% |
| 144 | perfect sheet | 12 | all dissolved, after 9 to 255 million steps, none closed again within 400 million |
| 144 | disorder | 12 | none closed |

Six of the eight small sheets also fell apart for at least a million steps. All six closed again. Counting predicts a share of 91.5% at 48 dots. This number was worked out after the runs, without fitting. At 144 dots both starts end with the same share of bent links, .302. T = 0.50 lies far above T\* at this size, so these runs agree with the switch temperature but do not test its value. Sheets that never closed again are partly a matter of time.

## Why size matters

A link can be joined to many places, and their number grows with the size. In equilibrium at T = 0.50 the mean number of missing squares in flawed networks is 4.3, 9.7, 19 and 44 at 64, 100, 144 and 256 dots ([script](flaws.py)). Four times as many dots carry ten times the damage. The reading of handles from the [previous study](../handles/REPORT.md) worked for all 40 networks at 64 and 100 dots, for 27 of 40 at 144 and for none at 256.

The [proof](PROOF.md) turns this into a statement about large sizes. At any fixed temperature the share of perfect sheets goes to zero, and so does the share of all networks that fit on a surface with a bounded number of handles. None of this is new as an idea. Chen and Plotkin ([2013](https://doi.org/10.1103/PhysRevD.87.084011)) derived a transition temperature that falls like 1/ln N from the same mechanism and measured the drift up to 2,000 dots. Conrady ([2010](https://arxiv.org/abs/1009.3195)) saw a falling transition temperature as well. This project had shown the loss at fixed temperature for a [similar energy](../../../../mathematics/proofs/flat_sheets_need_growing_beta.md) and for [earlier coefficients](../EXTENSION.md). **New here are the numbers for this energy, fixed by exact counts without a fitted constant.**

## What the product T\* ln N does

It is 2.11, 2.08, 2.09 and about 2.09 at the four sizes. It varies by about 2%, more than the errors allow for a constant. We noticed this after the runs and [froze a forecast](FORECAST.md) for 400 dots, a T\* between 0.344 and 0.354.

**The forecast is undecided.** The three runs average 0.353 and pass by the letter of the rule. They are not in equilibrium. At 1/T = 2.6 their mean energies are 119, 90 and 127, and at the coldest step two of them hardly share any energies. A replica exchange by the reviewer gave 0.366, outside the band, and was still drifting. We give no T\* for 400 dots. The four sizes cannot tell a limit of zero from a positive one. Only the proof does.

## Checks

* [check.py](check.py) counts the matrices by columns with Python integers and the sheets class by class, compares 300 energies with the exact transport code of the growth law, tests the sampler at 16 dots against random matrices drawn by rejection, finds T\* again from a plain integral of the mean energy, and judges the 40 direct runs again. All agree.
* A short comparison of mean energies at 100 dots and T = 0.50 had given 36.2 ± 1.1 for the growth law against 32.9 for the sampler. [Four runs of 500 million steps](compare.py) give 32.73 ± 0.08 for the growth law, 32.74 ± 0.09 for the sampler and 32.45 ± 0.10 for the sampler without far swaps.
* The reviewer drew 1,770,819 random networks of 18 dots. 105 of them were perfect sheets, and the counts predict 113.
* Flawed networks close to a sheet form a basin of their own. They weigh about 6% of the perfect sheets at 144 dots and 2% at 256 near T\*, which moves T\* by less than 0.0005.

## Limits

* The sampler keeps four links at every dot and two colors. The growth law may break both at a cost of at least 12. Only the direct runs include such moves.
* A perfect sheet here means no flaw at all. A large sheet with a few flaws counts as flawed. The proof says that the number of handles grows without limit at fixed temperature. It does not say that local patches disappear.
* One energy and sizes up to 256. No stage credit.

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\limit\judge.py
.\.venv\Scripts\python.exe -B research\astra\valence\limit\check.py
.\.venv\Scripts\python.exe -B research\astra\valence\limit\compare.py
.\.venv\Scripts\python.exe -B research\astra\valence\limit\slow.py
~~~
