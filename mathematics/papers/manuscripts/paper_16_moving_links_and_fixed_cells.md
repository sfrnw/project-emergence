# Moving Links and Fixed Cells

**Aleksandr Safronov** · *in collaboration with AI*

**Abstract.** A rule may change the links of a graph while walkers move along them. Can a cellular automaton on a fixed graph reproduce the same histories by storing the links as data? We answer this for a reversible rule on signed matchings of ports, with four ports at each vertex. If linked vertices always stay within a bounded distance in a fixed graph of bounded degree, a cell rule with finitely many states and finite range reproduces every history. On the square grid the walkers themselves create links of unbounded length. We show that no cell rule of finite range on the grid reproduces the positions for all finite sets of walkers, even with infinitely many states, if walkers are inserted and read locally. A single walker shifts a designated strip of squares by one step in $L - 1$ exchanges, where $L$ is the length of its closed line.

## 1. Introduction and prior art

Ilachinski and Halpern [1] let the states of cells and the links between them change together by local rules. Hasslacher and Meyer [2] describe a reversible lattice gas in which particles create and remove sites of a ring, and Baur, Rabin and Meyer [3] study its periodicity and growth. Klales et al. [4] treat particles on changing triangulations. Arrighi et al. [5] give a general theory of reversible local rules on changing graphs of bounded degree. Locality in the current graph and bounded speed on a fixed background are different conditions, and the results below concern the second one. A shift by one step along a line also describes the slip of a crystal [6]. We use the word slip only for this combinatorial shift and claim no mechanics.

Here we ask what changing links add to fixed ones. A link can be recorded as data at its two ends, so a rule for links resembles a rule for cells. The difference lies in range. The argument against an imitation is a light cone argument, which is standard. Our contribution is an explicit reversible rule for which it applies, and the exact conditions under which an imitation exists. We found no earlier statement for such a rule in a short search.

## 2. The rule

Let $V$ be a countable set of vertices. Each vertex $v$ has four *ports* $(v, 0), \dots, (v, 3)$, and $\mathrm{opp}(v, p) = (v, p + 2)$ with indices modulo four. The links are a matching of all ports, that is, an involution $\mu$ without fixed points. Every link carries a sign $\sigma = \pm 1$, which we read at either of its ports. Links between two ports of one vertex and several links between two vertices are allowed.

**Ports from a graph.** Let $G$ be a simple graph in which every vertex $v$ has four neighbors. Suppose that the pairs of neighbors with exactly one common neighbor besides $v$ form a cycle of length four, and that the two remaining pairs have no common neighbor besides $v$. Call such a graph *locally square*. The cycle numbers the ports of $v$ up to the eight symmetries of a square, and the remaining pairs are opposite. It does not suffice to ask for four pairs of the first kind and two of the second. In the product of the truncated octahedron graph with an edge these numbers occur at every vertex, but the four pairs do not form a cycle.

Let port $p$ of $v$ lead to $x$, let port $q$ of $x$ lead back, and let $y$ be the neighbor of $v$ at port $p + 1$. The further common neighbor of $x$ and $y$ lies at port $q - 1$ or $q + 1$ of $x$. We set $\sigma = +1$ in the first case and $\sigma = -1$ in the second. A reflection of the numbering at one vertex changes the signs of its links and the hands of the walkers there, and nothing else.

**Walkers.** A walker is a pair $(a, h)$ of a port $a$ and a hand $h = \pm 1$. It is at the vertex of $a$. A state consists of a signed matching and a set of walkers. One step has two parts.

1. *Cross.* Every walker $(a, h)$ becomes $(\mathrm{opp}\,\mu(a), h\,\sigma(a))$. Let it leave $u$ and reach $v$.
2. *Exchange.* A walker is *free* if $u \ne v$ and no other walker has $u$ or $v$ among the two vertices that it has just left and reached. For a free walker let $\alpha$ be the port of $u$ whose number is that of $a$ plus the old hand, and let $\beta$ be the port of $v$ whose number is the new port number plus the new hand. Let $P$ be the permutation of ports that exchanges $\alpha$ and $\beta$ for every free walker. Let $f$ be the sign of the crossed link at the ports $\alpha$ and $\beta$ of every free walker and $+1$ at all other ports. A link with ports $p, q$ and sign $e$ is replaced by a link with ports $Pp, Pq$ and sign $e f(p) f(q)$.

