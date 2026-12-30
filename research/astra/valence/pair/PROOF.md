# Extremal two-component masses

[Protocol](SPECIFICATION.md) frozen at 4dd9d0b. Assume the connected classification and symmetry orders used in [A01 and the largest-sheet derivation](../giant/PROOF.md#1-the-connected-mass). This is an additive convolution of two positive half-sizes. It includes the two proper spin assignments of each connected labelled graph.

## Claim

Put $c_d=(1+2\mathbf1_{d\ge3}+2\mathbf1_{d\ge5})/8$, $a=5/8$, and
$$
 A=\sum_{d\ge1}c_d/d^2,\qquad
 C_g=\sum_{\substack{u,v\ge1\\\gcd(u,v)=1}}\frac{c_{gu}c_{gv}}{u^2v^2},
 \qquad S(m)=\sum_{g\mid m} C_g/g^3.
$$
All $C_g$ are positive and bounded by $a^2\zeta(2)^2$. For $U_m=m^{-1}\sum_{j=1}^{m-1}b_jb_{m-j}$ and every integer $m\ge1$,
$$
 |U_m-S(m)|\le 16(1+\log m)^2/m.
$$
Consequently
$$
 \liminf_m U_m=\lim_{p\ \mathrm{prime},\,p\to\infty} U_p=C_1
 \quad <\quad A^2 \quad <\quad
 \sum_{g\ge1} C_g/g^3=\lim_{k\to\infty} U_{k!}=\limsup_m U_m .
$$
For $N=2m$ and penalty exponent $\log m$ per extra component, the exact two-component contribution after dividing by $N!$ is $U_m/2$. Indeed the choice of labels cancels the component factorials, the weight is $1/m$ and the two orders describe the same partition even for equal sizes. This is a mass before probability normalization.

## Divisor approximation and finite error

From the inherited formula,
$$
 b_j=T_j/(8j)+\sum_{d\mid j,\ j/d\ge3}(c_d-1/8)/d,
 \qquad 0\le \sigma_1(j)-T_j\le72 .
$$
Here $T_j$ counts index j sublattices with no short vector in checkerboard coordinates and $\sigma_1(j)=\sum_{d\mid j}d$. Let $w_j=\sum_{d\mid j}c_d/d$. The excluded lattices and omitted quotients 1 and 2 give
$$
 0\le w_j-b_j\le 9/j+(1+2)/(2j)=21/(2j).
$$
For $1\le j\le m$, $w_j\le aL$ with $L=1+\log m$. Replacing both factors by w therefore changes $U_m$ by at most $21aL^2/m$ by telescoping the products and summing reciprocals.

For $d,e\le m$ count integers $1\le j<m$ with $d\mid j$ and $e\mid m-j$. Write $g=\gcd(d,e)$. There are none unless $g\mid m$. Otherwise the solutions form one residue class modulo $de/g$, since dividing by g leaves coprime moduli in the equation for $j/d$. Its count differs from $mg/(de)$ by at most one. For clarity, include zero first on $[0,m)$, then remove it only for the zero class whose count was rounded upward or exact. After multiplying by $c_dc_e/(mde)$ and summing, rounding costs at most $a^2L^2/m$.

Extend the resulting density sum to all d and e. Its omitted part is at most
$$
 2a^2\sum_{d>m}\frac1{d^2}\sum_{e\le d}\frac1e
 \le 2a^2\int_m^\infty \frac{1+\log t}{t^2}\,dt
 =2a^2(2+\log m)/m ,
$$
using symmetry and $g\le e$ in the indicated triangle. Group the extended sum by $d=gu,e=gv$ to obtain $S(m)$. The total error is bounded as claimed since $2+\log m\le 2L^2$ and $21a+5a^2<16$.

## Extremes and the smooth null

For primes the only terms are $C_1$ and $C_p/p^3$. For factorial sizes each fixed g eventually contributes and convergence follows by the summable bound. Every m includes the g=1 term and at most the full sum. This proves both extrema because the finite error vanishes. Grouping the product defining $A^2$ by the same gcd yields
$$
 A^2=\sum_{g\ge1}C_g/g^4 .
$$
Both inequalities are strict already from g=2. In fact $A^2$ is the Cesàro mean of $U_m$ since the mean of $\mathbf1_{g\mid m}$ tends to $1/g$ and the weights are summable. Replacing the connected input by its mean loses arithmetic information even when the denominator $b_m$ is absent.

## Evaluating the constants

Let $B_g=\sum_{u\ge1}c_{gu}/u^2$. Separating the gcd of the two indices gives $B_g^2=\sum_{h\ge1}C_{gh}/h^4$. For $g\ge5$ all $C_g$ equal $C_*=a^2\zeta(2)^2/\zeta(4)$. For $g=4,3,2,1$ in descending order use
$$
 B_g=a\zeta(2)-\sum_{u:\,gu<5}(a-c_{gu})/u^2,\qquad
 C_g=B_g^2-C_*(\zeta(4)-1)-\sum_{2\le h\le4/g}(C_{gh}-C_*)/h^4 .
$$
The upper limit is $C_*\zeta(3)+\sum_{g=1}^4(C_g-C_*)/g^3$ and the null is $B_1^2$. [Rational interval evaluation](pair_check.py) encloses the finite zeta sums by rounding each term outward and the remaining tails by the integrals starting at the cutoff plus one and at the cutoff. The independent square truncation in the tests instead sums over d,e directly, with the same triangular tail bound as above. No asymptotic equality for the full disconnected sector follows here.
