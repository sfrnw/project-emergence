# A reversible detour through a deleted grid edge

31 December 2026 · [Protocol](../../research/astra/valence/paired/SPECIFICATION.md) 921eea9 · [Tables and proof](../../research/astra/valence/paired/REPORT.md) · [Review](../negative_results/adversarial_review_session91.md)

**[DERIVED]** Start with positive site 0 joined to 2, 9 and 15 on the otherwise unchanged punctured square torus of side eight. Permit only site 0 to reverse. At reversal allow at most one original core edge missing and one originally absent opposite-sign edge added. Each toggled edge must have a retained path of length two or three. The minimum peak to the balanced torus is 2687/36, lower by 31/45 than the fixed-core minimum.

Among 126,640 equality graphs, eight labelled states beat the old threshold. They form one symmetry class with a single deleted edge. Neither insertions alone nor a deletion accompanied by an insertion lowered the threshold. The [primary sweep](../../research/astra/valence/paired/scan.py) and [reverse-labelled dual calculation](../../research/astra/valence/paired/check.py) agree for all 16,041 representatives. The [route](../../research/astra/valence/paired/route.json) reaches this minimum at moves four and five.

The original fixed-core and edge-count-preserving results stand. No inference about the other starts, unrestricted paths, scaling or waiting time follows.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
