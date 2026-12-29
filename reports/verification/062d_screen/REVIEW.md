# Independent finite comparison

The proposed neighbor term reverses the motivating example. **Both universal predictions fail.** At 48 vertices the same four-regular bipartite graph with zero frustration gives the best adjacent and separated pairs. The separated pairs win.

I ran [check.py](check.py) on both archives under the [frozen protocol](SPECIFICATION.md). I solved each half-lazy transport problem as a rectangular linear program and verified integer primal feasibility, dual feasibility and equality of costs after clearing denominators. The maximum scalar discrepancy was below 5e-16. I checked archived energies at the original parameters before reweighting, then directly evaluated 30,648 pairs per model. All 36 records, including every minimizing pair and distance, and the pooled totals agree with [results.json](results.json).

The margin is the best separated energy minus the best adjacent energy. The restricted and unrestricted pools agree at each size.

| Vertices | Restricted / total | Point margin | Neighbor margin |
|---|---:|---:|---:|
| 36 | 7 / 20 | −5/4 | +17/20 |
| 48 | 4 / 16 | 0 | −21/20 |

At 36 vertices the point energies for b/0 and c/3 are −471.25 and −472.50. The new energies are −474.35 and −473.50. Yet on c/3 alone the separated pair still wins by 21/20. At 48 vertices on b/5, pairs (21,43) and (37,43) at distances six and seven both reach −25021/40. Adjacent pairs (2,43) and (12,43) reach only −24979/40. Across the 36 graphs the neighbor model gives 23 strict adjacent wins, two ties and 11 losses, compared with 20, two and 14 for the point model.

The periodic square grid ties everywhere. On the six-cycle a synthetic unit field at opposite vertices selects that pair uniquely under point coupling. With coefficient two the effective field sums three consecutive values. Opposite effective values therefore always sum to the entire raw field, making a strict opposite optimum impossible. The unit example ties all 15 pairs after smoothing.

On fixed geometry the occupation energy is additive. These selected terminal states establish neither a direct pair force nor an equilibrium frequency. Any claim about coevolution needs fresh dynamics with separate controls.
