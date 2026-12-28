# Session 56 (`EXP-019`) Technical Report — Exact Multiplicity of Flat Sheets, Projective Planes, and Spheres vs. Parallel Tempering

**Date**: 28 December 2026 | **RQs**: `RQ02`, `RQ08`, `RQ15` | **Design**: [`SPECIFICATION.md`](../../experiments/EXP-019/SPECIFICATION.md) | **Proof #17**: [`flat_sheets_need_growing_beta.md`](../../mathematics/proofs/flat_sheets_need_growing_beta.md) | **Role 6 Audit**: [`adversarial_review_exp019.md`](../negative_results/adversarial_review_exp019.md)  
**Verdicts**: **`H066a [OBSERVED]`**, **`H066b [OBSERVED]`**, **`H066c [OBSERVED]`** (`3/3` pre-registered gates passed, with documented mixing caveats); **Proposition 1 `[DERIVED]`** (**`proved_theorems: 16 -> 17`**); **Stage Ledger unchanged at `14/28`** (no stage credit requested).

---

## 1. Scientific Context & Formal Result (`proved_theorems: 16 -> 17`)

In the hard-degree-4 bipartite two-square rule (`EXP-017`, `EXP-018`) with $\mathrm{com}(u,v) \le 2$, every state whose edges each belong to `0` or `2` squares obeys $E = 2\chi$ (a flat torus/Klein bottle has $E = 0$, one projective plane $E = 2$, one sphere or two projective planes $E = 4$). `EXP-019` measures the exact labelled-graph multiplicity ratios $\Omega(X) / \Omega(\text{flat})$ up to $N = 36$ and tests whether 60,000-round parallel tempering recovers those equilibrium ratios.

**Theorem #17 (`flat_sheets_need_growing_beta.md`, Proposition 1 — Role 6 Certified `[DERIVED]`)**:
Along $N = 8K$, comparing all flat surfaces ($W(N) \le \frac{1}{2}\sum_{d \mid N} 1/d = O(\ln\ln N)$) against connected foams of $K$ cubes joined by a random color-preserving matching of their $4K$ black and $4K$ white corners yields $\mathbb{E}[B_1] = 4$ intra-cube links and $\mathbb{E}[B_2] \to 4.5$ inter-cube square-closing link pairs, with overlapping factorial-moment errors $O(1/K)$ and $P(\text{disconnected}) = O(K^{-3})$. Hence $P(\text{allowed and connected}) \to e^{-8.5} > 0$, giving
$$\ln\frac{a(4K)! e^{-4\beta K}}{W(N) K! 48^K} = 4K\!\left[\frac{3}{4}\ln N - \beta - 1.8911\right] - O(\ln N) \to +\infty$$
for every fixed $\beta$ and every $\beta(N) \le \frac{3}{4}\ln N - C$ ($C > 1.90$). Consequently, **flat sheets are ground states, not a fixed-temperature thermodynamic phase** of this ensemble.

