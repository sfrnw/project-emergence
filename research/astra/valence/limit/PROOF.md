# No perfect sheet survives at a fixed temperature

Aleksandr Safronov, in collaboration with AI

**Setting.** Let N = 2n. Consider all connected simple two-colorable networks on N labelled dots with four links at every dot. Give a network G the energy E(G) = 10 Σ κ² + 2 C, where κ is the curvature of a link with half of the mass at rest and C is the sum of (c − 2)² over pairs of dots with c > 2 common neighbors. At temperature T its probability is proportional to exp(−E(G)/T). A perfect sheet has E = 0. By [A01](../../A01/REPORT.md) these are exactly the two-colorable closed flat square surfaces.

**Proposition.** For every T > 0 the probability of a perfect sheet is at most
$$ \exp\big(-N(\ln N - 1-\ln 3 - 5/T) + O(\ln N)\big). $$
It goes to zero as N grows with T fixed. More generally this holds for any family that has at most $N!\,c^N$ labelled members, with another constant.

**Proof.** *Perfect sheets are few.* A sheet has N!/|Aut| labellings. The sum of 1/|Aut| over all two-colorable sheets with N dots is at most of order ln N by the formula of A01, whose terms are 1/(8N), 1/(8p) and 1/(4p) over divisors. So there are at most N! · O(ln N) labelled sheets.

*Random networks are many.* The number of n by n matrices of zeros and ones with four ones in each row and column is (4n)! / 24^(2n) · e^(−9/2) (1 + o(1)) by O'Neil ([1969](https://doi.org/10.1090/s0002-9904-1969-12393-1)). Choosing the colors gives the factor C(N, n)/2. In a uniformly random network of this kind the expected number of pairs of dots with more than two common neighbors is of order 1/N, and the network is connected with probability tending to one. So almost all of them are connected and have C = 0.

*Their energy is bounded.* On such a network κ = t/4 − 1/2, where t is 0, 1, 2 or 3 (see [the proof on flaws](../handles/PROOF.md)). Hence κ² is at most 1/4. There are 2N links, so E is at most 5N.

*Comparison.* The sum of all weights is at least the number of these random networks times exp(−5N/T). By Stirling's formula the logarithm of the number of random networks exceeds that of N! by N ln N − (1 + ln 3) N + O(ln N). Divide. The same steps work for any family with at most N! c^N members. $\square$

**Surfaces with few handles.** The networks that can be drawn on a surface with at most g extra handles form a family that is closed under deleting and contracting links. Norine, Seymour, Thomas and Wollan ([2006](https://doi.org/10.1016/j.jctb.2006.01.006)) proved that every such family, except the family of all graphs, has at most N! c^N labelled members. So for fixed T and g the probability that the network fits on such a surface goes to zero as well. In equilibrium the number of handles grows without limit.

**Two sides of one scale.** If perfect sheets are to keep a fixed share, 1/T has to grow at least like (ln N)/5. This project had already shown that 1/T must grow for a [curvature energy on four links per dot](../../../../mathematics/proofs/flat_sheets_need_growing_beta.md), and the same kind of suppression for earlier coefficients of the growth law, whenever the limit superior of 1/(T ln N) is below 3/16 ([EXTENSION](../EXTENSION.md)). It had also shown the opposite there for 1/T of at least 130010 ln N ([defects](../defects/PROOF.md)). The present coefficients are 10 and 2 in place of 16 and 1/2. Degree and sign terms are the same, so the gap above a perfect sheet is at least 0.625 times the earlier one, with the same perfect sheets. Here 1/T of at least 208016 ln N is therefore enough. So on sizes that admit a sheet the temperature of the switch lies between two constant multiples of 1/ln N. The two constants differ by a factor of about a million. The [measurement](REPORT.md) finds 1/(T ln N) between 0.47 and 0.48 from 64 to 256 dots, without showing that it converges.

**The full growth law.** The law also lets degrees and signs change. A larger set of networks can only lower the share of perfect sheets. With fixed balanced signs, sheets and random networks of the setting are cut down by the same factor, since each connected network has exactly two proper colorings. The proposition therefore holds for the full law at equilibrium.

**Earlier work.** S. Chen and S. S. Plotkin ([2013](https://doi.org/10.1103/PhysRevD.87.084011)) derived a transition temperature proportional to 1/ln N from the same mechanism in a graph model with triangles and measured its drift up to 2,000 vertices. F. Conrady ([2010](https://arxiv.org/abs/1009.3195)) saw a transition temperature that falls with size in another graph model. The proposition adapts a known argument to this energy. We make no claim of priority.
