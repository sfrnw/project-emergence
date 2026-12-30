# Removing the restriction to multiples of 72

[Protocol](EXTENSION_SPEC.md) frozen at 9c6f6af. Same energy, labels and square-sheet event as [the cube comparison](SHARP.md). Set $k=\lfloor(n-8)/72\rfloor$, $N=72k$, $q=n-N$, so $n\ge80$, $k\ge1$ and $8\le q\le79$. Reserve the last q labels. The following finite bound is sufficient:
$$
 P_n(\mathrm{sheet}\mid m=2n)\ \le\
 \min\left(1,\
 \frac{2^n C(n)n!\,9k(8!)^{9k}}
 {N!(k!)^{27}}\exp\{\beta(2n+45q+32)\}\right).
$$
It applies as well after any weight by edge count positive at 2n, and in the connected bipartite graph ensemble on even n. Thus $\limsup\beta/\log n<3/16$ suffices for suppression along **all sizes** in the unrestricted ensemble.

**Construction and count.** Use the counted connected cubes on the first N labels. Choose a deterministic external edge, for example the lexicographically first unordered external edge, writing u for its outgoing end and v for its incoming end. Their parity in their canonical cubes is even and odd respectively. Each block has eight external edges. Removal leaves the graph connected since a connected even-degree graph has no bridge by parity of the sum of degrees on either side of a cut.

On even q use a bipartite circulant with two sets of q/2 vertices. Left i joins right i+j modulo q/2 for j=0,1,2,3. On odd q use the circulant with steps ±1, ±2. Both are simple connected four-regular graphs. Choose an edge xy with x on the left in the bipartite case. Replace uv and xy by uy and xv. The result is simple, connected and four-regular. On even sizes the bipartition extends by taking x on the same side as u. The only two edges crossing the fixed label partition identify both old endpoints on each side. Removing the crossing edges and restoring the two deleted edges is an inverse. The lower graph count is therefore $N!(k!)^{27}/(9k(8!)^{9k})$ without further division.

**Local change.** Every retained base edge still has its original squares since uv was external. No new cycle of length at most five crosses the cut. It would have to traverse both crossing edges and an alternative u-to-v path of length at least five in the old base. Thus no triangle or pentagon can affect a retained base edge. The distance between opposite neighbor ports is one for a square and otherwise three. Equality of ports or a two-step shortcut would require a triangle or a pentagon (remove repeated vertices). The residual assignment in SHARP.md therefore still gives the same costs, including for the incident edges. Neither new crossing edge is in a short cycle, so each costs 4. In particular a conservative upper bound for total curvature energy is $2N+16(2q-1)+32$, allowing cost 16 on every new or block edge.

Within the base, common-neighbor counts cannot increase. A cross pair has at most two common neighbors because each endpoint has at most one crossing edge. Within the new block no pair gains a common neighbor from outside. For $0\le c\le4$ the congestion penalty before η is at most c. Summing common neighbors within the block gives at most $6q$ since each of its q possible centers has degree at most four. The penalty costs at most $3q$.

Choose proper base spins. The spin energy of the $2N-1$ retained base edges is $-3(2N-1)$, while the other $2q+1$ edges cost at most $3(2q+1)$. The total energy above $-6n$ is at most
$$
 (12q+6)+(2N+32q+16)+3q=2n+45q+22\le 2n+45q+32.
$$
The numerator follows from the sheet code bound with all spin assignments. The log ratio divided by n is bounded above by $-(3/8)\log n+2\beta+O(1)+O((\log n+\beta)/n)$ since q is bounded and $n!/N!\le n^q$. This yields the limit. The bound is intentionally conservative and supplies no conclusion for the two historical small sizes.
