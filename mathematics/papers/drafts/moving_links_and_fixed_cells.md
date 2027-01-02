# Moving Links and Fixed Cells

**Aleksandr Safronov** · *in collaboration with AI*

**Abstract.** A rule may change the links of a graph while tokens move along them. Can a cellular automaton on a fixed graph reproduce the same histories by storing the links as bits? We answer this for a reversible rule on graphs with four ordered ports at each vertex. If linked vertices always stay within a bounded distance on the first graph, a cell rule with finitely many states and finite range reproduces every history. On the infinite square grid the tokens themselves create links of unbounded length. No cell rule of finite range on a fixed graph of bounded grid distance reproduces their positions, even with infinitely many states. We describe the motion of a single token. It cuts a flat square surface along a closed line and glues it again one step further, so the surface is flat again after each passage. On finite graphs an imitation with unlimited range always exists.

## 1. Introduction and prior art

Ilachinski and Halpern [1] let the states of cells and the links between them change together. Hasslacher and Meyer, whose model is studied further in [2], describe a reversible lattice gas in which particles create and remove sites of a ring. Klales et al. [3] extend such models to triangulated surfaces. Arrighi et al. [4] give a general theory of reversible local rules on changing graphs of bounded degree. In crystals a slip by one step along a line, ended by a dislocation that glides, is classical [5].

Here we ask what changing links add to fixed ones. If a link is recorded as a bit at a pair of vertices, every rule for links looks like a rule for bits. The difference lies in range. Theorem 3 shows that links which stay near can be recorded locally. Theorem 4 shows that links which travel cannot. We found no earlier statement of this kind for a concrete reversible rule, and we do not claim that the slip itself is new.

## 2. The rule

Let $V$ be a countable set of vertices. Each vertex $v$ has four *ports* $(v, 0), \dots, (v, 3)$, and we write $\mathrm{opp}(v, p) = (v, p + 2)$ with indices modulo four. The links form an involution $\mu$ without fixed points on the set of ports. Every link carries a sign $\sigma = \pm 1$, the same at both of its ports.

**Ports of a square surface.** Let every vertex $v$ of a simple graph have four neighbors, such that two pairs of neighbors share only the vertex $v$ and the other four pairs share $v$ and exactly one further vertex. Call the first two pairs opposite. The other four pairs arrange the neighbors in a ring. This numbers the ports of $v$ up to the eight symmetries of a square. Let port $p$ of $v$ lead to $x$, let port $q$ of $x$ lead back, and let $y$ be the neighbor of $v$ at port $p + 1$. The second common vertex of $x$ and $y$ lies at port $q - 1$ or $q + 1$ of $x$. We set $\sigma = +1$ in the first case and $\sigma = -1$ in the second. Other numberings only change names and signs.

A *walker* is a pair $(a, h)$ of a port $a$ and a hand $h = \pm 1$. It is at the vertex of $a$. One step has two parts.

1. *Cross.* The walker $(a, h)$ becomes $(\mathrm{opp}\,\mu(a), h\,\sigma(a))$. Let it leave $u$ and reach $v$.
2. *Exchange.* A walker is *free* if $u \ne v$ and no other walker has $u$ or $v$ among the two vertices it has just left and reached. For a free walker let $\alpha$ be the port of $u$ whose number is that of $a$ plus the old hand, and let $\beta$ be the port of $v$ whose number is the new port number plus the new hand. Replace $\mu$ by $\tau \mu \tau$, where $\tau$ exchanges $\alpha$ and $\beta$. Let $s$ be the sign of the crossed link. The new link at $\alpha$ receives the old sign at $\beta$ times $s$, and the new link at $\beta$ receives the old sign at $\alpha$ times $s$. If $\mu(\alpha) = \beta$, nothing changes.

**Lemma 1.** *Each step is a bijection. It preserves the number of walkers and the four links at every vertex.*

**Proof.** The first part is a bijection for fixed links. The ports $\alpha$ and $\beta$ do not belong to the crossed link, so an exchange leaves this link, its sign, the walkers and their hands unchanged. Free walkers have disjoint pairs of vertices. Their permutations $\tau$ are disjoint and commute, and none touches the crossed link of another. The sign changes are products of fixed signs and commute as well. The same walkers are free before and after the second part, and the second part is its own inverse. $\square$

