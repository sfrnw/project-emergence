# Session 27 | Exact conditional invariance of mutual neighbor selection

24 December 2026 · RQ02 and RQ03 · [EXP-008p specification](../../experiments/EXP-008p/SPECIFICATION.md) frozen at `2d3faea` · [Exact margins and provenance](../../results/EXP-008p/summary.json)

**H051a [DERIVED]** conditional on the six stored coefficient arrays and the exact recurrence below. **H051b [REFUTED]** for the registered single-edge search. The [Role 6 review](../negative_results/adversarial_review_session27.md) accepted the argument and arithmetic checks. No proof assistant was used. LOCALITY remains 2/4 and the ledger remains 12/28.

## Statement and arithmetic boundary

Each initial weight matrix $W(0)$ comes from step 100 of an [EXP-008o](2026-12-24_session26_technical.md) D run. Each vertex has ten candidate neighbors. Its directed choices are the six largest incident weights, breaking ties by decreasing carried priority. An edge belongs to the mutual graph when both endpoints choose it. Let $S_i$ be the initial set of six incident edges chosen at vertex $i$ and $E_i$ its ten candidates.

For each candidate edge $e$ use the first long-trajectory empirical information $I_e$ from EXP-008n (`MI[8]`) and the terminal archived curvature $K_e$ for this initial mutual graph. Compute $d_e=(I_e+10^{-6})^{1.5}\exp(-1.6K_e)$ in NumPy binary64. From here onward the stored weights and positive symmetric drives are exact binary rationals. The proof covers these coefficient values. It supplies no error bound for entropy estimation, the transport calculation, the exponential, or future floating-point implementations.

**Claim.** For each of the six starts, arbitrary symmetric factors $a_e(t)\in[1-r,1+r]$ with $r=10^{-8}$ can multiply each drive independently at every integer step without changing any $S_i$ or the mutual graph. With $r=0$, weights converge geometrically to the nominal target.

## Proof

At any step with the initial mutual graph, its curvature coefficients are unchanged by definition. For $e=\{i,j\}$ write $x_e=a_e(t)d_e$. Each endpoint proposes its share of a budget $17/20$. The shared target and update are

$$
P_{i,e}=\frac{17}{20}\frac{x_e}{x_e+\sum_{f\in E_i\setminus\{e\}}x_f},
\qquad B_e(t)=\min\left(\frac{17}{80},P_{i,e},P_{j,e}\right),
\qquad W_e(t+1)=\frac{13W_e(t)+7B_e(t)}{20}.
$$

For $0\le r<1$ every denominator is positive. Each proposal increases with its own drive and decreases with each competitor. Its smallest allowed value therefore uses $1-r$ on the edge and $1+r$ on every competitor. The opposite assignment gives its largest value. Taking a minimum preserves lower and upper bounds. Because the numerator is shared, the smaller endpoint proposal uses the larger competitor sum. Put

$$
C_e=\max_{v\in\{i,j\}}\sum_{f\in E_v\setminus\{e\}}d_f,\qquad
T_e(s)=\min\left(\frac{17}{80},
\frac{17}{20}\frac{(1+s)d_e}{(1+s)d_e+(1-s)C_e}\right).
$$

Thus $T_e(-r)\le B_e(t)\le T_e(r)$. These simultaneous bounds remain valid even if the extremizers for different edges are incompatible. Define the certificate margin

$$
g(r)=\min_i\min_{e\in S_i,\ f\in E_i\setminus S_i}
\min\left(W_e(0)-W_f(0),\ T_e(-r)-T_f(r)\right).
$$

The exact comparisons below give $g(r)>0$. At step zero each included edge therefore exceeds every excluded edge at that vertex by at least $g(r)$. Suppose these inequalities hold at step $t$. They preserve all directed sets and hence the initial mutual graph, so the same drive bounds apply to this update. For every such pair,

$$
W_e(t+1)-W_f(t+1)
\ge \frac{13g(r)+7\big(T_e(-r)-T_f(r)\big)}{20}
\ge g(r)>0.
$$

This proves the induction for all integer steps, regardless of earlier factors. No tie at the selection boundary can occur. Ordering within a chosen set may change. At $r=0$ the target is constant, and subtracting $T_e(0)$ from both sides of the recurrence gives

