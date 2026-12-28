# Can three differences return to one?

Separate post-hoc check specified in [CURRENT_STATEMENT.md](CURRENT_STATEMENT.md)
at 5cec7e6 after the A04 primary archive. [Observed strata](currents.csv)
are raw counts, with no new statistical gate. Each growth map is counted
separately. Paired entries share probes and cannot be treated as independent.

## Lower bound [DERIVED]

On each unoriented circuit c, assign unit vector $e_c$ to ports in one
directed singleton orbit and $-e_c$ to ports in its reverse. Write $w_i$
for these vectors. In the alternating incidence graph of A02, both a local
matched step and an edge exchange reverse the sign on the same axis.
One free tick therefore preserves the vector. A head-on event substitutes
one occupied matched pair for another. Both sums are zero, even when the
two axes coincide at a self-intersection. Thus $J(x)=\sum_i x_i w_i$
and mass $M(x)=\sum_i x_i$ are conserved under a full tick, and also
under its inverse by bijectivity.

For a pair of trajectories on the **same growth map** at any tick t,

$$
d_H(x_t,y_t) \ge
\max\{|M(x_0)-M(y_0)|,\ \|J(x_0)-J(y_0)\|_1\}.
$$

Each differing bit contributes one in absolute value to the scalar sum
and one in L1 norm to the vector sum. The two triangle inequalities give
the result. Directions may be relabelled or reversed without changing
the bound. Recompute the axes when changing the growth map.

F has mass gap one, and its two cross changes contribute opposite vectors,
so its current norm is one. Equivalently, both gaps come from its one-bit
predecessor. X can have three changes of the same sign, forcing mass gap
three. Otherwise the two cross changes can have opposite signs. Their
signed contributions then add to two units on their axis, which the
remaining change can reinforce, partially cancel or leave on another
axis. This gives a second obstruction to distance one.

## Counts [OBSERVED]

| Probe | Absolute mass gap | Current norm | Trials | Ever at one | Ended at one |
|---|---:|---:|---:|---:|---:|
|F|1|1|83,712|29|7|
|X|3|1|61,930|0|0|
|X|1|3|12,167|0|0|
|X|1|1|9,615|4|3|

For X the mass check leaves 21,782 possible returns. Currents rule out
12,167 more. Only four of the remaining 9,615 reach distance one during
the observation window. For F both bounds permit every case, yet only
29 reach one. Recombination here means reaching **one**, since mass
conservation prevents equality. This small count says little about
partial reductions in distance or behavior beyond the horizon.

The [archive checker](currents.py) reconstructs the original backgrounds,
checks all reference mass shifts and signed gaps and tests every observed
endpoint and return flag. [Tests](test_currents.py) independently color the
port graph and trace both directions for the first block of every class.
Independent review reconstructed directed orbits and reproduced all 192
populated bins. No violations were found.
