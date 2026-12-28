# Size of the largest exact sheet

[Protocol](SPECIFICATION.md) frozen at 35d018c. This argument uses the connected square-quotient classification and symmetry orders in A01 (658b5f2) and the ground sector of Theorem 18 (63f1681). It does not assume the connected weights converge pointwise.

## Statement

Give equal weight to all labelled zero-gap graph-spin states on $N=2m$ vertices, including disconnected states. Let $L_m$ be the largest component size divided by two. Put
$$
 A=\tfrac58\zeta(2)-\tfrac14\left(\sum_{p=1}^4p^{-2}+\sum_{p=1}^2p^{-2}\right),
 \qquad t=\sqrt{A/m}.
$$
Then $P(tL_m-\log(A/t)\le x)\to\exp(-e^{-x})$ for each fixed real x. Thus the largest component occupies a vanishing fraction in probability. Its size in vertices has leading scale $2\sqrt{m/A}\log\sqrt{Am}$. This assertion concerns the exact sector as m grows, with no simulation clock.

## 1. The connected mass

Write $b_j$ for the number of connected labelled zero-gap states on $2j$ vertices divided by $(2j)!$. Each graph class contributes $2/|\mathrm{Aut}|$ because a connected bipartite graph has two proper spin assignments. No component has odd size by degree balance. Using A01's checkerboard coordinates, define $T_j$ as the number of index j sublattices of the integer plane with no nonzero vector of max norm ≤2. Then
$$
 b_j=\frac{T_j}{8j}
 +\sum_{p\mid j,\ p\ge5,\ j/p\ge3}\frac{1}{4p}
 +\sum_{d\mid j,\ d\ge3,\ j/d\ge3}\frac{1}{4d}.
$$
Indeed, the checkerboard basis $(1,1),(1,-1)$ doubles the max norm to give edge length. In the torus count an orbit of lattices under the eight signed symmetries contributes one term per lattice by orbit-stabilizer, with $2j$ translations per graph and the spin factor two. For axial Klein bottles the transverse period q is even, $pq=2j$, the single admissible offset parity equals p modulo two and the systole is $\min(q,p+(p\bmod2))$. The automorphism order is $8p$. For diagonal Klein bottles the longitudinal parameter is $2d$, the transverse parameter $j/d$ and the systole is $\min(2d,2j/d)$, with automorphism order $8d$. These conditions exclude loops, repeated neighbors and extra squares.

All index j sublattices have triangular generators $(a,0),(b,c)$ with $ac=j,0\le b<a$, giving $\sigma_1(j)$ choices. The number excluded is uniformly bounded. For each of the 24 forbidden vectors an integer change of basis carries it to $(g,0)$ where g is the coordinate gcd, at most two. A containing lattice in that basis requires $a\mid g$, giving at most three choices. Consequently $b_j\ge1/16$ for $j\ge144$, since $\sigma_1(j)\ge j$. This lower bound prevents hidden periodicity.

Summing the divisor terms by exchanging the two sums gives
$$
 B(y)=\sum_{j\le y} b_j=Ay+O(\log(2+y)).
$$
In detail, $\sigma_1(j)/j=\sum_{d\mid j}1/d$. Each divisor sum over j involves $\lfloor y/d\rfloor$ with an error at most two more when removing quotients 1 and 2. Weighted rounding errors and the excluded torus terms cost $O(\log(2+y))$. Extending the reciprocal-square sums to infinity costs $O(1)$. This proves the stated mean and $A>0$.

## 2. Conditioning the assembly

For component counts $r_j$ summing to total size $\sum j r_j=m$, the labelled state count is
$$
 (2m)!\prod_j b_j^{r_j}/r_j!.
$$
The unordered label partition cancels the component factorials and accounts for repeated sizes. Let $Z_j$ be independent Poisson variables of means $\lambda_j=b_j e^{-tj}$. Given $S=\sum jZ_j=m$, their law is exactly that of the component counts, since the tilt contributes the common factor $e^{-tm}$. All sums converge at positive t.

Let $h=\lfloor(\log(A/t)+x)/t\rfloor$, $S_h=\sum_{j\le h}jZ_j$. By independence,
$$
 P(L_m\le h)=\exp(-\sum_{j>h}\lambda_j)\frac{P(S_h=m)}{P(S=m)}.
$$
We show the exponential converges to the stated law and the ratio tends to one.

## 3. Sizes and the truncation error

Partial summation against B gives, for fixed $r=1,2,3$,
$$
 \sum_{j\ge1}j^r\lambda_j=A r!t^{-r-1}+O(t^{-r}\log(1/t)).
$$
The leading term integrates against $A\,dy$. The error is bounded by the integral of $\log(2+y)$ times the absolute derivative of $y^r e^{-ty}$, then scale $u=ty$. For the tail with r=0 the main integral is $A e^{-th}/t\to e^{-x}$. The error is $O(e^{-th}\log(2+h+1/t))=o(1)$ from the boundary and the integral of $t e^{-ty}\log(2+y)$ over $y>h$. For r=1,2 the tail is $O(t^{-r}\log^r(1/t))$. To see this, on each interval of length $1/t$ after h the B increment is $O(1/t+\log(2+h+(\ell+1)/t))$ for interval index $\ell\ge0$. Multiply by the right endpoint to power r and the exponential at the left endpoint and sum the geometrically decreasing bounds.

For either $Y=S$ or $S_h$, put $\mu=EY$, $\sigma^2=\mathrm{Var}(Y)$. Thus $\sigma^2\sim2A t^{-3}$, $\mu=m+O(t^{-1}\log(1/t))$ and $(m-\mu)/\sigma\to0$. Equality of mean scales alone would not justify conditioning.

## 4. Local probability at m

In Fourier inversion on $[-\pi,\pi]$, the integrand for $P(Y=m)$ is
$$
 \exp\left(\sum_{j\ \mathrm{included}}\lambda_j(e^{ij\theta}-1)-im\theta\right).
$$
For fixed real u at $\theta=u/\sigma$, the linear term vanishes in the limit, the quadratic term is $-u^2/2$, and the absolute remainder is at most $|u|^3\sum j^3\lambda_j/(6\sigma^3)=O_u(t^{1/2})$.

Both sums include $144\le j\le M=\lfloor1/t\rfloor$ eventually, with $\lambda_j\ge1/(16e)$. Thus the modulus is bounded by $\exp(-c\sum_{144\le j\le M}(1-\cos j\theta))$ for an absolute c>0. For $|\theta|\le10/M$, restrict to $M/20\le j\le M/10$. The sum is at least $c' M^3\theta^2$ by the quadratic bound for $|j\theta|\le1$. This gives an integrable Gaussian bound after scaling, on a u-window growing to infinity. For $10/M<|\theta|\le\pi$, the modulus of the geometric sum of exponentials from 144 to M is at most $\pi/|\theta|<\pi M/10$. Hence the cosine deficit is at least a positive multiple of M for large M. The outer integral is exponentially small even after multiplying by σ. Inversion and dominated convergence give
$$
 P(Y=m)\sim 1/(\sqrt{2\pi}\sigma)
$$
in both cases. Their ratio tends to one. This proves the limit and the absence of a component carrying a fixed positive fraction. No conclusion follows for a positive temperature held fixed or a metastable annealed state.
