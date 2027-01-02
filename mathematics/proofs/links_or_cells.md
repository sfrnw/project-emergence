# When can bits on a fixed network imitate a rule that moves links?

1 January 2027, corrected 2 January · [DERIVED] · proofs by hand, the construction of Theorem B also checked by simulation · [independent review](../../reports/negative_results/adversarial_review_exp080.md) · [Paper XVI](../papers/paper_16_moving_links_and_fixed_cells.pdf) states the hypotheses more carefully and replaces this note where they differ

## The rule

**Ports.** Every dot v has four ports (v, 0) to (v, 3). Write opp(v, p) = (v, p+2). A link joins two ports. So the links are an involution μ without fixed points on the set of ports. Every link carries a sign σ = ±1, the same seen from both ends. It says whether the two dots number their ports in the same turning direction.

**Ports come from the links.** In a flat sheet two neighbors x, y of v are *opposite* if they share no dot but v, and *adjacent* if they share v and exactly one more dot. Every dot then has two opposite pairs, and its four adjacent pairs form a ring. That fixes the numbering up to the eight symmetries of a square. Let port p of v lead to x, port q of x lead back, and let y be the neighbor at port p+1. The dot that x and y share besides v sits at port q−1 or q+1 of x. The sign is +1 in the first case and −1 in the second. Another choice among the eight numberings at a dot changes names and signs only.

**Walkers.** A walker is a pair (a, h) of a port a and a hand h = ±1. It is at the dot of a and heads through a. One tick:

1. *Cross.* (a, h) becomes (opp μ(a), h σ(a)). Call the dot it left u and the dot it reached v.
2. *Exchange.* A walker is *free* if u ≠ v and no other walker has u or v among its own two dots. For a free walker let α be the port of u on its hand side, which is the port number of a plus the old hand h, and β the port of v on its hand side, the new port number plus the new hand. The partners of α and β are exchanged: μ becomes τμτ, where τ swaps α and β. Let s be the sign of the link u–v. The new link of α gets the old sign of β times s, and that of β the old sign of α times s. If α and β are linked to each other, nothing changes, neither link nor sign.

**Dots without a ring.** A dot whose neighbors do not form two opposite and four adjacent pairs is blind. A walker that reaches it turns back through the port it came from, and no exchange takes place if u or v is blind.

**Lemma 0. Every tick can be undone, and walkers, links and the four links per dot are conserved.** Crossing is a bijection for fixed links, because μ, opp and turning back at blind dots are all their own inverses. The hand-side ports of u and v are no ends of the link u–v. So an exchange leaves the crossed link, its sign, the positions and the hands as they are. Two free walkers have disjoint pairs of dots. Hence neither exchange touches the crossed link of the other, and their swaps τ are disjoint. Conjugations by disjoint swaps commute, and so do the sign changes, because they are products of the fixed signs s. Whether a walker is free depends on positions and on which dots are blind, so the set of free walkers is the same before and after. Applied twice, the exchange restores μ and σ. So the tick is a bijection. ∎

## 1. One walker slips the sheet and leaves it flat

Let the line of a walker, which goes straight on through opposite ports, close after L different dots u_0, …, u_(L−1), and let the hand side stay on the same side around the loop. Let a_i be the hand-side port of u_i and x_i its partner. Assume that no x_i is one of the a_j.

**Theorem 1.** After k ticks, 0 < k < L, the partner of a_i is x_(i+1) for i < k, the partner of a_k is x_0, and all other links are the original ones. At k = L−1 every a_i is linked to x_(i+1), indices modulo L. The sheet has been cut along the line and glued again one step further. All 4n corners then lie on squares, as at the start. In between three squares of the strip next to the line are broken, which are 12 corners. Right after the first tick and right before the last, at k = 1 and k = L−2, only two are, which are 8 corners.

*Proof.* The exchange of tick t swaps a_(t−1) and a_t. After k ticks μ_k = πμπ⁻¹ with π = τ_k ⋯ τ_1 and τ_t = (a_(t−1) a_t). Since π fixes the x_i, the partner of a_i is μ(π⁻¹a_i), and π⁻¹ = τ_1 ⋯ τ_k with τ_k acting first. For i < k the first swap that moves a_i is τ_(i+1). It gives a_(i+1), and none of the remaining τ_i, …, τ_1 moves that port. For i = k the swaps carry a_k down to a_0. This gives the links. Around the line the partners now read x_1, …, x_k, x_0, x_(k+1), …, x_(L−1). A strip square u_i, u_(i+1) needs neighboring partners in the original order. This fails at three places, namely (x_k, x_0), (x_0, x_(k+1)) and (x_(L−1), x_1), and at none when k = L−1. For k = 1 the first pair, and for k = L−2 the second pair, consists of neighbors in reversed order, which still close a square. Away from the strip nothing changed. ∎

At k = L−1 the situation is that of the start, so the sheet is flat again after every multiple of L−1 ticks, slipped by one more step each time. This needs a hand side that is consistent around the loop, which fails on some lines of a Klein bottle. If the slipped sheet has a closed loop of four links, there are additional cycles of length four, and a strict test may call it thin. In the language of crystals the walker is the end of a slip: a dislocation that glides.

