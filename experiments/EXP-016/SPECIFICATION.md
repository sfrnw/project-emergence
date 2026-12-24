# EXP-016 | Sheets by counting, and the dynamics that misses them

Session 39, RQ02/RQ08/RQ15. No stage credit without a separate cross-model audit.

## Why this experiment

Session 38 showed that zero curvature action allows sheets, narrow surfaces and thin chains. A rule that also charges for a third square on an edge leaves only flat tori and Klein bottles at energy zero. The [shape law](../../mathematics/proofs/flat_torus_shape_law.md) predicts that a random flat torus is usually wide. Two questions follow. Does sampling confirm the counting? Does plain annealing reach wide sheets?

## Rule and measure

The energy of an edge with s squares is 1, 1/2, 0, 1 for s = 0, 1, 2, 3. Graphs, constraints and moves are those of EXP-014.

A vertex is flat when each of its edges lies in exactly two squares. The **block size** L is the largest L such that an L by L block of flat vertices embeds in the graph without repeating a vertex. A tube of circumference c scores at most c. A square torus with N vertices scores sqrt(N).

## Hypotheses

- **H063a.** For the exact torus counts, the mean share of tori with width at least c sqrt(N) lies within 0.015 of 1 - 6 c^2/pi^2 for c = 0.5, 0.75 and 1, both over even N from 4,000 to 4,198 and over even N from 16,000 to 16,038. Values near N = 300, 2,200 and 10,050 were seen before.
- **H063b.** In parallel tempering at N = 36 every visited state of energy zero is a closed flat surface, and the pooled share of tori among them is within 0.08 of the exact value 23/47 = 0.489.
- **H063c.** After annealing with 8,000 sweeps at each of 30 temperatures the block size is at most sqrt(N)/2 in at least 5 of 6 seeds at each of N = 100, 196 and 400, and at most 2 of the 18 runs reach energy zero.
- **H063d.** The median share of flat vertices in these runs is higher than in the archived runs of EXP-014 with the plain curvature action at the same N and sweeps, at N = 196 and at N = 400.

If H063a to H063c hold, wide sheets are typical by counting and are missed by the dynamics.

## Design

Tempering uses six ladders (seeds 200 to 205) with eight temperatures from beta 0.8 to 3.2 evenly spaced in log, 40,000 rounds of 10 sweeps, first tenth discarded, every second round recorded. Annealing uses seeds 5000 to 5005 and beta from exp(-0.5) to exp(3.2). Pilot runs with seeds 0 to 2 set the thresholds and are not pooled.

Report block sizes, flat shares, energies, distances and vertices within radius 8 for all runs, and the block sizes of the archived graphs of EXP-012 and EXP-014.

## Controls and verification

Block sizes of tori 20 by 20, 14 by 14, 10 by 40, 8 by 50 and 6 by 60 must be 20, 14, 10, 8 and 6. An independent verifier recounts lattices with a different parametrization, recomputes flat vertices and block sizes with explicit coordinate patches, and checks constraints.

Budget: six processes that opt out of power throttling, 2,400 seconds, 5 MB.

## What this cannot show

The rule contains two-dimensionality in its local part. Degree four and two squares per edge describe a surface. The open part tested here is the global shape. Annealing with edge switches is one dynamics among many.