$$
W_e(t)=T_e(0)+(13/20)^t\big(W_e(0)-T_e(0)\big).
$$

Since $13/20<1$, this proves the nominal convergence claim. Time-varying factors carry no such convergence guarantee.

## Six conditional starts

Rounded values from [decisions.csv](../../results/EXP-008p/decisions.csv) follow. Start is the minimum initial included-minus-excluded weight difference. The radius is the largest passing grid value among zero and powers of ten from $10^{-12}$ to $10^{-1}$. These are sufficient lower bounds. A nonpositive certificate margin is inconclusive about actual changes.

| Start ID | Start gap | g(0) | g(1e-8) | Radius | Directed hits / 640 | Mutual hits / 640 |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.67942145e-6 | 1.67942145e-6 | 1.67942128e-6 | 0.01 | 0 | 0 |
| 1 | 1.29110694e-7 | 1.29110694e-7 | 1.29109073e-7 | 0.0001 | 4 | 0 |
| 2 | 8.20434763e-7 | 8.20434763e-7 | 8.20434740e-7 | 0.001 | 0 | 0 |
| 3 | 1.06338087e-6 | 1.06338087e-6 | 1.06337922e-6 | 0.001 | 0 | 0 |
| 4 | 3.45438772e-7 | 3.45438772e-7 | 3.45438738e-7 | 0.0001 | 6 | 4 |
| 5 | 2.94580835e-7 | 2.94580835e-7 | 2.94580405e-7 | 0.001 | 0 | 0 |

## Single-edge sensitivity

Each [intervention](../../results/EXP-008p/perturbations.csv) multiplied one of 320 undirected drives by 99/100 or 101/100, holding the factor fixed. Until the first mutual change the graph stays fixed and the geometric formula applies with the perturbed target. If a vertex retains strict separation at both the start and target, every intervening convex combination preserves its membership. For the other vertices, the search checked integer steps 1–40 with exact comparisons and carried priority ties. A directed change alone leaves the formula valid while the mutual graph persists. Each search stopped at its first mutual change or step 40.

Ten interventions changed directed choices. The four mutual changes occurred in start 4 at step 1, for edges (14, 27) +1%, (14, 47) −1%, (22, 41) −1% and (41, 47) +1%. The first listed intervention is also the first recorded witness. **1/6** starts met the criterion, below the required 5/6. The exact two-sided 95% binomial reference interval is [0.00421, 0.64123] under independent identically sampled starts. This is descriptive for the six archived starts. The 3,840 interventions are a finite census within those starts. The result leaves larger coordinated perturbations and later changes open.

## Independent checks and replay

The [runner](../../experiments/EXP-008p/run_exp008p.py) used Python Fraction arithmetic. The [independent verifier](../verification/check_008p.py) instead scaled binary inputs to integers with common power-of-two denominators, compared ratios by cross multiplication and counted superior candidates directly. It checked the stored arrays against their sources, all 78 exact grid comparisons and both first-change ticks for all 3,840 interventions. The [verification record](../verification/check_008p.json) confirms the margins, counts and witnesses. The tied initial cutoff was rejected and the constructed strict swap changed the mutual graph at tick 5. Both implementations share the initial NumPy coefficient definition.

The primary run took 5.59 seconds against 180 allowed. To verify the original archive and then repeat in a fresh directory, use PowerShell at the repository root with project dependencies installed. The replay reads the existing EXP-008n and EXP-008o sources.

```powershell
$env:PYTHONPATH = 'src'
python -m pytest -q tests/test_session27.py
python reports/verification/check_008p.py
@'
import runpy, tempfile
from pathlib import Path
dest = Path(tempfile.mkdtemp(prefix="exp008p-", dir="reports/verification")) / "EXP-008p"
print(dest, flush=True)
main = runpy.run_path("experiments/EXP-008p/run_exp008p.py")["main"]
main.__globals__["OUT"] = dest
main()
verify = runpy.run_path("reports/verification/check_008p.py")["run"]
verify.__globals__["DATA"] = dest
print(verify())
'@ | python -
```

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
