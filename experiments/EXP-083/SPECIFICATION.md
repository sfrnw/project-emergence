# EXP-083 | Can a finite spectrum identify a sheet?

## Status and timing

Development only. The [original specification](../../research/geometry/spectrum/SPECIFICATION.md) was committed at ddccbeb before the implementation and feature calculation. It governs all primary comparisons and contains the preliminary results available then. The experiment number was assigned after the feature table was produced. This wrapper records the mapping and the following additional controls before computing their features or the power tables. Neither step turns development data into fresh evidence. No score change.

## Additional falsification check

Question. Is the decline of the eight-mode slope specific to distant shortcuts? A sufficient counterexample is a construction with no added long links and a strictly falling slope. Report magnitudes, since a tiny decline may be uninformative.

* Extend the fixed-circumference tube to 256 dots. Also use a grid with no switched links whose shorter side grows from 4 to 6 to 16 as size grows from 64 to 144 to 256, and the reverse change of aspect (8, 12, 8). All are ordinary periodic square grids. Account separately for the extra small cycles at circumference four.
* At 64, 144 and 256 dots, turn 2 or 4 pairs of opposite edges per 64 vertices through a local switch. Each move replaces two parallel unit links on adjacent rows by the two diagonals of the same unit square, excluding nonsimple or overlapping moves. Both new links have original graph distance two. This breaks bipartiteness. Include a second version on rows two steps apart (distance three) which preserves parity. Use 96 independent networks per setting and seed 790733. This comparison varies length and spatial arrangement, so it cannot estimate a unique causal effect of length.
* Compare the same two successive slopes, their difference, and the predeclared one-sided planning power. A successful construction establishes possibility only. The registered growth archive ends at 144. The controls alone cannot establish that the grown slope falls or identify its cause.

## Analysis conventions

AUC is the probability that a random graph of the first group scores above a random graph of the second, counting a tie as half. Use tolerance 1e-9 for numerical equality. Include the collapsed-level ratio as a sensitivity check only. Treat undefined comparisons as unresolved. Keep the two tube constructions separate. Use the empirical population variance with divisor equal to the sample count for planning, and fixed parameters for deterministic controls (no inference on a population of shapes). Use independent size bins. Power for a contrast is evaluated for 36 new draws per random group at each size under the empirical alternative. With exactly zero variance, report the deterministic contrast without attaching power. Use 10,000 resamples and seed 790732. No estimate of classification accuracy on fresh data.

The code must preserve the initial CSV, check for missing graphs and document any deviations. For independent verification compare an alternative calculation on archived networks with the measured values. Review the study separately before a journal entry.
