# Independent review of EXP-074 | Cold steps heal the sheet at 64 dots

31 December 2026 · H115a accepted with scope · H115b accepted as a gate · H115c rejected · SPACE stays at 3/4 · 17/28

**Decision.** More steps raise the yield at 64 dots under this law and schedule. The prediction for 100 dots failed. The control does not show that changing signs are needed.

## Checks by the reviewer

* The protocol, the code and the data were committed in that order. Ten networks grew again with the same links and signs, among them one of 100 dots with long cooling.
* A separate surface test agrees on all 144 networks. The 17 closed surfaces are 12 tori and 5 Klein bottles in 7 shapes. Three shapes, covering 11 of the 17, repeat EXP-048 or EXP-071.
* Pairs and p-values match. The pilot rate of 1 in 10 and the outcome 0 in 36 are compatible (Fisher p = .22).

## Which steps matter?

These runs came after the outcome and are exploratory. They use the starts of the long arm at 64 dots with new later seeds ([script](../verification/variants_074.py), [numbers](../verification/variants_074.json)).

| Variant | Closed |
|---|---:|
| Eight times longer in the hot stages only | 0/16 |
| Eight times longer in the cold stages only | 12/16 |
| The same long stages sorted into one falling sequence | 12/16 |
| Random balanced signs that never change | 11/16 |
| No signs and no reward for links | 0/8 |

Cold steps do the work, and the eight waves are not needed. **A fixed coloring works about as well as changing signs.** The registered control therefore shows less than its name suggests. It freezes at an energy similar to that of the open long runs, so it is trapped in disorder and does not merely fail to save energy.

## Are the defects permanent?

At 64 dots, no. Six of the seven open long networks have no single link swap that respects the signs and avoids a rise in energy. The cheapest swap costs 1.25 or 2.5. Held at one temperature, all seven still closed, after .5 to 24.3 million steps at T = .46 and after 2.0 to 21.6 million at .52.

At 100 dots 1 of 16 closed within 30 million steps at T = .46 and none at .52. Perfect tori of both sizes stay almost flat for 4 million steps up to T = .54 and fall into disorder at .58. This looks like slow nucleation of a stable sheet. Closure was checked every 100,000 steps.

The range of 10 to 14 bent links in the open long runs is no law. The short arm has runs with 5 and 6, and the variants ended with 4, 6 and 7.

## Limits

Zero of 36 bounds the share at 100 dots below .097. It does not show that such networks cannot close. Two sizes with different possible shapes give no scaling law. The preference for four links, forced connectivity and global moves still block SPACE 4/4.

## Next experiment

Measure the time to first closure at fixed temperatures between .40 and .54 for 64, 80 and 100 dots. Start from disorder, treat open runs as censored and use fixed signs as the rival. This separates slow nucleation from a true size limit.
