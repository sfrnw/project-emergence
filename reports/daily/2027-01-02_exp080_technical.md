# EXP-080 | Two walkers that change each other's path through links

2 January 2027 · H120a to H120d pass · [OBSERVED] · REALITY stays at 1/4

Protocol 17eb15e, code and controls ba7990a, data f89f4e6, independent checker ec15e08, in that order.

**Result.** Under one chosen reversible rule with stored directions, two walkers placed by hand on a closed grown sheet can change each other's path through the links they rewrite, but walkers on crossing lines wear the sheet out. The registered gates pass. The [review](../negative_results/adversarial_review_exp080.md) withholds a second REALITY check, because a fixed sheet with one bit per link shows the same mutual action.

## The rule

Every dot with a regular ring of four neighbors gets four ports, read once from the links: two neighbors are opposite if they share no other dot. Links join ports from then on. A walker crosses its link and goes straight on. Then the dot it left and the dot it reached exchange their partners on the walker's hand side. Every dot keeps its number of links and every tick can be undone. The [protocol](../../experiments/EXP-080/SPECIFICATION.md) has the exact definitions, including dots without a ring.

One walker slips the strip beside its path by one dot. After L−1 ticks on a closed line of L dots the sheet is perfect again and has another shape. This is [Theorem 1](../../mathematics/proofs/links_or_cells.md) and in crystals the glide of a dislocation.

## Registered results

| Gate | Measurement | Required | Found |
|---|---|---:|---:|
| H120a | Lone walkers on 20 two-sided sheets, flat at L−1 and 2(L−1) | all | 800 of 800 |
| H120a | Other spectrum at L−1 | ≥ 90% | all 800 |
| H120b | Pairs mutual without contact, mean of 39 closed sheets | ≥ 5% | 18.9% |
| H120b | Sheets with at least 1% | ≥ 35 | 39, lowest 8.5% |
| H120b | Mutual among pairs with any change | ≥ 90% | 99.99% |
| H120b | No change if the partner is silent | ≥ 99% | 2,947 of 2,947 |
| H120c | Pairs with a jump over more than 3 original links | ≥ 25% | 57.2%, longest 12 |
| H120c | Corners left at the later change | ≥ 85% | 94.3%, tied rival 80.4% |
| H120c | Sheets on which the free rule keeps more | ≥ 35 | 39 |
| H120d | Mutual without contact on 57 open networks | 1% to 18.9% | 5.0% |
| H120d | Any change on the 96 twins | ≤ 0.1% | 0 |

Without contact means at least three current links apart up to the later change. The 39 sheets have 18 different spectra. Averaged over these the share is 15.4%. On one-sided sheets only 230 of 760 lone walkers ever left a flat sheet within 2(L−1) ticks.

## What the gates do not show

**The rule is simple once the lines are known.** We checked every pair after the outcome ([program](../verification/bits_080.py), [numbers](../verification/bits_080.json)). On two-sided sheets all 3,931 pairs on crossing lines are mutual and none of the 4,069 on parallel lines. On an open grid the reviewer found no mutual pair.

**A fixed sheet does it too.** In the reviewer's rival no link moves. A walker flips a bit on each link it crosses and steps aside at a marked link on its hand side. We wrote it again from the description. It gives 26.4% mutual pairs without contact, at least 5.25% on every sheet, never moves more than two links and leaves the sheet perfect. So H120c compared the rule with a weak rival, and its title, "a fixed sheet with near links does worse", is wrong as a general statement.

**The sheet wears out where it matters.** The archived late counts mix two kinds of pairs.

| Corners left | 100 ticks | 1,000 | 10,000 |
|---|---:|---:|---:|
| Two-sided, parallel lines, 291 pairs | 94% | 93% | 95% |
| Two-sided, crossing lines, 309 pairs | 87% | 41% | 8% |
| One-sided, crossing lines, 495 pairs | 88% | 58% | 28% |

**Directions are stored.** The ports remember the first sheet. With random ports on the shuffled twins almost all pairs are mutual as well, so mutual action is no sign of a flat space.

## Links or bits

The [proofs](../../mathematics/proofs/links_or_cells.md) say what a fixed network can copy. If links never join dots farther apart than some fixed distance, a cell rule with finitely many states copies the history exactly. The links of this rule can join dots at any distance. On the infinite grid no cell rule of finite range on the fixed grid follows the walkers. On a finite network one with enough range always can. So nothing seen on a sheet of 100 dots separates links from bits in principle, and the rival above shows that mutual action does not separate them in practice either.

## Checks and corrections

* The [checker](../verification/check_080.py) replaces signs by a two-sided cover of the sheet and shares no code. It agrees on all 38,400 pairs, all 15,600 tied pairs and a quarter of the pairs on twins. Its first run stopped at one sheet. The error was in the checker. If the two hand-side ports are linked to each other, an exchange changes nothing, and the checker had missed this case on a one-sided sheet. The runner and the data were not touched. The late counts are not repeated by the checker.
* The protocol says that no result depends on the numbering of ports. That fails for walkers that start at a dot without a ring. Hands are drawn at random, so the averages should not shift.
* Three statements in the proofs were too strong and are corrected. The review lists them.
* The [film data](../verification/slip_080.py) show the first pair in the archive that meets a fixed rule of choice. They enter no count.

## Earlier work

Dislocations that glide, slip and Burgers vectors are textbook physics. Lattice gases whose particles change the lattice are known in [one](https://arxiv.org/abs/nlin/0506065) and [two dimensions](https://arxiv.org/abs/1002.4841). [Causal graph dynamics](https://arxiv.org/abs/1502.04368) treats reversible rules on changing graphs in general. We know of no earlier counts on self-grown networks. We searched briefly and claim no priority.

## Next

Directions would have to be read from the current links at every tick, by a rule that also keeps or repairs the sheet when lines cross. Any new test should carry the rival with one bit per link and name beforehand a measurement at which it fails.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests\test_exp080.py
.\.venv\Scripts\python.exe -B reports\verification\check_080.py
.\.venv\Scripts\python.exe -B reports\verification\bits_080.py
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
