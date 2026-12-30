# Two-component weights retain a dependence on divisors

29 December 2026 · [Protocol](SPECIFICATION.md) 4dd9d0b · [Derivation](PROOF.md) · [Data](checks.json)

**[DERIVED, conditional on A01]** Even after removing the single-component denominator, the weight of exactly two sheets depends on the divisors of half the vertex count. Averaging over sizes correctly predicts the mean and misses both extremes. This answers a narrower question than the earlier [connectivity result](../penalty/REPORT.md).

For $N=2m$, the statistic $U_m$ is the ordered convolution of the two connected graph-spin masses divided by m. At penalty exponent $\log m$ per extra component, the two-component contribution to the partition function divided by $N!$ equals **half** this statistic. None of these numbers is a probability.

| Quantity for $U_m$ | Lower bound | Upper bound |
|---|---:|---:|
| Global liminf, attained in the limit along primes | 0.1070629911 | 0.1070629914 |
| Cesàro mean $A^2$ | 0.1293704317 | 0.1293704320 |
| Global limsup, attained in the limit along factorials | 0.1791092386 | 0.1791092389 |

**[REFUTED]** Pointwise replacement by $A^2$ fails. A divisor d of the first half-size and e of the second can coexist only if their gcd divides m. This gives a positive contribution for each shared divisor allowed by m. The [proof](PROOF.md) bounds the absolute error of the resulting series by $16(1+\log m)^2/m$ uniformly. The extremal limits do not imply a split between all primes and all composites. For example $m=p^2$ for increasing primes also tends to the lower extreme because only the terms with gcd 1, p and $p^2$ occur.

## Finite challenge

| k | Previous prime | $U$ at prime | $k!$ | $U$ at factorial |
|---:|---:|---:|---:|---:|
|5|113|0.05701512|120|0.09406439|
|6|719|0.09457876|720|0.15239793|
|7|5039|0.10463114|5040|0.17247726|
|8|40289|0.10667438|40320|0.17613864|
|9|362867|0.10700982|362880|0.17680298|

**Finite failure.** At m=120 the factorial value is below the asymptotic mean, contrary to the proposed finite ordering. Removing the short-vector exclusions raises it to 0.12532994, still below the mean. This control also restores inadmissible small components. It is only an arithmetic diagnostic. At m=362880 even the leading series is about 0.17690066 because 9! still omits divisors. The uniform error bound concerns the difference from the size-specific series, not the distance to the factorial limit.

## Reproduction and review

* [Verifier](pair_check.py) compared all 362,880 integer connected counts scaled as $8j b_j$ between a width sieve and a multiplicative divisor calculation. Below j=16 the latter uses the earlier generator. The independent small-size test enumerated short vectors through 120. All 52 EXP-052 rational masses matched. Through m=120 ordered convolution and unordered pairs agreed exactly, including the equal-size factor. The first possible pair has m=18.
* **Implementation failure caught before data export.** The first sieve used $j/d\ge5$ in place of $d\ge5$ for one Klein term, giving 42 instead of 38 at j=15. The exact comparator stopped the run. The corrected sieve retains $j/d\ge3$ for both terms and checks the additional cutoff on d. A regression test covers j=15. No prediction changed.
* On the ten specified sizes, direct dot products and a zero-padded FFT differed by less than $9\times10^{-14}$ in absolute value. The finite values use floating point. All ten respected the analytic error bound. Rational interval arithmetic with outward rounding produced the much tighter asymptotic enclosures above. A separate $2048\times2048$ double sum with an explicit tail independently separated the three quantities at coarser precision.
* Five [tests](test_pair.py) passed, including constant-mass and zero-mass controls. Independent skeptical review accepted the proof, checked the numerical logic and flagged the m=120 exception and shared A01 assumption. Review was static. This is a local mathematical derivation, with no machine proof or new stage credit. The central ledger at 6787e76 remains 14/28. No claim follows for more than two components, thermal dynamics or spontaneous connectivity.

Run in PowerShell from the repository root. Existing data are compared on replay.

~~~powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
.\.venv\Scripts\python.exe -B research\astra\valence\pair\pair_check.py
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider --capture=sys research\astra\valence\pair
~~~
