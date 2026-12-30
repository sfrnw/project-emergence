# Exact sheet mass versus connected cubes

[Second protocol](SHARP_SPEC.md), frozen at 4d6faf3. This comparison generalizes the project's [cube idea](../../../mathematics/proofs/flat_sheets_need_growing_beta.md) to the actual spin and transport energy. All counting below is elementary. Only sizes n=72k with positive integral k are claimed. A sheet means a connected simple four-regular graph with two distinct simple four-cycles per edge and at most two common neighbors per pair. Its spins are unrestricted.

## Result

Let $P_n$ denote equilibrium probability in the [specified model](PROOF.md). Write $b=9k=n/8$. Define
$$
 C(n)=(8n)^3(1+8n)^8,\qquad
 R(n,\beta)=2^n C(n)(8!)^b\, k\,e^{2\beta n}/(k!)^{27}.
$$
Then $P_n(\mathrm{sheet}\mid m=2n)\le\min(1,R)$. Consequently the same upper bound holds unconditionally under any additional edge-count weight positive at 2n. We have
$$
 n^{-1}\log R\le -\tfrac38\log n+2\beta+O(1).
$$
Hence if $\limsup\beta/\log n<3/16$ the sheet probability tends to zero on this subsequence. There is no sufficiency or critical point claim. The proof does not cover 36 or 48.

### 1. Counting sheets by frames

At a vertex make a link on its four incident edges by joining two when they share a square there. The common-neighbor cap ensures uniqueness of the other corner and makes this link simple. Each edge belongs to two squares, so the link is a four-cycle. A frame assigns the four directions $\pm e_1,\pm e_2$ in cyclic order up to reflection to these four neighbors. There are eight choices at each vertex.

A unit step in one direction transports the frame. The reverse edge has the opposite direction, each transverse direction continues along the unique corresponding square and the last edge points forward. The two transverse edges at the new vertex are the distinct link neighbors of the reverse edge. Transport back recovers the original frame. The steps X and Y in the positive directions commute on frames. Indeed both orders reach the opposite corner of the same square, and both transported frames agree on the two incoming edges there, pointing in directions $-e_1,-e_2$. Two adjacent directions determine a frame. This argument uses neither orientability nor absence of odd cycles.

From a chosen frame f the orbit under X,Y and inverses projects onto the whole connected graph, since at every visited vertex all four moves are available. It has at most 8n frames. Encode this transitive action by three numbers. Take a the period of X at f, h the first positive power of Y returning to the X-orbit of f, and $0\le c<a$ with $Y^hf=X^cf$. Commutation gives representatives $(i,j)$ with $0\le i<a,0\le j<h$ and wrap shift c. They are distinct by minimality. So at most $(8n)^3$ choices suffice.

It remains to identify frames sitting over the same vertex. For each of the eight signed permutation matrices g, let $f g$ denote reindexing directions so direction v now points along the old gv. Store its orbit index if present, or an absent mark. For any integer displacement u write $T_u=X^{u_1}Y^{u_2}$. The transport definition is invariant under renaming axes, hence
$$
 (T_u f)g=T_{g^{-1}u}(f g).
$$
Thus the eight entries determine all vertex fibers on the orbit. An absent entry cannot become present elsewhere by invertibility. Collapsing the fibers and keeping step adjacencies recovers the graph. The count of unlabelled graphs is at most C(n), allowing invalid and repeated codes. Giving each graph at most n! labellings, at most $2^n$ spins and energy at least $-6n$ bounds its sector weight by $C(n)n!2^n e^{6\beta n}$.

### 2. A counted family with external edges

Partition the labels into nine ordered groups of k unordered blocks of eight. There are $n!/((8!)^{9k}(k!)^9)$ choices. Give each block the cube graph on three bits, with the binary positions assigned in increasing label order. Even parity vertices are outgoing ports, odd ones incoming. In each parity assign the four ports offsets 1 to 4 in increasing label order.

For every group i modulo nine and offset j from 1 to 4 choose a bijection of its blocks to those of group i+j. Join outgoing port j to incoming port j of the image block. Require the nine offset-one bijections to compose to a k-cycle on group zero. This condition makes all blocks connected through one cycle. The first eight maps are unrestricted, and each target k-cycle determines the ninth. Including all other maps yields $(k!)^{36}/k$ choices.

No two blocks have more than one edge between them. The offsets contain no opposite pair modulo nine. External edges form a matching so a four-cycle containing one would require two such edges between the same blocks. Hence all squares are internal. The graph is simple, bipartite, four-regular and connected. The edges lying in squares recover exactly the cube components. Outgoing offset one at each sorted block gives a directed cycle of length 9k, so specifying which of nine groups contains the block with smallest label recovers every group in order. **Divide the count by nine** to cover these choices.

### 3. Transport and the comparison

Two vertices in one cube share at most two neighbors. Across blocks, a common neighbor must use one external edge between those blocks, since external edges are a matching, so there is at most one. The congestion term vanishes.

In units of 1/8 cancel one unit at each endpoint x,y of the edge. Cancellation is optimal without loss by the triangle inequality. Remaining supplies are three units at x and one at each other neighbor of x. Demands are three at y and one at each other neighbor of y. Every distance is one or three by bipartiteness. The only possible distance-one pairs are x to y and the cross-neighbor pairs given by squares. For an internal edge those two pairs have distinct ends, for an external edge there are none. Using all these pairs minimizes cost. The costs are $8/8$ internally and $12/8$ externally. Each of the n/2 external edges costs $16(1/2)^2=4$ and the remaining curvature terms vanish. Proper spins give $H=-6n+2n=-4n$.

The state count in the denominator must account for the ninefold group ambiguity. To remove it from the ratio, sharpen the numerator count. There are at most $8n$ choices per integer in the orbit code as before, but the identity entry for the root is forced to be the index of f. Thus only seven entries require storage, giving $C(n)/(1+8n)$ codes. Using even one proper spin assignment in the denominator gives
$$
 \frac{[C(n)/(1+8n)]n!2^ne^{6\beta n}}
 {n!(k!)^{27} e^{4\beta n}/[9k(8!)^{9k}]}
 =\frac{9R(n,\beta)}{1+8n}\le R(n,\beta).
$$
Finally $\log(k!)\ge k\log k-k$ yields the asserted bound. This comparison also holds if one restricts to connected four-regular bipartite graphs before summing spins. Additional constraints excluding the cube family require a new comparison.
