# EXP-070j | Spacing and first arrivals from slot five

31 December 2026 · [OBSERVED] · H110j passed its finite criterion · SPACE 3/4

The adjusted schedule brought 33/192 copies to slot zero compared with 20/192 for the original schedule. The pooled gain was 6.77 percentage points. The 48-site difference was one arrival. Neither size gives evidence here about a change in flatness.

## Design

The [specification](../../experiments/EXP-070j/SPECIFICATION.md) was locked at ed2e6bd before the new runs. The [runner](../../experiments/EXP-070j/run_exp070j.py), [design calculation](../../experiments/EXP-070j/design.py), four control tests and initial independent checker followed at 7cfe60e. A further replay and unchanged-slot checks were added at 54534d3. The [archive](../../results/EXP-070j/summary.json) at fe0614b holds 384 trajectories in 192 matched pairs. Production took 914 seconds on six workers.

We used the 16 fixed-order development starts per size from [EXP-070h](2026-12-30_exp070h_technical.md). For each link from 0–1 to 4–5 we assigned a cost equal to the negative logarithm of its smoothed acceptance fraction. We interpolated the log couplings to divide the cumulative cost evenly across five links. This is a spacing heuristic. A sequence of accepted exchanges can remain strongly dependent.

| Sites | Original couplings at slots 1–4 | Adjusted couplings at slots 1–4 |
|---|---|---|
| 36 | .65, .42, .27, .175 | .723628, .480498, .286755, .184915 |
| 48 | .70, .48, .33, .22 | .709726, .512608, .328835, .222689 |

Both schedules started with the same graph and spins in each fresh pair. The fixed slots were 0 and 5 onward. The four intervening couplings differed throughout all 75 rounds. Every pair shared its per-slot random seeds and per-link uniforms. There were 65 rounds without exchanges and ten with odd-indexed links offered first. The number of attempted local updates matched. We marked the copy at slot five just before the first offer and counted a success if it reached slot zero at least once, including either half sweep. Start indices 1000–1095 at each size were disjoint from development. All pairs entered the analysis.

## Registered comparison

| Sites | Original visits | Adjusted visits | Adjusted only | Original only | Ties | Net gain | Exact 95% interval for a win given a discordant pair |
|---|---:|---:|---:|---:|---:|---:|---:|
| 36 | 5/96 | 17/96 | 15 | 3 | 78 | +12.50 pp | .586–.964 |
| 48 | 15/96 | 16/96 | 9 | 8 | 79 | +1.04 pp | .278–.770 |
| Pooled | 20/192 | 33/192 | 24 | 11 | 157 | +6.77 pp | .507–.831 |

Both sizes had more wins than losses. Given 35 discordances, the probability of at least 24 wins under independent fair signs is .0204798, below .05. This is the one-sided pooled tail. The separate direction requirements make the full rule more restrictive. The exact intervals assume a common conditional win probability within each row. The pooled interval in particular assumes a shared probability across sizes. The sign test under the specified null does not require common discordance rates. The observed directions do not establish an effect at 48 sites or an interaction with size.

The [power calculation](../../experiments/EXP-070j/design.py) enumerated discordances and wins within sizes and convolved the two joint distributions. A scenario with 25% discordance and 70% conditional wins gives .841 power for a ten-point difference. With 20% discordance and 62.5% conditional wins, power is .394 for a five-point difference. These scenarios were fixed in advance. They do not measure achieved power.

## Descriptive checks

Each link had 960 offers per schedule at each size. The last column counts post-trade observations with zero magnetization and no equal-sign edges in slot zero, out of 960. Observations from the same run share a history.

| Sites and schedule | 0–1 | 1–2 | 2–3 | 3–4 | 4–5 | Target sign criterion |
|---|---:|---:|---:|---:|---:|---:|
| 36 original | 164 | 238 | 288 | 311 | 309 | 489 |
| 36 adjusted | 228 | 259 | 275 | 314 | 292 | 466 |
| 48 original | 196 | 260 | 308 | 300 | 267 | 199 |
| 48 adjusted | 184 | 276 | 250 | 296 | 253 | 234 |

There were 2,641 versus 2,627 accepted offers along the five route links, each out of 9,600. Meanwhile the target sign criterion fell at 36 and rose at 48. A higher number of visits cannot be equated with better sign quality, equilibrium mixing, or crystallization. Changing the four slots before the exchanges also changes the environment in which a marked copy travels. The study cannot isolate one link or a late-only mechanism. No inference to size 64.

## Verification

The [separate checker](../verification/check_070j.py) reproduced all 216,000 graph snapshots' metrics, random streams, exchange decisions and first visits using a directed position trace. Of 187,200 potential offers across the full schedules, 24,960 were enabled. The checker compared all untouched slots through the pre-offer snapshot in round 66. It independently conditioned on total discordance and split it between sizes by the hypergeometric law to verify the power scenarios.

A [complete replay](../verification/replay_070j.py) through the earlier trajectory driver reproduced the 13 arrays in each arm at index 1000 at both sizes. It uses the same local update kernel. The [figure test](../../tests/test_exp070j_archive.py) reconstructs first visits from recorded identities and the last exchange. [Independent review](../negative_results/adversarial_review_exp070j.md) limits the conclusion to this finite comparison. To repeat the checks without writing to the archive, run from the project root.

```powershell
.\.venv\Scripts\python.exe -B experiments\EXP-070j\design.py
.\.venv\Scripts\python.exe -B reports\verification\check_070j.py
.\.venv\Scripts\python.exe -B reports\verification\replay_070j.py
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
