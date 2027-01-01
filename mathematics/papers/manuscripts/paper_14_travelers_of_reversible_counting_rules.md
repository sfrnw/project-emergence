# Travelers of Reversible Counting Rules on Square Surfaces

**Aleksandr Safronov** · *in collaboration with AI*

**Abstract.** We study two-state cellular automata of second order, in which the next state is a function of the present state and a count of live neighbors, added modulo two to the previous state. On the square grid with four neighbors no nonempty finite pattern returns to itself with a nonzero shift. A single entry of the rule table decides between two cases. Either every finite pattern repeats in place, or every nonempty finite pattern ends up growing on all four sides by one row per step. The theorem holds on $\mathbb{Z}^d$ for $d \ge 2$ and fails for $d = 1$. If the count also includes vertices at distance two with at least two common neighbors, travelers exist. We prove that a pair of live vertices runs forever on every bipartite graph in which each edge lies in exactly two squares that share only this edge, and we give an exact local criterion on arbitrary graphs. We also list the causes that make such a rule retrace its own history, and we show for one rule that two lines of live cells in a head-on collision retrace their paths under an explicit condition on the offsets of both pairs of ends. The main statements except the last are verified in Lean 4.

## 1. Introduction and prior art

Fredkin turned an arbitrary rule into a reversible one by adding the previous state modulo two. The construction is described in [1, 2, 3]. It is a simple source of reversible dynamics on graphs, since a rule that only counts live neighbors needs neither directions nor coordinates. Our first question is which of these rules carry a localized pattern from place to place.

Moving signals are known for rules of second order with eight neighbors. Vlasov [4] describes lines of three or more cells that advance by one cell per step, and uses them for logic gates. In [7] he counts the live cells that grow from a single cell under four rules of second order. Two of them read the four nearest neighbors and react to an odd number or to exactly one, so they belong to the class of Theorem 1. For ordinary rules of first order Eppstein [5] relates births from few neighbors to growth and confinement of patterns, and excludes spaceships when a bounding box cannot shrink. Our confinement lemma follows the same idea. We do not claim that the domino on the grid is new. We did not find Theorem 1, Theorem 4 or Theorem 7 in the literature. The reversal statements of Section 5 are a special case of folklore on reversible maps, collected by Lamb and Roberts [6].

## 2. Definitions

Let $G$ be a simple graph with finite degrees. A *configuration* assigns $0$ (dead) or $1$ (live) to each vertex. A *state* is a pair $(p, q)$ of the previous and the present configuration. For a reaction $R$, which maps configurations to configurations, the rule of second order is
$$(p, q) \mapsto (q, r), \qquad r(v) = R(q)(v) + p(v) \pmod 2.$$
A *counting rule* has $R(q)(v) = F(q(v), n(v))$, where $n(v)$ is the number of live neighbors of $v$ and $F$ is a table with entries in $\{0, 1\}$. We assume $F(0, 0) = 0$. A state is *finite* if both configurations have finitely many live vertices, and *nonempty* if at least one of them has a live vertex. On $\mathbb{Z}^2$, with the four nearest cells as neighbors, a state *returns* after $T \ge 1$ steps with shift $s$ if both configurations then equal the initial ones moved by $s$.

## 3. No travelers with four neighbors

**Theorem 1.** *Let $F(0, 0) = 0$ and consider the counting rule on $\mathbb{Z}^2$.*

1. *If a nonempty finite state returns with shift $s$, then $s = 0$ and $F(0, 1) = 0$.*
2. *If $F(0, 1) = 0$, every finite state stays in each rectangle that contains it. In a rectangle of $m \times k$ cells it returns in place after at most $4^{mk}$ steps.*
3. *If $F(0, 1) = 1$, then for every nonempty finite state there is a step after which each of the four sides of the present configuration moves outward by exactly one row or column per step.*

