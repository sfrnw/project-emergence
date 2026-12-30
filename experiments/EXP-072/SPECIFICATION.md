# EXP-072 · Do different rules share one critical law on networks that grew by themselves?

30 December 2026 · Aleksandr Safronov, in collaboration with AI

Frozen before any spin rule runs on the evaluation networks. [EXP-006d](../EXP-006d/SPECIFICATION.md) earned SCALE 2/4 on supplied square lattices. Its [review](../../reports/negative_results/adversarial_review_session20.md) refused a third check because the lattices were put in by hand. This experiment asks the same question on networks grown by the rule of [EXP-048](../EXP-048/SPECIFICATION.md).

## Networks

Take **all 84** final networks of [EXP-071](../EXP-071/SPECIFICATION.md), 12 with 36 dots, 24 with 48 and 48 with 64. No classifier selects them and none is left out, including the 44 that are not closed flat surfaces. Their links were archived at 7e42897 before this protocol. No spin rule of this experiment has run on them. The number that passed the flatness classifier is already known.

Each network gets a **shuffled twin**. Swap the ends of random link pairs, 20 successful swaps per link, and repeat with a new seed until the twin is connected. Every dot keeps its number of links. The local geometry is lost.

## Rules

Spins sit on dots. One step picks a random dot and redraws its spin from the sum h of its neighbors. A sweep is N steps. The adjacency matrix alone defines every rule.

| Rule | Update | Coupling on the infinite square lattice |
|---|---|---|
| Two-state equilibrium (Ising) | up with chance 1/(1+exp(−2Kh)) | K = ln(1+√2)/2, exact |
| Noisy majority | follow the majority with chance 1/(1+exp(−K)), fair coin at h = 0 | noise 0.075, K = ln(0.925/0.075), numerical estimate |
| Three-state equilibrium (Blume–Capel, no crystal field) | weights exp(Kh), 1, exp(−Kh) for +1, 0, −1 | K = 1/1.69378, numerical estimate |

The majority rule has no detailed balance. The first and third are equilibrium models with different states. Run each rule at t = 0.68, 0.76, 0.84, 0.92, 1.00 and 1.08 times its square-lattice coupling. Start with all spins up, discard 20,000 sweeps and measure 200,000 sweeps in eight blocks. Record the means of |m|, m² and m⁴.

## Estimator

For each network and t compute U = 1 − ⟨m⁴⟩/(3⟨m²⟩²) and X = N⟨m²⟩. Average U and ln X over the networks of one size. Fit a quartic in t to U(64) − U(36) and take its upward zero in the range as the **crossing** t*. Fit a quartic to [ln X(64) − ln X(36)]/ln(64/36) and read the **growth exponent** y at t*. For a two-dimensional critical point of this class y = 7/8. For random networks of degree four mean-field theory gives y = 1/2 in the limit of large size. Values at 36 and 64 dots carry corrections. None or several upward zeros makes the affected hypothesis fail.

Uncertainty comes from resampling whole networks, together with their twins, 20,000 times within each size.

## Criteria

* **H113a, transferred coupling.** On grown networks |t* − 1| ≤ 0.06 for each of the three rules. No coupling is fitted.
* **H113b, shared exponent.** On grown networks |y − 0.875| ≤ 0.08 for each rule, and the largest and smallest y differ by at most 0.08.
* **H113c, the network matters.** For each rule the twin has t* below 0.94, lower than the grown networks by at least 0.06, and y lower by at least 0.05. The 95% resampling intervals of t* for grown networks and twins do not overlap.

Report without gates the crossings for 36 to 48 and 48 to 64 dots, the networks that passed and failed the flatness classifier separately, and exact square tori of 36 and 64 dots under the same estimator.

## Calibration and power

A pilot on 48 older networks of EXP-046 and EXP-048 fixed the design. The first version compared U and X at t = 1 only. It was dropped because shuffled networks followed the same relation between the three rules at these sizes. A match between rules at one coupling therefore proves nothing here. The present estimator gave t* = 1.016, 1.009 and 1.000 on the pilot networks and 0.854, 0.796 and 0.868 on their twins. The exponents were 0.90, 0.88 and 0.87 against 0.76, 0.70 and 0.72. Resampling the pilot at the planned sizes passes all gates in 99.8% of 4,000 repetitions. The 64-dot resamples have only 12 donors, so this figure says nothing about kinds of networks missing from the pilot. New networks often repeat older shapes.

## Limits fixed in advance

The largest networks have 64 dots. Two sizes cannot establish a universality class or an asymptotic exponent. The growth law rewards zero curvature. Flatness is a target of that law, while coordinates, square lists and the dimension two are absent from it. The spins do not act back on the links. A pass lets an independent reviewer consider the third SCALE check. A fail leaves 2/4. Budget 10 minutes and 5 MB. Seeds come from SeedSequence([72072, 317]).
