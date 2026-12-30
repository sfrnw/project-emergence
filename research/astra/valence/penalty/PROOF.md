# Connectivity under an imposed component penalty

[Scope](SPECIFICATION.md) frozen at eb66c6f. Assume the connected classification and automorphism orders of A01 (658b5f2), as used in [the connected mass derivation](../giant/PROOF.md#1-the-connected-mass). Use only the labelled exact sector of Theorem 18 (63f1681). All logs are natural.

## Claim

On $N=2m$ vertices, weight each graph and its proper spin assignment by $e^{-s_m(r-1)}$ for r components. Take $s_m\ge0$, $x_m=m e^{-s_m}$ and write $P_m$ for connectivity probability. Define
$$
 A=\frac58\zeta(2)-\frac14\left(\sum_{d=1}^4d^{-2}+\sum_{d=1}^2d^{-2}\right),
 \qquad F(x)=\sum_{r\ge2}\frac{A^r x^{r-1}}{r!(r-1)!}.
$$
With $b_m$ the connected mass divided by $(2m)!$, along **any** sequence of sizes tending to infinity,
$$
 P_m\to1\iff F(x_m)/b_m\to0,\qquad
 P_m\to0\iff F(x_m)/b_m\to\infty .
$$
For an eventually nondecreasing $s_m$ and convergence over **all** large integers m, $P_m\to1$ iff $s_m-\log N\to+\infty$. Without monotonicity only sufficiency holds in this simpler statement. For every fixed $x_m=x>0$ (eventually), $P_m$ has no limit over all m.

## 1. Arithmetic control

Write $T_j$ for admissible index j sublattices in the checkerboard basis. The connected formula, including two spin choices per connected graph, is
$$
 b_j=\frac{T_j}{8j}+
 \sum_{d\mid j,\ j/d\ge3}\frac{\mathbf1_{d\ge5}+\mathbf1_{d\ge3}}{4d},
 \qquad 0\le \sigma_1(j)-T_j\le72 .
$$
Here $\sigma_a(j)=\sum_{d\mid j}d^a$. The exclusion bound follows by counting the sublattices containing one of 24 forbidden vectors with gcd at most two, at most three sublattices per vector. Thus $b_j\ge1/16$ for $j\ge144$ and $0\le b_j\le(5/8)\sigma_{-1}(j)\le(5/8)(1+\log j)$. For $B(y)=\sum_{j\le y} b_j$ and real $y\ge1$,
$$
 |B(y)-Ay|\le16(1+\log y),\qquad \sum_{j\le y} b_j^2\le2y .
$$
For the first bound interchange divisors and multiples. Rounding costs at most one per d in the torus count and at most three in each remaining count because quotients 1 and 2 are omitted. Together with the exclusions this costs at most $(1/8+6/4+9)(1+\log y)$. Extending the main sums costs at most $(5/8)y\sum_{d>y}d^{-2}\le5/4$. For the second, count common multiples of d and e and put $g=\gcd(d,e)$. Dropping coprimality of $d/g,e/g$ gives
$$
 \sum_{j\le y} b_j^2
 \le (5/8)^2 y\sum_{d,e\ge1}\frac{\gcd(d,e)}{d^2e^2}
 \le (5/8)^2 y\,\zeta(3)\zeta(2)^2 <2y .
$$
For the r-fold additive convolution $f_r=b^{*r}$, extended by zero to nonpositive integers, Cauchy-Schwarz and the terms with both indices at least 144 now give
$$
 (\ell-287)_+/256\le f_2(\ell)\le2\ell_+ .
$$

## 2. Comparing the disconnected mass

Fix m, put $x=x_m$ and keep $\epsilon=x/m$ fixed in every subproblem. The normalized disconnected mass and odds are
$$
 D_m=\sum_{r\ge2}\frac{\epsilon^{r-1}}{r!} f_r(m),
 \qquad \frac{1-P_m}{P_m}=\frac{D_m}{b_m}.
$$
The multinomial assignment of labels cancels the component factorials after normalization by $(2m)!$. Every partition of the labels into r nonempty sets has exactly $r!$ orders even for equal sizes.

We show $cF(x)\le D_m\le CF(x)$ with positive absolute constants for all sufficiently large m and $0<x\le\log^2 m$. This is a comparison, with no assertion of relative error tending to zero.

Define $Q(u)=\min\{j:B(j)\ge Au\}$ for $u>0$. The interval mapped to j has length $b_j/A$. There exists $H=O(\log m)$ such that $|Q(u)-u|\le H$ whenever $u\le m$ **or** $Q(u)\le m$. Indeed in the first case $Q(u)\le2m$ eventually by the mean bound and in either case use $B(j-1)\le Au\le B(j)$ at $j=Q(u)$, with $B(0)=0$.

For $k=r-2$ integrate $A^k f_2(m-\sum_i Q(u_i))$ over the positive k-dimensional orthant to obtain $f_r(m)$. For the upper bound a nonzero integrand implies each $Q(u_i)\le m$. For the lower bound restrict to $\sum u_i\le m-287-kH$ where every $u_i\le m$. Integrating the two linear positive parts over their simplices yields
$$
 \frac{A^k(m-287-kH)_+^{k+1}}{256(k+1)!}
 \le f_r(m)\le
 \frac{2A^k(m+kH)^{k+1}}{(k+1)!}.
$$
For k zero use the two-component bound directly. For $r\le R=\lceil\log^4 m\rceil$ both shifted powers divided by $m^{k+1}$ equal $1+o(1)$ uniformly, since $(R+1)(287+RH)/m\to0$. Consequently the r-th term of $D_m$ is between fixed positive multiples of the corresponding term of F. The constant factors before the shift errors are $1/(256A^2)$ and $2/A^2$.

For $r>R$, simply bound $f_r(m)\le2m B(m)^{r-2}$ and use $B(m)\le Km$ for a fixed $K\ge1$. Divided by x the tail of $D_m$ is at most $\sum_{r>R}2(K\log^2 m)^{r-2}/r!=o(1)$. The ratio of successive majorants tends uniformly to zero and the first goes to zero by $r!\ge(r/e)^r$. The same majorant works for $F(x)/x$ since $0<A<1$. As $F(x)\ge A^2x/2$, the tails preserve the comparison even for tiny x.

When $x>\log^2 m$, the r=2 term alone gives $D_m\ge x(m-287)/(512m)$. Both ratios $D_m/b_m$ and $F(x)/b_m$ then diverge uniformly by the logarithmic upper bound on $b_m$. Splitting an arbitrary sequence between these two ranges proves both equivalences.

## 3. Sharpness and counterexamples

* If $s_m-\log N\to+\infty$, then $x_m\to0$. Use $F(x)\sim A^2x/2$ at zero and the lower bound on $b_m$. In particular $s_m=\log N+\log\log N$ works and eventually falls below $\log N+2\log\log N+C$ for **every** fixed C. The sufficient implication of Theorem 18 part 4 survives. The necessity suggested in its final physical interpretation fails.
* Conversely suppose $s_m$ is eventually nondecreasing and $x_m\ge\delta>0$ infinitely often. For every such large m, $x_j\ge\delta/2$ throughout $\lceil m/2\rceil\le j\le m$. Since $B(m)\le Km$, some such j has $b_j\le2K$. Along these j the disconnected odds are bounded away from zero by the two-component term. This contradicts convergence to one over all sizes.
* Along $m=k!$, $b_m\ge(\sum_{d\le k}1/d-72/m)/8\to\infty$. Along primes $b_m\to1/8$ since only the torus term remains. At any fixed positive x the disconnected mass is bounded above and bounded away from zero. Thus $\limsup P_m=1$ and $0<\liminf P_m<1$. No prime-subsequence limit is needed or claimed.
* Choose $x_m=1$ at factorial sizes and $x_m=1/m$ elsewhere. Then $P_m\to1$ over all sizes but $s_m-\log N$ stays at $-\log2$ on the factorial subsequence. This rules out unrestricted necessity of the simpler threshold. Conversely, $s_m\le(1-\delta)\log N$ eventually for fixed $0<\delta<1$ forces $P_m\to0$.

These statements condition on zero gap before taking large size. They do not address the weight of this sector in a thermal ensemble, the kinetics of reaching it or the origin of the global penalty.
