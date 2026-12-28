# A02 transfer | EXP-040

Source commit f1680937103ccb883d5bbecddf84c3fddd71c159. The first complete
archive was read through Git, with no simulation or live results access.
The SHA-256 of final_graphs.npz is
b91e686448634f06e87bf8d3a06bed8473d495bafc4959f2051dff4e3cf95ded.

[Original protocol](../A02/SPECIFICATION.md) at f4e80b1.
[Graph rows](../A02/transfer_040.csv) and [cell means](../A02/transfer_040_arms.csv)
at 32883ff. All 48 graphs and 8,078 directed singleton starts entered the
analysis. Degree is the fraction of vertices of degree four. Paired is the
fraction with a unique minimizing neighbor matching. E is the average
three-step distance divided by three, first over directed arrivals in a
graph, then over the eight graphs of a cell. Ambiguous and irregular sites
reflect. No full gas trial or random routing comparator is used here.

| Generating arm | N | All-square hits | Degree | Paired | E |
|---|---:|---:|---:|---:|---:|
|cyclic_warm_eta05|36|5/8|1.0000|.9722|.9699|
|cyclic_warm_eta10|36|5/8|1.0000|.9375|.9340|
|no_spin_cyclic_null|36|0/8|1.0000|.8299|.8171|
|cyclic_warm_eta05|48|0/8|.9792|.8880|.8689|
|cyclic_warm_eta10|48|0/8|.9844|.8984|.8793|
|no_spin_cyclic_null|48|0/8|1.0000|.7266|.7287|

### Related A04 animation

![A04 comparison of two routes on a 48-vertex census graph](preview.gif)

[Play A04](https://sfrnw.github.io/project-emergence/transport/split.html) |
[A04 report](REPORT.md) | [All animations](../README.md)

This 48-vertex example comes from the separate A04 census study.
All ten EXP-040 surfaces below have 36 vertices.

### Surface classes

The ten surfaces have unique pairings everywhere and E = 1. The five
distinct A01 classes are as follows. Seeds are scoped to N=36.

| Class | Systole | eta05 seeds | eta10 seeds |
|---|---:|---|---|
|torus-36-5-1|6|0, 1|1|
|diagonal-6-6-0|6|2, 6|none|
|torus-6-2-6|6|4|none|
|axial-6-6-0|6|none|2, 4|
|torus-12-5-3|8|none|0, 5|

The two systole-eight tori extend the sufficient unique-geodesic range
of the A03 survival law from three to four collisions. This extrapolation
uses the stationary model assumed by that theorem. The transfer observes
only the graph and its single-particle routes.

**Three false positives for E = 1 as a surface screen.** All three also
pair every vertex uniquely. The eta05 N=36 seed 7 and eta10 N=48 seed 3
graphs have multiple faces using the same corner. The no-spin N=36 seed 0
graph has an incomplete vertex link. Thus three-step pulses alone would
overcount the hits as 13. Keep the all-square predicate for EXP-042.

[test_transfer040.py](test_transfer040.py) compares BLISS canonical graphs
against the full A01 catalogue including nonbipartite classes and computes
every pulse independently with neighbor sets and graph distances. A separate
reviewer used all-square links, VF2++ isomorphism against reconstructed
quotients and direct lift systoles, and reproduced all six cells. This is
a descriptive transfer on the same archived graphs. It supplies no additional
independent seeds or score change.