## 3. A single walker slips the surface

Let the line of a walker, which continues through opposite ports, close after $L$ distinct vertices $u_0, \dots, u_{L-1}$. Suppose that the hand stays on the same side of this line. Let $a_i$ be the port of $u_i$ on that side and let $x_i = \mu(a_i)$. Assume that no $x_i$ equals any $a_j$.

**Theorem 2.** *After $k$ steps with $0 < k < L$ the port $a_i$ is linked to $x_{i+1}$ for $i < k$, the port $a_k$ is linked to $x_0$, and all other links are unchanged. After $L - 1$ steps $a_i$ is linked to $x_{i+1}$ for all $i$ modulo $L$.*

**Proof.** Step $t$ exchanges $a_{t-1}$ and $a_t$. After $k$ steps the links are $\mu_k = \pi \mu \pi^{-1}$ with $\pi = \tau_k \cdots \tau_1$ and $\tau_t = (a_{t-1}\ a_t)$. Since $\pi$ fixes every $x_i$, we have $\mu_k(a_i) = \mu(\pi^{-1} a_i)$, where $\pi^{-1} = \tau_1 \cdots \tau_k$ acts with $\tau_k$ first. For $i < k$ the first transposition that moves $a_i$ is $\tau_{i+1}$. It gives $a_{i+1}$, which the later ones $\tau_i, \dots, \tau_1$ fix. For $i = k$ the transpositions carry $a_k$ to $a_0$. $\square$

Consider a square surface in which the squares along this side of the line have corners $u_i, u_{i+1}$ and the vertices of $x_{i+1}, x_i$. After $L - 1$ steps the corners are $u_i, u_{i+1}$ and the vertices of $x_{i+2}, x_{i+1}$, which are linked. So every square of the strip is replaced by a square, and the surface is flat again. It has been cut along the line and glued one step further. For $2 \le k \le L - 3$ exactly three squares of the strip are open, namely where the partners read $(x_k, x_0)$, $(x_0, x_{k+1})$ and $(x_{L-1}, x_1)$. For $k = 1$ and for $k = L - 2$ one of the first two pairs consists of neighbors in reversed order, and only two squares are open.

## 4. What fixed cells can do

Let $S$ be a fixed graph on $V$. A *cell rule* of range $r$ on $S$ gives every vertex a state, and the next state of $v$ depends on the states within distance $r$ of $v$ in $S$.

**Theorem 3.** *Let $S$ have bounded degree and let $R \ge 1$. There is a cell rule on $S$ with finitely many states and finite range that reproduces every history of the rule of Section 2 in which linked vertices have distance at most $R$ in $S$ at all times and in which the number of walkers at a vertex is bounded by a fixed number.*

**Proof.** The graph that joins vertices at distance at most $2R$ in $S$ has bounded degree, so finitely many colors separate such vertices. Let the state of $v$ consist of its color, its walkers and, for each of its ports, the color and the port number of the partner and the sign. Two vertices within distance $R$ of $v$ have different colors, so a color names the partner. One step at $v$ depends on vertices that are reached by at most four links. They lie within distance $4R$ in $S$. $\square$

The argument applies to every rule that is local in the current links, has finitely many states at each vertex and keeps its links within a fixed distance on a fixed graph. Walkers in different states stay in different states by Lemma 1, so at most eight are at one vertex if no two start in the same state.

**Theorem 4.** *Let $V = \mathbb{Z}^2$ with the usual ports at the start, and let $S$ be a graph on $V$ in which linked vertices have bounded distance in the grid. Let a cell rule on $S$ of any range, with any number of states, be given together with initial states for all finite sets of walkers. Suppose that an additional walker changes the initial states only within a bounded distance of its place, and that the presence of a walker at $v$ can be read from the states within a bounded distance of $v$. Then the cell rule does not reproduce the places of the walkers for all finite sets of walkers.*