*(Per Role 6 audit, the single-sphere comparison via Engel & Smillie (2018) is explicitly scoped as a **Conditional Remark** assuming a uniform positive share of valid balanced `(4,4)` spheres, with corrected threshold $\beta \ge \frac{5}{4}\ln N - \frac{1}{4}\ln W(N) - C'$.)*

---

## 2. Exact Enumeration vs. Parallel Tempering (`N = 22..36`)

### 2.1 Exact Multiplicity Table (`results/EXP-019/exact.csv`, verified vs. OEIS A111361)

Exhaustive backtracking from a corner (`corner_surfaces.py`, stored in `experiments/EXP-019/surfaces.npz`) matched [OEIS A111361](https://oeis.org/A111361) across all 27 sizes $n_{\mathrm{sq}} = 8..34$ ($N = 10..36$) after subtracting `1` whenever $n_{\mathrm{sq}} \equiv 2 \pmod 4$. Independent brute-force verification (`reports/verification/check_019.py`) checked all `1,074` surfaces at $N \in \{24, 28, 32, 34, 36\}$ from scratch (`0` mismatches).

| `N` | $\Omega(\text{flat})$ | $\Omega(\text{proj}) / \Omega(\text{flat})$ | $\Omega(\text{sphere}) / \Omega(\text{flat})$ | $\Omega(\text{2 proj}) / \Omega(\text{flat})$ | Engel–Smillie `modular(N)` |
|---:|---:|---:|---:|---:|---:|
| `22` | `1/44` | `0.000` | `159.500` | `0.000` | `28.005` |
| `24` | `13/96` | `0.923` | `69.231` | `0.000` | `44.780` |
| `26` | `3/104` | `34.667` | `1,034.222` | `0.000` | `69.964` |
| `28` | `1/28` | `35.000` | `2,012.500` | `0.000` | `103.238` |
| `30` | `19/120` | `6.316` | `934.737` | `0.000` | `150.576` |
| `32` | `23/256` | `5.565` | `3,800.580` | `0.000` | `212.080` |
| `34` | `5/136` | `74.800` | `14,349.700` | `5.100` | `293.620` |
| `36` | `47/288` | `27.574` | `5,176.340` | `3.638` | `394.790` |

### 2.2 Pre-Registered Parallel-Tempering Outcomes (`6` Ladders/Size, `60,000` Rounds, `1,994.7 s`)

Each size ran `6` independent 10-replica ladders ($\beta_0 = 0.80 \dots \beta_9 = 4.00$, log-spaced; `3` random starts on even seeds `8000, 8002, 8004`, `3` flat starts on odd seeds `8001, 8003, 8005`; `10` sweeps/round; first `10%` discarded).

| `N` | State | Exact Ratio | Random GM / Exact | Flat GM / Exact | All-6 GM / Exact (95% CI) | Pre-Reg Band `[0.741, 1.350]` |
|---:|---|---:|---:|---:|---:|---|
| `32` | `sphere` | `3,800.58` | `1.1239` | `1.1400` | **`1.1319`** `[1.015, 1.262]` | **PASS (`H066a`)** |
| `34` | `sphere` | `14,349.70` | `1.1856` | `1.1520` | **`1.1687`** `[1.045, 1.306]` | **PASS (`H066a`)** |
| `36` | `sphere` | `5,176.34` | `1.2196` | `0.8759` | **`1.0335`** `[0.807, 1.324]` | **PASS (`H066a`)** |
| `32` | `projective` | `5.565` | `1.0890` | `1.2236` | **`1.1543`** `[0.970, 1.374]` | **PASS (`H066b`)** |
| `34` | `projective` | `74.800` | `1.0844` | `1.1638` | **`1.1234`** `[1.054, 1.198]` | **PASS (`H066b`)** |
| `36` | `projective` | `27.574` | `1.1128` | `0.9639` | **`1.0356`** `[0.890, 1.206]` | **PASS (`H066b`)** |

**`H066c` (`N = 36` Crossover — PASS)**:
- Warm replica `k = 5` ($\beta = 1.9562$, exact $\text{sphere/flat} = 2.0692$): spheres beat flat sheets in **`6/6` ladders** (ratios `2.738, 2.040, 1.975, 1.618, 2.172, 2.421`).
- Cold replica `k = 9` ($\beta = 4.000$, exact $\text{sphere/flat} = 0.000583$): flat sheets beat spheres in **`6/6` ladders** (ratios `0.00041, 0.00047, 0.00075, 0.00052, 0.00056, 0.00049`).

**Ladder Mobility & `two_projective` Non-Ergodicity**:
- Round trips: `N = 32`: `192–220` (`min exchange 0.373–0.390`); `N = 34`: `214–269` (`0.365–0.371`); `N = 36`: `127–163` (`0.301–0.317`).
- `two_projective`: at `N = 34` (exact `5.10`), `4/6` ladders had `0` visits while `seed 8004` stuck for `177` visits (`estimate = 60.80`); at `N = 36` (exact `3.638`), **`0/6` ladders** visited `two_projective` despite `~120` expected visits across `k = 5..9`.

---

## 3. Forensic Mixing Findings (Independent Role 6 Audit)

Although all three pre-registered gates passed and `reports/verification/reach_019.py` proved `0` completely isolated (`exits == 0`) flat classes across $N = 24..40$, Role 6 uncovered why `N = 32` and `N = 34` sit systematically `12–17%` above `1.0` across **both** random and flat starts:
1. **Exact detailed balance**: Independent pure-Python verification of `fast_gas.py` (`5,000` steps) had `0` mismatches, and the flat-cancelling ratio $(\text{sphere}/\text{projective}) / \text{exact}$ is **`1.00`** at all sizes (`N=32: 0.981`, `N=34: 1.040`, `N=36: 0.998`).
2. **Narrow-doorway flat-class deficit (`T(34,1,9)`)**: At `N = 34`, replica `k = 5` ($\beta = 1.956$) shows an 11-sigma flat deficit (`sph/ex = 1.255`, `proj/ex = 1.246`, `sph/proj = 1.007`) across both start types, tapering to `1.013` / `1.012` at `k = 9`. Direct 5,000-round replay of seeds `8000` and `8001` revealed that torus `T(34,1,9)` (`40%` of flat weight, `0` exits at $E \le 3.5$, only `136` exits at $E = 4.0$) received **`0` visits** (`0/4356` and `0/4360` at `k = 9`), while `T(34,1,5)` and `T(34,1,13)` equilibrated rapidly near `2:1`. Cold replicas hoard nucleated flat states via downhill swaps while warm transition replicas remain starved.
3. **`N = 36` start divergence**: Slower cross-ladder mixing (`127–163` round trips) left random (`1.220`) and flat (`0.876`) sphere estimates separated by `1.39×`, bracketing `1.000`.

---

## 4. Visuals & Reproducibility

![EXP-019 4-panel exact vs sampled figure](../../visualizations/figures/exp019_sphere_vs_sheet.png)

![EXP-019 3D rotating sphere vs flat sheet crossover](../../assets/exp019-sphere-vs-sheet.gif)

- Interactive 3D viewer: [`visualizations/interactive/exp019_sphere_vs_sheet_live.html`](../../visualizations/interactive/exp019_sphere_vs_sheet_live.html)
- Historical square-rule synthesis: [`reports/synthesis_square_rules.md`](../synthesis_square_rules.md)

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
.\.venv\Scripts\python.exe reports\verification\check_019.py
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests\test_session42.py
```

---

## 5. Limits & Scope

- Exact enumeration and tempering cover $N \le 36$ under hard degree-4, hard bipartition, hard $\mathrm{com} \le 2$, and explicit square counting; the large-$N$ statement rests on Proposition 1 of `flat_sheets_need_growing_beta.md`.
- Round trips (`127–269`) did not guarantee full ergodicity across narrow-doorway flat classes (`T(34,1,9)`) or disconnected-surface pairs (`two_projective`).
- Carries **no stage credit** (`14/28` unchanged).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
