# Adversarial Audit (Role 6) — Session 42 / EXP-019 (`H066a`, `H066b`, `H066c`) & `flat_sheets_need_growing_beta.md`

**Reviewer**: Role 6 (Independent Hostile Skeptical Reviewer & Proof Auditor)  
**Date**: 2026-12-28  
**Branch Audited**: `antigravity/exp019-cert` (zero-import recomputation from archived CSV/NPZ/JSON + independent replay diagnostics)  
**Audited Artifacts**:
- **Formal Proof**: `mathematics/proofs/flat_sheets_need_growing_beta.md`
- **Pre-Registration**: `experiments/EXP-019/SPECIFICATION.md`
- **Code & Tests**: `experiments/EXP-019/{run_exp019.py, spectrum.py, corner_surfaces.py, pilot.py}`, `tests/test_session42.py`
- **Primary Data**: `results/EXP-019/{visits.csv, exact.csv, estimates.csv, summary.json}`, `experiments/EXP-019/surfaces.npz`
- **Verification & Synthesis**: `reports/verification/{check_019.py, check_019.json, reach_019.py, reach_019.json}`, `reports/synthesis_square_rules.md`

---

## 1. Executive Binding Rulings

| Target | Binding Ruling | Details |
|---|---|---|
| **`flat_sheets_need_growing_beta.md` — Proposition 1** | **ACCEPT `[DERIVED]`** | Complete, gap-free proof for $N \equiv 0 \pmod 8$ up to standard Poisson convergence ($\mathbb{E}[B_1]=4$, $\mathbb{E}[B_2]\to 4.5$, MC-verified). |
| **`flat_sheets_need_growing_beta.md` — Proposition 2** | **REVISED -> Conditional Remark** | Downgraded from `Proposition 2` under blanket `[DERIVED]` to a Conditional Remark (unproved positive weighted share), and threshold corrected to $\beta \ge \frac{5}{4}\ln N - \frac{1}{4}\ln W(N) - C'$. |
| **`proved_theorems` counter** | **ADVANCE `16 -> 17` (post-patch)** | Patch applied cleanly; Proposition 1 is formally certified as theorem #17 (`[DERIVED]`). |
| **`H066a` (sphere ratio within $1.35\times$)** | **PASS `[OBSERVED]` (with mixing caveat)** | Zero-import exact match (`max_diff = 1.78e-15`): `N=32: 1.1319`, `N=34: 1.1687`, `N=36: 1.0335`. All inside `[0.741, 1.350]`, with a proven non-equilibrium flat-nucleation deficit at `N=32, 34` and a `1.220` vs `0.876` start split at `N=36`. |
| **`H066b` (projective ratio within $1.35\times$)** | **PASS `[OBSERVED]` (with mixing caveat)** | Zero-import exact match (`max_diff = 2.00e-15`): `N=32: 1.1543`, `N=34: 1.1234`, `N=36: 1.0356`. |
| **`H066c` (`N=36` crossover)** | **PASS `[OBSERVED]`** | `k=5` ($\beta = 1.9562$, exact `sph/flat = 2.0692`): sphere wins **`6/6`** (`1.618–2.738`); `k=9` ($\beta = 4.0$, exact `0.000583`): flat wins **`6/6`** (`0.00041–0.00075`). |
| **Stage Ledger** | **NO CHANGE (`14/28`)** | Confirmed `SPECIFICATION.md` ("No stage credit"); `SPACE` stays `3/4`, `LOCALITY` stays `2/4`. |
| **`reports/synthesis_square_rules.md`** | **ACCEPTED WITH SCOPE BANNER** | Scoped explicitly to the Sessions 31–42 hard-degree-4 square-counting track with cross-link to Session 55 `EXP-046` (`SPACE: 3/4`). |

---

## 2. Line-by-Line Formal Proof Audit (`flat_sheets_need_growing_beta.md`)

