# EXP-007 Specification — Emergence of Persistent Localized Objects

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running EXP-007)
**Linked Hypothesis & RQs**: H018 | RQ11, RQ12, RQ15

---

## 1. Research Question

Can elementary, translation-invariant local computational rules without explicitly programmed "particles" spontaneously generate **persistent, localized, mobile structures** from random initial conditions—and how do conservation laws and reversibility govern object lifetime, mobility, collision survival, and perturbation stability compared to established CA positive controls (Conway's Game of Life) and random CA negative controls?

---

## 2. Systems Tested ($L = 48$ periodic 2D torus, $T = 250$ steps, $R = 25$ seeds each)

1. `margolus_critters` (reversible, period-2 conserved; showed slow droplet cohesion in EXP-003!).
2. `margolus_gas` (reversible, strictly conserved elastic gas — tests whether strict conservation without cohesion yields mobile localized clusters or pure diffusive noise!).
3. `conway_life` (B3/S23 irreversible positive control: known gliders, blinkers, still lifes).
4. `highlife` (B36/S23 irreversible replicator/glider CA).
5. `random_bs_null` (negative control: random Life-like outer-totalistic B/S rules sampled without selection, excluding trivial all-dead/all-alive extremes).

---

## 3. Quantitative Object-Tracking Observables (Automated Component Tracker)

At every sampled frame (modulo period-2 parity on Critters so background flips don't corrupt foreground density: always track the minority-state species!), extract 8-connected localized foreground clusters ($2 \le \text{size} \le 25$ cells) and track objects across frames via nearest-centroid periodic matching ($\Delta r \le 3$ cells):
1. **Object lifetime** (steps survived before merging/dissolving).
2. **Net displacement & mobility** (fraction of persistent objects with lifetime $\ge 15$ that move net distance $\ge 4$ cells — distinguishing *mobile gliders* from static *still lifes*!).
3. **Structural stability** (mean size variance over lifetime).
4. **Perturbation survival rate**: flip 1 random bit inside a tracked persistent object (lifetime $\ge 15$) and check whether a coherent localized object persists 20 steps later!

**Falsification Criterion (H018)**: Falsify H018 if `random_bs_null` produces mobile persistent objects at rates equal to or higher than `margolus_critters` and `conway_life`, OR if `margolus_critters` produces zero spontaneous mobile objects from sparse random initial conditions ($\rho_0 \in \{0.10, 0.25\}$).
