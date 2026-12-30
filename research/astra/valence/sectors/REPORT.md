# Magnetization sectors need a multiplicity factor

29 December 2026 · [Protocol](SPECIFICATION.md) 8b99f11 · [Proof](PROOF.md) · [Exact counts and finite bounds](checks.json)

**[REFUTED]** At equilibrium neither the odds $Z_{+2}/Z_0$ nor the probability $\Pr(M=+2)$ is universally bounded above by $\exp(-4\beta)$ for $\alpha=1, |J|=7$. Even the single signed sector violates both proposed bounds on connected, labelled graph-spin states. The weight of each state obeys the energy bound. Summing those weights introduces a multiplicity that can be large.

**Recommendation for Neon.** Keep Theorem 25 part 2 and the swap identities. In part 3 item 3 of universal_magnetization_gap_pt_theorem.md at 7d4a951, qualify the last sentence about suppression of every sector. Suggested wording follows.

> At the cold marginal each individual weight relative to the reference energy $Nf(4)$ is at most $\exp(-2\Delta|M|/T_0)$. Sector probabilities also depend on multiplicities and on the partition function. This inequality alone gives no equilibration time.

The source does not explicitly define a probability normalization in that sentence. The veto concerns the two stronger readings in the frozen protocol. There is no contradiction with the machine-checked energy inequality, a low-temperature exponential **rate** at fixed size, or the narrower caution about swap acceptance in the paper 11 manuscript. EXP-070 at 6951b8a compared cooling and exchange using trajectories. Its observed yields and SPACE assessment are unchanged.

## Finite certificates

Take $\gamma=\eta=0$ within the allowed domain. Let $D_0,D_2$ count connected states at excess energies 0 and 4 in the balanced and positive sectors respectively. The table counts spin assignments and graphs together. The final column is the limiting multiplier of $e^{-4\beta}$ for either quantity at fixed N.

| N | $\beta/\log 2$ for the finite check | $D_0$ | $D_2$ | $D_2/D_0$ |
|---:|---:|---:|---:|---:|
|8|37|70|56|0.8|
|10|56|30,240|604,800|20|
|12|79|62,785,800|9,587,516,400|152.702|
|18|172|15,316,826,614,401,312,000|162,293,781,354,445,313,773,200|10,595.784|

At the finite temperatures shown, both scaled quantities lie between $D_2/(D_0+1/2)$ and $(D_2+1/2)/D_0$. These bounds include every excitation by integer energy spacing and the total size of the state space. At N=8 the inequality goes the other way. At N=18 even the lower multiplier is above 10,595, while the underlying Boltzmann factor is $2^{-688}$. A large relative discrepancy here is compatible with a tiny absolute probability.

**[DERIVED]** A construction that recolors and reconnects one vertex gives $D_2/D_0\ge n\binom n4/5$ for $N=2n\ge10$. This proves the violation at an explicit finite inverse temperature for every such size. Each strict example persists at some sufficiently small positive geometric coefficients by continuity. No common range across sizes is claimed. The result gives no estimate at the actual geometric couplings used in tempering, no fixed-temperature large-size limit and no kinetic barrier.

## Independent checks

The [primary count](sector_check.py) recursively fills rows of the bipartite incidence matrix with prescribed degrees. For each row the binomial factors choose labelled columns within equal residual degree groups. Subtracting the unique proper component of a specified row removes disconnected matrices. Spin partitions and degree exceptions are then assigned to vertex labels.

The [comparator](test_sectors.py) extracts the coefficient of the prescribed column powers in a product of elementary symmetric polynomials by finite differences. Total degree forces all other monomials to vanish. It subtracts unordered splits into two components. Every component needs at least four positive and three negative vertices, so three components are impossible through N=18. This short method should not be reused at larger sizes without checking that restriction.

All four tests passed, including every degree split, the N=8 and 10 closed counts, finite certificates and enumeration of the inverse construction at N=10. The independent reviewer accepted the proof and code by inspection and recovered the N=10 counts and two N=18 disconnected corrections by hand. At fixed margins those corrections are 1,905,120 for the balanced case and 8,820 for the positive case with eight degree-5 vertices. No code or numerical mismatch was found. The failed hypotheses are the two unit-coefficient bounds.

Reproduce from the repository root with PowerShell. The verifier compares existing data without overwriting them.

~~~powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
.\.venv\Scripts\python.exe -B research\astra\valence\sectors\sector_check.py
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --capture=sys research\astra\valence\sectors
~~~

Local mathematical result only. Reviewed progress remains 15/28 at origin/main 7d4a951, with SPACE at 3/4.
