# Equilibrium between perfect sheets and flawed networks

2 January 2027 · [Protocol](../../research/astra/valence/limit/SPECIFICATION.md) 33da0ad · [Amendment](../../research/astra/valence/limit/AMENDMENT.md) 7400f26 · [Report and data](../../research/astra/valence/limit/REPORT.md) · [Review](../negative_results/adversarial_review_session105.md)

**[OBSERVED]** The temperature T* at which all flawed networks together weigh as much as all perfect sheets is 0.5065 ± 0.0007 at 64 vertices, 0.4506 ± 0.0004 at 100, 0.4215 ± 0.0009 at 144 and 0.377 ± 0.003 at 256. The method combines exact counts of labelled random networks and labelled sheets with thermodynamic integration. It has no fitted constant. At T = 0.43 the logarithm of the ratio flawed to perfect is −1.6 at 100 vertices, +1.4 at 144 and +21.6 at 256.

**[OBSERVED]** With the growth law itself at T = 0.50, sixteen networks of 48 vertices spend 92% of the second half of their runs as perfect sheets from either start, against 91.5% from counting. Twelve of twelve sheets of 144 vertices dissolve within 255 million steps. None closes again within 400 million and none of twelve hot starts closes.

**[DERIVED]** For every fixed temperature the share of perfect sheets is at most exp(−N(ln N − 1 − ln 3 − 5/T) + O(ln N)). The share of networks on surfaces with a bounded number of handles goes to zero too. This [adapts a known argument](../../research/astra/valence/limit/PROOF.md) to the present energy.

**Criteria.** L1 to L4 passed after an amendment, with two values and pilots known. The frozen stopping rule had failed at 64 and 100 vertices.

**Not decided.** A forecast for 400 vertices. The mean of three runs lies in the band, but the runs are not in equilibrium and a replica exchange by the reviewer lies outside. The product T* ln N varies by about 2% between 64 and 256 vertices, more than its errors. The data do not show a limit.

**Consequence.** Longer waiting at T = 0.43 cannot make perfect sheets of 256 vertices the preferred state. Lifetimes are a separate question. No stage credit.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
