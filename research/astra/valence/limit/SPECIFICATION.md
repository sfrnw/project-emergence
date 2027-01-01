# How large can a perfect sheet be at one temperature?

31 December 2026. Frozen before any network of 100, 144 or 256 dots is measured in this study.

[EXP-075](../../../../reports/daily/2026-12-31_exp075_technical.md) closed 38 of 72 sheets of 100 dots at T = 0.43 and one of 24 at 144. Is a larger sheet only slower to form, or does it stop being the state that the law prefers? The [previous study](../handles/SPECIFICATION.md) says that every flaw is a handle or a crosscap. A handle can join any two places, and the number of pairs of places grows faster than the number of dots. So flaws should win at large sizes.

## What is compared

Take connected two-colorable networks with four links at every dot, labelled dots, and the curvature and crowding terms of the growth law, 10 sum κ² + 2 C. At temperature T a network has weight exp(−E/T). A perfect sheet has E = 0. Let R(T) be the total weight of all networks with flaws divided by the total weight of all perfect sheets. **T\*** is the temperature with R = 1. The law may also change degrees and signs. At these temperatures such changes cost at least 12 and are neglected, except in the direct test.

## Method without fitted numbers

1. The labelled count of random networks is exact. It is the number of 0/1 matrices with four ones in every row and column, times the ways to choose the colors.
2. The labelled count of perfect sheets is exact and follows from the census [A01](../../A01/REPORT.md).
3. Networks with flaws are followed from infinite temperature down. Bennett's estimate between neighboring temperatures gives the change of ln Z. A run ends at the first temperature where a perfect sheet appears. The switch is therefore found without waiting for a sheet to form or to dissolve.

The temperatures are 1/T = 0, 0.05, ..., 3. Runs use 20,000 steps per dot and temperature above T = 0.71 and 100,000 below, after a quarter of that for settling. Four runs each at 64, 100, 144 and 256 dots with seeds 990000 + 1000 N + j, j = 0 to 3. T* is the mean of the runs, its error the standard error.

## Criteria

* **L1, the method.** At 64 dots replica exchange from sheets and from random networks, eight temperatures from 0.46 to 0.58, 600 million steps per start, gives the temperature where half of the time is spent in perfect sheets. Both starts agree within 0.02, and their mean agrees with T* within 0.015.
* **L2, the switch falls with size.** T* decreases at every step from 64 to 100 to 144 to 256, each time by more than three combined standard errors.
* **L3, the working temperature.** At T = 0.43 perfect sheets outweigh all flawed networks at 100 dots, and flawed networks outweigh all perfect sheets at 256.
* **L4, opposite fates.** The project's own law from `src/emergence/fast_growth.py` runs at T = 0.50 with fixed balanced signs. At 48 dots eight runs start from a perfect sheet and eight from a hot start, for 100 million steps each. At 144 dots twelve runs start from a perfect sheet and twelve from a hot start, for 400 million steps each. In the second half of the time the 48-dot runs spend at least 70% in perfect sheets for both starts. At 144 dots at most one hot start ends as a sheet, at least six of the twelve sheets dissolve, and no dissolved sheet closes again before the end. A sheet has dissolved once ten tests in a row, 100,000 steps apart, find more than 5% bent links.

Report without gates T* and R(0.43) at 144 dots, the energy per dot of the flawed networks, and the number of handles by size.

## A statement to prove

For every fixed T the share of perfect sheets goes to zero as the size grows. The same should hold for all networks that can be drawn on a surface with a bounded number of handles.

## Known in advance

Pilot runs at 48, 64 and 80 dots gave T* near 0.566, 0.505 and 0.48, and direct sampling at 48 and 64 agreed. At 100 dots and T = 0.50 one of a few sheets dissolved within 56 million steps, at 0.54 one survived 60 million. Extrapolation puts T* between 0.44 and 0.47 at 100 dots, between 0.38 and 0.44 at 144, and below 0.42 at 256. If L2 or L3 fails, the picture of multiplying handles is wrong at these sizes. If L4 fails while L2 passes, the barrier hides the preference on this time scale. No stage credit is at stake.
