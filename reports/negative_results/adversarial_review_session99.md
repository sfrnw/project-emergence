# Independent review of the surface reading of open networks

1 January 2027 · Accepted with changes · No stage credit · 18/28

**Decision.** The measurements and proofs hold. The headline that a flaw is never local and the section on healing did not. Both were rewritten.

## Checks by the reviewer

* The protocol and the reader were committed before the measurements and did not change. The measuring script was not frozen but matches the text. All 30 networks excluded for links have exactly two dots without four links, and their share of bent links resembles that of the others. The filter still removes 16 of 36 networks at 144 dots.
* A reader without any rule about squares gave the same h on 9 of 16 networks and one less on 3. On 4 it did not converge. h is not the smallest possible value.
* Proposition 2 agrees with direct transport calculations on a sample of the archive. Three eligible networks violate its assumption about shared neighbors. Lean proves integer arithmetic from assumed identities and nothing about surfaces.

## Objections

* **The twins are an easy control.** Perfect sheets with up to five nearby swaps or three random ones are readable as well. A pass means a lightly damaged square sheet.
* **"A flaw is never local" is false in plain English.** One swap between nearby links of a perfect 10 by 10 sheet changes 8 links in one patch and gives h = 1. Nothing shows long handles.
* **A real difference was underreported.** At h near 5 swapped sheets have 4.9 large faces and 38 bent links, slowly cooled networks 2.0 and 19. Clustering is the more specific finding.
* **The correlation with distance is mostly damage and schedule.** Long cooling alone gives −.13. With bent links held fixed h adds nothing.
* **Slow healing is not excluded.** Equal numbers of rises and falls are expected of any bounded series. Closed runs leave the average. The slope after ten million steps is −.63 per 100 million, with a 95% interval from −1.60 to +.29.
* **"All handles vanish at once" contradicts the data.** Thirteen of 15 closures followed a reading of at most 3.

## What changed

The report withdraws both statements, gives the correlations by schedule and with bent links held fixed, states that h depends on the rule, and cites the related work of Kelly, Trugenberger and Biancalana. The comparison with swapped sheets was repeated on all 61 networks of 100 dots, each with a partner of equal h, and is marked as exploratory.

**Not checked by the reviewer.** The runs of EXP-075 were not grown again, and the new control was written after the review.