**Proof.** A dead cell without live neighbors does not react, and a dead cell with exactly one live neighbor reacts with the constant $c = F(0, 1)$. We use nothing else about $F$.

(a) *Light cone.* Let $h$ change by at most one along each edge, and let $h \le m$ on all live cells of a state. A cell with $h > m + 1$ is dead in both configurations and has dead neighbors only. After $t$ steps therefore $h \le m + t$ on all live cells.

Now let $h$ be one of $x, -x, y, -y$. Every cell has exactly one neighbor with a smaller value of $h$. A cell above the largest value on the present configuration has at most one live neighbor.

(b) *Case $c = 0$.* If $h \le m$ on all live cells of a state, then a cell with $h > m$ is dead in both configurations and does not react. The bound persists. This proves confinement. A state that returns with shift $s$ satisfies $h(s) \le 0$ for all four choices of $h$, so $s = 0$. The map on states is injective. Among the first $4^{mk} + 1$ states of a confined run two agree, and by injectivity the initial state recurs.

(c) *Case $c = 1$, rising sides.* Let $a$ be the maximum of $h$ on the present configuration, and suppose that $h \le a$ on the previous one. The cell above a maximal cell was dead and has exactly one live neighbor, so it is born. By (a) the maximum becomes $a + 1$, and the assumption holds again. We call such a side rising. A rising side moves by one in every later step.

(d) *Case $c = 1$, falling sides.* Finite nonempty states stay finite and nonempty, since influence crosses one edge per step and the rule is invertible. If $h$ is not rising in a nonempty finite state, the previous configuration has a maximum $b$ of $h$, and $h \le b - 1$ on the present one. This includes the case of an empty present configuration. The present configuration is the previous one of the next state. As long as $h$ does not start to rise, $b$ falls by at least one in each step.

Suppose that a state returns after $T$ steps with shift $s$. If $h$ rises at the start, then $h(s) = T$ by (c). Otherwise $h$ does not rise at step $T$, where the state is a copy of the first one, nor at any step before, since rising is permanent. By (d) then $h(s) \le -T$. Hence $|s_x| \ge T$ and $|s_y| \ge T$. The functions $\pm x \pm y$ change by one along each edge, so (a) gives $|s_x| + |s_y| \le T$. This contradicts $T \ge 1$.

(e) *Growth.* Suppose that the side $x$ never starts to rise. By (d) there is a constant $B$ with $x \le B - t$ on the live cells of step $t$, and (a) gives $-x \pm y \le m + t$. Therefore $\pm y \le m + B$ at all times. But the side $y$ either starts to rise and exceeds every bound, or falls by at least one in each step and exceeds every bound in the other direction. This is impossible. The other sides follow by symmetry. $\square$

**Corollary 2.** *Under a rule with $F(0, 0) = 0$, either all finite states are periodic or no nonempty finite state is, according to $F(0, 1)$.*

**Proposition 3.** *Part 1 of Theorem 1 holds on $\mathbb{Z}^d$ for every $d \ge 2$. It fails for $d = 1$.*

**Proof.** For $d \ge 2$ apply the proof to any two coordinates. For $d = 1$ let a cell react if exactly one neighbor is live. The state with previous configuration $\{0\}$ and present configuration $\{1\}$ is followed by $\{1\}$ and $\{2\}$, since the cells $0$ and $2$ react and $0$ was live. $\square$

**Remark (symmetric returns).** Suppose that a state returns as its image under a symmetry $g$ of $\mathbb{Z}^2$. The rule commutes with $g$, and $g^k$ is a translation for some $k \le 4$. The state then returns after $kT$ steps with a shift, and Theorem 1 applies.

**Remark (sharpness).** The proof uses only that all four single neighbors have the same effect. Rules that depend on the arrangement of several live neighbors are included. With eight neighbors a cell above the top row can see up to three live cells, and the argument breaks down. The next section shows that the conclusion does too.

