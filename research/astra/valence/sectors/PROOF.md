# An energy gap does not fix a sector probability

[Scope](SPECIFICATION.md) frozen at 8b99f11. Use Theorem 25, parts 2 and 3, at 7d4a951. We test two possible quantitative readings of the suppression sentence in part 3 item 3. Neither inequality is stated in its Lean energy lemma. All graphs below are connected, simple and labelled.

## Conclusion

Take $N=2n$, $\alpha=1$, $|J|=7$, $\gamma=\eta=0$ and the unscaled cold replica. For **every** $n\ge5$, at
$$
 \beta=\left(N(N+1)/2+1\right)\log 2
$$
both
$$
 \frac{Z_{+2}}{Z_0}>e^{-4\beta},
 \qquad
 \Pr(M=+2)>e^{-4\beta}
$$
hold. Here $Z_m$ sums over graphs and spins with signed magnetization m. These are strict counterexamples even without pooling the two signs. They also persist at some strictly positive $\gamma,\eta$ at each fixed N. They concern a missing multiplicity factor. Both probabilities and odds still vanish at low temperature for fixed N in the zero-geometry example.

## Equality cases

Write $E=H-N f(4)=H+8N$. Let F count frustrated edges. Direct expansion gives
$$
 E=\tfrac12\sum_v(d_v-4)^2+14F .
$$
This is a nonnegative integer since the sum of degrees is even. A zero requires a properly colored 4-regular graph, hence $M=0$. Such connected graphs exist for every $n\ge4$ by linking each positive index i to the negative indices $i,i+1,i+2,i+3$ modulo n. Let $D_0$ count these graph-spin states.

At $M=+2$ the two sides have sizes $n+1,n-1$. Any state with $E\le4$ is properly colored. Equality of the two degree sums yields
$$
 \sum_{v\in V_+}(4-d_v)+\sum_{v\in V_-}(d_v-4)=8.
$$
For each signed deviation t on the left, $t^2\ge t$, with equality precisely at 0 and 1. Thus the minimum possible E is at least 4. A state attains 4 exactly when it is properly colored, a positive vertices have degree 3, b negative vertices have degree 5, $a+b=8$, and all others have degree 4. Denote the number by $D_2$. Existence follows below and at $n=4$ from $K_{5,3}$.

## A many-to-few count for all sizes

In any state counted by $D_0$, choose a negative vertex v. Delete its four incident edges. The remainder on the other vertices is connected. Indeed in any component of the remainder with p positive and q negative vertices, the number of deleted edges incident on that component is $4p-4q$ by the bipartite degree sums. It must be positive by original connectivity. The total is four, allowing just one component.

Flip v to positive. Join v to any three or any four distinct remaining negative vertices. The resulting graph is simple, connected and properly colored. The four former neighbors now have degree 3. The new neighbors have degree 5 and v has degree 3 or 4 respectively. These give exactly eight unit deviations. There are $n\binom n4$ choices per input, by Pascal's identity.

Each output has at most five preimages including the choices. In the three-edge case, v is one of five positive vertices of degree 3. In the four-edge case, v must be a positive degree-4 vertex adjacent to **all four** degree-5 vertices, so at most five candidates by considering any one of them. The cases are distinguishable by the number of degree-5 vertices. Once v is identified, the old neighbors are precisely the four other degree-3 vertices on the positive side (all four if v has degree 4). This reconstructs the input and the choices uniquely. Consequently
$$
 D_2/D_0\ \ge\ n\binom n4/5 \ \ge\ 5\qquad(n\ge5).
$$
This is a lower bound of order $N^5$, without an assertion of the exact growth rate. At $n=4$ the two minimizing graphs for a prescribed spin partition are complete bipartite, giving $D_2/D_0=\binom85/\binom84=4/5$.

## Finite temperature with all excitations

Normalize weights by the common floor and put $q=e^{-\beta}$. There are at most $B=2^{N+\binom N2}$ graph-spin states even before connectivity is imposed. The full shifted partition function is in $[D_0,D_0+Bq]$ since every excitation costs at least one. The shifted positive sector is in $q^4[D_2,D_2+Bq]$ by the same integer-spacing argument. Thus
$$
 \frac{D_2}{D_0+Bq}
 \le \frac{\Pr(M=+2)}{q^4}
 \le \frac{Z_{+2}}{Z_0 q^4}
 \le \frac{D_2+Bq}{D_0}.
$$
At the displayed inverse temperature $Bq=1/2$. The lower bound exceeds one for $n\ge5$. At $n=4$ even the upper bound is below one. This proves both finite-temperature claims and the negative control. For fixed N both scaled quantities converge to $D_2/D_0$ as $\beta\to\infty$.

For each fixed counterexample the two strict inequalities survive in a neighborhood of the origin in the nonnegative $(\gamma,\eta)$ quadrant by continuity of finite sums with positive denominators and finite geometric penalties. This proves existence with both coefficients positive, without claiming a uniform neighborhood or giving a simulation regime. One can embed the cold marginal in a two-replica ladder by taking $T_0=1/\beta,\ T_1=2T_0,\ \lambda_0=1,\ \lambda_1=1/2$. Only the equilibrium marginal is used.

## Replacement statement

In the general Theorem 25 domain the gap bounds each individual weight relative to $e^{-\beta Nf(4)}$. If $D_0>0$ balanced states attain that floor and $L_m$ counts all states of signed magnetization m, summing gives
$$
 \Pr(M=m)\le Z_m/Z_0\le (L_m/D_0)\,e^{-2\beta\Delta |m|}.
$$
This may be loose. In the special case above the sharper two-sided bound shows why a coefficient of one fails even when the exponent is exact. No conclusion about equilibration time, empirical trapping or exchange performance follows.
