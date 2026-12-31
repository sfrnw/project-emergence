# Matching upper and lower bounds for one specified cut

31 December 2026 · [Construction protocol](../../research/astra/valence/lift/SPECIFICATION.md) 471b7a0 · [Optimality protocol](../../research/astra/valence/forced/SPECIFICATION.md) 738af5d · [Reviews](../negative_results/adversarial_review_session92.md)

**[DERIVED]** Only site 0 reverses. Each edge toggle needs a retained path of length two or three. Outside site 0, the only edge allowed to change joins (0,1) to (1,1). The least peak is 2687/36 for every prescribed triple on every even side from six.

The [first study](../../research/astra/valence/lift/PROOF.md) verified the upper bound. Of 154 intermediate choices, all 56 starts reach the common triple. The longest certified approach takes eight moves, then the ten-step suffix applies. On side eight the four axial sites form an isolated choice. Side six permits 392 transitions among the prefix states compared with 352 at larger sizes. Short cycles and their transport tables lift uniformly from side eight. Side six was checked separately.

The [second study](../../research/astra/valence/forced/PROOF.md) tested exactness separately. With the cut absent at a reversal below 76, degrees force the two neighbors. With the edge present the intact-core reversal lower bound applies even if the core was open earlier. Two solvers agreed on every qualifying candidate across 17,720 assignments of neighbors and core status. A shifted cut leaves five possible pairs at the minimum degree and sign cost. No optimum for arbitrary cuts follows.

Lean covers three coordinate implications and two arithmetic implications. The computational and graph arguments are outside that verification. No stage credit.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