Two free walkers may exchange opposite ends of the same link. The product then takes both of them into account.

**Lemma 1.** *Each step is a bijection on states. It preserves the matching property, and therefore four link ends at every vertex, and the number of walkers. At most eight walkers are at one vertex.*

**Proof.** For a fixed signed matching the first part permutes the pairs $(a, h)$. There are eight pairs at each vertex. For the second part, the vertex pairs of free walkers are disjoint, so $P$ is well defined and $P^2 = 1$. The ports $\alpha$ and $\beta$ are not ends of the link that their walker has crossed. They are not ends of a link that another walker has crossed either, since that walker would have $u$ or $v$ among its vertices. So all crossed links and their signs survive the second part.

To invert a step, take a walker $(b, g)$ after the step. It came from the port $a = \mu(\mathrm{opp}\, b)$ with the hand $g\,\sigma(a)$, and these values can be read after the step. This determines all crossings, the free walkers, $P$ and $f$. Since $f \circ P = f$, a second application of the exchange restores all links and all signs. $\square$

## 3. A single walker shifts a strip

Let a single walker start at $u_0$, and let its line, which continues through opposite ports, close after $L$ distinct vertices $u_0, \dots, u_{L-1}$. Suppose that its hand returns to the same side after one circuit. Let $a_i$ be the port of $u_i$ on that side, and let $x_i = \mu(a_i)$. Assume that no $x_i$ equals any $a_j$.

**Theorem 2.** *After $k$ steps with $1 \le k \le L - 1$ the port $a_i$ is linked to $x_{i+1}$ for $0 \le i < k$, the port $a_k$ is linked to $x_0$, and all other links are unchanged as pairs of ports.*

**Proof.** Step $t$ exchanges $a_{t-1}$ and $a_t$ and no other ports. After $k$ steps the matching is $\pi \mu \pi^{-1}$ with $\pi = \tau_k \cdots \tau_1$ and $\tau_t = (a_{t-1}\ a_t)$. Since $\pi$ fixes every $x_i$, the partner of $a_i$ is $\mu(\pi^{-1} a_i)$, where $\pi^{-1} = \tau_1 \cdots \tau_k$ acts with $\tau_k$ first. For $i < k$ the first transposition that moves $a_i$ is $\tau_{i+1}$. It gives $a_{i+1}$, which $\tau_i, \dots, \tau_1$ fix. For $i = k$ the transpositions carry $a_k$ to $a_0$. $\square$

After $L - 1$ steps the port $a_i$ is thus linked to $x_{i+1}$ for all $i$ modulo $L$. Let $y_i$ be the vertex of $x_i$. Suppose that $y_0, \dots, y_{L-1}$ are distinct, differ from all $u_i$ and form a closed line, and that the squares $u_i u_{i+1} y_{i+1} y_i$ are designated faces of a closed surface. Then $u_i u_{i+1} y_{i+2} y_{i+1}$ are closed squares after $L - 1$ steps. They form a strip that replaces the old one. The surface has been cut along the line and glued one step further. The next step exchanges $a_{L-1}$ and $a_0$ and undoes the uniform shift of the partners.

**Two cautions.** The new surface consists of squares, but its graph need not be locally square in the sense of Section 2. Take the quotient of $\mathbb{Z}^2$ by the lattice spanned by $(9, 0)$ and $(1, 4)$. It is locally square. After eight steps of a walker along the row, four steps up lead back to the starting vertex, and two opposite neighbors have gained a common neighbor. Second, call a square of the strip open if two consecutive partners are not adjacent. The number of open squares during the passage depends on the closed line $y_0, \dots, y_{L-1}$. If this line is an induced cycle and $L \ge 5$, then exactly three squares of the strip are open for $2 \le k \le L - 3$ and two for $k = 1$ and $k = L - 2$. On a torus of $3 \times 7$ vertices the cycle has length three, and no square is open after one step.

