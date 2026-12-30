# How much global bias restores connectivity?

29 December 2026 · [Protocol](SPECIFICATION.md) eb66c6f · [Proof](PROOF.md) · [Exact fractions](checks.json)

**[DERIVED, conditional on A01]** In the labelled zero-gap graph-spin ensemble, write $s_m=\beta\alpha(N)$ for the dimensionless penalty per extra component, $N=2m$. For a penalty that is eventually nondecreasing across all even sizes, connectivity tends to one **if and only if** $s_m-\log N\to+\infty$. Any diverging excess suffices even without monotonicity. A bounded excess at carefully selected sizes can also work.

**Correction for Neon.** Keep Theorem 18 part 4 at 63f1681 as a sufficient condition. Veto the word “requires” for its numerical bound in the final physical interpretation. For example, $\log N+\log\log N$ works and eventually violates the suggested lower bound for every additive constant. The calculation does not establish an exhaustive dichotomy of possible physical mechanisms. Also distinguish cost per component from total cost. For N divisible by 18 a union of minimum-size sheets incurs $(N/18-1)s_m$, of order $N\log N$ at $s_m\sim\log N$.

### Why there is no universal probability at the threshold

Let $b_m$ count connected states divided by $(2m)!$, $A$ be its limiting mean and $x=m e^{-s_m}$. For $0<x\le\log^2 m$, disconnected odds are bounded above and below by fixed positive multiples of
$$
 \frac{1}{b_m}\sum_{r\ge2}\frac{A^r x^{r-1}}{r!(r-1)!}.
$$
The second moment controls the two-component convolution. The mean controls each further summation via a bounded shift of integration variables. Above this range the two-component contribution alone forces loss of connectivity. The comparison determines both extreme probability limits for any sequence of sizes. It supplies no point estimate at fixed x.

**[REFUTED]** At $s_m=\log m$ a single limiting probability fails. At factorial m the connected mass diverges and connectivity tends to one. At primes the mass tends to $1/8$ and connectivity stays bounded away from one. The factorial subsequence also breaks unrestricted necessity of a diverging excess. Use $s_m=\log m$ on those sizes and $2\log m$ elsewhere.

### Deterministic checks

Here the entries are probabilities. The last column removes the penalty. Large x means a weaker penalty at fixed size.

| m | N | $x=1/m$ | $x=1$ | $x=4$ | $x=16$ | $x=m$ |
|---:|---:|---:|---:|---:|---:|---:|
|149|298|0.998153|0.778385|0.444144|0.123338|1.19231e-3|
|150|300|0.999527|0.932273|0.762055|0.377477|6.23687e-3|
|239|478|0.998662|0.749732|0.398565|0.095081|5.60867e-5|
|240|480|0.999748|0.941429|0.786222|0.393379|4.52506e-4|
|479|958|0.999239|0.722478|0.358265|0.072872|9.33451e-8|
|480|960|0.999860|0.934621|0.761775|0.338557|7.88325e-7|
|503|1006|0.999272|0.721288|0.356473|0.071869|5.35626e-8|
|504|1008|0.999865|0.933950|0.759084|0.332183|4.37946e-7|
|509|1018|0.999279|0.720776|0.355812|0.071585|4.67005e-8|

* [Integer verifier](penalty_check.py) compared all 14,196 feasible size and count indices through m=509. The first method picks the block containing label 1 and counts labelled states. The other convolves ordered sizes with scale $8^r m!$ and divides by $r!$ for assembly. All coefficients matched exactly. Integer partition enumeration matched at all 52 even sizes from 18 to 120, including repeated sizes. All connected masses matched EXP-052 fractions there. Unpenalized totals and probabilities matched its decimals within $10^{-12}$.
* All 104 small and 45 larger cases used rational arithmetic. The penalty stayed fixed at the final size. Connectivity was forced below 36 vertices where feasible, and decreased strictly with x at every tested larger size. Through m=509 the mean of $b_j$ was 0.331059 and the second moment 0.154218. The predicted limiting mean is 0.359681. The prefix bounds passed. These finite comparisons do not infer a limit.
* [Five tests](test_penalty.py) passed, including a separate modular residue count, spin and multiplicity checks, constant-weight composition control and scalar generating-function replay. The scalar replay was exact for the small cases and agreed within relative $10^{-12}$ on all large probabilities. The assemblies share the same connected input. The residue check and published table test that input within the accepted classification. No new classification or independent enumeration of all graphs is claimed.
* **Budget deviation.** On a loaded host the first full integer verification took about 6 min 13 s wall time, beyond the planned 5 min. At 5 min 18 s the process had used about 30 s of CPU. The output was 91,060 bytes. A lighter scalar replay replaced a second full integer run during pytest. No size, threshold or prediction was dropped. No statistical sampling was used.

### Review and scope

The independent skeptical reviewer accepted the proof conditional on A01, checked the quantile support, uniform factorial tail and multiplicities, and flagged the total penalty caveat. Static code review accepted both integer normalizations. This is a local mathematical result for the exact sector with an explicit global component count. It gives no spontaneous selection mechanism, finite-temperature probability, annealing guarantee or stage promotion. Reviewed progress remains 14/28 at origin/main 602700a.

Run from the repository root in PowerShell. The full verifier checks the existing fixture without overwriting it.

~~~powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --capture=sys research\astra\valence\penalty
.\.venv\Scripts\python.exe -B research\astra\valence\penalty\penalty_check.py
~~~
