# Flat surfaces can carry substantial weight in thin shapes

[All research topics](../../README.md) | [Geometry and scaling](../../geometry/README.md) | A01

**27 December 2026 | Both preregistered predictions refuted**

The census contains **1,048** spin-blind square surfaces up to graph isomorphism
across eight sizes. **526** are bipartite and therefore support the antiferromagnetic
zero-defect sector. At 480 vertices, thin shapes carry **37/58 (63.79%)** of
the labelled graph mass in that sector. Compact shapes carry **223/986 (22.62%)**.
The short loops occur on genuine closed flat surfaces. Excluding branched graphs
alone cannot exclude this mechanism.

All four historical crystals pass a spin-blind scan of all 112 archive entries.
They represent three classes. At 36 vertices the minimum permissible bipartite
systole already meets the compact threshold. Those four hits therefore supply
no evidence for an additional preference for compact shapes.

**Decision.** No new stage credit. The separate [proof re-audit](proof_reaudit_ff09fd3.md)
supports restoring the two previously withheld proof credits at ff09fd3.
No EXP-040 data entered this study.

## Related animation from A04

How does a change travel on a surface from the census? In this later
experiment both panels start with the same three differences. The graph
stays fixed while the camera rotates. This example uses 48 vertices.

![A04 rewind with intrinsic and balanced routes](../A04/preview.gif)

