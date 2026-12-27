# A01 | Intrinsic square surfaces and exact-sector entropy

Frozen before implementation and census, from ff09fd3. Scope is the Astra subtree only.
The four historical hits and the shifted-seam construction were seen in the preceding
referee audit. They are regression controls. No EXP-040 outcomes are used.

## Question and ensemble

Among all connected simple graphs on N vertices whose complex of **all** simple
four-cycles is a closed locally Euclidean unit-square surface, how much labelled
mass is lost to thin shapes? The primary sector requires bipartiteness, equivalent
here to admitting a proper two-coloring. It represents the zero-defect states at
J<0, 2 lambda > |J| and gamma, eta > 0. Each graph has two such spin states.
Also report the entire spin-blind surface sector and the nonbipartite complement.
The latter need not have zero curvature. Never fold in branched graphs, excited
states, dynamic success probabilities or thermodynamic-limit claims.

## Definitions and tests

- N = 36, 48, 64, 72, 96, 144, 240, 480. Enumerate square-grid translation
  lattices in Hermite normal form modulo square symmetries and both kinds of
  fixed-point-free glide quotients. Include precisely minimum graph displacement
  greater than four. Justify coverage, absence of duplicates and that cutoff.
- The classifier consumes adjacency alone. Recover the deck group by developing
  ordered local frames along edges. Report a canonical translation basis, torus
  or axial/diagonal Klein type with glide data, spin-blind acceptance and
  bipartition, exact graph systole L (fewest edges in a noncontractible loop),
  and aspect ratio (longer/shorter Euclidean successive minima of the translation
  lattice, i.e. the orientable double cover for Klein). Keep aspect separate from L.
- Compact means L >= sqrt(N). Thin means L <= 0.75 sqrt(N). Report the open
  interval between them separately. Use integer comparisons. One unlabelled
  class contributes N! / |Aut| labelled graphs, or reduced mass 1 / |Aut|.
  Report exact rational totals by class, topology and shape and compare with
  equal-class counting. Analyze each size separately without pooling.
- A01-H1 (directional, primary) predicts strictly more compact than thin labelled
  mass in the bipartite sector at **every** listed size. One tie or reversal
  refutes it. A01-H2 predicts that the compact share under labelled weighting
  is at least the compact share under equal-class counting at **every** size
  in that sector. Any decrease refutes it. Empty primary cells are unresolved.
  Also report the count of failures. No nominal sampling errors or p-values
  apply to an exhaustive census. These are finite conjectures, not selection gates.

## Verification and release

- Compare every generated class with an independent graph canonical form and
  automorphism count (BLISS). Require exact class recovery from adjacency,
  no BLISS duplicates per N, correct bipartition, and invariance after fresh
  numeric-order rebuilds under reversal and permutation (fixed seed 10101).
  Check systoles independently on small examples using lifted paths or a
  shortest-cycle test. Any mismatch blocks release until explained and fixed.
- Scan both complete EXP-036 and EXP-038 archives without using outcome flags
  or spins as filters. Require exactly the four known 36-vertex hits, known
  topology and automorphism orders 72,24,24,72, with one repeated Klein class.
  Test odd shifted seams at 36 and 48, the thin products C6 x C24 and C6 x C80,
  twin blow-ups including C24[2K1], short wraps and malformed inputs. Include
  tests of both glide types, integer weights and threshold boundaries.
- Use Python from the prescribed environment. Run pytest with bytecode and
  cache disabled. Save deterministic per-class data, grouped totals, archive
  identifications, reproducible commands, completeness argument, independent
  skeptical review, limitations and the proof re-audit here. Budget one CPU
  process, 30 minutes per census and 50 MB saved data. Abort on unresolved
  checks. Preserve the frozen specification and document any deviation.