## 4. When fixed cells suffice

Let $S$ be a graph of bounded degree on $V$. A *cell rule* of range $r$ on $S$ gives every vertex a state from a fixed alphabet, and the next state of $v$ depends only on the states within distance $r$ of $v$ in $S$.

**Theorem 3.** *For every $S$ of bounded degree and every $R \ge 1$ there are a finite alphabet, a cell rule of range $4R$ on $S$ and a local encoding with the following property. Every history of the rule of Section 2 in which linked vertices have distance at most $R$ in $S$ at all times is reproduced step by step.*

**Proof.** Join all pairs of vertices at distance at most $2R$ in $S$. The resulting graph has bounded degree and a proper coloring with finitely many colors. Let the state of $v$ consist of its color, its walkers, of which there are at most eight, and for each port the color, the port number and the sign of its partner. Two vertices within distance $R$ of $v$ have different colors, so a color names the partner.

To find the new partner of a port $p$ of $v$, determine $Pp$, its old partner $q$, the port $Pq$ and the signs $f$ at $Pp$ and $q$. The port $q$ and the vertex of $Pq$ are at most two links away from $v$, since an exchange moves a port across one link. Whether an exchange takes place at a vertex depends on the walkers that cross into it or start there, and on those at the other end of the crossed link. All of these start at most four links away from $v$. The same bound holds for the walkers that arrive at $v$. Links have length at most $R$ in $S$, so range $4R$ suffices. On states that encode no configuration the rule may be completed in any way. $\square$

The argument extends to every rule on changing graphs for which the record of a vertex comes from a fixed finite set and depends, after one step, on records within a fixed number of current links, as long as links stay within a fixed distance in $S$.

## 5. When they do not

Now let $V = \mathbb{Z}^2$ with the usual ports and all signs $+1$ at the start. Let $S$ be a graph on $\mathbb{Z}^2$ in which linked vertices have grid distance at most $c$. We say that a cell rule on $S$ *reproduces the positions* if there are initial states for all finite sets of walkers and a number $b$ with two properties. An additional walker changes the initial states only within distance $b$ of its place. After every number of steps the presence of a walker at $v$ can be read from the cells within distance $b$ of $v$, by a method that does not depend on the time.

**Theorem 4.** *No cell rule of finite range on $S$ reproduces the positions, whatever its alphabet.*

**Proof.** Fix $k \ge 6$ and $M \ge 1$. For $0 \le j < M$ put $t_j = k + 3j$, $X_0 = 0$ and $X_{j+1} = X_j + t_j$. *Builder* $j$ starts at $(X_j, -3j - 1)$, heads right and has its hand side up. A *passenger* starts at $(0, k)$ and heads down, with either hand.

*The builders alone.* They move in different rows, and their exchanges concern vertical ports in the strips between the rows $-3j - 1$ and $-3j$. These strips are disjoint. As in Theorem 2, after $t \ge 1$ steps the lower port of $(X_j, -3j)$ is linked to the upper port of $(X_j + t, -3j - 1)$, where builder $j$ is.

*With the passenger.* We claim that until time $T = k + 3(M - 1) + 1$ every builder moves as before, and that at time $t$ the passenger is at height $k - t$ in column $X_i$, where $i$ is the number of indices $j$ with $t_j < t$. Suppose that this holds up to some time. The passenger reaches the upper row of the strip of builder $j$ at time $t_j$. This affects no port that the builder uses. It then meets the builder only in two steps.

In the step from $t_j$ to $t_j + 1$ it crosses the lower port of $(X_j, -3j)$ and lands at $(X_{j+1}, -3j - 1)$. Builder $j$ leaves this vertex in the same step. Neither of the two is free, and both cross as claimed. The long link stays where it is. In the next step the passenger goes down from $(X_{j+1}, -3j - 1)$, and builder $j$ goes from $(X_{j+1} + 1, -3j - 1)$ to the right. The two pairs of vertices are disjoint, so both walkers are free. The passenger may change the link behind the builder, even at its trailing port, but never its forward link or a vertical port.