[Play A04](https://sfrnw.github.io/project-emergence/transport/split.html) |
[A04 report](../A04/REPORT.md) | [All animations](../README.md)

## 1. Registered comparisons

[Specification](SPECIFICATION.md) frozen in 26ee8a2. [Amendment 1](AMENDMENT_1.md)
frozen in bb315c4, also before code, preserved the original long-period subset
and added legitimate odd systole-three surfaces to the spin-blind census.
The primary comparisons were unchanged.

For each N, count labelled graphs uniformly conditional on the exact bipartite
sector. A class has weight N! / |Aut|, with a common factor of two for proper
spin assignments. Divide out N! and work with rational mass 1 / |Aut|.
L is the shortest noncontractible closed edge walk. Compact means L^2 >= N.
Thin means 16 L^2 <= 9 N. The interval between those thresholds is intermediate.
The word compact here denotes the registered shape bin. All the surfaces are
topologically compact.

| N | All classes | Bipartite classes | Bipartite reduced mass | Compact % | Intermediate % | Thin % | Compact %, equal classes |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 36 | 27 | 10 | 47/288 | 100.00 | 0.00 | 0.00 | 100.00 |
| 48 | 41 | 20 | 25/96 | 44.00 | 56.00 | 0.00 | 50.00 |
| 64 | 33 | 17 | 79/512 | 89.87 | 0.00 | 10.13 | 88.24 |
| 72 | 65 | 30 | 169/576 | 20.71 | 39.05 | 40.24 | 26.67 |
| 96 | 81 | 42 | 31/96 | 33.87 | 33.87 | 32.26 | 42.86 |
| 144 | 129 | 65 | 431/1152 | 44.78 | 7.42 | 47.80 | 55.38 |
| 240 | 232 | 117 | 19/40 | 30.48 | 18.42 | 51.10 | 43.59 |
| 480 | 440 | 225 | 493/960 | 22.62 | 13.59 | 63.79 | 38.67 |

- **A01-H1 [REFUTED].** Compact mass was required to exceed thin mass at every
  size. It lost at 72, 144, 240 and 480. At 96 it won by only 1/62 of total mass.
  The wins at 36 and 48 are structurally easy. Thin bipartite shapes are impossible
  there because L is even and at least six.
- **A01-H2 [REFUTED].** Labelled weighting lowered the compact share at 48, 72,
  96, 144, 240 and 480. It left the share unchanged at 36 and raised it at 64.
  For example, 36 of the 65 classes at 144 are compact, but those classes get
  only 193/431 of the mass.

At 480, multiply every reduced weight by 8N. The resulting integer totals expose
the mechanism.

| Family | Classes | Compact weight | Intermediate weight | Thin weight |
|---|---:|---:|---:|---:|
| Torus | 195 | 320 | 156 | 252 |
| Axial Klein | 14 | 0 | 44 | 438 |
| Diagonal Klein | 16 | 126 | 68 | 568 |
| Total | 225 | 446 | 268 | 1258 |

The torus comparison alone favors compact shapes. Only 30 of 225 classes are
Klein bottles, yet they contribute 1006 of the 1258 thin units. A diagonal
glide with parameters (6,80) has only 24 automorphisms, giving 160 units by
itself. The labelled count rewards small symmetry groups. It is unsafe to
extrapolate a torus-only entropy calculation to all closed square surfaces.

These are exact conditional counts. There is no sampling interval. A simulator
with finite cooling time may visit the classes in completely different proportions.
The analysis assumes uniform labellings, fixed N, hard connectivity and the
specified exact energy sector. It yields no partition function over defects,
equilibration claim or large-size estimate from a fitted slope.

## 2. Recognition from adjacency

Call classify(g) in [surface.py](surface.py) with a NetworkX graph. It returns an
immutable Deck, or raises NotSurface. The archive scan ignores spins and outcome
flags. No vertex coordinates, ordering conventions or input faces are required.

1. Require a connected, simple, undirected 4-regular graph. At each vertex u,
   every pair v,w of its neighbors forms one link edge per common neighbor
   other than u. Multiplicity above one is forbidden. Missing link edges must
   form a perfect matching of the four directions. The link is therefore C4.
   This enforces two faces per edge and angle sum 2 pi. Every simple square
   is used. Even triangles are permitted if all link checks succeed.
2. Develop an arbitrary vertex into the origin with an arbitrary adjacent pair
   of directions as a unit frame. Across an edge the reverse direction is fixed,
   the opposite direction continues straight, and the two transverse directions
   are propagated by their unique fourth corners. Store one frame and position
   per vertex along a breadth-first tree. A second arrival gives the signed
   permutation matrix and offset mapping the stored lift to the arrival.
   The non-tree edges generate the fundamental group before imposing face
   relations. Their developed maps therefore generate the full deck group.
3. Compute the translation kernel using one glide representative t with linear
   part F when present. Include pure translations, their F-images, differences
   of glide offsets and t+Ft. These generate all even words because two odd
   maps differ by a translation and conjugation acts by F. Reduce to integer
   Hermite normal form (HNF) and check the index. Normalize the resulting
   quotient as below. A different tree, root or frame conjugates the deck
   group by a grid symmetry. Graph bipartition is checked independently.

For a connected simple graph, the link test is both necessary and sufficient
for the specified flat surface. Every accepted bipartite graph admits exactly
two proper colorings. A common-neighbor count of three would give repeated
link edges. The degree, link and coloring conditions then imply zero lazy
Ollivier curvature by the local matching theorem. The converse follows from
the energy bound and positive congestion penalty in proof 12. This identifies
the primary ensemble. The spin-blind sector permits short odd cycles and need
not have zero transport curvature. At zero congestion penalty a flat energy
minimum need not be a surface.

## 3. Why the census is exhaustive

The surfaces themselves were classified before us by C. Thomassen (Trans. AMS, 1991), as described in [Wang, Cong and Xu](https://arxiv.org/abs/2610.03770). We list them by symmetry and count their labelings. The weight 1/|Aut| is the symmetry number of statistical mechanics, [measured on clusters of spheres](https://people.seas.harvard.edu/~vnm/pdf/Meng-Science-2010-postprint.pdf).

A finite closed flat unit-square surface is complete. Its simply connected
Euclidean cover develops to the plane. Starting from one square, continuation
across sides gives the standard grid. Its deck group is a free cocompact subgroup
of the grid symmetries, integer translations extended by the eight signed
coordinate permutations D4. Conversely such a subgroup gives a square tiling
quotient, subject to the all-square check below. Any graph isomorphism takes
all four-cycles to all four-cycles and extends over their squares by isometries.
It lifts to a grid symmetry. Thus the relevant equivalence is conjugacy inside
the grid group, including changes of origin. No arbitrary continuous rotation
or change of integer basis of the ambient grid is allowed.

### Translation case

An orientation-preserving plane isometry with nontrivial rotational part fixes a
point, so every orientation-preserving deck map is a translation. With no
orientation reversal the lattice has index N. Its HNF generators are (a,0),
(b,c) with ac=N and 0<=b<a. Enumerate every divisor a and every such b.
Keep the lexicographically least HNF under D4. The torus graph automorphism
order is N times the lattice stabilizer order, i.e. 8N divided by its D4 orbit
size. Bipartition requires a and b+c even, since every generator must preserve
the checkerboard coloring.

### Glide case

Two different reflection matrices would multiply to a forbidden rotation.
Up to D4 the only possibilities are reflection in an axis or in a diagonal.
Project the group onto the invariant axis by x or by x+y respectively. The
kernel consists of perpendicular translations, since a reflection with zero
axial shift would fix a line. The image is p times the integers. An element
projecting to p must reverse orientation, otherwise it and the kernel generate
only translations. The primitive perpendicular generator and this glide
generate the group. In both cases p,q>0 and pq=N, as the translation double
cover has index 2pq.

| Family | Glide | Perpendicular translation | Square of glide | Bipartite iff |
|---|---|---|---|---|
| Axial | (x+p,k-y) | (0,q) | (2p,0) | q and p+k even |
| Diagonal | (y+p,x) | (q,-q) | (p,p) | p even |

For the axial family changing the glide generator adds a multiple of q to k,
and changing origin adds an even integer. Thus take 0<=k<gcd(2,q). For the
diagonal family changing origin adds an arbitrary (j,-j) to the offset, giving
the displayed unique representative. Reflection of coordinates or inversion
of the glide creates no further identifications. The two types have distinct
linear conjugacy classes in D4.

Every automorphism lifts, so its group is the grid normalizer modulo the deck
group. The grid group has index 8N over the deck group (eight ordered frames
per quotient vertex). The normalizer index is the number of conjugate subgroups.
Axial subgroups have two possible axis directions and q/gcd(2,q) offsets per
direction. Diagonal subgroups have two axis directions and q offsets each.
Hence the automorphism orders are **4p gcd(2,q)** and **4p**, respectively.
For fixed p these stay bounded as the transverse period grows. This explains
the large labelled weights of several thin Klein families.

### Period test, systole and aspect

The shortest noncontractible graph loop is the least Manhattan displacement
of any grid vertex by a nonidentity deck element. A lifted loop joins such
a pair, and a shortest grid path between them projects to a witness.
For translations minimize

    |a i + b j| + c |j|  over integer (i,j) != (0,0).

Start at a, consider positive j while cj can improve it, and minimize the
horizontal residue modulo a. For axial glides the displacement has odd multiple
of p in the first component and k+jq-2y in the second, giving minimum p+k
in normal form. Diagonal glides have displacement sum an odd multiple of p,
and (p,0) is attained. Take the smaller of translation and glide minima.

A unit displacement gives a loop edge. A displacement of two identifies two
neighbors of a midpoint. Excluding those, a nonidentity displacement of four
projects a shortest lifted path to a simple four-cycle. An interior repeat
would require displacement one or two, or leave a loop at closure. This cycle
would be noncontractible despite every four-cycle being filled. Conversely,
if 1, 2 and 4 are absent, all simple four-cycles lift closed by checkerboard
parity and are precisely unit squares. This proves the cutoff. Three alone is
harmless. In particular C3 x C12 is accepted. A glide of minimum three can
also realize length four if it changes parity between offsets. The axial
test explicitly solves k+jq-2y = 4-p for p<=4. Translation norm four is
checked directly. The long subset excludes all systole-three surfaces.

Aspect uses the translation lattice of the torus or of the Klein orientation
double cover. Gauss reduction gives basis vectors u,v with |u|<=|v| and
2|u dot v|<=|u|^2. For coefficient of v equal to +/-1, adding multiples
of u cannot shorten v. For coefficient magnitude at least two the perpendicular
component alone is at least sqrt(3)|v|. Thus these are successive Euclidean
minima. The reported aspect is |v|/|u|. It is a different observable from the
graph systole. In particular a diagonal glide may be shorter than any translation.

## 4. Validation and independent challenge

The graph generator in [census.py](census.py) folds one translation cell by
the glide involution when present. Every one of the 1,048 classes was rebuilt,
classified from adjacency, compared to BLISS canonical adjacency and automorphism
order, and checked under reversal and a fresh numeric-order permutation with
seed 10101. No collisions or disagreements occurred. There were 870 tori,
109 axial Klein and 69 diagonal Klein classes. The bipartite counts were
430, 41 and 55. The 43 systole-three cases added by the amendment are all
outside the primary sector.

**Independent mass count.** Every bipartite torus lattice lies in the even
checkerboard lattice. In its (1,1),(1,-1) basis the index is N/2, and the graph
norm is twice the maximum norm. Enumerate HNFs there without canonicalizing
and add 1/(8N) per surviving HNF. Orbit-stabilizer gives exactly the desired
mass. Adding the Klein contributions by divisors reproduced every bipartite
family-by-systole mass. No test uses rounded percentages to decide a gate.

**Independent reviewer.** The separate Role 6 reviewer reported matching all
1,048 classes and all 128 grouped rows via finite abelian generating pairs
for the torus case and layer displacements for the Klein case, without project
imports. A separate VF2++ archive check also matched all four hits. The
reviewer caught the pre-code odd-period omission and then a helper bug for
axial (3,5,0), where an odd transverse period allows both displacements three
and four. The latter case lies outside every registered even size. I fixed
the parity test, added regression coverage, reran the entire census and
obtained identical SHA-256 digests for all three CSV files. The reviewer
accepted the amended census subject to passing tests.

**30 tests passed.** Independent opposite-pair faces and real boundary ranks
verified orientation on all 68 classes at 36 and 48. A separate shortest
nonzero mod-two homology search on those classes also matched every L.
It reduces fundamental cycles of BFS trees rooted at every vertex modulo
square boundaries. A shortest nonboundary has a root on it. Its edges give
fundamental cycles of length at most that of the original cycle, and at least
one must have nonzero class since they sum to it. This is a comparator, not
an assumption that every noncontractible loop has nonzero mod-two class.
The tests also compare quotient links to analytic admissibility on all
candidate representatives at sizes 1 through 49.

| Archive or control | Recovered type | L | Aspect | Aut |
|---|---|---:|---:|---:|
| 036 no_cn2_af_ricci_sa_wolff s1 | torus (36,5,1) | 6 | 1.38675 | 72 |
| 036 no_cn2_af_ricci_sa_wolff s4 | diagonal (6,6,0) | 6 | 1 | 24 |
| 038 pure_3term_eta00 s0 | diagonal (6,6,0) | 6 | 1 | 24 |
| 038 pure_3term_eta00 s3 | torus (18,4,2) | 6 | 1.84391 | 72 |
| C6 x C24 | thin torus | 6 | 4 | 576 |
| C6 x C80 | thin torus | 6 | 13.33333 | 1920 |

Shifting the vertical seam by one on 6 by 6 and 6 by 8 produces valid
nonbipartite tori, each with L=6. Twin blow-ups of cycles of lengths 6, 8,
24 and 80 fail the link test. Products with a length-four wrap and the
four-cube also fail. Metrics computed only on bipartite successes would
miss valid spinless surfaces.

## 5. Additional analytic consequence after the census

**A fixed-systole family retains positive conditional mass along an infinite
size sequence.** This is a separate derivation suggested by the data and
reviewed independently. It was not a registered empirical prediction.

Let N=6r for prime r>=5. In checkerboard coordinates the torus index is 3r.
There are sum_{d|3r} d = 4(r+1) sublattices by HNF. Exactly eight fail the
period bound. Indeed a forbidden nonzero vector has maximum norm at most
two. If it is twice a primitive vector, that primitive vector belongs too,
since multiplication by two is invertible in the odd-order quotient.
There are (24-8)/2=8 primitive rays in that box up to sign. Each determines
one index-3r sublattice containing it, by taking the unique index-3r subgroup
of the infinite cyclic quotient by its span. Two such rays cannot occur
together since 3r would divide a nonzero determinant of magnitude at most
eight. The torus mass is therefore (4r-4)/(48r) = (r-1)/(12r).

The divisor and parity conditions leave only axial (r,6,1) and diagonal
(6,r,0), (2r,3,0). All three Klein classes have L=6. Their combined mass
is 1/(8r)+1/24+1/(8r). Consequently their exact share is

    (r+6)/(3r+4)  ->  1/3.

For primes r>=11 these classes are thin. The thin share along this sequence
has liminf at least 1/3. Other thin tori can contribute too. This rules out
universal suppression of bounded-systole surfaces by labelling alone in
the exact sector. It makes no claim about the full positive-temperature law.

## 6. Reproduction and handoff

From the repository root, using the specified Python 3.13.2 environment
(NetworkX 3.7, igraph 1.0.0 and NumPy), run in PowerShell

    $py = '..\project-emergence\.venv\Scripts\python.exe'
    $env:OPENBLAS_NUM_THREADS = '1'
    $env:OMP_NUM_THREADS = '1'
    $env:MKL_NUM_THREADS = '1'
    & $py -B research\astra\A01\census.py
    & $py -B -m pytest -q -p no:cacheprovider --capture=sys research\astra\A01\test_a01.py

[Classes](classes.csv) gives the canonical key and translation basis
(tx,0),(shear,ty), canonical glide offset, bipartition, L, shape, aspect,
automorphism order and exact weights. Read large labelled counts as integers.
[Totals](totals.csv) contains overlapping views (all, long, bipartite,
nonbipartite) and family subtotals. Only the bipartite all-family rows carry
H1 and H2. [Archive](archive.csv) maps unfiltered scan positives to keys.
The census is deterministic and writes these three tables after all checks.
The files together occupy under 1 MB. The run fit the single-process budget.

For A02, retain the original graph and its canonical key, L, normalized L,
topology and parity for every success and the rejection reason for each failure.
Compare dynamics on the same intrinsic classes before attributing differences
to the generation rule. At 48 every bipartite hit has L=6 or 8, giving a
natural preregistered split. The registered thin bin is empty there. Include
a larger admissible size or a long thin positive control to test sensitivity
to a genuinely narrow direction.