## 4. A traveler that reads square surfaces from edges

Two distinct vertices of $G$ are *close* if they are adjacent or have at least two common neighbors. On $\mathbb{Z}^2$ these are the eight surrounding cells. Let $R(q)(v) = F(q(v), c(v))$, where $c(v)$ counts the live vertices close to $v$, with
$$F(0, 0) = F(0, 1) = 0, \qquad F(0, 2) = 1, \qquad F(1, 0) = F(1, 1) = 0.$$

A *square at the edge* $ab$ is a pair $(c, d)$ with edges $ac$, $bd$, $cd$ and $c \ne b$, $d \ne a$.

**Theorem 4.** *Let $a_0, a_1, \dots$ and $b_0, b_1, \dots$ be sequences of vertices such that for every $t \ge 1$*

1. *the squares at the edge $a_t b_t$ are exactly $(a_{t-1}, b_{t-1})$ and $(a_{t+1}, b_{t+1})$, with $a_{t-1} \ne a_{t+1}$ and $b_{t-1} \ne b_{t+1}$,*
2. *no vertex is adjacent to both $a_t$ and $b_t$,*
3. *no vertex outside the neighborhoods of $a_t$ and $b_t$ has two common neighbors with $a_t$ and two with $b_t$.*

*Then the state $(\{a_0, b_0\}, \{a_1, b_1\})$ is $(\{a_t, b_t\}, \{a_{t+1}, b_{t+1}\})$ after $t$ steps, for all $t \ge 0$.*

**Proof.** Write $a = a_t$ and $b = b_t$. A dead vertex sees at most two live close vertices and reacts only at two. A live vertex sees at most one and does not react. So the reaction to $\{a, b\}$ is the set $C$ of vertices close to both. Let $v \in C$. If $v$ is adjacent to $a$, it is not adjacent to $b$ by 2, so it has two common neighbors with $b$. One of them is a vertex $w \ne a$, and $(v, w)$ is a square at $ab$. By 1 the vertex $v$ is $a_{t-1}$ or $a_{t+1}$. If $v$ is adjacent to $b$, it is $b_{t-1}$ or $b_{t+1}$ in the same way. By 3 there is no other case. Conversely, the vertex $a_{t \pm 1}$ is adjacent to $a$ and has the common neighbors $a$ and $b_{t \pm 1}$ with $b$, and similarly for $b_{t \pm 1}$. Hence $C = \{a_{t-1}, b_{t-1}, a_{t+1}, b_{t+1}\}$. The pairs with indices $t - 1$ and $t + 1$ are disjoint by 1 and 2. Adding the previous configuration $\{a_{t-1}, b_{t-1}\}$ modulo two leaves $\{a_{t+1}, b_{t+1}\}$. $\square$

**Theorem 5.** *Let $G$ be bipartite, and let every edge lie in exactly two squares that share only this edge. Then for every edge $a_1 b_1$ and every square $(a_0, b_0)$ at it, the state $(\{a_0, b_0\}, \{a_1, b_1\})$ moves forever as in Theorem 4.*

**Proof.** The ends of an edge have different colors, and vertices with a common neighbor have equal colors. This gives 2 and 3 at every edge. Let $(a_2, b_2)$ be the square at $a_1 b_1$ other than $(a_0, b_0)$. Then $(a_1, b_1)$ is a square at the edge $a_2 b_2$. Induction gives both sequences. $\square$

The hypothesis holds for bipartite closed square surfaces, that is, for bipartite $4$-regular graphs in which any two neighbors of a vertex $u$ have at most one further common neighbor and each neighbor of $u$ has one with exactly two others. It also holds on $\mathbb{Z}^2$ itself. No coordinates enter the rule or the proof.