### Proposition 1 (No flat phase at fixed $\beta$; $\beta(N) \le \frac{3}{4}\ln N - C$ for $N = 8K$)
Every combinatorial factor and probabilistic link was checked independently:
1. **Cube partition factor $N!/(K!\,48^K)$**: Exact. $|\mathrm{Aut}(Q_3)| = |B_3| = 48$ (24 color-preserving + 24 color-swapping automorphisms), giving exact uncolored cube-union count $N!/(K!\,48^K)$.
2. **Coloring & $(4K)!$ long-link matchings**: Valid lower bound with zero overcounting. Fixing one arbitrary 2-coloring of each cube drops $2^{K-1}$ into $-O(K)$ without affecting the leading $3K\ln K$ term. In any allowed graph $G = C \cup M$ (no long link in a square), the cube edges are uniquely recoverable as the $s=2$ edges and $M$ as the $s=0$ edges, so distinct $(C, M)$ produce distinct labelled graphs $G$.
3. **Forbidden squares, simplicity, and $\mathrm{com} \le 2$**: Complete. Because $M$ is a matching, a 4-cycle containing a long link uses either 1 long link + 3 cube edges (intra-cube, $B_1$) or 2 opposite long links + 2 opposite cube edges (intra-cube or inter-cube, $B_2$). Forbidding $B_1 = 0$ also forbids duplicating cube edges; forbidding $B_1 = B_2 = 0$ forbids every $K_{2,3}$ (since every edge of $K_{2,3}$ lies in 2 squares and $Q_3$ contains no $K_{2,3}$).
4. **Poisson convergence**: Exact expectations are $\mathbb{E}[B_1] = 16K / (4K) = 4$ and $\mathbb{E}[B_2] = 72K(K-1) / (4K(4K-1)) \to 4.5$. Overlapping $B_2$ events share a cube pair ($O(K^2)$ choices, $\ge 3$ forced links $\sim O(K^{-3})$), so overlapping factorial-moment errors vanish as $O(1/K)$. Thus $(B_1, B_2) \xrightarrow{d} \mathrm{Pois}(4) \otimes \mathrm{Pois}(4.5)$ and $P(B_1 = B_2 = 0) \to e^{-8.5} \approx 2.03 \times 10^{-4} > 0$. Independent Monte Carlo (`20,000` random matchings at $K = 100$) yields $\widehat{\mathbb{E}}[B_1] = 4.003$ and $\hat P(B_1 = B_2 = 0) = 3.0 \times 10^{-4}$.
5. **Connectivity**: Union bound over subsets of $1 \le m \le K/2$ cubes yields $P(\text{disconnected}) \le \sum_{m=1}^{\lfloor K/2\rfloor} \binom{K}{m} / \binom{4K}{4m} = O(K^{-3}) \to 0$, so $P(\text{allowed and connected}) \to e^{-8.5} > 0$.
6. **Flat-surface bound & Stirling asymptotics**: $W(N) \le \frac{1}{2}\sum_{d \mid N} 1/d = O(\ln\ln N)$, giving
   $$\ln\frac{a (4K)! e^{-4\beta K}}{W(N) K! 48^K} = 4K\!\left[\frac{3}{4}\ln N - \beta - 1.8911\right] - O(\ln N) \to +\infty$$
   for all $\beta(N) \le \frac{3}{4}\ln N - C$ ($C > 1.90$).

### Conditional Remark (One Sphere vs. One Sheet via Engel & Smillie 2018)
- Zero-import check of `surfaces.npz` ($N=10..36$) confirms our degree-$\{3,4\}$, $\mathrm{com} \le 2$ spheres account for a rising share of unoriented `modular(N)` (`0.218` at $N=10$ to `0.742` at $N=36$); balanced $(4,4)$ spheres hold `95.6%–98.1%` of spheres and `0.709–0.732` of `modular(N)` at $N=32..36$, while unbalanced $(6,2)/(8,0)$ spheres admit `0` pairings.
- Required patch (applied before publication): (i) explicitly separate this conditional scaling estimate from `[DERIVED]` Proposition 1, (ii) correct the threshold to $\beta \ge \frac{5}{4}\ln N - \frac{1}{4}\ln W(N) - C'$ because $W(N) = O(\ln\ln N)$ is unbounded along highly composite $N$, and (iii) document the factor-of-2 $\beta$ convention relative to `bits_make_closed_surfaces.md`.

---

## 3. Zero-Import Raw-Data & Exact-Enumeration Audit

- **Exact flat & corner-surface enumeration**: Independently verified all flat tori & Klein bottles via `GraphMatcher` (`N=32: 23/256`, `N=34: 5/136`, `N=36: 47/288`), exact OEIS A111361 match across all 27 sizes $n_{\mathrm{sq}} = 8..34$ (`N=10..36`) after subtracting 1 for $n_{\mathrm{sq}} \equiv 2 \pmod 4$, and exact `two_projective` counts (`N=34: 5.100000`, `N=36: 3.638298`).
- **Pre-registered gates (`visits.csv` vs `exact.csv` vs `summary.json`, max diff $\le 2 \times 10^{-15}$)**:
  - **`H066a` (`sphere`) — PASS `[OBSERVED]`**:
    - `N=32`: `1.1319` (`95% CI [1.015, 1.262], t=+2.93`; `rnd 1.124`, `flt 1.140`)
    - `N=34`: `1.1687` (`95% CI [1.045, 1.306], t=+3.60`; `rnd 1.186`, `flt 1.152`)
    - `N=36`: `1.0335` (`95% CI [0.807, 1.324], t=+0.34`; `rnd 1.220`, `flt 0.876`)
  - **`H066b` (`projective`) — PASS `[OBSERVED]`**:
    - `N=32`: `1.1543` (`95% CI [0.970, 1.374], t=+2.12`; `rnd 1.089`, `flt 1.224`)
    - `N=34`: `1.1234` (`95% CI [1.054, 1.198], t=+4.66`; `rnd 1.084`, `flt 1.164`)
    - `N=36`: `1.0356` (`95% CI [0.890, 1.206], t=+0.59`; `rnd 1.113`, `flt 0.964`)
  - **`H066c` (`N=36` crossover) — PASS `[OBSERVED]`**:
    - `k=5` ($\beta=1.95617$, exact `sph/flat = 2.0692`): sphere wins **`6/6`** (`[2.738, 2.040, 1.975, 1.618, 2.172, 2.421]`).
    - `k=9` ($\beta=4.0$, exact `sph/flat = 0.000583`): flat wins **`6/6`** (`[0.00041, 0.00047, 0.00075, 0.00052, 0.00056, 0.00049]`).

