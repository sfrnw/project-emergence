# Adversarial Audit (Role 6) — Proof Referee Report on Proposed Theorem #19 & Independent Skeptical Verification of EXP-054 (`H089a`, `H089b`, `H089c`)

**Reviewer**: Role 6 (Hostile Independent Skeptical Reviewer & Proof Referee)  
**Date**: 2026-12-28  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration & Proposed Proof**: `experiments/EXP-054/SPECIFICATION.md`, `mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md` (commit `83c3bbb`, `2026-12-28 20:23:30 UTC`)
- **Runner, Pre-Data Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-054/run_exp054.py`, `tests/test_exp054.py`, `reports/verification/check_054.py`, `src/emergence/visualize_exp054.py`, `assets/render_exp054_movie.py` (commit `e846df6`, `2026-12-28 20:27:01 UTC`)
- **Primary Data, Visuals & Verifier Disclosure Patch**: `results/EXP-054/runs.csv`, `results/EXP-054/summary.json`, `results/EXP-054/final_graphs.npz`, `results/EXP-054/staircase_movie_data.json`, `visualizations/figures/exp054_dimensional_staircase.png`, `assets/exp054-1d-2d-3d-staircase.gif`, `visualizations/interactive/exp054_1d_2d_3d_staircase_live.html`, plus post-data MILP-unpack disclosure in `reports/verification/check_054.py` and movie-renderer adjustment in `assets/render_exp054_movie.py` (commit `dc340a2`, `2026-12-28 20:52:28 UTC`)

---

## 1. Executive Summary & Binding Verdicts

1. **Theorem #19 Certification Verdict — `ACCEPT WITH MINOR NON-BLOCKING EXPOSITIONAL PATCHES` (`[DERIVED]`, `proved_theorems: 18 -> 19`)**:
   - Every algebraic step, primal transport plan, Kantorovich dual Lipschitz check, Diophantine classification, link-graph handshaking argument, discharging balance, and sharpness construction in Parts 1–4 of `mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md` was audited line-by-line and independently stress-tested against SciPy HiGHS LP across **4,495 edges in 143 bipartite $(0, 2)$-graphs** (`max|err| = 4.441e-16`, zero counterexamples).
   - All four parts are **mathematically sound and gap-free**. Part 2 carefully scopes $D = 3$ to bipartite $6$-regular octahedral-link $(0, 2)$-graphs (including closed flat cubical 3-manifolds $\mathbb{Z}^3/\Gamma$, explicitly verified at $N = 38, 42, 46, 48$) without falsely claiming every octahedral-link $(0, 2)$-graph is a flat 3-manifold. Part 4(b) cleanly avoids all double-counting across degree-$5$ discharging, heterogeneous $(3, d_v \neq 3)$ edges (`100%` charge), and homogeneous $(3, 3)$ edges (`50/50` split), honestly scopes its domain to bipartite $(0, 2)$-graphs, and achieves exact sharpness on $C_m \square P_k$ ($m \ge 6$ even, $k \ge 3$).
   - Three minor non-blocking expositional polish items are logged in Section 3.5 (noting per-component McShane–Whitney extension on disconnected graphs, adding one explicit connectedness sentence ruling out $(2, 2)$-edges anywhere in Case 2B, and stating explicitly that $V_5 \neq \emptyset \implies \Delta > 0$ in Part 4(b)). None affects proof validity.

2. **EXP-054 Pre-Registered Gate Verdicts — `H089a [REFUTED]`, `H089b [REFUTED]`, `H089c [REFUTED]` (`0/3 PASS`)**:
   - Strict zero-goalpost-moving gate enforcement confirms **all three pre-registered gates FAIL**:
     - **`H089a` (`REFUTED`, `10/14` sub-checks pass)**: Missed by **1 crystal** at `dim2_r7 N=36` (`5/8` vs `>= 6/8`), **1 crystal** at `dim2_r7 N=48` (`2/8` vs `>= 3/8`), **1 cut edge** on `dim2_r7 N=48 s4` (true certified exact min-bisection `9 < 10`), and **1 congestion pair** on `dim3_r11 N=38 s2` (`sum_cong = 1` at pair `(1, 7)` with `(A^2)_{1,7} = 3`).
     - **`H089b` (`REFUTED`, `1/3` sub-checks pass)**: Spinless control cleanly produced `0/16` flat 2D manifolds (`0/16` bipartite), but `5` vs `0` wins at `N = 36` yields `p = 0.03125 >= 0.02` and `7` vs `0` pooled wins yields `p = 0.0078125 >= 0.001`.
     - **`H089c` (`REFUTED`, `3/5` coded + `1/1` test checks pass)**: `5/8` `odd_r575_g0` baseline runs stalled at `30` deg-$3$ + `6` deg-$4$ vertices (`mean_deg = 3.167 > 3.15`, `frac_d3 = 0.833 < 0.85` due to independent-set degree-$4$ metastability) and `odd_r575_g60 s0` retained `sum_cong = 1` (pair `(6, 10)`), even though all three substantive curvature-jump checks passed decisively (`8/8` paired jumps upward, `frac_d4`: `11.1% -> 60.8%`, `p = 0.0078125`; `<d>`: `3.111 -> 3.632`; `rms_kappa`: `4.06x` drop).

3. **Critical Forensic Catches & Scope Discipline**:
   - **Reproducibility**: `60/60` standalone HiGHS LP + MILP + `A01` + $K_{2,2,2}$ verification passes (`max_raw_diff = 6.217e-15`, `mismatches = 0`), and **two independent from-scratch bit-exact replays** (`dim2_r7_N36_s1` and `odd_r575_g60_N36_s7`) from `SeedSequence([54054, 113])` matched archived `A`, `S`, energy, curvature, and `A01` key bit-for-bit (`A_eq = S_eq = True`).
   - **Two implementation bugs in frozen `run_exp054.py`**: (i) `exact_min_bisection_milp` unpack-swap + omitted `threshold=10` (line 632), reversing `primal_ub` and `dual_lb` in `runs.csv` (independent exact MILP confirms `s4 = 9 < 10` legitimately fails while all other `7/8` runs are exact `10–16`); (ii) `n_workers = min(12, max(4, full_speed()))` (line 754) treated `bool` return value `True` (`1`) as a CPU count, capping execution at `4` workers and contributing to a severe **`5.63x` wall-clock overrun** (`1350.23 s` vs `240 s` hard limit).
   - **3D octahedral links are NOT 3D cubical patches**: Independent $Q_3$ 3-cube enumeration shows the `6` octahedral vertices on `dim3_r11_N38_s3` participate in only `0–1` 3-cubes each (`1` total $Q_3$ cube in the entire graph vs `38` cubes / `8` per vertex on ideal $\mathrm{Cay}(\mathbb{Z}_{38}, \{\pm 1, \pm 7, \pm 11\})$).
   - **Completing-the-square transparency**: At `r = 7.0` (`dim2_r7`), the vertex parabola $d^*(r) = (r+1)/2$ is still centered at `4.0`; the strongest non-trivial empirical evidence for genuinely emergent degree `4` is therefore the curvature-forced jump at `r = 5.75` (`odd_r575_g60` vs `odd_r575_g0`), where the vertex prior strictly prefers `d = 3`.
   - **Evidence Ledger Ruling**: Stage 2 `SPACE` remains unchanged at **`3/4`** (total **`14/28`**). Proofs counter certified for **`proved_theorems: 18 -> 19`**.

---

## 2. Check 1 — Git Provenance, Code Hygiene & Pre-Data Unit Tests

### 2.1 Chronological Git Ancestry & Post-Code Immutability

Strict linear ancestry verified via `git merge-base --is-ancestor`:
- `83c3bbb < e846df6`: exit code `0` (`PASS`)
- `e846df6 < dc340a2`: exit code `0` (`PASS`)

| Stage | Commit | Exact UTC Timestamp | Scope | Audit Verdict |
|---|---|---|---|---|
| 1. Pre-Registration & Proof | `83c3bbb` | `2026-12-28 20:23:30 UTC` | `SPECIFICATION.md` (`81` lines), `dimension_free_wedge_ricci_quantization_theorem.md` (`164` lines) | Frozen strictly before code & primary data |
| 2. Runner, Tests & Verifier | `e846df6` | `2026-12-28 20:27:01 UTC` | `run_exp054.py` (`913` lines), `test_exp054.py` (`237`), `check_054.py` (`201`), visualizers | Strictly after spec (`+3m 31s`) & before primary data |
| 3. Primary Data & Visuals | `dc340a2` | `2026-12-28 20:52:28 UTC` | `results/EXP-054/*` (`117 KB` total, `<= 15 MB`), visuals, `check_054.py` MILP-swap disclosure, movie script | Strictly after code (`+25m 27s`); frozen runner & spec untouched |

- **Post-code immutability**: `git diff --stat e846df6..dc340a2 -- experiments/EXP-054/SPECIFICATION.md experiments/EXP-054/run_exp054.py tests/test_exp054.py mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md` returned empty output (`0` lines changed).
- **Shared-library immutability**: `git diff --stat 83c3bbb..dc340a2 -- src/emergence/compute.py src/emergence/layout3d.py research/astra/A01/surface.py experiments/EXP-050/run_exp050.py` returned empty output (`0` files changed).
- **Post-data diff on `reports/verification/check_054.py` (`dc340a2`)**: Inspected directly via `git show dc340a2 -- reports/verification/check_054.py`. In `e846df6`, `check_054.py` contained the same MILP unpack-swap bug as `run_exp054.py`; `dc340a2` corrected the unpack order in `check_054.py`, added `threshold=10`, and documented the frozen runner's reversed columns without modifying any data or frozen runner code.
- **Seed stream disjointness**: Full scan across `experiments/EXP-*/run_exp*.py` confirms `SeedSequence([54054, 113])` is strictly disjoint from all prior streams (`EXP-001e..EXP-052`, including `EXP-050 [50050, 107]` and `EXP-052 [52052, 109]`).

### 2.2 Code Hygiene & Exact Detailed Balance in `_run_stage_wedge_numba`

Line-by-line inspection of `experiments/EXP-054/run_exp054.py` (`_run_stage_wedge_numba`, lines 111–405):
- **Zero hardcoded target degree (`2`, `4`, `6`)**: The sole degree-dependent energy deltas are `d_wedge = alpha_w * float(deg[u] + deg[v])` on edge addition (since $\binom{d_u+1}{2} - \binom{d_u}{2} = d_u$), `d_wedge = -alpha_w * float((deg[u] - 1) + (deg[v] - 1))` on edge deletion (since $\binom{d_u-1}{2} - \binom{d_u}{2} = -(d_u-1)$), and `0.0` on degree-preserving 2-switches. The only literal `4` in the function (`if a_cnt * 4 >= m_max:`) is a uniform non-edge rejection-sampling branch threshold.
- **Zero connectivity guards**: `0` Tarjan bridge DFS, `0` BFS connectivity checks, `0` component-count rejections anywhere in the Monte Carlo kernel.
- **Exact detailed balance**:
  - Spin heat-bath updates and AF Wolff cluster flips (`_wolff_fast`, valid for $J \le 0$; disabled via `wolff = 0` when $J = 0$) preserve the exact conditional Boltzmann measure on spins.
  - Edge add/delete uses exact uniform proposal over non-edges / edges (both the rejection-sampling and candidate-list branches are exactly uniform over unordered pairs) with exact boundary Hastings ratios (`m=0 <-> 1` and `a=0 <-> 1`).
  - Both local $z$-switch and global 2-switch are exactly symmetric ($q(G \to G') = q(G' \to G)$) because degrees $d_z, d_a, d_b, d_c, d_d$ and the sets of shared-neighbor pivots for $\{a, b\}$ and $\{c, d\}$ outside $\{a, b, c, d\}$ are invariant under the switch.
  - Local curvature update set `u_list` (`{u, v} \cup N(u) \cup N(v)` for add/del, `{u, v, x, y} \cup N(\{u, v, x, y\})` for 2-switch, built pre-toggle so $U_{\mathrm{before}} \supseteq U_{\mathrm{after}}$) strictly covers every edge whose Ollivier–Ricci distance matrix ($d_G \in \{0, 1, 2, 3\}$) can change under toggling `(u, v)`.

### 2.3 Independent Pre-Data Unit Tests & Standalone Verifier

1. **Pre-data unit tests** (`..\project-emergence\.venv\Scripts\python.exe -m pytest -v tests/test_exp054.py`):
   - `test_exp054_n5_all1024_wedge_boltzmann`: **PASSED** (both `AF_wedge` and `Edge_ctrl_wedge` within `3.5 SE` of exact all-1,024-graph partition function)
   - `test_theorem19_mixed_degree_formula_and_3d_torus`: **PASSED**
   - `test_theorem19_part4b_sharp_axial_strip_threshold`: **PASSED**
   - `test_exp054_zero_target_degree_source_lock`: **PASSED**
   - Summary: **`4 passed in 17.61s`** (exit code `0`).
2. **Standalone verifier** (`..\project-emergence\.venv\Scripts\python.exe reports/verification/check_054.py`):
   - Output: `EXP-054 FULL 60/60 standalone HiGHS LP + MILP + A01 + K222 check (27.0s): max_raw_diff=6.217e-15 | max_reagg=0.000e+00 | pooled_p=7.812e-03 | mismatches=0` (exit code `0`).

---

## 3. Check 2 — Hostile Line-by-Line Audit of Proposed Theorem #19

### 3.1 Part 1 — Exact Universal Mixed-Degree Curvature Law

- **Matching bound $0 \le M(e) \le d_u - 1$**: Bipartiteness ensures $\{u\}, \{v\}, A := N(u)\setminus\{v\}, B := N(v)\setminus\{u\}$ are pairwise disjoint. For any $x \in A$, $(A^2)_{x, v} = 1 + |N(x) \cap B| \le 2$ forces $\deg_{H_e}(x) \le 1$, and symmetrically $\deg_{H_e}(y) \le 1$ for $y \in B$. Thus $H_e$ is a matching of size $M(e) \le \min(|A|, |B|) = d_u - 1$. **VERIFIED.**
- **Primal transport plan**: With $1 \le d_u \le d_v$, we have $\frac{1}{2 d_v} \le \frac{1}{2 d_u}$ and $\frac{M(e)}{2 d_v} \le \frac{d_u - 1}{2 d_u} \le \frac{d_v - 1}{2 d_v}$, so all four flow components are non-negative, conserve marginals at $\{u\}, A, \{v\}, B$, and sum to $W_1(\mu_u, \mu_v) \le 2 - \frac{1}{d_u} - \frac{1 + M(e)}{d_v}$. **VERIFIED.**
- **Kantorovich dual $\phi$ & Lipschitz constraints**: With $\phi(u) = 1$, $\phi(v) = 0$, $\phi|_A = 2$, $\phi|_{B_{\mathrm{m}}} = 1$, $\phi|_{B_{\mathrm{u}}} = -1$, every pair in the same bipartition class has $|\Delta \phi| \le 2 \le d_G$, and every opposite-class pair satisfies $|\Delta \phi| = 1 \le d_G$ except $(x, y) \in A \times B_{\mathrm{u}}$, where $(x, y) \notin E(G)$ and bipartiteness force odd $d_G(x, y) \ge 3 = |2 - (-1)|$. The dual inner product equals $2 - \frac{1}{d_u} - \frac{1 + M(e)}{d_v}$, matching the primal bound identically (including boundary cases $d_u = 1$ stars/trees and $d_u = d_v = 1$ isolated $K_2$ edges where $W_1 = 0, \kappa = 1$). **VERIFIED.**
- **Independent hostile computational stress test**: Tested against exact SciPy HiGHS LP across **4,495 edges in 143 bipartite $(0, 2)$-graphs** ($K_2$, stars $K_{1,5}, K_{1,10}$, paths, $C_4, C_6$, $Q_3, Q_4$, disconnected unions, necklaces $m = 3, 4, 5$, diagonal strips $W \in \{2, 3, 4\} \times L \in \{3, 4\}$, 3D flat tori $N \in \{38, 42, 46, 48\}$, and `120` random mixed-degree bipartite $(0, 2)$-graphs): **`max|formula - LP| = 4.441e-16`**, `0` failures.

### 3.2 Part 2 — Complete Classification of Connected Flat Bipartite $(0, 2)$-Graphs

- **Diophantine uniqueness for $d_u < d_v$**: From $\frac{1}{d_u} + \frac{1 + M}{d_v} = 1$, $d_u = 1$ forces $M = -1$ (impossible). For $d_u \ge 2$, $\gcd(d_u, d_u - 1) = 1$ forces $d_u \mid d_v \implies d_v \ge 2 d_u \implies 2(d_u - 1) \le M + 1 \le d_u \implies d_u = 2, d_v = 4, M = 1$ uniquely. **VERIFIED.**
- **Case 2A ($d$-regular)**: Because $G$ is bipartite and $(0, 2)$, each link graph $L(v)$ on $N(v)$ is a simple $(d - 2)$-regular graph on $d$ vertices (no edges inside $N(v)$ by bipartiteness; at most one common neighbor $w \neq v$ per pair by $(A^2) \le 2$). Hence $\overline{L(v)}$ is a perfect matching on $d$ vertices, which exists iff $d = 2D$ is even, uniquely forcing $L(v) \cong K_{2, \dots, 2}$. Odd regular flat graphs are strictly excluded. **VERIFIED.**
- **$D = 3$ scope & existence**: Theorem 19 carefully classifies $D = 3$ as bipartite $6$-regular octahedral-link $(0, 2)$-graphs "(including closed flat Euclidean cubical 3-manifolds $\mathbb{Z}^3/\Gamma$, existing already at $N = 38, 42, 46, 48, \dots$)", avoiding the false claim that every octahedral-link $(0, 2)$-graph closes all 3-cubes into a flat 3-manifold. Independent search confirmed explicit flat 3D cubical tori at all four listed sizes:
  - $N = 38$: $\mathrm{Cay}(\mathbb{Z}_{38}, \{\pm 1, \pm 7, \pm 11\})$ (`bip_02 = True`, `oct = 100%`, `max|k| = 2.22e-16`, `38` $Q_3$ cubes)
  - $N = 42$: $\mathrm{Cay}(\mathbb{Z}_{42}, \{\pm 1, \pm 5, \pm 13\})$ (`bip_02 = True`, `oct = 100%`, `max|k| = 2.22e-16`)
  - $N = 46$: $\mathrm{Cay}(\mathbb{Z}_{46}, \{\pm 1, \pm 7, \pm 17\})$ (`bip_02 = True`, `oct = 100%`, `max|k| = 2.22e-16`)
  - $N = 48$: $\mathrm{Cay}(\mathbb{Z}_{48}, \{\pm 1, \pm 5, \pm 13\})$ (`bip_02 = True`, `oct = 100%`, `max|k| = 2.22e-16`)
- **Case 2B ($\{2, 4\}$-mixed)**: Connectedness restricts degrees to $\{2, 4\}$ whenever any $(2, 4)$-edge exists; any degree-$2$ vertex adjacent to a degree-$4$ vertex must have both incident edges in the same 4-cycle ($M = 1$), ruling out a degree-$2$ neighbor and hence (by connectedness) ruling out any $(2, 2)$-edge anywhere in $G$. Handshaking on $L(v)$ for $d_v = 4$ gives $8 - k_2(v)$ even $\implies k_2(v) \in \{0, 2, 4\}$ with unique 4-vertex simple links $C_4, P_4, 2K_2$. Independent verification confirmed:
  - $m$-square necklaces (`k_2 == 4`): `m = 2` fails $(0, 2)$; `m = 3, 4, 5` are bipartite $(0, 2)$ and flat (`max|k| = 0.0`, including odd $m = 3$ since all degree-$4$ vertices lie in one bipartition class and all degree-$2$ vertices in the other).
  - Diagonal-boundary strips (`u in 0..W, v in Z_{2L}, u == v mod 2`): `L = 2` fails $(0, 2)$; `W = 2, L >= 3` recovers the $L$-square necklace (`k_2 == 4`); `W >= 3, L >= 3` realizes $k_2 \in \{0, 2\}$ with `max|k| = 0.00e+00`.
  - Energy per vertex for alternating spins is $p_2 f(2) + (1 - p_2) f(4)$, strictly between $f(2)$ and $f(4)$ for all $r \neq 5$ (since $f(2) = f(4) \iff r = 5$). **VERIFIED.**

### 3.3 Part 3 — Exact Zero-Target-Degree Dimensional Staircase

- Exact identity $H(S, G) = \sum_{\{i,j\}\in E} |J|(1 + S_i S_j) + \sum_{i=1}^N f(d_i) + \gamma \sum_{e \in E} \kappa(e)^2 + \eta \sum_{u < v} \max(0, (A^2)_{uv} - 2)^2$ holds on all $(S, G) \in \{-1, +1\}^N \times \mathcal{G}_N$.
- With $f(d + 1) - f(d) = \frac{\alpha}{2}(2d - r)$, for $r \in (4D - 2, 4D)$ we have $f(d + 1) < f(d)$ for all $0 \le d \le 2D - 1$ (strictly penalizing isolated vertices $d = 0$ and all lower degrees) and $f(d + 1) > f(d)$ for all $d \ge 2D$.
- Equality $H(S, G) = N f(2D)$ for any $\gamma > 0, \eta > 0$ forces all four non-negative terms to vanish simultaneously: alternating spins (bipartiteness), $d_i \equiv 2D$, $(A^2)_{uv} \le 2$, and $\kappa \equiv 0$, which by Part 2 characterizes component-wise $2D$-regular flat $(0, 2)$-graphs with cross-polytopal links $K_{2, \dots, 2}$. **VERIFIED.**

### 3.4 Part 4(a) & 4(b) — Odd-Degree Floor & Sharp Curvature-Forced $3 \to 4$ Discharging Proof

- **Part 4(a)**: Link-graph handshaking on $(2D + 1)$ vertices makes $\sum_{x \in N(v)} M(v, x)$ even vs $(2D+1)(2D-1)$ odd, forcing $\ge 1$ edge per vertex with $|\kappa| \ge \frac{1}{2D+1}$, hence $\ge N/2$ such edges and curvature energy $\ge \frac{\gamma}{2(2D+1)^2} N$. At $r = 4D + 1$, $f(2D) = f(2D+2) = f(2D+1) + \frac{\alpha}{2}$, yielding the exact threshold $\gamma > (2D+1)^2 \alpha$. **VERIFIED.**
- **Part 4(b) — Discharging & Zero Double-Counting Audit**:
  - Degree potential excess $f(d) - f(4)$ for $r \in (5.5, 6)$: $d = 3$ is the unique negative degree ($-s_3 = -\frac{\alpha}{2}(6 - r) < 0$); $d = 4$ gives $0$; $d \in \{0, 1, 2\} \cup [6, \infty)$ are strictly positive; $d = 5$ satisfies $\frac{1}{5}(f(5) - f(4)) = \frac{\alpha}{10}(8 - r) > \frac{\alpha}{2}(6 - r) = s_3 \iff r > 5.5$.
  - **Double-counting audit**:
    1. Step 1 transfers strictly vertex potential ($f(5) - f(4)$) from $V_5$ to its neighbors; zero edge curvature is touched.
    2. Step 2 partitions edge curvature cleanly by edge-degree type: every heterogeneous $(3, d_v \neq 3)$ edge assigns `100%` of $\gamma \kappa(e)^2$ to its unique degree-$3$ endpoint (`0%` to $v$); every homogeneous $(3, 3)$ edge assigns `50%` to each of its two degree-$3$ endpoints (`50% + 50% = 100%`); every $(d_a \neq 3, d_b \neq 3)$ edge assigns `0%`. Even if a vertex $u \in V_3^{\mathrm{hom}}$ borders a vertex $x \in V_3^{\mathrm{het}}$, the shared edge $(u, x)$ is a homogeneous $(3, 3)$ edge and is never claimed under the heterogeneous `100%` rule. **ZERO double-counting.**
  - **Exhaustive neighbor-degree curvature check for $u \in V_3^{\mathrm{het}}$**:
    - $d_v = 1$: $\kappa = +1/3$ ($|\kappa| \ge 1/12$);
    - $d_v = 2$: $\kappa \in \{-1/6, +1/6\}$ ($|\kappa| \ge 1/12$);
    - $d_v = 4$: $\kappa \in \{-5/12, -1/6, +1/12\}$ ($|\kappa| \ge 1/12$);
    - $d_v \ge 6$: $\kappa \le \frac{1}{3} + \frac{3}{6} - 1 = -\frac{1}{6}$ ($|\kappa| \ge 1/6 \ge 1/12$).
    Thus every $u \in V_3^{\mathrm{het}}$ receives $\ge \frac{\gamma}{144} > s_3$ for $\gamma > 72(6 - r)\alpha$.
  - **Homogeneous check for $u \in V_3^{\mathrm{hom}}$**: Link-graph handshaking at $u$ forces $\ge 1$ incident $(3, 3)$-edge with $M \in \{0, 2\} \implies |\kappa| = 1/3$, assigning $u$ at least $\frac{1}{2}\gamma(1/9) = \frac{\gamma}{18} > \frac{\gamma}{144} > s_3$.
  - **Equality condition ($\Delta = 0$)**: Forces $V_0 = V_1 = V_2 = V_3 = V_5 = V_{\ge 6} = \emptyset$ (any $w \in V_5$ leaves strictly positive balance on its neighbors whether they lie in $V_3$ or $V \setminus V_3$), $d_v \equiv 4$, $\kappa \equiv 0$, and alternating spins, i.e., component-wise closed flat 2-manifolds.
  - **Sharpness & domain honesty**: On $C_m \square P_k$ ($m \ge 6$ even, $k \ge 3$), all $(3, 3)$ boundary edges have $M = 1$ ($\kappa = 0$), all $(4, 4)$ interior edges have $M = 2$ ($\kappa = 0$), and the $2m$ perpendicular $(3, 4)$ edges have $M = 2$ ($\kappa = +1/12$), giving $H = N f(4) + 2m(\frac{\gamma}{144} - \frac{\alpha(6-r)}{2})$ identically (`-1.0, 0.0, +2.0` at $\gamma = 24, 36, 60$ on $C_6 \square P_3$ vs $C_6 \square C_3$). Independent tests across all `143` bipartite $(0, 2)$-graphs gave $\min(H - N f(4)) \ge 0$, and non-$(0, 2)$ spot checks ($K_{3,3}, K_{2,3}, K_{4,4}$, 3-regular bridge-$K_{3,3}$) all had $\Delta \ge +46.0 > 0$ at $\gamma = 60, \eta = 2$; Theorem 19 honestly scopes Part 4(b) to bipartite $(0, 2)$-graphs because Part 1 requires both hypotheses. **VERIFIED.**

### 3.5 Non-Blocking Expositional Polish Items (Theorem #19)

1. **Part 1 (McShane–Whitney on disconnected graphs)**: Note explicitly that $\tilde{\phi}(w) = \min_{p \in S_e}(\phi(p) + d_G(w, p))$ is applied on the connected component of $e = (u, v)$ (where $d_G$ is finite and both $\mu_u, \mu_v$ are supported).
2. **Part 2 (Case 2B, ruling out $(2, 2)$-edges globally)**: Add one explicit sentence noting that if any $(2, 2)$-edge existed in a connected $\{2, 4\}$-mixed graph, a shortest path from that edge to a degree-$4$ vertex would yield a degree-$2$ vertex adjacent to both a degree-$4$ and a degree-$2$ vertex, contradicting the proved local exclusion.
3. **Part 4(b) ($\Delta = 0 \implies V_5 = \emptyset$)**: Add one explicit sentence noting that any degree-$5$ vertex transfers $> s_3 > 0$ to each of its $5$ neighbors, producing strictly positive final net balance on every neighbor regardless of whether that neighbor has degree $3$ or degree $\neq 3$.

---

## 4. Check 3 — Independent Bit-Exact Replays & Forensic Audit of EXP-054

### 4.1 Bit-Exact From-Scratch Replays from `SeedSequence([54054, 113])`

Both selected runs were re-executed from scratch directly from the master `SeedSequence([54054, 113])` spawn tree without touching archived outputs:

| Run Key | Replay Time | `A_eq` | `S_eq` | Replay `final_energy` (Archived) | Replay `rms_kappa` (Archived) | Replay `frac_d4` / `<d>` | Replay `a01_key` (Archived) |
|---|---:|:---:|:---:|---|---|---|---|
| `dim2_r7_N36_s1` | `52.43 s` | **`True`** | **`True`** | `-2304.0` (`-2304.0`) | `0.0` (`0.0`) | `1.0000` / `4.0000` | `'torus-12-5-3'` (`'torus-12-5-3'`) |
| `odd_r575_g60_N36_s7` | `27.48 s` | **`True`** | **`True`** | `-373.15` (`-373.15`) | `0.0614313` (`0.0614313`) | `0.7500` / `3.8889` | `''` (`''`) |

Bit-exact determinism is confirmed on both runs (`A_eq = S_eq = True`, zero floating-point drift).

### 4.2 Strict Gate-by-Gate Audit (`0/3` Passed — Zero Goalpost Moving)

| Gate | Verdict | Passed / Total | Exact Failing Sub-Checks & Margins |
|---|---|---:|---|
| **`H089a`** | **`REFUTED`** | `10 / 14` | (1) `dim2_r7 N=36`: `5/8` flat 2D crystals vs `>= 6/8` (**missed by 1 crystal**; `s0, s3, s5` froze with `(3, 5)` defects). (2) `dim2_r7 N=48`: `2/8` flat 2D crystals vs `>= 3/8` (**missed by 1 crystal**; `s0, s1, s6` 4-regular with `sum_k2 = 0.50–0.75`; `s2, s3, s4` froze with `(3, 5)` defects). (3) `dim2_r7 N=48`: `s4` true exact min-bisection **`9 < 10`** (**missed by 1 cut edge**). (4) `dim3_r11 N=38`: `s2` has `sum_cong = 1` (pair `(1, 7)` with `(A^2)_{1,7} = 3`) vs `4/4` zero congestion. |
| **`H089b`** | **`REFUTED`** | `1 / 3` | Control cleanly gave `0/16` flat 2D (`0/16` bipartite), but paired one-sided sign tests gave `p = 0.03125 >= 0.02` at `N = 36` (`5` vs `0`) and `p = 0.0078125 >= 0.001` pooled (`7` vs `0`). |
| **`H089c`** | **`REFUTED`** | `3 / 5` (+`1/1` test) | (1) `odd_r575_g0`: `5/8` runs (`s1, s2, s3, s4, s7`) ended with `{3: 30, 4: 6}` (`mean_deg = 3.1667 > 3.15`, `frac_d3 = 0.8333 < 0.85`). (2) `odd_r575_g60`: `s0` retained `sum_cong = 1` (pair `(6, 10)` with `(A^2)_{6,10} = 3`). All 3 curvature-jump checks passed (`8/8` pairs up, `frac_d4`: `11.1% -> 60.8%`, `p = 0.0078125`; `<d>`: `3.111 -> 3.632`; `rms_kappa`: `4.06x` drop). |

**Forensic explanation of the `odd_r575_g0` baseline miss (`{3: 30, 4: 6}`)**: At $r = 5.75, \alpha = 2$, $f(4) - f(3) = +0.25$ whereas $f(2) - f(3) = +1.75$. If the `6` degree-$4$ vertices form an independent set (every incident edge connects degree $4$ to degree $3$), deleting any single edge changes a $(4, 3)$ pair into $(3, 2)$, raising energy by $\Delta H = -0.25 + 1.75 = +1.50$ (`+30 kT` at `T = 0.05`)! Thus `{3: 30, 4: 6}` is a genuine kinetic local minimum under single-edge moves, explaining why `5/8` baseline runs stalled `0.0167` below `frac_d3 >= 0.85`. Meanwhile, `0/8` `odd_r575_g60` runs reached a complete `4`-regular closed torus (`H = -396.0`; best run `s6` achieved `H = -385.0`, `frac_d4 = 55.6%`), confirming a strong bulk valence shift (`60.8%` deg-$4$, peak `75.0%` on `s7`) accompanied by kinetic arrest in mixed `{2, 3, 4}` defect states.

Note on **`dim1_r3`** (`8/8` PASS): All `8/8` runs crystallized to exact flat 1D even-cycle unions (`H = -288.0`, `rms_kappa = 0.0`, `sum_cong = 0`, `d_s_loc_15 = 0.976`), with component lengths `[8, 14, 14]`, `[14, 22]`, `[12, 24]`, `[12, 24]`, `[36]`, `[14, 22]`, `[14, 22]`, `[14, 22]` (all even $\ge 6$, zero $C_4$, `7/8` multi-component as expected under unconstrained topology without connectivity guards).

### 4.3 Code Bug #1 — `exact_min_bisection_milp` Unpack-Swap & Missing Threshold (`run_exp054.py:632`)

In `experiments/EXP-054/run_exp054.py` line 632:
```python
bal_lb, bal_ub, bal_opt = exact_min_bisection_milp(A, time_limit=15.0)
```
In `experiments/EXP-050/run_exp050.py` line 1138, `exact_min_bisection_milp(A, threshold=8, time_limit=12.0, feas_limit=15.0)` returns `(primal_ub, dual_lb, is_cert)` — **in reverse order**, and defaults to `threshold=8` rather than `10`. Consequently:
1. Archived `bal_cut_dual_lb` in `results/EXP-054/runs.csv` stores **`primal_ub`**, and `bal_cut_ub` stores **`dual_lb`** (producing impossible-looking `bal_lb > bal_ub` rows on `s0` `[14, 8]` and `s7` `[16, 11]`).
2. Omitting `threshold=10` caused `s0` to stop early at `dual_lb = 8` without invoking the feasibility certification pass at threshold `10`.

Independent exact HiGHS MILP verification (`threshold=10, time_limit=30.0, mip_rel_gap=0.0`) solved **all `8/8` `dim2_r7 N=48` graphs to exact global optimality (`primal_ub == dual_lb`)**:

| Seed | Classification | Archived `bal_cut_dual_lb` (actually `primal_ub`) | Archived `bal_cut_ub` (actually `dual_lb`) | Independent Exact MILP `primal_ub` | Independent Exact MILP `dual_lb` | Certified Exact | Meets `>= 10` |
|---:|---|---:|---:|---:|---:|:---:|:---:|
| `s0` | defect (`{4:48}`) | `14` | `8` | **`14`** | **`14`** | `True` | PASS |
| `s1` | defect (`{4:48}`) | `12` | `12` | **`12`** | **`12`** | `True` | PASS |
| `s2` | defect (`{3:5,4:40,5:3}`) | `10` | `10` | **`10`** | **`10`** | `True` | PASS |
| `s3` | defect (`{3:5,4:40,5:3}`) | `12` | `12` | **`12`** | **`12`** | `True` | PASS |
| `s4` | defect (`{3:4,4:40,5:4}`) | `9` | `9` | **`9`** | **`9`** | `True` | **FAIL (`< 10`)** |
| `s5` | `diagonal-6-8-0` | `12` | `12` | **`12`** | **`12`** | `True` | PASS |
| `s6` | defect (`{4:48}`) | `12` | `12` | **`12`** | **`12`** | `True` | PASS |
| `s7` | `torus-16-5-3` | `16` | `11` | **`16`** | **`16`** | `True` | PASS |

Thus the gate failure on `d2_48_milp_ge_10` is **genuinely caused by `s4` (`exact min-bisection = 9 < 10`)** and is unaffected by the unpack-swap bug.

### 4.4 Code Bug #2 & Severe Runtime Overrun (`1350.23 s` vs `240 s`, `5.63x`)

`EXP-054` severely violated its pre-registered `<= 240 s` wall-clock hard limit, taking **`1350.23 s` (`5.63x` overrun)**. Forensic inspection identified three compounding causes:
1. **`full_speed()` bool-as-CPU-count bug (`run_exp054.py:754`)**: `n_workers = min(12, max(4, full_speed()))` passed the boolean return value of `emergence.compute.full_speed()` (`True == 1`) into `max(4, ...)`, capping parallelism at **`4` workers** regardless of host cores, while also failing to call `full_speed()` inside worker processes `_run_job`.
2. **Slow general MCF fallback on `dim3_r11` (`d = 6`)**: `_exact_orc_edge_lazy_ultra` only accelerates equal degrees `1 <= du == dv <= 4`. Every `dim3_r11` run fell back to general integer min-cost flow on `d = 6` edges, costing **`415.2–447.8 s` per run** (`1,732` CPU-seconds across 4 runs alone — exceeding `240 s` even on infinite workers!).
3. **Slow MCF fallback on `(3, 5)` defects in `dim2_r7`**: Runs that crystallized to `{4: N}` completed in `34.5–57.4 s` (`N = 36`) and `76.9–87.8 s` (`N = 48`), whereas runs trapped with `(3, 5)` defect pairs blew up `2.3–3.4x` to `118.0–119.1 s` (`N = 36`) and `182.8–198.9 s` (`N = 48`). Implementing Theorem 19 Part 1's exact $O(d_u d_v)$ closed-form curvature fast path for bipartite $(0, 2)$-edges in future work will eliminate both bottlenecks.

### 4.5 Forensic Inspection of `dim3_r11` (`N = 38`): Local Octahedral Links vs True 3D Cubical Patches

Independent enumeration of all induced 3-cubes ($Q_3$ subgraphs) and octahedral $K_{2,2,2}$ links across all `4` `dim3_r11` runs vs ideal $\mathrm{Cay}(\mathbb{Z}_{38}, \{\pm 1, \pm 7, \pm 11\})$:

| Graph | Degree Distribution | Octahedral $K_{2,2,2}$ Vertices | Edges / Components Among Oct. Vertices | Total $Q_3$ 3-Cubes in Graph | $Q_3$ Cubes per Octahedral Vertex | `sum_cong` | `d_s_loc_15` |
|---|---|---:|---|---:|---|---:|---:|
| Ideal `3D_torus_38` | `{6: 38}` | `38` (`100%`) | `114` edges / `1` comp | **`38`** | `8` per every vertex | `0` | — |
| `dim3_r11_N38_s0` | `{5:11, 6:26, 7:1}` | `1` (`[9]`) | `0` / `1` | `4` | `{9: 0}` | `0` | `0.698` |
| `dim3_r11_N38_s1` | `{4:1, 5:8, 6:29}` | `2` (`[2, 3]`) | `0` / `2` | `2` | `{2: 1, 3: 2}` | `0` | `0.688` |
| `dim3_r11_N38_s2` | `{5:12, 6:24, 7:2}` | `1` (`[14]`) | `0` / `1` | `1` | `{14: 0}` | `1` (`(1, 7)`) | `0.690` |
| `dim3_r11_N38_s3` | `{5:10, 6:28}` | `6` (`[3,6,14,24,28,29]`) | `4` / `2` | **`1`** | `{3:0, 6:0, 14:1, 24:1, 28:0, 29:0}` | `0` | `0.705` |

**Finding**: The `6` octahedral vertices on `dim3_r11_N38_s3` are **NOT a genuine 3D cubical manifold patch**. Only `2` of the `6` vertices (`14, 24`) touch a single 3-cube, and the other `4` (`3, 6, 28, 29`) lie in **zero** 3-cubes (`1` total $Q_3$ cube in the entire 38-vertex graph vs `38` cubes in the flat 3D torus). Their surrounding 4-cycles form local octahedral links $K_{2,2,2}$ that fail to close into 3-cubes. Consequently, `dim3_r11` demonstrates **degree-$6$ valence emergence (`70.4%` deg-$6$, `<d> = 5.74`) and isolated local octahedral links**, NOT 3D Euclidean cubical crystallization.

### 4.6 Transparency on Completing the Square (`r = 7.0` vs `r = 5.75`)

Deleting $\lambda \sum_i (d_i - 4)^2$ in favor of $\alpha \sum_i \binom{d_i}{2}$ genuinely removes the explicit integer `4` from the Hamiltonian and code. However, by completing the square,
$$f(d) = -\frac{|J|}{2}d + \alpha\binom{d}{2} = \frac{\alpha}{2}\left(d - \frac{r+1}{2}\right)^2 - \frac{\alpha(r+1)^2}{8},$$
so `dim2_r7` (`r = 7.0`) still places the continuous vertex-potential minimum $d^*(r) = (r + 1)/2$ directly at **`4.0`**. It is therefore scientifically essential to emphasize that the **strongest non-trivial test of genuinely emergent degree `4`** in `EXP-054` is **`odd_r575_g60` vs `odd_r575_g0` at `r = 5.75`** ($d^*(5.75) = 3.375$, where the vertex prior strictly favors **`d = 3`**), in which turning on Ollivier–Ricci curvature above Theorem 19's sharp threshold ($\gamma = 60 > 36$) drives a `5.5x` degree-$4$ jump (`11.1% -> 60.8%` across `8/8` pairs, two-sided `p = 0.0078125`, peak `75.0%` and `<d> = 3.889` on `s7`) purely from link-graph parity exclusion of odd flat valence.

---

## 5. Final Binding Rulings & Evidence Ledger Summary

| Item | Binding Audit Verdict | Ledger Impact |
|---|---|---|
| **Proposed Theorem #19** (`dimension_free_wedge_ricci_quantization_theorem.md`) | **`ACCEPT WITH MINOR NON-BLOCKING EXPOSITIONAL PATCHES`** (`[DERIVED]`) | **`proved_theorems: 18 -> 19`** |
| **`H089a`** (Zero-target-degree 1D/2D/3D staircase) | **`REFUTED`** (`10/14` sub-checks pass; 4 exact misses) | No upgrade |
| **`H089b`** (AF spin causal necessity, zero-target-degree) | **`REFUTED`** (`1/3` pass; `0/16` ctrl vs `5/8` & `2/8`, `p = 0.03125 / 0.0078125`) | No upgrade |
| **`H089c`** (Curvature-forced `3 -> 4` jump at `r = 5.75`) | **`REFUTED`** (`3/5` coded + `1/1` test pass; baseline `5/8` at `0.833 < 0.85`, `s0 sum_cong = 1`; substantive `8/8` jump `11.1% -> 60.8%`, `p = 0.0078`) | No upgrade |
| **Stage 2 `SPACE` & Total Evidence Ledger** | **UNCHANGED** | **`SPACE = 3/4`**, **Total `14/28`** |
| **Operational / Code Action Items for Follow-Up** | Fix `exact_min_bisection_milp` unpack order + `threshold=10`; fix `n_workers` (`os.cpu_count()`, call `full_speed()` inside workers); implement Theorem 19 Part 1 fast path for bipartite $(0, 2)$ mixed/`d=6` curvature to bring runtime well under `240 s`. | Non-retroactive (do not edit archived `EXP-054`) |