## 2. What a fixed network can imitate

A *cell rule* of range r on a fixed network S gives every dot a state. The next state of v is a function of the states within distance r of v in S. Any number of states is allowed unless stated otherwise.

**Theorem A. Links that stay near can be written in cells.** Let S have bounded degree, and consider histories of the rule above in which at every time linked dots have distance at most R in S. Then a cell rule with finitely many states and finite range on S reproduces all of them exactly.

*Proof.* Color the dots of S so that two dots within distance 2R have different colors. Finitely many colors suffice because the degree is bounded. Walkers in different states stay in different states, since the tick is a bijection, so a dot holds at most eight of them. The state of v holds its color, its walkers, and for each of its ports the color and port number of the partner and the sign. Within distance R the color names the partner. One tick of the rule reads dots at most four links away, which are within 4R in S. Each cell can therefore compute its new state. ∎

So as long as the links stay near, nothing that the dots do can tell a rule for links from a rule for bits. The same proof covers every rule that is local in the current links, has finitely many states per dot and keeps its links within a fixed distance. If exchanges can depend on an order of the walkers, as with a limit on distances, the state has to hold that order as well.

**Far links are no condition for mutual action.** On a fixed sheet with one bit per link two walkers also change each other's course without coming near ([program](../../reports/verification/bits_080.py)). The theorems below concern what such a rule cannot copy step by step, not what it can show.

**Theorem B. Links that go far cannot, on the grid.** Take the infinite square grid with its usual ports. Let S be the grid, or any fixed network on the same dots in which linked dots have bounded distance in the grid. No cell rule of any finite range on S, even with infinitely many states, reproduces the places of the walkers for all finite sets of walkers, if a walker added to the start changes the initial states only within a bounded distance of it and if the presence of a walker at v can be read within a bounded distance of v.

*Proof.* Fix k ≥ 6 and M ≥ 1. Builder j = 0, …, M−1 starts at (X_j, −3j−1), heads right and has its hand side up. Here X_0 = 0 and X_(j+1) = X_j + t_j with t_j = k+3j. By Theorem 1, applied to an open line, the link that went up from its starting place to (X_j, −3j) leads from (X_j, −3j) to the place (X_j+t, −3j−1) of the builder after t ticks. A passenger starts at (0, k) and heads down. At tick t_0 = k it is at (0, 0). With the next tick it crosses the long link and lands at (X_0+t_0, −1). The builder leaves that place in the same tick. The two walkers share a dot, so neither exchanges at this tick, but both move on. The passenger goes on straight down and after two more ticks is at (X_1, −3), the upper end of the next long link, at tick t_1 = k+3. This repeats. The exchanges of the passenger concern horizontal ports in the columns it has passed. In the rows still ahead they touch nothing before the passenger arrives, so the later builders are not disturbed, and the long links are vertical ports that these exchanges leave alone. After T = k+3(M−1)+1 ticks the passenger is at (X_M, −3M+2), where X_M = Mk+3M(M−1)/2. Without the passenger no walker is there, since the last builder has just left and the others are in other rows.

Two starts that differ only near (0, k) thus lead to different states near (X_M, −3M+2) after T ticks. In a cell rule of range r on S a difference spreads by at most rcT in the grid, where c bounds the grid distance of linked dots of S. Put k = 3M. Then T < 6M, while the distance exceeds 4M². For large M this contradicts every r. ∎

The script [chain.py](../../experiments/EXP-080/prototype/chain.py) runs the construction. With 12 builders and k = 24 the influence crosses 544 grid links in 58 ticks.

**Theorem B′. Without hidden memory no network of bounded degree works.** Take as states all finite sets of walkers on networks that differ from the grid in finitely many links. Let S be any fixed network of bounded degree on the same dots. Suppose the state of a cell is at every tick a function of the walkers, ports, partners and signs of the dots within distance d of it in S, and that the walkers at v can be read from the cells within distance d of v. Then no finite range r suffices.

*Proof.* Let a builder start at (0, −1), head right and have its hand side up. After t ticks the link of (0, 0) that went down leads to (t, −1). Compare this state with the one that has in addition a walker at (0, 0) heading down. The two differ at one dot, so their cells differ only within distance d of (0, 0). One tick later the added walker is at (t, −1), where the other state has none, because the builder has moved on. The distance of (0, 0) and (t, −1) in S is therefore at most r+2d, and this holds for all t ≥ 1. But a ball in a network of bounded degree is finite. ∎

With hidden memory and an arbitrary network S the question stays open. Cells could send a message ahead of the passenger through extra links of S.

**Theorem C. On a finite network imitation always exists.** With n dots and no limit on the range, take range equal to the diameter of S. Every cell then sees all states, and any rule for links can be written as a cell rule with finitely many states.

So on a sheet of 100 dots no observation separates links from bits in principle. What can be stated is a price. If a walker or its effect crosses J links of the first sheet in one tick, a cell rule without hidden memory on that sheet needs range about J.