**Proof.** Fix $k \ge 6$ and $M \ge 1$. For $0 \le j < M$ put $t_j = k + 3j$, $X_0 = 0$ and $X_{j+1} = X_j + t_j$. *Builder* $j$ starts at $(X_j, -3j - 1)$, heads right and has its hand side up. The argument of Theorem 2 applies to an open line. After $t$ steps the lower port of $(X_j, -3j)$ is linked to the vertex $(X_j + t, -3j - 1)$, where the builder is.

A *passenger* starts at $(0, k)$ and heads down. At time $t_0 = k$ it is at $(0, 0)$. In the next step it crosses the long link and lands at $(X_1, -1)$. The builder leaves this vertex in the same step, so neither of the two is free, and both move on. The passenger continues down and is at $(X_1, -3)$ at time $k + 3 = t_1$. There the lower port is linked to the place of builder $1$, and the same happens again. The exchanges of the passenger concern horizontal ports in rows that it has just passed. Each builder has left the column of the passenger by then, and the later builders move in lower rows. So no builder is disturbed. At time $T = k + 3(M - 1) + 1$ the passenger is at $(X_M, -3M + 2)$ with $X_M = Mk + \tfrac{3}{2} M (M - 1)$. Without the passenger no walker is at this vertex, since the last builder has just left it and the others are in other rows.

The two initial states differ only near $(0, k)$. Under a cell rule of range $r$ on $S$ a difference spreads by at most $rc$ per step in the grid, where $c$ bounds the grid distance of linked vertices of $S$. For $k = 3M$ we have $T < 6M$, while $X_M > 4M^2$ for large $M$. This is a contradiction. $\square$

The next statement allows an arbitrary fixed graph but no hidden memory.

**Theorem 5.** *Let the initial graph be $\mathbb{Z}^2$ with its usual ports, and consider all states with finitely many walkers in which finitely many links differ from the initial ones. Let $S$ be any graph of bounded degree on $\mathbb{Z}^2$. Suppose that at every time the state of a cell $v$ is a function of the walkers, partners and signs at the vertices within distance $d$ of $v$ in $S$, and that the walkers at $v$ can be read from the cells within distance $d$ of $v$. Then no cell rule of finite range on $S$ reproduces the rule of Section 2.*

**Proof.** Let a builder start at $(0, -1)$, head right and have its hand side up. After $t \ge 1$ steps the lower port of $(0, 0)$ is linked to $(t, -1)$. Compare this state with the one that has an additional walker at $(0, 0)$ heading down. The cells of the two states differ only within distance $d$ of $(0, 0)$. One step later the additional walker is at $(t, -1)$. The other state has no walker there. So $(0, 0)$ and $(t, -1)$ have distance at most $r + 2d$ in $S$ for a rule of range $r$, and this holds for every $t$. A ball of finite radius in a graph of bounded degree is finite. $\square$

We do not know whether a cell rule with hidden memory can succeed on a suitable graph of bounded degree. Its cells might send messages ahead of the passenger.

**Remark (finite graphs).** On a finite connected graph every rule can be written as a cell rule whose range is the diameter. For finite systems the statements above therefore bound the range that a cell rule needs. They do not separate links from bits in principle. The theorems also concern exact imitation only. A rule on a fixed graph can show similar effects in its own way.

## 5. Verification

The proofs are written out above and have not been formalized. A program runs the construction in the proof of Theorem 4. With $M = 12$ and $k = 24$ the passenger is displaced by $486$ columns in $58$ steps, as the formula predicts.

## References

1. A. Ilachinski and P. Halpern, *Structurally dynamic cellular automata*, Complex Systems **1** (1987), 503–527.
2. K. Baur, J. M. Rabin and D. A. Meyer, *Periodicity and growth in a lattice gas with dynamical geometry*, arXiv:nlin/0506065 (2005).
3. A. Klales, D. Cianci, Z. Needell, D. A. Meyer and P. J. Love, *Lattice gas simulations of dynamical geometry in two dimensions*, arXiv:1002.4841 (2010).
4. P. Arrighi, S. Martiel and S. Perdrix, *Reversible causal graph dynamics*, arXiv:1502.04368 (2015).
5. J. P. Hirth and J. Lothe, *Theory of Dislocations*, 2nd ed., Wiley, 1982.