**Remark (necessity).** Let the state $(\{a', b'\}, \{a, b\})$ with $a \ne b$ be given on any graph. The next configuration is a pair $\{a'', b''\}$ if and only if $C$ is the symmetric difference of $\{a', b'\}$ and $\{a'', b''\}$. Two pairs differ in at most four vertices, so no pair can follow if $C$ has five elements. This happens when a new vertex is joined to the vertices $(0, 0)$ and $(0, 1)$ of $\mathbb{Z}^2$ and to no other. For the pair $(0, 0), (0, 1)$ conditions 1 and 3 still hold, condition 2 fails, and the new vertex is close to both. It also happens on $\mathbb{Z}^2$ modulo the lattice spanned by $(2, -3)$ and $(11, 0)$. There $(1, -1)$ and $(-1, 2)$ are the same vertex, which is close to $(0, 0)$ and to $(0, 1)$. Conditions 1 and 2 hold and condition 3 fails. So neither condition 2 nor condition 3 can be dropped.

## 5. When the history runs backward

Let $x_t$, $t \in \mathbb{Z}$, be a sequence of configurations with $x_{t+1} = R(x_t) + x_{t-1}$. Any two consecutive configurations determine the whole sequence, and $x_{n-t}$ is such a sequence as well.

**Proposition 6.** *Let $m$ and $n$ be integers.*

1. *We have $x_{2m-t} = x_t$ for all $t$ if and only if $R(x_m) = 0$.*
2. *We have $x_{2m+1-t} = x_t$ for all $t$ if and only if $x_{m+1} = x_m$.*
3. *If $(x_s, x_{s+1}) = (x_{r+1}, x_r)$ for some $r, s$, then one of these cases occurs.*
4. *If $x_{n-t} = x_t$ for all $t$, then $x_{n'-t} = x_t$ for all $t$ if and only if $x_{t+n'-n} = x_t$ for all $t$.*

**Proof.** In 1 the two sequences agree at $t = m$, and they agree at $t = m - 1$ if and only if $x_{m+1} = x_{m-1}$, that is, $R(x_m) = 0$. In 2 compare them at $m$ and $m + 1$. In 3 the sequences $x_t$ and $x_{s+r+1-t}$ agree at $s$ and $s + 1$, and the parity of $s + r + 1$ selects the case. For 4 substitute $n - t$ for $t$. $\square$

An empty present configuration is the simplest instance of case 1. A pattern whose live vertices vanish for one step retraces its path exactly. For a counting rule on $\mathbb{Z}^2$ with $F(0, 0) = 0$ and $F(0, 1) = 1$ the empty configuration is the only finite one with $R(x) = 0$. By Theorem 1 and part 4, the history of a nonempty finite state then has at most one center of symmetry.

In terms of the map $L(p, q) = (q, R(q) + p)$ and the exchange $S(p, q) = (q, p)$ we have $S L S = L^{-1}$. Fixed points of $S$ and of $LS$ on an orbit give its centers of symmetry. Proposition 6 follows the general pattern of [6, Theorem 4.2] for reversible maps.

## 6. Head-on collisions of lines

On $\mathbb{Z}^2$ let $c(v)$ count the live cells among the eight around $v$, and let a cell react if and only if it is dead and $c(v) \in \{2, 3, 5, 6, 7\}$. A *line* of length $L \ge 2$ has $L$ consecutive live cells of one row in the present configuration, and the $L$ cells behind them in the previous one. It advances by one row per step. In front of it the cells see two or three live cells and are born. Cells beside its ends see one. The cells behind it react as well and were live, so they are dead afterwards.

Two lines of lengths $a$ and $b$ run toward each other along columns. Let $l$ be the column of the left end of the second line minus that of the first, and let $r = l + b - a$ be the same difference for the right ends. Let $f$ be the number of free rows between them. Its parity does not change while the lines approach.

