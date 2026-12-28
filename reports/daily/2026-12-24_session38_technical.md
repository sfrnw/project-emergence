# Session 38 | Every shape with zero curvature action, counted exactly

24 December 2026 | [Theorem](../../mathematics/proofs/zero_action_sheets_or_chains.md) | [Design](../../experiments/EXP-015/SPECIFICATION.md) | [Exact classes](../../results/EXP-015/exact.csv) | [Visits](../../results/EXP-015/visits.csv) | [Role 6](../negative_results/adversarial_review_session38.md)

**H062a, H062b and H062c [OBSERVED]. Classification and weights [DERIVED]**, with one lemma settled by exhaustive search. No stage credit. The curvature action does not select a sheet even at zero temperature with perfect sampling. Among random zero-action graphs near N = 1,000, thin chains make up 45% on average and wide surfaces 15%.

## The question left by Session 37

Slow annealing made degree-four graphs longer than a square sheet. Is that an effect of the dynamics, or are long shapes typical when the curvature action is zero?

## Classification

The graphs are connected and bipartite, every vertex has four links, and two vertices share at most two neighbors. The action is zero when every edge lies in at least two squares. For more than 24 vertices there are three families.

* **Flat tori** and **flat Klein bottles**, where every edge lies in exactly two squares.
* **Chains.** Any edge in a third square forces the whole graph into a line or ring of layers with at most 10 vertices. A ball of radius r has at most 16 r + 12 vertices. The commonest chain is a tube of circumference 8 closed by a cap at each end.

The proof cuts the complex of squares along the edges with three squares and applies the Gauss-Bonnet formula to every piece. Tubes cannot branch, because each such edge line has room for at most two tube ends. One case was settled by exhaustive search. A vertex whose six pairs of edges all span squares occurs only in graphs with 14 or 16 vertices. That search ended by itself after 4,277 steps with at most 21 vertices on the board.

## Exact frequencies

If all labelled graphs of action zero are equally likely, a graph counts with weight one over the order of its symmetry group. Capped chains have few symmetries and a torus has many, so chains count heavily. Their total weight is 5/32 + 1/N for N divisible by 4, 1/8 for remainder 2 modulo 8 and 1/16 for remainder 6.

The table uses this measure, in which every labelling of the vertices is a separate state.

| N | Chain | Klein bottle | Torus | Surface with shortest loop of at least sqrt(N) steps |
|---:|---:|---:|---:|---:|
| 100 | 0.49 | 0.22 | 0.29 | 0.34 |
| 196 | 0.51 | 0.17 | 0.32 | 0.30 |
| 400 | 0.34 | 0.36 | 0.30 | 0.20 |
| 1,024 | 0.42 | 0.25 | 0.33 | 0.20 |
| 10,000 | 0.32 | 0.37 | 0.30 | 0.14 |
| mean, even N from 1,000 to 1,198 | 0.45 | 0.20 | 0.35 | 0.15 |

Shares depend on the divisors of N ([all values](../verification/zero_action_large_sizes.json)). Between N = 1,000 and 1,198 chains range from 0.21 to 0.67. Many tori and Klein bottles are narrow as well.

**The shares depend on the measure.** If every shape had one vote, tori would hold 98.8% and chains 0.2% at N = 10,000, and wide surfaces 42% instead of 14%. The labelled measure is the one that the edge-switch dynamics samples at zero temperature.

## Sampling test

Parallel tempering visits all zero-action graphs with equal probability if it mixes. We compared visits with the exact list.

| N | Ladders | Visits at zero action | Outside the exact list | Chain, sampled | Chain, exact | Torus, sampled | Torus, exact |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 28 | 6 | 91,531 | 0 | 0.850 | 0.843 | 0.150 | 0.157 |
| 36 | 6 | 63,019 | 0 | 0.520 | 0.530 | 0.226 | 0.230 |
| 32 | 2 | 8,858 | 0 | 0.794 | 0.676 | not separated here | 0.211 |
| 40 | 2 | 3,802 | 0 | 0.728 | 0.527 | not separated here | 0.236 |

* **H062a.** No visited graph was missing from the list.
* **H062b.** At N = 28 the total variation distance over the six classes was 0.012. The scores against the exact values were 0.02, -0.09, 2.97, 3.45, 0.85 and -1.64, all within the registered 4.
* **H062c.** At N = 36 chains had a share of 0.520, between 0.43 and 0.63, and more than tori.

The sampler did not mix well above N = 28. At N = 32 and 40 chains were visited too often and tori with a shortest loop of 8 too rarely, and at N = 40 seven of 17 classes were never visited. Longer ladders run by Role 6 at N = 32 brought these tori back to 0.121 against the exact 0.099. The sampling confirms the exact weights at N = 28 only. At the other sizes it confirms the list of classes.

The two scores near 3 and 3.5 at N = 28 belong to two classes that are visited together. With block errors they fall to about 1.2. Role 6 could not exclude chance.

## Reading

Session 34 showed for degree three that equal total curvature allows a circle and a network with logarithmic distances. In degree four, action zero allows sheets, narrow surfaces and thin chains. In the measure of the dynamics the curvature action does not select a sheet, even in the ideal case of perfect sampling at zero temperature. This does not prove that the long shapes of Session 37 have the same cause, because those graphs still had positive action.

## Verification

The [verifier](../verification/check_015.py) repeats the exhaustive search with other data structures and another branching rule. It confirmed the 14 and 16 vertex result in 4,826 steps, found the same number of chain classes at every size up to 28, and recomputed the symmetry orders and all verdicts.

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
python experiments/EXP-015/exact_shapes.py 36
python reports/verification/check_015.py
python -m pytest -q tests/test_session38.py
```

## Limits

The theorem covers connected bipartite graphs at action exactly zero. It says nothing about positive action, disconnected graphs or what a given dynamics reaches. Graphs of case 1 are close to a [known classification](https://doi.org/10.1016/S0012-365X(02)00818-X) of locally grid graphs. We found no earlier source for the chains.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
