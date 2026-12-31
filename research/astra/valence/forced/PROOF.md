# Optimality with one specified extra link

Aleksandr Safronov, in collaboration with AI

**Proposition.** In the [uniform route setting](../lift/PROOF.md), for every even side $L\ge6$ and every one of the 56 starts, the least possible peak is $2687/36$. The only core edge that may be toggled is the edge joining $a=(0,1)$ and $b=(1,1)$. Edges incident to 0 can change freely subject to the same support condition. Only spin 0 may reverse.

**Proof.** The [uniform construction](../lift/PROOF.md) gives the upper bound. Any path to the target has a reversal at 0. Use the higher endpoint energy at the first one. If its degree and sign cost W exceeds 72, it is at least 76 since $\sum_i(d_i-4)^2$ is even. By the [single-flip inequality](../flip/PROOF.md) the only remaining case is equality at 72. At equality 0 has one positive and one negative neighbor, and the other positive vertices have degree at least three, the other negative vertices degree at least four.

If the core edge is present at the flip, the fixed-core **endpoint** calculation gives a lower bound of $751/10$ for [side six](../star/PROOF.md) and $13559/180$ for [every larger even side](../grids/PROOF.md). We use the comparison of reversal pairs in those calculations. The path before the flip need not have kept the core intact. Both values exceed $2687/36$.

If the edge is absent, discard site 0 temporarily. The positive vertex a originally had four neighbors, but now lacks 0 and b. Its degree is two. The negative vertex b did not originally touch 0. Its degree has fallen to three. Each therefore needs a link to 0. These two requirements fill both places. The reversal graph is forced and is exactly the one at moves four and five of the [recorded suffix](../paired/REPORT.md), lifted to side L. Its energy is $2687/36$ by the local comparison for $L\ge8$ and by direct evaluation for six. This completes the lower bound. $\square$

**Scope.** The choice of extra link is essential to this argument. If we instead delete the edge from (1,2) to b, the former has degree three in the core. It does not have to reconnect to 0. In fact the four original neighbors of 0 and (1,2) are now all eligible positive partners for b at W equal to 72. The degree argument does not price those five graphs or determine an unrestricted optimum.
