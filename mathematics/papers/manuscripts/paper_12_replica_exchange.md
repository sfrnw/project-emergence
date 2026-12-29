# Magnetization Bias in Replica Exchange on Finite Graphs

**Aleksandr Safronov** · *in collaboration with AI*

**Abstract.** We study replica exchange for an antiferromagnet whose graph can change. Scaling the spin interaction and the cost of incident edge pairs together gives a simple sufficient condition for a swap to transfer a balanced state to the more strongly coupled replica. The condition compares a degree defect with an energy excess. It holds independently of the size of any common geometric penalty. We prove that the local dynamics and the swaps preserve a product Gibbs law at fixed temperature. We also give a pair of graphs for which the swaps favor the imbalanced state.

## 1. A graph energy and its lower bound

Let $X=(G,s)$, where $G=(V,E)$ is a connected simple graph on $N$ labelled vertices and $s_v\in\{-1,1\}$. Write $d_v$ for the degree, $M=\sum_v s_v$ for the magnetization and $F$ for the number of edges with equal endpoint spins. Given $\alpha>0$ and $6\alpha<J<8\alpha$, put
$$W(X)=J\sum_{\{u,v\}\in E}s_us_v+\alpha\sum_{v\in V}\binom{d_v}{2},\qquad f(d)=\alpha\binom d2-Jd/2.$$
We use the same finite function $B(G)$ in every replica. At scale $\lambda>0$ the energy is $H_\lambda(X)=\lambda W(X)+B(G)$. A common choice for $B$ penalizes squared edge curvature and pairs of vertices with many common neighbors.

**Lemma 1.** Put $\Delta=\min(J-6\alpha,8\alpha-J)$. Then $f$ has a unique minimum at degree four and
$$W(X)-Nf(4)\ \ge\ 2\Delta |M|+(2J-\Delta)F.$$

**Proof.** Each edge contributes $-J$ unless it is one of the $F$ exceptions, so $W=\sum_v f(d_v)+2JF$. Factoring the difference gives
$$2(f(d)-f(4))=(d-4)(\alpha(d+3)-J)\ge\Delta|d-4|.$$
For $d\ge5$ the second factor is at least $8\alpha-J$, and for $d\le3$ it is at most $6\alpha-J$. Write $F_+$ and $F_-$ for the numbers of edges internal to the two spin classes. Edges between the classes cancel in the signed degree sum. Thus
$$\sum_v |d_v-4|\ge\left|\sum_v s_v(d_v-4)\right|=|2(F_+-F_-)-4M|\ge4|M|-2F.$$
Combining the inequalities proves the claim. $\square$

## 2. The direction of a swap

At inverse temperature $\beta>0$ take two scales $\lambda>\mu>0$. We propose to exchange $X$ at scale $\lambda$ with $Y$ at scale $\mu$. The Metropolis acceptance probability is $\min(1,\exp L)$, where $L$ is the logarithm of the ratio of the proposed and current product weights.

**Theorem 2.** Suppose $M(X)\ne0$, $M(Y)=0$ and $\varepsilon=W(Y)-Nf(4)$. If $\varepsilon<2\Delta |M(X)|$, then the exchange is accepted with probability one. The probability of immediately reversing it, conditional on proposing the reverse pair without another update, is at most
$$\exp\!\left[-\beta(\lambda-\mu)\big(2\Delta|M(X)|-\varepsilon\big)\right].$$

**Proof.** The two terms involving $B$ appear once on each side of the swap and cancel. Hence
$$L=\beta(\lambda-\mu)(W(X)-W(Y))\ge\beta(\lambda-\mu)(2\Delta |M(X)|-\varepsilon)>0$$
by Lemma 1. Reversing the pair changes the sign of $L$. $\square$

**Example.** Take $N=8$, $\alpha=4$ and $J=28$. Use opposite spins on the two parts of each complete bipartite graph. For $X=K_{3,5}$ the degrees are five and three, $|M|=2$ and $W(X)=-240$. For $Y=K_{4,4}$ we have $W(Y)=-256$, so the bound is sharp. Replace $Y$ by an alternating cycle of length eight. It remains balanced, but $W(Y)=-192$. The sign of $L$ now favors the imbalanced graph at the larger scale. The energy comparison alone therefore gives no uniform rate of recovery of zero magnetization.

**Remark.** If the only term that changes with scale is proportional to $F$, every swap between two states with $F=0$ has $L=0$. Joint scaling retains the degree contribution even on this subset. The common penalty can still influence which states the local dynamics supplies.

## 3. Equilibrium at fixed temperature

**Proposition 3.** Consider finitely many replicas. Suppose the local transition matrices have a common support on a finite state space, each preserves its own Gibbs law, and the common support is irreducible and aperiodic. In every round take one independent local step per replica and then a fixed sequence of adjacent Metropolis exchanges. The product Gibbs law is invariant. The chain sampled after each full period of a periodic exchange schedule is irreducible and aperiodic.

**Proof.** Independent updates preserve the product law. Each exchange pairs two configurations with symmetric proposal probability and accepts according to their weight ratio. Detailed balance for this pair gives invariance under the entire sequence.

For sufficiently large $m$ the support admits a path of length $m$ between every ordered pair of states. Choose such an $m$ divisible by the period and prescribe acceptance of every exchange. All these acceptances have positive conditional probability. They induce a known permutation of the starting labels. Assign each label the target state of its destination and let it follow a path of length $m$ to that state. Each prescribed step has positive probability in every slot by the common support assumption. Thus all sufficiently high powers of the period transition matrix are strictly positive. $\square$

**Application.** For $N\ge3$, mix two updates with positive, state-independent weights. In the first, resample a uniformly chosen spin by heat bath. In the second, choose a vertex uniformly. If its degree is below two, stay put. Otherwise choose two distinct neighbors uniformly, propose toggling the edge between them and accept with probability $\min(1,\exp(-\beta\Delta H_\lambda))$, where $\Delta H_\lambda$ is the proposed energy change.

The proposal is symmetric because the center and its neighbors are unchanged. The endpoints retain a path through the center. Successively adding missing edges along paths of length two reaches the complete graph, and reversing such paths reaches any connected graph. Spin resampling permits any assignment and gives a self-loop. This verifies the support assumptions at finite positive temperature. Further Gibbs-preserving moves may be mixed in if the support remains common to all slots. Cooling changes the invariant measure, so the proposition gives no equilibrium guarantee for a final quenched sample.

## 4. Formal verification

We formalize seven integer identities and inequalities in Lean 4.37.1 in the module **LambdaScaleHremdPumping**. The inputs include the degree lists and the two handshaking identities. The proofs cover cancellation, the degree minimum, the scaled gap, the two swap bounds and the comparison with scaling only the frustrated edges. Positive rational scales and inverse temperatures in these homogeneous inequalities admit a common positive denominator, which we can clear before applying the integer results. The probability interpretation and Proposition 3 are mathematical arguments given here.

## References

[1] A. Safronov. *Universal Non-Bipartite Magnetization Energy Gaps and Replica-Exchange Cancellation on Finite Simple Graphs*, Paper XI, 2026.

[2] A. Safronov. *Proposal Symmetry and Exact Connected-Component Conservation Under Strictly Local Graph Moves*, Paper VI, 2026.
