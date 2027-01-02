# EXP-075 | Waiting at one temperature for flat surfaces of 100 and 144 vertices

31 December 2026 · [OBSERVED] · SPACE stays at 3/4 · 17/28 overall

After a short hot start, networks held at T = 0.43 closed into flat surfaces in 23 of 36 runs at 100 vertices. With random balanced signs that never change 15 of 36 closed. At 144 vertices 1 of 24 closed. All four registered criteria passed.

## What was locked

The [protocol](../../experiments/EXP-075/SPECIFICATION.md) froze at 62cbf6d. The [runner](../../experiments/EXP-075/run_exp075.py), [tests](../../tests/test_exp075.py) and [comparator](../verification/check_075.py) followed at c4c128e, before any evaluation network grew. Energy and moves are those of EXP-048. Each run has the seven opening stages of that schedule and then one temperature. There are no waves and no final cooling. Every 50,000 steps a test reads the links, and the first closed surface ends the wait. The test never steers the growth. The run then continues for 5 million steps.

## Results

The rate counts closures per million steps, with open runs censored at their limit. Brackets are exact 95% intervals.

| Arm | Vertices | Limit, million steps | Closed | Rate |
|---|---:|---:|---:|---|
| moving signs | 100 | 120 | 23/36 | .0079 [.0050, .0118] |
| fixed signs | 100 | 120 | 15/36 | .0043 [.0024, .0071] |
| moving signs | 144 | 200 | 1/24 | .0002 [.00001, .0012] |

* **H116a passed.** 23 of 36 closed, at least 4 were required.
* **H116b passed.** 15 of 36 closed with fixed signs, at least 4 were required.
* **H116c passed.** One network of 144 vertices closed, after 196.75 of 200 million steps.
* **H116d passed.** In 38 of 39 closed networks the mean share of links that are not flat stayed at or below .02 during the next 5 million steps. The exception, .021, changed from a Klein bottle into a torus during that time. The criterion measures flatness and not the persistence of one shape.

The log-rank test between moving and fixed signs gives p = .045. It was registered without a gate, and a paired test by the reviewer gives .085. Fixed signs suffice and may be slower. The sheets of 100 vertices have 14 distinct graphs in the moving arm and 10 in the fixed arm. Of all 39 sheets 20 are tori and 19 are Klein bottles. Their shortest closed loops have 6 to 14 steps, and 16 at 144 vertices. All 57 open networks are two-colorable, and one of them has two vertices without four links.

## What the review added

The [independent review](../negative_results/adversarial_review_exp075.md) ran further tests after the outcome ([script](../verification/equal_steps_075.py), [numbers](../verification/equal_steps_075.json)).

| Schedule at 100 vertices | First closure within 50.4 million steps |
|---|---:|
| One temperature, moving signs | 9/36 |
| One temperature, fixed signs | 5/36 |
| Eight waves of EXP-074 | 1/36 |

* EXP-074 had tested only the final networks. One of its long runs had closed after 14.23 million steps, and the next hot stage destroyed the sheet. The report of 0 closed networks in EXP-074 remains correct for final states.
* At equal steps moving signs beat the waves with p = .014 (Fisher, post hoc). Fourteen of the 23 closures came after 50.4 million steps. The gain has three sources: the schedule, the longer wait and the end of the run at closure.
* All 38 sheets of 100 vertices were held for 30 million more steps. Thirty-six stayed flat, one formed again and one ended open.
* Closure times do not fit a constant rate from the first step (p = .009). After 10 million steps they do (p = .12). This is compatible with a rare event after a settling phase and does not prove nucleation. [Chen and Plotkin 2012](https://arxiv.org/abs/1210.3372) describe a nucleation barrier in a related graph model, and that order forms best at a moderate temperature is [known from self-assembly](https://arxiv.org/abs/1407.2505).

## Deviations

* A two-hour limit of the tool that starts background commands stopped the run when 88 of 96 networks were finished. The same command then read the finished networks and grew the remaining eight from their own seeds. Nobody had looked at the outcomes.
* The comparator completed all comparisons and then failed to print its summary, because one integer had a type that JSON does not accept. One argument of the print call was added after the data were known. The full comparator then ran again without error.

## Separate check

The comparator uses its own orientation and loop tests, SciPy for the statistics and the surface test written for EXP-071. It agrees on all 96 networks. It repeated five closed runs from their seeds, including all 196.75 million steps of the sheet of 144 vertices, with identical links and signs. The compiled growth law itself is shared.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests\test_exp075.py
.\.venv\Scripts\python.exe -B reports\verification\check_075.py
```

The comparator takes about 40 minutes.

## Scope

The result covers one energy, one set of moves, one temperature and two sizes. The energy favors four links per vertex, the moves keep the network connected and include global swaps, and fixed signs come in equal numbers. One closure at 144 vertices gives no useful rate, and two sizes give no scaling law. These limits still block SPACE 4/4.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
