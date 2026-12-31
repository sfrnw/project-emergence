# One added core link cannot lower the side-eight reversal peak

31 December 2026 · [Protocol](SPECIFICATION.md) 87dd566 · [Independent review](../../../../reports/negative_results/adversarial_review_session96.md)

**Result.** Keep the [56 starts and one allowed sign change site](../lift/PROOF.md) on the periodic eight by eight grid. At the reversal permit any number of missing core links and at most one new core link. The least peak remains **2687/36** from each start. The core consists of the vertices other than site 0. Toggling any link requires a retained path of length two or three.

## What was left to test

The [existing route](../lift/REPORT.md) already attains 2687/36 and uses no new core links. Consider the first reversal on any cheaper path. Its sign and degree cost W must equal 72 by the [single-flip inequality](../flip/PROOF.md) and divisibility by four. Thus every core link joins unlike signs and 0 has one neighbor of each sign. The [balance identity](../balance/PROOF.md) says that the number of additions minus deletions equals the number of negative vertices of degree five minus one. With at most one insertion there are at most two deletions.

The table covers all possible classes at W equal to 72. Each entry is the least higher endpoint energy in units of 1/1440, with multiplicity counted on labelled graphs. The first four comparisons are from the [previous census](../paired/REPORT.md). The last one is new.

| Insertions | Deletions | States | Symmetry classes | Minimum | Ties |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 124 | 19 | 108472 | 8 |
| 0 | 1 | 572 | 81 | 107480 | 8 |
| 1 | 0 | 10,080 | 1,278 | 108834 | 8 |
| 1 | 1 | 115,864 | 14,663 | 108738 | 8 |
| 1 | 2 | 293,864 | 37,007 | 108930 | 8 |

## Coverage and price

Use labels 8x+y and write each core link with the positive end first. Delete (a,b) and (c,d), add (r,s) absent from the original core, and join 0 to positive p and negative q. All negative degrees must return to four, so the unordered pair q,s equals b,d **with multiplicity**. On the positive side, start with one missing degree at each of 1, 7, 8 and 56 and add one at a and one at c. Subtract one at p and one at r. Every remaining deficit must be zero or one. This description allows the cuts to meet, and permits p and r to coincide when there is enough deficit.

The [enumerator](scan.py) applies those conditions, identifies only rotations and reflections fixing the origin, and tests connectivity and both costs on each representative. It finds 548 classes of four and 36,459 classes of eight. For each link it prices transport by assignment of replicated masses. The [independent program](check.py) uses reversed numbering. It starts with every possible insertion and computes the squared degree norm after both deletions. If even the smallest possible pair of degree increments exceeds the target it skips that combination. Otherwise it tests the full matrix of possible positive and negative neighbors. It expands the saved classes by group generators and checks the labelled set exactly once, then prices every representative by integral Lipschitz potentials. The two retained controls include the original winning cut and a deletion that violates W equal to 72.

**The shared endpoint matters.** Among the 3,048 states whose deleted links share the negative endpoint, eight attain 108930 units, or 3631/48. One example deletes 14–15 and 23–15, adds 56–15 and gives 0 the neighbors 1 and 15. The other 290,816 states have minimum 109280 units. Excluding shared endpoints would give the wrong minimum. Even the cheapest new state exceeds the old route by 145/144.

**A third computation agrees.** The [raw sweep](raw.py) does not use the degree identity. It keeps only the restriction to core links between unlike signs and one neighbor of each sign at 0, takes at most two deletions and one insertion, and tries all 6,681,734,048 choices for their degree cost. The least cost leaves 420,504 labelled graphs, exactly the five rows of the table. It then prices every one of them, not one per symmetry class, with a separate transport method. All five minima and multiplicities agree.

Only the original one-cut class reaches 107480 units. The endpoint comparison and the known route therefore match. We have no improvement to connect to the target. We do not infer reachability of the cheapest new state, an optimum with two insertions, a result for larger grids with insertions, or a stochastic waiting time.

## Files and reproduction

Each row is p, q, a, b, c, d, r, s, multiplicity, 14400 times the squared-curvature sum K, and common-neighbor cost C. Add 103680 to the curvature column and 2880 times C to get the full energy in the stated units. Sorted representatives are split by index modulo eight into [0](part0.json), [1](part1.json), [2](part2.json), [3](part3.json), [4](part4.json), [5](part5.json), [6](part6.json) and [7](part7.json). The first script resumes by checking the keys in existing parts. The second verifies all costs independently without overwriting anything.

~~~powershell
.\.venv\Scripts\python.exe -B research\astra\valence\oneadd\scan.py
.\.venv\Scripts\python.exe -B research\astra\valence\oneadd\check.py
.\.venv\Scripts\python.exe -B research\astra\valence\oneadd\raw.py
~~~
