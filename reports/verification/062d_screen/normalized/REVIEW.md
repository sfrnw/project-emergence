# Independent fixed-weight comparison

**N1 and N2 hold for these stored graphs.** With total weight 19/4 no mixing fraction strictly favors contact at both sizes. With total weight 63/5 the common interval is (4/5, 1). The full and restricted collections give the same preference sets.

| Weight | Vertices | Strict contact | Equal minima |
|---|---:|---|---|
| 19/4 | 36 | Empty | 4/5 |
| 63/5 | 36 | (25/63, 1] | 25/63 |
| Either | 48 | (4/5, 1) | 0, 4/5, 1 |

At 36 vertices and weight 19/4, the isolated tie at 4/5 has separation on **both** sides. Testing only for sign changes would miss it. At 48 vertices pure neighbor averaging gives a tie.

| Neighbor fraction | Contact | Tied | Separated |
|---|---:|---:|---:|
| 0 | 20 | 2 | 14 |
| 2/3 | 23 | 2 | 11 |
| 6/7 | 28 | 3 | 5 |
| 1 | 20 | 13 | 3 |

On each fixed graph the separated minimum minus the adjacent minimum equals the positive weight times the difference between the two maximal field sums, adjacent first. This proves sign invariance for every positive weight. When pooling, the minimizing graphs can differ and the bulk terms survive. At 6/7 the margins at 36 and 48 vertices change from −19/112 and +19/112 to +11/20 and +9/20 as weight increases from 19/4 to 63/5. The individual counts stay unchanged. These selected terminal states provide no equilibrium frequencies.

[Independent code](check.py) recomputed curvatures by certified transport LPs and intersected rational line inequalities separately for each pair class and their union. Direct enumeration using integers checked every breakpoint, endpoint and interval interior witness. The point and neighborhood controls matched the earlier minima on all 36 graphs. At weight 147/5 and fraction 6/7 the full margins were 87/20 and 21/20, and the restricted margins were 15/8 and 21/20, as in the earlier scan.