---

## 4. Forensic Mixing Diagnosis — Why `N=32, 34` Sit Systematically Above `1.0`

1. **Detailed balance is exact**: A pure-Python mirror of `fast_gas.py` (`5,000` steps at $\beta = 0.5$, `144` accepts, `1,487` `com > 2` rejections) had `0` mismatches; a fresh `N=24` (`10,000`-round) check showed no positive bias (`0.84–0.99` random, `0.72–1.04` flat).
2. **The excess is 100% a flat-surface deficit**: The flat-cancelling ratio $(\text{sphere}/\text{projective}) / \text{exact}$ is dead-on **`1.00`** across all three sizes (`N=32: 0.981, t=-0.28`; `N=34: 1.040, t=+0.93`; `N=36: 0.998, t=-0.04`).
3. **Replica-by-replica profile exposes an 11-sigma warm-transition flat deficit at `N=34`**:
   - `k=4` ($\beta=1.636$): `sph/ex = 1.222 (t=+3.02)`, `proj/ex = 1.232 (t=+3.53)`
   - `k=5` ($\beta=1.956$): **`sph/ex = 1.255 (t=+10.86)`** (`rnd=1.254, flt=1.254`), **`proj/ex = 1.246 (t=+6.84)`**, `sph/proj = 1.007`
   - `k=6` ($\beta=2.339$): `sph/ex = 1.195 (t=+4.59)`, `proj/ex = 1.191 (t=+4.50)`
   - `k=7` ($\beta=2.797$): `sph/ex = 1.115 (t=+1.88)`, `proj/ex = 1.107 (t=+4.04)`
   - `k=8` ($\beta=3.345$): `sph/ex = 1.080 (t=+0.86)`, `proj/ex = 1.046 (t=+2.28)`
   - `k=9` ($\beta=4.000$): **`sph/ex = 1.013 (t=+0.12)`**, **`proj/ex = 1.012 (t=+0.49)`**, `sph/proj = 1.001`
4. **Root cause proven by direct replay (`N=34`, seeds `8000` & `8001`, `5,000` rounds)**:
   - Although `reach_019.json` proves `0` completely frozen flat classes (`exits > 0` for all classes at `N=24..40`), `T(34,1,9)` (`40%` of flat weight) has **`0` exits at $E \le 3.5$ and only `136` non-even exits at $E = 4.0$** (`6x` narrower doorway per unit weight than `T(34,1,13)`), and `flat_start(34)` initializes in `T(34,1,5)` (`68` exits at $E=3.5$).
   - In **BOTH** random (`8000`) and flat (`8001`) replays, **`T(34,1,9)` received `0` visits (`0/4356` and `0/4360` at `k=9`; `0/83` and `0/96` at `k=5`)**, while `T5` and `T13` equilibrated near their exact `2:1` ratio (`2827:1529` and `3141:1219`). Warm replicas melt quickly while cold replicas hoard nucleated flat states via 100%-accepted downhill swaps, leaving `k=5, 6` starved of flat regardless of start type.
5. **`N=36` start split & `two_projective` non-ergodicity**:
   - At `N=36`, round trips fall (`127–163` vs `214–269` at `N=34`), leaving random (`1.220`) and flat (`0.876`) sphere estimates separated by `1.39x` (bracketing `1.000`, so pooled GM `1.034` benefits from cancellation).
   - **`two_projective` is NOT ergodic** in 60k-round single-switch tempering: at `N=34` (exact `5.10`), `4/6` ladders had `0` visits while `seed 8004` stuck for `177` visits (`60.80`); at `N=36` (exact `3.638`), **`0/6` ladders** visited `two_projective` across `324,000` rounds despite `~120` expected visits across `k=5..9`.

---

## 5. Binding Ledger Verdict

- **`H066a`, `H066b`, `H066c`**: **`[OBSERVED]`** (all three pre-registered gates passed; report mixing caveats explicitly).
- **`flat_sheets_need_growing_beta.md` Proposition 1**: **CERTIFIED `[DERIVED]`** (**`proved_theorems: 16 -> 17`**).
- **Stage Ledger**: **UNCHANGED at `14/28`** (`METRIC 3, SPACE 3, LOCALITY 2, TIME 2, OBJECTS 2, SCALE 2, REALITY 0`; `EXP-019` carries no stage credit by pre-registration).
