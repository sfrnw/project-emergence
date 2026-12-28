# Why fixing the mean degree does not buy a sheet

Candidate derivations under the [frozen scope](SPECIFICATION.md), commit 1ca24e5. No stage credit.

Write M=n(n−1)/2, m=|E|, d=2m/n and L=log n. The graph is connected and simple. The energy is
$$
H=-J\sum_{uv\in E}s_us_v+\lambda\sum_i(d_i-4)^2+
\gamma\sum_{uv\in E}(1-W_1(\mu_u,\mu_v))^2+
\eta\sum_{u<v}(c_{uv}-2)_+^2 .
$$
Here $c_{uv}$ counts common neighbors and $\mu_v$ puts half its mass on v and the rest uniformly on its neighbors. The transport cost uses graph distance. The triangle inequality via the two vertex point masses gives $0\le W_1\le 1/2+1+1/2=2$. Thus each curvature term before multiplying by γ is at most one. Every spin contribution is bounded in absolute value by $|J|m$ in total.

## 1. Degree in the model with fluctuating edge count

For fixed coefficients as specified, $0<b\le\beta=o(L)$ and $a=L/(4\beta\lambda)$,
$$
\log Z=(1+o(1))\frac{nL^2}{16\beta\lambda},\qquad
\frac1n\sum_i(d_i/a-1)^2\longrightarrow 0
$$
in Gibbs probability. In particular $d/a\to 1$ and the fraction at degree four tends to zero. This statement concerns the limit with a diverging a. It gives no estimate of the crossover size.

**Lower count used twice.** Draw a uniform ordered spanning path on the labels, add t=m−n+1 edges uniformly without replacement from the B=M−n+1 remaining pairs, and take independent fair spins. Each graph arises from at most $n\prod_i d_i\le n d^n$ ordered paths. Record the start and a successor neighbor at every nonterminal vertex, filling the last entry by a fixed neighbor. This encoding recovers a path by taking n−1 steps. For each path the remaining chords are determined. Jensen's inequality therefore gives
$$
 Z_m\ge \frac{2^n n!\binom Bt}{n d^n}\exp(-\beta\,\mathbb E H)
$$
for the contribution at m. The expectation uses this path construction, not a uniform connected graph.

The spin mean is zero. Given the path, the extra degree at i is hypergeometric with mean $(n-1-b_i)t/B$ and variance at most that mean, where $b_i$ is its path degree. The sum of the variances is at most 2t. The conditional mean degrees differ from d by $(1-t/B)(b_i-2+2/n)$. Their squared deviations sum to at most 2. Hence
$$
\mathbb E\sum_i(d_i-4)^2\le n(d-4)^2+2t+2.
$$

For n≥6 the congestion sum is bounded by the number of copies of $K_{2,3}$ counted by their side of size two and a triple of common neighbors, since $(x-2)_+^2\le\binom{x}{3}$ for integers x≥0 (check 3,4 then use successive differences). A prescribed subset of j of its six edges can lie on the spanning path only if it is a linear forest. Contracting components gives probability at most $2^j/(n)_j$, with falling factorial notation. Conditional on the exact subset used, the other edges must be chords, of probability at most $(t/B)^{6-j}$. Summing over subsets bounds the expected congestion by
$$
 U=\binom n2\binom{n-2}3(2/(n-5)+t/B)^6.
$$
This is $O((1+d)^6/n)$ for the sizes in the limit. The crude bound U can be large at small n.

Take m nearest to na/2. Then $d=a+O(1/n)$, $a\to\infty$ and $a=O(L)$. Using $\binom Bt\ge(B/t)^t$ and $\log(n!)\ge nL-n$, the log count after dividing by the path multiplicity is at least $mL-O(nd\log(2d)+nL)$. The expected energy is at most $\lambda nd^2+O(nd)+\eta U$. All errors after weighting are $o(nL^2/\beta)$. Optimizing at this d gives the claimed leading lower bound.

