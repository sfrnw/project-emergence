# Width from a sequence of return probabilities

28 December 2026 · SPACE · [Protocol](SPECIFICATION.md) frozen at 42e7cba · [Data](measurements.json)

**An exact short sequence identifies the registered width bin on a square-grid quotient. A single later return probability fails to order thin and compact surfaces.** A detection floor of $10^{-12}$ also changed 87 of 1,048 exact classifications. These results concern intrinsic width after the square covering has been established. The four historical crystals remain compact by A01's rule. No stage promotion follows.

## 1. Why the short sequence works [DERIVED]

Assume the square plane with its unit cells covers the given connected finite cell surface. Require four distinct graph neighbors and use every incident direction once. Let $L$ be the length of the shortest noncontractible closed **edge walk**, with each edge of length one. This is a combinatorial systole. The shape bins here are those of A01.

Take $P=(4I+A)/8$. Define $R(t)=\mathrm{tr}(P^t)/n$ and let $B(t)$ be the return probability on the infinite square grid. The excess $D(t)=R(t)-B(t)$ compares the same lazy rule. One can first subtract the stationary contribution $1/n$ from the graph observation, in which case the corresponding reference is $B(t)-1/n$. At a fixed n this common shift cannot change any ranking. There is no uniform stationary distribution on the plane.

**Proposition.** The first t with $D(t)>0$ equals L.

**Proof.** Fix a start vertex and a lift. Each walk has one lift from this point. It returns to the start in the quotient precisely when its lifted endpoint is in the fiber of the starting vertex. Paths ending at the chosen lift contribute exactly $B(t)$ for every vertex, because all directions and holding probabilities are preserved. Other endpoints in the fiber contribute nonnegative mass. They correspond exactly to noncontractible loops since the square plane is simply connected. Removing holds leaves an edge walk, so before L no such endpoint contributes. At L at least one vertex has such a return of positive probability. Averaging over all vertices preserves this strict inequality even when only some starts contribute. No orientation or vertex transitivity is needed. A single starting vertex need not see the earliest excess.

Set $h=\lceil\sqrt n\rceil-1=\lfloor\sqrt{n-1}\rfloor$. With no excess through h, $L^2\ge n$ and the bin is compact. Otherwise read the first crossing and classify as thin if $16L^2\le9n$ and intermediate otherwise. A compact result does **not** specify L. This algorithm needs neither a layout nor deck labels once the hypothesis is certified.

**Scope controls.** A 6 by 24 and a 12 by 12 periodic grid agree through five steps. At step six the narrow grid adds $2/8^6$ per vertex while the wide one adds zero. Both have 144 vertices. On a periodic 4 by 6 grid the chosen elementary cells give a genuine covering, but 24 edges lie in three graph squares. Filling all graph squares would change the cell complex. A four-regular bipartite graph with parts indexed by integers modulo 13, joining i to i+{0,1,3,9}, has no squares because every nonzero difference occurs once. Its fourth return excess is **negative**, $-8/8^4$, missing the eight oriented square traversals per vertex. A nonnegative measured prefix alone cannot certify the covering.

## 2. Benchmarks and falsifications [OBSERVED]

The [runner](study.py) reads A01's two CSVs by immutable commit 658b5f2854bbdee986c985b293757d9b90a4b2d4. It does not generate a new census. Counts are by isomorphism class, without labelled-state weights. The bipartite subset is inside the full catalog. Each table entry gives **thin / compact / total**. The gap is minimum thin minus maximum compact excess at $t=n/4$. Intermediate classes enter only the prefix tests. Positive gaps pass. A dash means no thin comparator. All extremal ties and exact numerators are saved in the data file.

| n | Bipartite | Gap | All | Gap | Floor errors, bipartite / all |
|---:|---:|---:|---:|---:|---:|
|36|0 / 10 / 10|—|6 / 19 / 27|+0.00414929|0 / 0|
|48|0 / 10 / 20|—|9 / 18 / 41|+0.00136682|0 / 0|
|64|2 / 15 / 17|+0.00212144|7 / 23 / 33|+0.00212144|0 / 0|
|72|10 / 8 / 30|+0.00042921|23 / 21 / 65|−0.00001813|0 / 0|
|96|10 / 18 / 42|+0.00038991|27 / 30 / 81|+0.00038991|0 / 0|
|144|24 / 36 / 65|−0.00017248|59 / 58 / 129|−0.00040927|0 / 0|
|240|39 / 51 / 117|+0.00002520|84 / 79 / 232|+0.00002520|0 / 11|
|480|93 / 87 / 225|−0.00010920|185 / 160 / 440|−0.00010920|34 / 76|

