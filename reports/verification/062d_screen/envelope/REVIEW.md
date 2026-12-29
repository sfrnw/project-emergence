# Independent coefficient review

**E1 and E2 both fail.** At fixed coupling 21/5, a neighbor multiplier of 6 strictly favors adjacency in both pooled comparisons at both sizes. At 36 vertices the separated minimum exceeds the adjacent minimum by 15/8 in the restricted set and 87/20 in the full set. At 48 vertices the margin is 21/20 in either set.

| Collection | Strict contact | Equal minima |
|---|---|---|
| 36 vertices, restricted or full | (25/21, ∞) | 25/21 |
| 48 vertices, restricted or b/5 alone | (4, ∞) | 0, 4 |
| 48 vertices, full | (4, 1471/140) | 0, 4, 1471/140 |

Thus simultaneous strict preference holds on **(4, ∞)** under restriction and **(4, 1471/140)** without it. Past the upper endpoint the unrestricted 48-vertex pool favors separation. A larger multiplier can reverse the result.

[Independent code](check.py) uses the [transport LP](../check.py) and computes each affine line's feasible interval by intersecting the inequalities against all competing slopes. This retains isolated ties. I used exact fractions for the two classes separately and for their union, then tested the uncompressed pair lists at every breakpoint, inside each interval and on the final ray, including a check of the asymptotic slopes. The crossing and all-tied controls passed. At multiplier 2 the ten class minima matched the earlier enumeration.

The sets contain selected terminal graphs and their fixed spin assignments. A pooled preference can be decided by a single graph. These intervals give no probability of reaching that graph in a fresh simulation, and no implication of a two-particle force.