**Upper count and tail.** For connected graphs $m\ge n-1$, so $\log\binom Mm\le m\log(eM/m)\le m(L+1)$. Write $V=n^{-1}\sum_i(d_i-d)^2$. After including all spin choices the log weight for a fixed m and a lower bound v on V is at most
$$
 n\log2+n\{(L+1+\beta|J|)d/2-\beta\lambda[(d-4)^2+v]\}.
$$
Completing the square centers at $a'=4+(L+1+\beta|J|)/(4\beta\lambda)=a+O(1)$. The peak at v=0 is $nL^2/(16\beta\lambda)+o(nL^2/\beta)$ including spin entropy. The loss is $n\beta\lambda[(d-a')^2+v]$. On $(d-a)^2+V\ge\epsilon a^2$, take $v=\max(0,\epsilon a^2-(d-a)^2)$. The bracket is at least $\epsilon a^2/4$ eventually by the triangle inequality. Summing over at most M+1 edge counts preserves exponential suppression. This proves both conclusions.

## 2. Short cycles even after arbitrarily reweighting edge count

For fixed D,k and ρ>0 condition on any feasible $m\le Dn/2$. Let F require at least $r=\lceil\rho n\rceil$ vertex-disjoint simple cycles of lengths 3 to k. Then uniformly
$$
\log P(F\mid m)\le -\rho n\log n + O(n+\beta n).
$$
This bound works also at β=0. For a sequence β=o(log n), any edge-count tilt, including hard selection, gives the same bound on the joint event F and $d\le D$ by averaging conditional probabilities. If the count is unbounded, this does not bound F alone.

Indeed the spanning-path estimate gives $\log Z_m\ge mL-O(n+\beta n)$ uniformly since $0\le t=O(n)$, with the binomial factor one for t=0. For a list of r lengths totaling s≤min(n,m), assign vertices in at most $n^s$ ways. Summing over lists and dividing by r! is valid because each unordered packed collection has r! orders in the sum. There are at most $k^r$ lists. Remaining edges can be chosen in at most $\binom M{m-s}$ ways. Its log is at most $(m-s)L+O(n)$ uniformly, including m=s, by boundedness of $x\log(1/x)$ for bounded x≥0. Including spins and the maximum Boltzmann factor $e^{\beta|J|m}$ gives the claim.

On a four-regular graph with every edge in exactly two squares there are n squares and four through each vertex. Choosing one deletes at most $1+4(4-1)=13$ candidates including itself. So at least $\lceil n/13\rceil$ disjoint squares are available. The conditional conclusion applies even to the **spin-blind** sheet event. This rules out a typical equilibrium sheet at fixed positive temperature under any weight depending only on edge count in addition to the stated energy. It does not rule out hubs sharing many cycles, rare optimizers, kinetic first hits or an ordered phase when β grows sufficiently fast.

## 3. Finite square certificate

For n divisible by four, n≥8, m=2n and $r=\lceil n/13\rceil$, write $q=m-4r$. Here $F_\square$ requires r disjoint four-cycles. Triangles do not count. A count upper bound for graphs with this packing is
$$
 A=\frac{(n)_{4r}}{8^r r!}\binom{M-4r}q
 \le A_*=\frac{n^{4r}}{8^r(r/e)^r}(eM/q)^q .
$$
Eight traversals encode each undirected square. Set $E_*=\lambda(2t+2)+\gamma m+\eta U$. Cancelling the fair-spin count gives
$$
 P(F_\square\mid m)\le \min(1,e^{nB_*}),\qquad
 nB_*=\log A_*+\log(n4^n)-n\log(n/e)-t\log(B/t)+\beta(|J|m+E_*).
$$
For the specified parameters $B_*/L\to-1/13$ at fixed β. The code reports the unclipped log upper bound per vertex. A positive entry supplies only the trivial bound one. Numerical displays are rounded. The inequality above is analytic.