In all other steps the passenger is alone. It exchanges horizontal ports in rows that it has reached or left, so it changes no vertical port and no row of a later builder. Hence the vertical links that it uses are those of the grid and the long links of the builders. This proves the claim.

*Conclusion.* At time $T$ the passenger is at $(X_M, -3M + 2)$ with $X_M = Mk + \tfrac{3}{2} M (M - 1)$. Without the passenger no walker is there, since the last builder has just left this vertex and the others are in other rows. The two initial states differ only within distance $b$ of $(0, k)$ in $S$. In a cell rule of range $r$ the states after $T$ steps then agree at all cells farther than $b + rT$ from $(0, k)$. Reading the walker at $(X_M, -3M + 2)$ requires a difference within distance $b$ of it. So the grid distance of the two places is at most $c(2b + rT)$. For $k = 3M$ we have $T = 6M - 2$ and $X_M = \tfrac{1}{2}(9M^2 - 3M)$, which is a contradiction for large $M$. $\square$

The next statement allows every fixed graph of bounded degree, but no hidden memory.

**Theorem 5.** *Let $S$ be any graph of bounded degree on $\mathbb{Z}^2$. Consider all states with finitely many walkers whose signed matching differs from that of the grid in finitely many links. Let the cell state of $v$ at every time be a function of the walkers, the partners and the signs at the vertices within distance $d$ of $v$ in $S$, and let the walkers at $v$ be readable from the cells within distance $d$ of $v$. Then no cell rule of finite range on $S$ reproduces the rule of Section 2 on all these states.*

**Proof.** Let a builder start at $(0, -1)$, head right and have its hand side up. After $t \ge 1$ steps the lower port of $(0, 0)$ is linked to $(t, -1)$, where the builder is. Compare this state with the one that has an additional walker at $(0, 0)$ heading down. Both belong to the class. Their cell states differ only within distance $d$ of $(0, 0)$. One step later the additional walker is at $(t, -1)$, and the other state has no walker there. So $(0, 0)$ and $(t, -1)$ have distance at most $r + 2d$ in $S$ for a rule of range $r$. This holds for every $t$, but a ball of finite radius in $S$ is finite. $\square$

The theorem does not exclude cells with hidden memory on a suitable graph $S$. They might send messages ahead of the passenger.

**Remark (finite graphs).** On a finite connected graph with named vertices every rule can be written as a cell rule whose range is the diameter. So no observation on a finite system separates links from cells in principle. The theorems concern exact imitation of all histories. A rule on a fixed graph can show similar effects in its own way.

## 6. Verification

The proofs are written out above and have not been formalized. Two programs without common code run the construction of Theorem 4. For $k = 24$ and $M = 12$ the passenger is displaced by $486$ columns in $58$ steps, and for $k = 60$ and $M = 20$ by $1770$ columns in $118$ steps, as the formula predicts. One of them also undoes every step and checks Lemma 1 on random signed matchings.

## References

1. A. Ilachinski and P. Halpern, *Structurally dynamic cellular automata*, Complex Systems **1** (1987), 503–527.
2. B. Hasslacher and D. A. Meyer, *Modelling dynamical geometry with lattice gas automata*, Int. J. Mod. Phys. C **9** (1998), 1597–1605.
3. K. Baur, J. M. Rabin and D. A. Meyer, *Periodicity and growth in a lattice gas with dynamical geometry*, Phys. Rev. E **73** (2006), 026129, arXiv:nlin/0506065.
4. A. Klales, D. Cianci, Z. Needell, D. A. Meyer and P. J. Love, *Lattice gas simulations of dynamical geometry in two dimensions*, arXiv:1002.4841 (2010).
5. P. Arrighi, S. Martiel and S. Perdrix, *Reversible causal graph dynamics*, arXiv:1502.04368 (2015).
6. J. P. Hirth and J. Lothe, *Theory of Dislocations*, 2nd ed., Wiley, 1982.
