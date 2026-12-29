# Independent review of EXP-070 and the exchange theorem

29 December 2026 · [Frozen specification](../../experiments/EXP-070/SPECIFICATION.md) at `de42805` · [Runner](../../experiments/EXP-070/run_exp070.py) at `a77f788` · [Archive](../../results/EXP-070/)

**Hold SPACE at 3/4.** Only H099c passed. Exchange produced three flat surfaces in the 16 paired runs, exactly as many as ordinary cooling. The data support a difference from the spinless control under this protocol. They do not establish the necessity of spins in general.

## Independent checks

I recomputed connectivity, bipartition, degree counts, energy and gaps from all 46 terminal arrays without importing the runner. All graphs were connected. All 36 spin runs obeyed the magnetic bound. All ten spinless controls satisfied the degree bound. They have no magnetic observable.

For each edge of endpoint degrees (d,e), I converted the two half-lazy measures to equal-mass lists of length $2\operatorname{lcm}(d,e)$. I solved a minimum assignment with integer shortest-path costs and summed squared curvatures as rational numbers. The largest absolute discrepancy in RMS curvature was below $5\times10^{-17}$. All 46 spectral dimensions and widths agreed using binomial expansions of ordinary walk traces and Boolean matrix closure within each distance layer. For each of the six flat graphs I checked the four-cycle vertex links, rebuilt the torus from its two listed period vectors, verified graph isomorphism and minimized the nonzero lattice length in the Manhattan norm. The exchange systoles were 8, 6, 6 and the reference systoles were 8, 8, 6.

All six archived cut solver flags indicate optimality. The upper and lower bounds coincide at 12, 15, 18, 12, 15 and 12 in seed order. The [separate verifier](../verification/check_070.py) handles solver reruns and trajectory replay. I did neither here. The archive records 685.42 seconds against a 420-second target, an overrun of 265.42 seconds.

## Frozen decisions

- **H099a fails.** Balance occurred in 12/16 core runs, including 8/10 at 36 vertices, below 13/16 and 9/10. At 36 vertices the three crystals miss the five required, and mean RMS curvature was 0.05310 above 0.05. At 48 vertices the degree-four fraction was 260/288 below 0.92. At 64 vertices seed 3 was balanced but nonbipartite with one frustrated edge. Only 3/4 passed the joint connectivity and bipartition requirement.
- **H099b fails.** Pairing by size and seed, dropping ties and summing exact one-sided binomial tails gave 6 wins and 1 loss for balance (`p = 1/16`), 7 and 3 for degree-four fraction (`p = 11/64`). Both degree means increased. Crystal counts tied and pooled mean RMS curvature worsened from 0.06449 to 0.06665. This compares whole schedules. At 48 vertices the first stage made 4,864,000 spin picks per exchange run versus 304,000 in the reference.
- **H099c passes.** None of the ten controls was bipartite or flat. The paired spin arm won 10/10 on bipartition (`p = 1/1024`) and 9/10 on lower RMS curvature (`p = 11/1024`).

The smallest pooled adjacent swap rates were 87/650 and 44/390 at 36 and 48 vertices. Both pass the local acceptance threshold. The logs nevertheless record only two full cold-to-warm-to-cold trips across the 20 spin exchange runs, both at 36 vertices. The magnitude of magnetization at the end of stage A matched the final magnitude in all 20. These endpoint comparisons reveal neither intermediate crossings nor a mixing rate.

## Mathematical scope

I accept the narrower [Paper XII](../../mathematics/papers/manuscripts/paper_12_replica_exchange.md) claims. The signed degree sum gives the stated bound. With opposite spins across each edge, the energies of the complete bipartite graphs on parts (3,5) and (4,4) and the eight-cycle are respectively −240, −256 and −192. A balanced warm state can therefore reverse the favorable direction. Product invariance and irreducibility of the fixed-temperature period chain follow under the stated common-support assumptions. The seven Lean results cover integer algebra. The probability and support arguments are separate proofs. The original proposal's rapid-mixing and finite-temperature geometry claims remain unsupported.