**Theorem 7.** *Let $a, b \ge 3$ and $(a, b) \ne (3, 3)$. Suppose that $f$ is even and $l, r \in \{-2, -1, 1, 2\}$, or that $f$ is odd and $l, r \in \{-1, 0, 1\}$. Then some configuration $x_m$ of the run satisfies $R(x_m) = 0$, and both lines return along their own paths. For $a = b = 3$ this holds for $l \in \{-2, -1, 1, 2\}$ in both cases.*

**Proof.** Start at $f = 4$ or $f = 3$, where the two lines have not yet influenced each other. For all $515$ admissible pairs with $3 \le a, b \le 24$ a direct computation gives $R(x_3) = 0$, or $R(x_2) = 0$ for two pairs with $a = b = 3$. Two programs without common code agree on this. Now let one of the lengths exceed $24$. Since $|b - a| = |r - l| \le 4$, both lengths are at least $21$. The value of $R(x_3)$ in a column $x$ depends only on the columns $x - 4, \dots, x + 4$ of the first state. These nine columns cannot contain both a left and a right end. The same nine columns occur in an admissible pair with the same $l$ and $r$ and with both lengths between $20$ and $24$, where $R(x_3) = 0$. Hence $R(x_3) = 0$ in every column, and Proposition 6 applies. $\square$

Two lines of different lengths that satisfy the condition can therefore be told apart after the collision, and neither passes through the other. Lines of length two are excluded. They can also leave at right angles. The computation also covers all $2585$ overlapping pairs with $3 \le a, b \le 12$ that violate the condition. None of them has a configuration without reaction within $14$ steps. We do not know their later fate.

The theorem carries over to a square surface as long as the region used by the run, together with its neighbors, is embedded.

## 7. Formal verification in Lean 4

The statements are verified in Lean 4.37.1 without additional axioms and without external libraries. The module `SecondOrderTravelers.lean` contains Theorem 1 (`no_traveler_under_neighbor_counts`, `grid_confined`, `grid_periodic`, `grid_growth`), Corollary 2 (`repeats_in_place_iff`) and Proposition 3 (`no_traveler_in_dimension`, `line_has_traveler`). The module `DominoRuns.lean` contains Theorem 4 (`domino_runs_along_path`), Theorem 5 (`every_domino_runs_forever`, `dominoes_run_on_ring_tested_sheets`) and the criterion in the last remark of Section 4 (`pair_step_iff`). The module `HistoryReversal.lean` contains Proposition 6 (`xor_mirror_at_tick_iff`, `mirror_between_ticks_iff`, `reversed_pair_iff`, `second_mirror_iff_period`) and the two statements about $\mathbb{Z}^2$ after it (`grid_silent_iff_empty`, `grid_mirror_unique`). It also contains the retracing after an empty configuration for runs with a beginning (`run_retraces`, `counting_run_retraces_at_empty`). The two remarks after Proposition 3, the examples in the remark on necessity and the relation $SLS = L^{-1}$ are proved here in prose only. Theorem 7 rests on the finite computation described in its proof and is not part of the formal development.

## References

1. N. Margolus, *Physics-like models of computation*, Physica D **10** (1984), 81–95.
2. E. Fredkin, *Digital mechanics: an informational process based on reversible universal cellular automata*, Physica D **45** (1990), 254–270.
3. T. Toffoli and N. Margolus, *Invertible cellular automata: a review*, Physica D **45** (1990), 229–253.
4. A. Yu. Vlasov, *Modelling reliability of reversible circuits with 2D second-order cellular automata*, Physica D **464** (2024), 134186, arXiv:2312.13034.
5. D. Eppstein, *Growth and decay in Life-like cellular automata*, in Game of Life Cellular Automata, Springer, 2010, 71–97, arXiv:0911.2890.
6. J. S. W. Lamb and J. A. G. Roberts, *Time-reversal symmetry in dynamical systems: a survey*, Physica D **112** (1998), 1–39.
7. A. Yu. Vlasov, *On number of nonzero cells in some two-dimensional reversible second-order cellular automata*, arXiv:1407.6553.
