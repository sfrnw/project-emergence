# Independent review of EXP-075 | Sheets of 100 dots close by waiting

31 December 2026 · H116a, H116b, H116c and H116d accepted with scope · SPACE stays at 3/4 · 17/28

**Decision.** The four criteria pass. The law can make closed flat sheets of 100 and 144 dots. The registered runs do not isolate the schedule as the cause, and nothing changes in the ledger.

## Checks by the reviewer

* The protocol, the code and the data were committed in that order. All 96 part files equal the archive. A separate surface test finds 23 of 36, 15 of 36 and 1 of 24 closed networks, 20 tori and 19 Klein bottles.
* Seventeen runs grew again from seeds derived independently, among them four of the restarted batch. All match exactly.
* The pooled sheets of 100 dots have 17 distinct shapes. Two repeat saved sheets from the pilot. None is among the final networks of EXP-074.
* Testing every 400 steps finds the first closure 2,400 to 49,200 steps earlier than recorded in 14 closed runs, and no earlier visit. The interval of 50,000 steps does not matter.

## The earlier waves at equal steps

These runs came after the outcome. The reviewer repeated all 36 long runs of EXP-074 with 100 dots and tested them every 2,000 steps ([script](../verification/equal_steps_075.py), [numbers](../verification/equal_steps_075.json)).

| Schedule | First closure within 50.4 million steps |
|---|---:|
| One temperature, moving signs | 9/36 |
| One temperature, fixed signs | 5/36 |
| Eight waves of EXP-074 | 1/36 |

**One wave run had closed.** Run 32 became a perfect sheet after 14.23 million steps at T = .26, and the next hot stage at T = .62 destroyed it. EXP-074 looked only at final networks. Moving signs against waves gives p = .014 in Fisher's test, fixed signs against waves p = .20. Fourteen of the 23 closures came later than 50.4 million steps. Schedule, number of steps and testing only the end all contribute.

## Do sheets last?

The reviewer held all 38 sheets of 100 dots for 30 million more steps. Thirty-six never lost flatness for long, one formed again and one ended open. Six continuations of the sheet of 144 dots all held. The exception to H116d is no small overshoot. That network changed from a Klein bottle into a torus. The criterion measures flatness and does not show that a shape persists. Three other sheets were momentarily open at the end of the registered 5 million steps.

## How does the wait look?

A constant rate from the first step is rejected (Weibull shape 1.52, p = .009). After the first 10 million steps it is not (p = .12). The share of bent links in open runs levels off near 10%. This fits a settling phase followed by a rare event. It does not prove nucleation.

## Limits

* The log-rank p of .045 between moving and fixed signs had no gate. A paired test gives .085 and Fisher's test on the counts .098. Fixed signs suffice. They may be slower.
* One of 24 at 144 dots means a share between .001 and .21. It shows existence and gives no size law.
* The law favors four links per dot and zero curvature. Moves keep the network connected and include global swaps and cluster flips. Fixed signs are balanced. The temperature came from pilots. All 96 final networks are two-colorable, so sheets without a two-coloring were not sampled.

## A new test of SCALE

Closed sheets alone would make that test circular, because the surface test already demands a local square grid. An acceptable design keeps every network at a fixed time, uses 64, 100, 144 and preferably 256 dots, and gates the distance slope together with the exponent. Slabs, solid blocks and tori with the observed density of defects run under the same estimator. Closed sheets may serve as a positive control without credit. At 144 dots this first needs much longer runs or a faster local rule.