1. **Exact truncated prediction passes.** All 1,048 labels matched, including 526 bipartite classes. Every first crossing matched L when L was within the observed horizon. All compact prefixes lacked a crossing.
2. **Single-time separation [REFUTED].** The bipartite comparison failed at two of six eligible sizes. At n=144 the thin axial Klein bottle axial-8-18-0 (L=8) gives 0.000428075 while the compact twisted torus torus-24-6-6 (L=12) gives 0.000600554. At n=480 the corresponding pair axial-16-30-0 and torus-40-10-12 gives 0.000068714 and 0.000177912. The full catalog also reverses at 72. At a later time the number and placement of returning paths matter alongside their shortest length. This refutes the specified threshold ordering only.
3. **Detection-floor invariance [REFUTED].** At the stated absolute floor, 117 classes had a delayed or missing crossing within the horizon. Of these, 26 thin classes became intermediate and 61 intermediate became compact. In the bipartite subset the changes were 11 and 23 respectively. For example, on a 20 by 24 torus the only nonzero prefix excesses through h=21 are $2/8^{20}$ and $168/8^{21}$. Neither exceeds the floor. This is a deterministic loss of information. No measurement noise was simulated.

## 3. Historical graphs and independent checks

The four original adjacency matrices give zero excess through h=5. At t=6 the independent check found the following nonzero integer trace differences $n8^tD(t)$. The repeated Klein class appears in two archives.

| Archive and seed | A01 deck | Difference at 6 | D(9) |
|---|---|---:|---:|
| EXP-036 s1 | torus-36-5-1 | 432 | 0.000605106 |
| EXP-036 s4 | diagonal-6-6-0 | 768 | 0.001037598 |
| EXP-038 s0 | diagonal-6-6-0 | 768 | 0.001037598 |
| EXP-038 s3 | torus-18-4-2 | 1080 | 0.001441956 |

At this size every bipartite class in A01 is compact. These four observations cannot establish preferential selection. The recovered labels describe supplied terminal graphs only.

**Arithmetic.** For the prefix, multiply integer adjacency operators $4I+A$ up to half-time and take row inner products for even and odd powers. Each diagonal is at most $8^t/2$ for positive t because no entry of P exceeds 1/2, a bound preserved by averaging. Products and partial sums are nonnegative, so signed 64-bit rows are safe through t=21. The trace uses unbounded Python integers. The plane count at t is the sum over even j of $\binom tj4^{t-j}\binom{j}{j/2}^2$. After choosing moving steps, the two diagonal coordinates change by independent signs. The threshold comparison uses integer multiplication.

**Late time.** Sum the grid kernel over translation images of zero. For Klein quotients also sum over the translated glide displacement for each starting point. Divide the total over a translation cell by two since each Klein vertex has two lifts there. A separate eigenvalue calculation on all quotient adjacencies differed by at most $9.41\times10^{-16}$ in absolute return probability. Direct integer recurrence on graph automorphism orbit representatives agreed for all 23 distinct extremal classes and all four archive matrices. Archive results survived rebuilding with permuted numeric labels. Scores and rankings use integer counts, never spectral rounding.

**Skeptical review.** A separate reviewer independently reproduced all class prefixes and late values from binomial counts and coset congruences, and checked the four historical matrices by integer powers through t=9. The review distinguished the 4 by 6 warning from a graph without a square covering. The additional girth-six regression checks that distinction. This was an ordinary review of one study.

**Reproduction.** The data file contains per-class prefix numerators, late traces, numerators and group extrema. Repeating the runner checks the archived content without overwriting it. The Git object for A01 must remain available locally.

~~~powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$d = 'research\astra\valence\returns'
.\.venv\Scripts\python.exe -B "$d\study.py"
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --capture=sys $d
~~~

Six scoped tests passed. Historical context and source scope are recorded in the protocol. This decision covers physical interpretation, mathematical proof, exact and numerical computation, information loss, network shape, skeptical review, provenance and research direction. The next question is whether small positive defect density can be distinguished from an exact sheet in the Gibbs measure.
