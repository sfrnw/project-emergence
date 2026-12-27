# Adversarial Audit (Role 6) — Final Re-Audit of Patched Proof #12, Zero-Import Verification of EXP-038 (`H079a`, `H079b`), and Forensic Kinetic Diagnosis

**Reviewer**: Role 6 (Independent Skeptical Reviewer & Proof Auditor)  
**Date**: 2026-12-27  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp038-gentle-cn2-crystallization`)  
**Audited Formal Proof & Pre-Registration**:
- **Proof #12 (Final Re-Audit)**: `mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md` (2-line Proof item 3 patch applied in commit `23cd279`)
- **Pre-Registration**: `experiments/EXP-038/SPECIFICATION.md` (frozen in commit `73a9fce`)
- **Implementation & Verification Suite**: `experiments/EXP-038/run_exp038.py`, `tests/test_exp038.py`, `reports/verification/check_038.py`, `src/emergence/visualize_exp038.py`, `assets/render_exp038_movie.py` (committed in `2092510`)

**Audited Primary Outputs & Visuals**:
- `results/EXP-038/runs.csv` (`48` runs), `results/EXP-038/final_graphs.npz` (`48` adjacency + spin arrays; note exact filename `final_graphs.npz`), `results/EXP-038/summary.json`, `results/EXP-038/gentle_cn2_movie_data.json`
- `assets/exp038-gentle-cn2-crystallization.gif`, `visualizations/interactive/exp038_gentle_cn2_live.html`

---

## 1. Executive Summary & Binding Rulings

1. **Final Re-Audit of Patched Proof #12 (`mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md`, commit `23cd279`) — BINDING PASS `[DERIVED]` (`proved_theorems: 12 -> 13`)**:
   - Both analytical errors cited in the `EXP-036` Role 6 veto were repaired cleanly and completely in commit `23cd279`:
     - **(a) `bal_cut(G_{2L}) == 8` with `c = 1` contiguous split-layer block bound ($\ge 2k + 6 \ge 10$)**: Algebraically airtight across all boundary cases ($k = 0$, $k = 2L$, $c \ge 2$, and $c = 1$) and computationally verified exhaustively for $m \in \{4, 5, 6, 7, 8, 9, 10\}$ and via exact dynamic programming on $C_{12}[2K_1]$, $C_{18}[2K_1]$, $C_{24}[2K_1]$ (plus odd $m \in \{11, 13\}$). Zero incident-boundary count discrepancies (`0` errors across all layer occupancy vectors); sharp minimum cut in the $c = 1$ even-$m$ case equals **`10`** ($\min(\mathrm{cut} - (2k + 6)) = 0$).
     - **(b) Exact 1D lazy random walk return probability prefactor $\frac{1}{2\sqrt{\pi t}}$**: Direct eigenspectrum and matrix-power verification of $P = \frac{1}{2} I + \frac{1}{2} D^{-1} A$ on $C_m[2K_1]$ ($m \in \{12, 18, 24, 400, 1000\}$) confirms $P_{G_m}(t) = \frac{1}{2} P_{C_m}^{\mathrm{lazy}}(t) + \frac{1}{2}(1/2)^t$ to $\le 4.16 \times 10^{-17}$, exact binomial identity $P_{C_m}^{\mathrm{lazy}}(t) = 2^{-2t}\binom{2t}{t}$ for $t < m/2$, and asymptotic convergence $P_{G_m}(t) / \frac{1}{2\sqrt{\pi t}} = 1 - \frac{1}{8t} + O(t^{-2})$ (`0.998751` at $t = 100$, `0.999375` at $t = 200$, `0.999688` at $t = 400$; Stirling-corrected ratio `1.000000`).
   - **Binding Ruling**: Proof #12 is formally **CERTIFIED `[DERIVED]`** (**`proved_theorems` advances `12 -> 13`**).

2. **Zero-Import Provenance, Raw-Data & Visual Audit of `EXP-038` — PASS**:
   - Strict chronological provenance: `SPECIFICATION.md` frozen in `73a9fce` (`21:06:54 UTC`) $\to$ runner/tests/verifier/visuals committed in `2092510` (`21:11:07 UTC`) $\to$ primary results generated at `21:13:42 UTC`. One uncommitted working-tree edit exists solely in `src/emergence/visualize_exp038.py` (2 lines adding matplotlib label `zorder=6` and white `bbox` padding; strictly cosmetic figure rendering, zero impact on simulation, data, metrics, or tests).
   - Budgets, seed hygiene & tests: runtime **`152.25 s <= 240 s`**, outputs **`147,939 bytes = 0.1411 MB <= 15 MB`**, disjoint seed stream `np.random.SeedSequence([38038, 73])` (strictly disjoint from `EXP-036`'s `[36036, 71]` and all prior experiments), **`0` Cyrillic characters**, `pytest tests/test_exp038.py` passes **`2/2` in `11.44 s`**, and `check_038.py` passes with `0` mismatches.
   - **100% Zero-Import SciPy HiGHS LP Audit across ALL `48/48` graphs (`4,035` edges)**: **`0` integer/boolean mismatches**, `max |diff| = 2.776e-17` (`rms_kappa`), and **`0.000e+00`** on `final_energy`, `e_cong`, `frac_flat_edges`, `frac_edges_in_2sq`, `frac_edges_in_gt2_sq`, `mean_dist`, `d_s_loc_15`, and `p6_over_inv_n`.
   - **Visual bit-verification**: `exp038_gentle_cn2_live.html` embeds the `56,891`-byte `gentle_cn2_movie_data.json` **byte-for-byte identically**; all `3/3` final movie frames match `final_graphs.npz`, HiGHS LP `edge_flat`, and `runs.csv` bit-for-bit; `assets/exp038-gentle-cn2-crystallization.gif` (`756,023 bytes`, `1080 x 440`, `45 = 9 x 5` frames) passes **`45/45` frame pixel-exact verification (`max pixel diff = 0`)**.
   - **Prospective Replication of Pure 3-Term Crystallization (`pure_3term_eta00`, `N = 36`)**: Both crystallized graphs (`s0` and `s3`) are verified exact defect-free closed flat Euclidean 2-manifolds (`V = 36, E = 72, F = 36, chi = 0`, every edge in `2` faces, every vertex link $C_4$, every closed star an embedded `9`-vertex $2 \times 2$ patch):
     - **`s0`**: Flat **Klein bottle $K^2$** (`|Aut| = 24`, non-vertex-transitive, `6 x 12` geodesics), **isomorphic to `EXP-036`'s `s4`** (diagonal-glide Klein bottle $\mathbb{Z}^2 / \langle g(x, y) = (-y - 3, -x + 3),\; t(x, y) = (x + 6, y + 6) \rangle$, $12\times$ higher labelled entropy than $C_6 \square C_6$).
     - **`s3`**: Flat **torus $T^2$** (`|Aut| = 72 = 2N`, vertex-transitive, `4 x 18` geodesics), **DISTINCT from both `EXP-036` `s1` & `s4` and from $C_6 \square C_6$** — a **new non-cyclic twisted flat torus** $\mathbb{Z}^2 / \langle (4, 2), (-2, 8) \rangle \cong \mathrm{Cay}(\mathbb{Z}_2 \times \mathbb{Z}_{18}, \{\pm (1, 4), \pm (0, 1)\})$ ($4\times$ higher labelled entropy than $C_6 \square C_6$).

3. **Pre-Registered Gate Outcomes (`0/2` PASS) & Forensic Kinetic Breakthrough**:
   - Independent `10,000`-resample bootstrap confirms `summary.json` verbatim: **`H079a [REFUTED]`** and **`H079b [REFUTED]`**.
   - **Root Kinetic Cause (Forensically Proven & Directly Tested on Archived Defect Graphs)**:
     1. **Premature Freezing & Dead 60,000-Step Cold Polish**: `gentle_cn2_eta05 N = 48 s0` froze with **zero edge changes from stage `s15` (`T = 0.343`) through `s26` (`T = 0.04`) — `110,000` consecutive frozen steps** including the entire `60,000`-step cold polish (`T = 0.22 -> 0.04`). Across all `30` non-perfect spin-active runs, **`28/30` (`93.3%`)** are **strict 1-switch local minima** (`8/8` gentle `N = 36`, `7/8` gentle `N = 48`), and **`25/27` (`92.6%`)** of bipartite 4-regular defect graphs also have **zero downhill local 3-edge cyclic switches**.
     2. **Reverse-Goldilocks Trap at `eta = 0.5` + Proposal Starvation**: Because `eta = 0.5 < 1.0 = \gamma(1/4)^2` (the single-edge Ricci quantum), `eta = 0.5` is too weak to break trapped $K_{2,3}$ pockets (`10/16` gentle runs kept `cn = 3` pairs; `75–80%` of `gt2sq` edges are $K_{2,3}$, whereas bumping to `eta = 2.0` immediately opens `24` and `13` downhill 1-switches), yet strong enough (`0.5 > T_polish`) to choke **`30.8%` (`N = 36`)** and **`38.6%` (`N = 48`)** of zero-curvature neutral defect-diffusion moves. Meanwhile, `pure_3term_eta00 N = 48` lost `3/8` runs (`s0, s5, s6`) to **non-adjacent degree-5 monopole pairs** separated by graph distances `5, 3, 4` (`+29..+44` energy gaps).
     3. **Exact 2-Switch Barriers & Direct Healing Breakthrough at BOTH `N = 36` AND `N = 48`**: Exact 2-switch enumeration proves `gentle_cn2_eta05 N = 36 s5` (`gap = 5.0`) and `s0` (`gap = 7.0`) sit literally **2 switches from exact `H = -216.0` flat 2D manifolds** across intermediate barriers `dH1 = +3.0` (`exp(-3/0.22) = 1.2e-6`, dead frozen!) and `dH1 = +1.0`. Direct intervention tests on the archived `EXP-038` defect graphs show that repeating the `EXP-038` cold polish gives **`0/8` perfected / `0/8` improved** at `N = 36` (`gap 8.81 -> 8.81`), whereas:
        - `eta = 0.0 -> 2.0` warm plateau (`60k` pure 2-switch steps) crystallizes **`4/8` (`50%`)** of archived `gentle N = 36` defect graphs (`gap 8.81 -> 4.00`, `mean_cong = 0.00`), and
        - **2-cycle cyclic warm annealing (`T = 0.80 -> 0.55 -> 0.35 -> 0.08` x `2`, `160k` pure 2-switch steps) under the EXACT SAME constant single-rule `eta = 0.5` Hamiltonian** crystallizes **`3/8` (`37.5%`)** of archived **`gentle N = 48`** defect graphs to **exact `H = -288.0, rms_kappa = 0.000, max_cn = 2` closed flat 2D manifolds** (`mean_gap 16.81 -> 6.88`, `mean_cong = 0.25`)!

| Audit Target | Gate / Verification Outcome | Binding Role 6 Ruling | Key Verified Evidence |
|---|---|---|---|
| **Proof #12 (`ricci_flat_quantization_and_k23_nonmanifolds.md`)** | Both Proof item 3 patches airtight (`23cd279`) | **PASS — CERTIFIED `[DERIVED]` (`proved_theorems: 12 -> 13`)** | Exact `bal_cut == 8`, `c = 1` bound `>= 2k+6 >= 10` verified exhaustively ($m \le 10$) & via DP ($C_{12}, C_{18}, C_{24}$); lazy-walk prefactor $\frac{1}{2\sqrt{\pi t}}$ verified to machine precision & Stirling $1 - \frac{1}{8t}$. |
| **Provenance, Code, Raw Data & Visuals (`EXP-038`)** | `73a9fce -> 2092510 -> data`; `2/2` tests; `48/48` HiGHS LP (`4,035` edges) | **PASS** | `152.25 s <= 240 s`, `0.1411 MB <= 15 MB`, `0` Cyrillic, `0` integer mismatches, `max |diff| = 2.776e-17`, HTML byte-exact, GIF `45/45` frames `0` pixel diff. |
| **`H079a`** (Gentle `eta = 0.5` multi-size crystallization) | `H079a_g1` **FAIL** (`N = 36` & `N = 48`) | **`[REFUTED]`** | Passes `bip = 8/8`, `zmag = 8/8`, `deg = 4.00` at both sizes; fails crystallization (`0/8` & `0/8`), `gt2sq <= 0.03` (`0.113 / 0.092`), and `rms <= 0.065` (`0.0825 / 0.1016`). |
| **`H079b`** (Non-pinched 2D geometry & `eta = 0` replication) | `H079b_g2` **FAIL** (`ext_36`, `ext_48`) | **`[REFUTED]`** | Passes `3c = 8/8`, `min_bal >= 10` (`12 / 10`), size growth, `N = 48` anti-1D (`ds15 = 1.801`, `p6n = 5.22`, `rw = 6.00`), and prospective `eta = 0` replication (**`2/8` at `N = 36`: `1` $K^2$ + `1` new $T^2$**); fails `r3b` (`1.091 < 1.10`, `1.131 < 1.15`). |
| **Evidence Ledger & Counters** | `0/2` pre-registered gates; Proof #12 certified | **Ledger STAY `13/28` (`SPACE: 2/4`); `proved_theorems: 12 -> 13`** | `METRIC: 3/4`, `SPACE: 2/4`, `LOCALITY: 2/4`, `TIME: 2/4`, `OBJECTS: 2/4`, `SCALE: 2/4`, `REALITY: 0/4`. |

---

## 2. Part 1 — Final Re-Audit of Patched Proof #12 (`ricci_flat_quantization_and_k23_nonmanifolds.md`)

Comparing commit `23cd279` against `769ef37` confirms that Propositions 1, 2, Claims 1–4 of Proposition 3, and Proof items 1, 2, 4 were untouched (already certified airtight in `EXP-034` and `EXP-036`), and **ONLY** the two flagged sub-bullets of Proposition 3 Proof item 3 were patched:

### 2.1 Algebraic & Computational Verification of `bal_cut(G_{2L}) == 8` (All Boundary Cases)

Because every adjacent pair of layers $(t, t+1)$ in $G_m = C_m[2K_1]$ forms a complete bipartite graph $K_{2,2}$, the cut across boundary $(t, t+1)$ depends **solely** on the layer occupancies $s_t := |U \cap \{(t, 0), (t, 1)\}| \in \{0, 1, 2\}$ via
$$w(s_t, s_{t+1}) = s_t(2 - s_{t+1}) + (2 - s_t)s_{t+1} = \begin{cases} 0 & s_t = s_{t+1} \in \{0, 2\}, \\ 2 & \text{at least one of } s_t, s_{t+1} \text{ equals } 1, \\ 4 & \{s_t, s_{t+1}\} = \{0, 2\}. \end{cases}$$
For even $m = 2L$ ($L \ge 2$) and any balanced bisection $|U| = 2L = \sum_{t=0}^{2L-1} s_t$, the number of split layers $k := |\{t : s_t = 1\}|$ satisfies $k \equiv \sum_t s_t = 2L \equiv 0 \pmod 2$, so $k$ is necessarily even:
- **$k = 0$**: Exactly $L$ layers have $s_t = 2$ and $L$ have $s_t = 0$. On the cycle $C_{2L}$, transitioning from $2$ to $0$ and back forces $\ge 2$ homogeneous $(2, 0)$ boundaries of cut $4$ each $\implies \mathrm{cut} \ge 8$ (achieved by two contiguous arcs of $L$ layers).
- **$k = 2L$**: Every boundary is split-incident $\implies \mathrm{cut} = 2 \cdot 2L = 4L \ge 8$ for all $L \ge 2$.
- **$2 \le k < 2L$**: Decompose the $k$ split layers into $c \ge 1$ maximal contiguous blocks of lengths $b_1, \dots, b_c$ ($\sum b_i = k$). Because distinct maximal blocks are separated by at least one homogeneous layer $t$ (whose two incident edges $(t-1, t)$ and $(t, t+1)$ on $C_{2L}$ are distinct for $2L \ge 4$), the $b_i + 1$ incident boundaries of each block are pairwise disjoint across all $c$ blocks, yielding **exactly** $\sum_{i=1}^c (b_i + 1) = k + c$ split-incident boundaries contributing $2(k + c)$ cut edges:
  - If **$c \ge 2$**: $2(k + c) \ge 2k + 4 \ge 8$ (since $k \ge 2$).
  - If **$c = 1$**: The complementary $2L - k \ge 2$ homogeneous layers form a single contiguous path in $C_{2L}$ with sum $2L - k$, forcing $(2L - k)/2 \ge 1$ layers with $s_t = 2$ and $(2L - k)/2 \ge 1$ layers with $s_t = 0$. Any path containing both $2$ and $0$ (and no $1$) must contain at least one internal $(2, 0)$ boundary strictly outside the $k + 1$ split-incident boundaries, adding $+4$ cut edges: $\mathrm{cut} \ge 2(k + 1) + 4 = 2k + 6 \ge 10 > 8$.

Independent zero-import computational verification across exhaustive enumeration ($m \in \{4..10\}$) and exact dynamic programming ($m \in \{11, 12, 13, 18, 24\}$) confirms every bound sharply (including checking odd $m$, where $|U| = m$ forces odd $k \ge 1$ and the $c = 1, k = 1$ formula $2(1) + 6 = 8$ still holds; Proposition 3 item 3 cleanly restricts to even $m = 2L$):

| Graph | Method | `bal_cut` | `k = 0` min | `k = m` min | `c = 1` min | $\min_{c=1}(\mathrm{cut} - (2k+6))$ | `c >= 2` min | Incident-Count Errors |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| $C_4[2K_1]$ ($L = 2$) | Exhaustive | `8` | `8` | `8` | `10` | `0` | `8` | `0` |
| $C_6[2K_1]$ ($L = 3$) | Exhaustive | `8` | `8` | `12` | `10` | `0` | `8` | `0` |
| $C_8[2K_1]$ ($L = 4$) | Exhaustive | `8` | `8` | `16` | `10` | `0` | `8` | `0` |
| $C_{10}[2K_1]$ ($L = 5$) | Exhaustive | `8` | `8` | `20` | `10` | `0` | `8` | `0` |
| $C_{12}[2K_1]$ ($L = 6$) | Exact DP | **`8`** | `8` | `24` | **`10`** | **`0`** | `8` | — |
| $C_{18}[2K_1]$ ($L = 9$) | Exact DP | **`8`** | `8` | `36` | **`10`** | **`0`** | `8` | — |
| $C_{24}[2K_1]$ ($L = 12$) | Exact DP | **`8`** | `8` | `48` | **`10`** | **`0`** | `8` | — |
| Odd $C_5, C_7, C_9, C_{11}, C_{13}[2K_1]$ | Exh. / DP | `8` | N/A | $2m$ | `8` ($k = 1$) | `0` | `10` | `0` |

Additionally, direct graph checks on $C_{12}[2K_1], C_{18}[2K_1], C_{24}[2K_1]$ re-verify $\kappa_v = 4$, exact SciPy HiGHS LP $\max|\kappa_{\mathrm{OR}}| = 0.00 \times 10^0$, $\mathrm{diam} = L \in \{6, 9, 12\}$, $\mathrm{reeb\_1width} = 4$, exactly `5` 4-cycles per edge, and bipartiteness.

### 2.2 Exact Lazy Random Walk Spectrum & Prefactor $\frac{1}{2\sqrt{\pi t}}$

For $G_m = C_m[2K_1]$, $A_{G_m} = A_{C_m} \otimes J_2$ and $D = 4 I_{2m}$. Letting $\Pi_{\mathrm{sym}} = \frac{1}{2} J_2$ and $\Pi_{\mathrm{anti}} = I_2 - \Pi_{\mathrm{sym}}$, the lazy transition matrix $P_{G_m} = \frac{1}{2} I_{2m} + \frac{1}{2} D^{-1} A_{G_m}$ decomposes orthogonally as
$$P_{G_m} = \left(\frac{1}{2} I_m + \frac{1}{2} P_{C_m}\right) \otimes \Pi_{\mathrm{sym}} + \frac{1}{2} I_m \otimes \Pi_{\mathrm{anti}},$$
with $m$ twin-symmetric eigenvalues $\frac{1}{2} + \frac{1}{2}\cos(2\pi j / m) = \cos^2(\pi j / m)$ ($j = 0, \dots, m-1$) and $m$ twin-antisymmetric eigenvalues $\frac{1}{2}$. By vertex transitivity,
$$P_{G_m}(t) = \frac{1}{2m} \operatorname{Tr}(P_{G_m}^t) = \frac{1}{2} P_{C_m}^{\mathrm{lazy}}(t) + \frac{1}{2}(1/2)^t.$$
For $t < m/2$ (and in the diffusive regime $1 \ll t \ll L^2$), one step of the lazy walk on $\mathbb{Z}$ takes values $\{-1, 0, +1\}$ with probabilities $(1/4, 1/2, 1/4)$, step variance $\sigma^2 = \frac{1}{2}$, and exact return probability $P_{\mathbb{Z}}^{\mathrm{lazy}}(t) = 2^{-2t}\binom{2t}{t} = \frac{1}{\sqrt{\pi t}}\left(1 - \frac{1}{8t} + O(t^{-2})\right)$. Therefore $P_{G_{2L}}(t) \sim \frac{1}{2\sqrt{\pi t}}$.

| Graph | $t$ | Exact $P_{G_m}(t)$ | $\frac{1}{2\sqrt{\pi t}}$ | Ratio $P / \frac{1}{2\sqrt{\pi t}}$ | Stirling Ratio $P / \left[\frac{1 - 1/(8t)}{2\sqrt{\pi t}}\right]$ | $|P_{\mathrm{mat}} - P_{\mathrm{spec}}|$ | $|P_{\mathrm{spec}} - P_{\mathrm{binom}}|$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| $C_{12}[2K_1]$ | `5` | `0.13867188` | `0.12615663` | `1.099204` | `1.127389` | `0.00e+00` | `0.00e+00` |
| $C_{18}[2K_1]$ | `8` | `0.10014343` | `0.09973557` | `1.004089` | `1.020027` | `0.00e+00` | `0.00e+00` |
| $C_{24}[2K_1]$ | `10` | `0.08858681` | `0.08920621` | `0.993057` | `1.005627` | `4.16e-17` | `4.16e-17` |
| $C_{400}[2K_1]$ | `50` | `0.03979462` | `0.03989423` | `0.997503` | `1.000003` | — | `6.94e-18` |
| $C_{400}[2K_1]$ | `100` | `0.02817424` | `0.02820948` | `0.998751` | `1.000001` | — | `3.12e-17` |
| $C_{1000}[2K_1]$ | `200` | `0.01993465` | `0.01994711` | `0.999375` | `1.000000` | — | `2.43e-17` |
| $C_{1000}[2K_1]$ | `400` | `0.01410033` | `0.01410474` | `0.999688` | `1.000000` | — | `1.91e-17` |

**Binding Ruling on Proof #12**: **PASS — FORMALLY CERTIFIED `[DERIVED]`** (**`proved_theorems: 12 -> 13`**).

---

## 3. Part 2 — Zero-Import Independent Audit of `EXP-038`

### 3.1 Git Provenance, Seed Disjointness & Hygiene
- **Chronology**: `73a9fce` (`2026-12-27 21:06:54 UTC`, `experiments/EXP-038/SPECIFICATION.md`) strictly precedes `2092510` (`2026-12-27 21:11:07 UTC`, `run_exp038.py`, `test_exp038.py`, `check_038.py`, `visualize_exp038.py`, `render_exp038_movie.py`), which strictly precedes `results/EXP-038/*` (`2026-12-27 21:13:42 UTC`).
- **Definition & working-tree check**: Zero definition drift between `SPECIFICATION.md` and `run_exp038.py`. `git status` shows only one uncommitted modification in `src/emergence/visualize_exp038.py` (adding `zorder=6` and white `bbox` to text labels on the static figure — strictly cosmetic, zero impact on data, runner, or tests).
- **RNG disjointness**: `np.random.SeedSequence([38038, 73])` is verified completely disjoint from `EXP-036`'s `[36036, 71]` and all prior `SeedSequence` tags across `experiments/`.
- **Budgets, tests & hygiene**: Runtime **`152.25 s <= 240 s`**; saved output size **`147,939 bytes = 0.1411 MB <= 15 MB`** (`gentle_cn2_movie_data.json` `56,891 B`, `summary.json` `33,750 B`, `final_graphs.npz` `32,842 B`, `runs.csv` `24,456 B`); `0` Cyrillic characters across all `EXP-038` and Proof #12 files; `pytest -q -p no:cacheprovider tests/test_exp038.py` passes **`2/2` in `11.44 s`**; `check_038.py` passes (`48 graphs, mismatches = 0`).

### 3.2 Full 48/48 Zero-Import Raw-Graph Re-Verification (`4,035` Edges via SciPy HiGHS LP)
From `results/EXP-038/final_graphs.npz` (zero imports from `src/` or `experiments/`), we verified symmetry, zero diagonal, binary adjacency, spin bounds $S \in \{-1, +1\}^{1 \times N}$, and connectivity on all `48/48` graphs, and independently recomputed exact SciPy HiGHS LP Ollivier–Ricci curvature on all **`4,035 / 4,035` edges** alongside every observable:
- **Integer & boolean mismatches (`n_edges`, `abs_magnetization`, `sum_cong`, `max_cn`, `n_cn_gt2_pairs`, `odd_cycle_free`, `node_connectivity`, `bal_cut`, `sweep_cut_min`, `diam`, `reeb_1width`, `perfect_flat_surface`)**: **`0 / 576` checks**.
- **Maximum absolute floating-point differences**: `rms_kappa`: `2.776e-17`; `mean_kappa`: `3.469e-18`; `final_energy`, `e_cong`, `frac_flat_edges`, `frac_edges_in_2sq`, `frac_edges_in_gt2_sq`, `mean_dist`, `d_s_loc_15`, `p6_over_inv_n`: **`0.000e+00`**.
- **Independent stochastic rewiring check (`10` fresh connected rewires/graph)**: `dist_ratio_vs_rewired` mean signed diff `+0.00033` (`max |diff| = 0.0249`), `dist_ratio_vs_bipartite_rewired` mean signed diff `-0.00332` (`max |diff| = 0.0188`) — fully consistent with Monte Carlo sampling variance of `5`-rewire estimates.

### 3.3 Independent `10,000`-Resample Bootstrap & Pre-Registered Gate Audit (`0/2` PASS)

| Arm | `N` | `|M|=0` | `bip` | `3c` | `min_bal` | `perf (T/K)` | `rms_kappa` | `flat` | `2sq` | `gt2sq` [10k CI] | `r3b` [10k CI] | `ds15` | `rw` | `H` |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---|---:|---:|---:|
| `gentle_cn2_eta05` | `36` | `8/8` | `8/8` | `8/8` | `12` | `0/8 (0/0)` | `0.0825` | `0.889` | `0.826` | `0.113 [0.063, 0.182]` | `1.091 [1.075, 1.107]` | `1.618` | `4.00` | `-207.19` |
| `gentle_cn2_eta05` | `48` | `8/8` | `8/8` | `8/8` | `10` | `0/8 (0/0)` | `0.1016` | `0.845` | `0.797` | `0.092 [0.047, 0.145]` | `1.131 [1.122, 1.145]` | **`1.801`** | **`6.00`** | `-271.19` |
| `pure_3term_eta00` | `36` | `8/8` | `8/8` | `8/8` | `10` | **`2/8 (1/1)`** | **`0.0670`** | **`0.908`** | `0.752` | `0.222 [0.118, 0.316]` | `1.124 [1.107, 1.141]` | `1.517` | `4.75` | **`-209.00`** |
| `pure_3term_eta00` | `48` | `7/8` | `7/8` | `8/8` | `10` | `0/8 (0/0)` | `0.0912` | `0.818` | `0.726` | `0.179 [0.116, 0.241]` | `1.166 [1.138, 1.196]` | `1.698` | `5.62` | `-268.22` |
| `no_spin_eta05_null` | `36` | `1/8` | `0/8` | `8/8` | `10` | `0/8 (0/0)` | `0.0811` | `0.623` | `0.467` | `0.003 [0.000, 0.010]` | `null` | `1.604` | `4.12` | `+7.69` |
| `no_spin_eta05_null` | `48` | `1/8` | `0/8` | `7/8` | `10` | `0/8 (0/0)` | `0.0864` | `0.596` | `0.439` | `0.000 [0.000, 0.000]` | `null` | `1.653` | `5.00` | `+11.66` |

- **`H079a_g1_multi_size_flat_manifold_crystallization` -> FAIL (`H079a [REFUTED]`)**: `gentle_cn2_eta05` achieves **`16/16` (`100%`) spontaneous bipartition, zero magnetization, and exact 4-regularity** (`bip_36 = True`, `bip_48 = True`), **but fails** crystallization (`0/8` at `N = 36`, `0/8` at `N = 48`), $K_{2,3}$ suppression (`gt2sq = 0.113 / 0.092 > 0.03`, with 10k CIs overlapping `pure_3term_eta00`), and ensemble flatness (`rms_kappa = 0.0825 / 0.1016 > 0.065`, `2sq = 0.826 / 0.797 < 0.88`, and `rms_kappa` not below `no_spin_eta05_null`'s `0.0811 / 0.0864`, which benefits from `1/8` odd-cycle half-quanta per Proposition 1 Corollary 1.1).
- **`H079b_g2_non_pinched_2d_geometry_and_replication` -> FAIL (`H079b [REFUTED]`)**: `gentle_cn2_eta05` passes `5/7` sub-checks — `c3c_36` (`8/8`, `min_bal = 12`), `c3c_48` (`8/8`, `min_bal = 10`), size growth (`mean_dist` `2.982 [2.946, 3.019] -> 3.399 [3.364, 3.441]`), `N = 48` anti-1D 2D geometry (`d_s_loc_15 = 1.801 >= 1.68`, `p6_over_inv_n = 5.216 >= 2.0`, `reeb_1width = 6.00 >= 5.5`), and prospective fresh-seed replication of `pure_3term_eta00` crystallization (`2/8` at `N = 36`) — **but fails** `dist_ratio_bip_3c` (`1.091 < 1.10` at `N = 36`; `1.131 < 1.15` at `N = 48`).

### 3.4 Exact Topological & Algebraic Classification of Both Crystallized `N = 36` Surfaces (`pure_3term_eta00` `s0` & `s3`)

| Property | `EXP-036` `s1` (Ref) | `EXP-036` `s4` (Ref) | **`EXP-038` `pure_3term_eta00_N36_s0`** | **`EXP-038` `pure_3term_eta00_N36_s3`** |
|---|---|---|---|---|
| **Cell Complex $(V, E, F, \chi)$** | `(36, 72, 36, 0)` | `(36, 72, 36, 0)` | **`(36, 72, 36, 0)`** | **`(36, 72, 36, 0)`** |
| **2-Faces / Link $C_4$ / 9-Vertex Star** | `True / True / True` | `True / True / True` | **`True / True / True`** | **`True / True / True`** |
| **Exact HiGHS LP `max|kappa|` / `max_cn` / `H`** | `0 / 2 / -216.0` | `0 / 2 / -216.0` | **`0.00e+00 / 2 / -216.0`** | **`0.00e+00 / 2 / -216.0`** |
| **Orientability / Topology** | Flat Torus $T^2$ | Flat Klein Bottle $K^2$ | **Flat Klein Bottle $K^2$** | **Flat Torus $T^2$** |
| **Automorphism Order $|\mathrm{Aut}|$ (Entropy vs $C_6 \square C_6$)** | `72 = 2N` (`4x`) | `24` (`12x`) | **`24` (`12x`)** | **`72 = 2N` (`4x`)** |
| **Vertex-Transitive (`|orbit(0)|`) / Geodesics** | `True (36)` / `2 x 36` | `False (12)` / `6 x 12` | **`False (12)` / `6 x 12`** | **`True (36)` / `4 x 18`** |
| **Canonical Quotient / Cayley Representation** | $\mathrm{Cay}(\mathbb{Z}_{36}, \{\pm 1, \pm 5\})$ | $\mathbb{Z}^2 / \langle g(x,y)=(-y-3,-x+3),\; t=(6,6) \rangle$ | **$\mathbb{Z}^2 / \langle g(x,y)=(-y-3,-x+3),\; t=(6,6) \rangle$** | **$\mathbb{Z}^2 / \langle (4, 2), (-2, 8) \rangle \cong \mathrm{Cay}(\mathbb{Z}_2 \times \mathbb{Z}_{18}, \{\pm(1, 4), \pm(0, 1)\})$** |
| **Isomorphism vs `EXP-036` & $C_6 \square C_6$** | — | — | **Isomorphic to `EXP-036 s4`** (distinct from `s1`, $C_6 \square C_6$) | **NEW — distinct from `EXP-036 s1`, `s4`, `EXP-038 s0`, and $C_6 \square C_6$** |

The prospective fresh-seed discovery of **yet another** low-symmetry twisted flat torus (`s3`, $\mathbb{Z}^2 / \langle (4, 2), (-2, 8) \rangle$, verified via exact group homomorphism $(x, y) \mapsto (x \bmod 2,\; (y + 4x) \bmod 18)$) alongside an exact independent re-crystallization of the `12x`-entropy diagonal-glide Klein bottle (`s0`) provides striking prospective confirmation of our `EXP-036` labelled-entropy prediction: spontaneous crystallization selects lower-$|\mathrm{Aut}|$ flat manifolds (`|Aut| = 24, 72`) over high-symmetry $C_6 \square C_6$ (`|Aut| = 288`).

### 3.5 Bit-Exact Verification of GIF & Interactive HTML Viewer
- **`visualizations/interactive/exp038_gentle_cn2_live.html`**: Embedded `const DATA = ...` JSON payload is **byte-for-byte identical** (`56,891` bytes) to `results/EXP-038/gentle_cn2_movie_data.json`.
- **Archived `gentle_cn2_movie_data.json` vs `final_graphs.npz` & `runs.csv` (`N = 48, s = 0`)**: All `3/3` arms (`9` frames each, ending at `s26, step = 260,000, T = 0.04`) match `final_graphs.npz` edges, `spin0`, HiGHS LP `edge_flat`, `rms_kappa`, `frac_flat`, `sum_cong`, `is_bipartite`, and `mean_dist` **100% bit-for-bit**.
- **`assets/exp038-gentle-cn2-crystallization.gif`**: `756,023` bytes, `1080 x 440`, `45 = 9 x 5` frames (`durations = [650, 110, ..., 1600]` ms). Independent in-memory re-rendering from `gentle_cn2_movie_data.json` confirms **`45/45` frames have `0` maximum RGB pixel difference** — zero fabrication.

---

## 4. Part 3 — Forensic Kinetic Diagnosis (`gentle_cn2_eta05` `0/16` & `N = 48` `0/16`)

### 4.1 Freezing Temperature & Failure of the 60,000-Step Cold Polish (`T = 0.22 -> 0.04`)

Inspecting the archived stage-by-stage edge symmetric differences (`|E_k \triangle E_{k-1}| / 2`) in `gentle_cn2_movie_data.json` (`N = 48, s = 0`) reveals the smoking gun immediately:

| Stage Transition | `T_end` | `gentle_cn2_eta05` (`eta = 0.5`) | `pure_3term_eta00` (`eta = 0.0`) | `no_spin_eta05_null` (`J = 0`) |
|---|---:|---:|---:|---:|
| `init -> s3 -> s7 -> s11` | `0.795` | `98 -> 90 -> 82` edges | `89 -> 89 -> 87` edges | `94 -> 93 -> 89` edges |
| `s11 -> s15` (`110k -> 150k`) | `0.343` | `33` edges (`rms = 0.108, cong = 0`) | `47` edges (`rms = 0.111, cong = 4`) | `53` edges (`rms = 0.122`) |
| **`s15 -> s18` (`150k -> 180k`)** | **`0.183`** | **`0` edges (COMPLETELY FROZEN)** | `32` edges (`bip: False -> True`) | `20` edges |
| **`s18 -> s20` (`180k -> 200k`)** | **`0.120`** | **`0` edges (COMPLETELY FROZEN)** | `16` edges | `9` edges |
| **`s20 -> s23` (`200k -> 230k`, polish)** | **`0.120`** | **`0` edges (ZERO POLISH EFFECT)** | `14` edges (neutral diffusion) | `8` edges |
| **`s23 -> s26` (`230k -> 260k`, polish)** | **`0.040`** | **`0` edges (ZERO POLISH EFFECT)** | `21` edges (neutral diffusion) | `4` edges |

- `gentle_cn2_eta05 N = 48 s0` froze solid at **`T = 0.343` (`s15`)** and underwent **ZERO edge changes for the final `110,000` steps (`42%` of the entire run)**, including the entire `60,000`-step cold polish (`T = 0.22 -> 0.04`)!
- By contrast, `pure_3term_eta00` kept diffusing (`14–21` edges/stage) down to `T = 0.04` solely because `eta = 0` preserves zero-energy iso-curvature neutral moves (`zeroH = 2..27`).

### 4.2 Exhaustive 1-Switch, Local 3-Edge Cyclic Switch & Topological Defect Census (All `32` Spin-Active Runs)

Exhaustively enumerating **every valid connected 2-edge switch** across all `32` spin-active runs (plus every local `dist <= 2` 3-edge cyclic switch on all `27` bipartite 4-regular defect graphs) establishes **four distinct kinetic mechanisms**:

| Arm & Size | Perf | Strict 1-Sw Local Minima | Downhill 1-Sw at `eta` | Downhill 1-Sw at `eta = 2.0` | Runs with `cn > 2` | `zeroK2` Neutral Moves Penalized by `eta` | `gt2sq` Edges (`K_{2,3}` vs 3-Match Cube) | Bipartite 4-Reg Graphs with `0` Downhill Local 3-Cyc |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| `gentle_cn2_eta05 N = 36` | `0/8` | **`8/8` (`100%`)** | `0` total | **`24`** | `5/8` | **`8/26` (`30.8%`)** | **`52` $K_{2,3}$ (`80%`)** vs `13` cube | **`7/8`** (only `s4` has `8`) |
| `gentle_cn2_eta05 N = 48` | `0/8` | **`7/8` (`87.5%`)** | `1` (`s1` only) | **`13`** | `5/8` | **`17/44` (`38.6%`)** | **`53` $K_{2,3}$ (`75%`)** vs `18` cube | **`8/8` (`100%`)** |
| `pure_3term_eta00 N = 36` | `2/8` | **`6/6` (`100%`)** | `0` total | **`75`** | `6/8` | `5/43` (`11.6%` have `dc > 0`) | `119` $K_{2,3}$ vs `9` cube | **`6/6` (`100%`)** |
| `pure_3term_eta00 N = 48` | `0/8` | **`7/8` (`87.5%`)** | `3` (`s3` only) | **`106`** | `7/8` | `4/66` (`6.1%` have `dc > 0`) | `129` $K_{2,3}$ vs `9` cube | **`4/5`** (only `s3` has `3`) |

1. **93.3% (`28/30`) Strict 1-Switch Local Minima & 92.6% (`25/27`) Local 3-Edge Cyclic Minima**: Nearly every final defect graph is locked against BOTH single 2-edge switches AND single local 3-edge cyclic switches! Residual defects are paired negative/positive curvature dislocation dipoles (`k = -0.25, -0.50` paired with `+0.25` 3-matching cube/short-wrap edges or `cn = 3` $K_{2,3}$ pockets).
2. **The Reverse-Goldilocks Trap of `eta = 0.5`**:
   - **Too weak to break $K_{2,3}$ pockets (`0.5 < 1.0 = \gamma(1/4)^2`)**: Unwinding a `cn = 3` ($K_{2,3}$) pair via a 1-switch typically increases `sum_k2` by `+1/16` (`+1.0` energy) or `+1/8` (`+2.0` energy) while reducing `e_cong` by only `-0.5` (`-1.0` for `dc = -2`). Consequently `10/16` `gentle_cn2_eta05` runs still ended trapped in `cn = 3` ($K_{2,3}$) pockets (`75–80%` of their `gt2sq` edges!), whereas raising `eta` to `2.0 > 1.0` immediately creates `24` (`N = 36`) and `13` (`N = 48`) downhill 1-switches!
   - **Yet strong enough (`0.5 > T_polish = 0.04..0.22`) to freeze zero-curvature neutral diffusion**: `eta = 0.5` penalized **`30.8%` (`N = 36`)** and **`38.6%` (`N = 48`)** of `d_k2 == 0` neutral defect-migration switches (including **`100%` (`3/3`)** on `N = 48 s0`, **`85.7%` (`6/7`)** on `N = 36 s4`, and **`66.7%` (`6/9`)** on `N = 48 s5`), converting zero-temperature diffusion into thermally frozen barriers below `T ~ 0.35`.
3. **Separated Degree-5 Monopole Pairs in `pure_3term_eta00 N = 48`**: Three of the eight `pure_3term_eta00 N = 48` runs (`s0, s5, s6`) finished with `97` edges (`deg = {4: 46, 5: 2}`, energy gaps `29.68, 28.96, 43.57`). Direct shortest-path inspection proves their two degree-5 vertices are **non-adjacent**, separated by graph distances **`5` (`s0`), `3` (`s5`), and `4` (`s6`)** — so no direct edge exists to delete, and every single add/delete step crosses a `+3.0` spin or `+15.0` degree barrier permanently frozen below `T ~ 0.6`.
4. **Exact 2-Switch Saddle Barriers & Geometric-Cooling Proposal Starvation**:
   - Exact 2-switch (double 2-edge switch) enumeration on archived `EXP-038` defect graphs reveals:
     - **`gentle_cn2_eta05 N = 36 s5` (`gap = 5.00`)**: `4` downhill 2-switch paths with **`min_tot_dH = -5.00` (literally 2 switches from an exact `H = -216.0` flat 2D manifold!)**, gated by an intermediate saddle barrier **`dH1 = +3.00`** (`exp(-3.0 / 0.22) = 1.20e-6` at `T_polish_max = 0.22` vs `exp(-3.0 / 0.65) = 9.9e-3` at `T = 0.65`, **`8,250x` faster**!).
     - **`gentle_cn2_eta05 N = 36 s0` (`gap = 7.00`)**: `3` downhill 2-switch paths with **`min_tot_dH = -7.00` (literally 2 switches from an exact `H = -216.0` flat 2D manifold!)**, gated by **`dH1 = +1.00`**.
     - **`gentle_cn2_eta05 N = 48 s6` (`gap = 12.50`)** & **`s0` (`gap = 18.00`)**: `6` (`min_tot = -4.50, dH1 = 0.00`) and `2` (`min_tot = -1.00, dH1 = +2.00`) downhill 2-switch paths; while `N = 36 s6, s7` and `N = 48 s7` require `>= 3` switches or `dH1 > 3.0`.
   - Furthermore, `EXP-038`'s geometric schedule spent only `5` stages (`50,000` steps, `19%` of budget) inside the active defect-annealing window `T in [0.35, 0.90]`, and **50% of every step** went to add/delete moves (which have **`0.00%` acceptance** once 4-regular below `T = 0.5`), leaving only **`~25,000`** actual 2-edge switch proposals in the entire active window!

### 4.3 Direct Healing Intervention Experiments on Archived `EXP-038` Defect Graphs

To test these hypotheses causally, we ran exact detailed-balance healing protocols starting **directly from the archived `EXP-038` final defect graphs** (`8` `gentle N = 36`, `8` `gentle N = 48`, and `5` bipartite 4-regular `pure_3term N = 48` runs):

| Intervention Protocol (Budget & Moves) | `gentle N = 36` (`8` runs): Perf / Imp / Gap / `cong` | `gentle N = 48` (`8` runs): Perf / Imp / Gap / `cong` | `pure N = 48` (`5` runs): Perf / Imp / Gap / `cong` |
|---|---|---|---|
| **`P0`: EXP-038 Cold Polish Replay** (`60k`, `T=0.22->0.04`, 2-sw, `eta=0.5`) | **`0/8` / `0/8` / `8.81 -> 8.81` / `1.62`** | `0/8` / `1/8` / `16.81 -> 16.56` / `1.62` | `0/5` / `2/5` / `13.40 -> 12.30` / `3.00` |
| **`P1`: Cold `eta` Off** (`60k`, `T=0.22->0.04`, 2-sw, `eta=0.0`) | `1/8` / `2/8` / `8.81 -> 7.31` / `1.62` | `0/8` / `5/8` / `16.81 -> 13.44` / `3.38` | `0/5` / `1/5` / `13.40 -> 13.60` / `4.80` |
| **`P2`: Cold `eta = 2.0` Blast** (`60k`, `T=0.22->0.04`, 2-sw, `eta=2.0`) | **`3/8` / `5/8` / `8.81 -> 5.50` / `0.00`** | `0/8` / `5/8` / `16.81 -> 15.12` / `0.25` | `0/5` / `4/5` / `13.40 -> 11.80` / `0.40` |
| **`P3`: Warm Plateau** (`60k`, `T=0.75->0.04`, 2-sw, `eta=0.5`) | `1/8` / `5/8` / `8.81 -> 6.06` / `1.62` | `0/8` / `7/8` / `16.81 -> 13.31` / `1.12` | `0/5` / `3/5` / `13.40 -> 11.20` / `2.40` |
| **`P4`: Warm `eta = 0 -> 2.0`** (`60k`, `T=0.75->0.04`, 2-sw) | **`4/8` / `6/8` / `8.81 -> 4.00` / `0.00`** | `0/8` / `4/8` / `16.81 -> 15.81` / `0.12` | `0/5` / `3/5` / `13.40 -> 12.30` / `0.60` |
| **`P5`: Cold + Global 3-Cyc/Dbl** (`60k`, `T=0.22->0.04`, `eta=0.5`) | `0/8` / `0/8` / `8.81 -> 8.81` / `1.62` | `0/8` / `2/8` / `16.81 -> 16.50` / `2.00` | `0/5` / `2/5` / `13.40 -> 12.30` / `1.40` |
| **`P6`: Warm + Global 3-Cyc/Dbl** (`60k`, `T=0.75->0.04`, `eta=0.5`) | `1/8` / `3/8` / `8.81 -> 6.88` / `0.75` | `0/8` / `3/8` / `16.81 -> 16.31` / `2.12` | `0/5` / `3/5` / `13.40 -> 13.30` / `1.80` |
| **`P7`: Warm + Global 3-Cyc/Dbl + `eta=0->2`** (`60k`) | **`4/8` / `6/8` / `8.81 -> 4.00` / `0.00`** | `0/8` / `3/8` / `16.81 -> 15.88` / `0.25` | `0/5` / `0/5` / `13.40 -> 17.60` / `0.00` |
| **`E1`: 2-Cycle Cyclic Warm (`160k`, 2-sw, `eta=0->2.0`)** | — | `1/8` / — / `16.81 -> 13.56` / `0.12` | — |
| **`E2`: 2-Cycle Cyclic Warm (`160k`, 3-cyc+dbl, `eta=0->2.0`)** | — | `1/8` / — / `16.81 -> 13.31` / `0.12` | — |
| **`E3`: 2-Cycle Cyclic Warm (`160k`, pure 2-sw, CONSTANT `eta = 0.5`!)** | — | **`3/8` (`37.5%`!) / — / `16.81 -> 6.88` / `0.25`** | — |

**Key Experimental Takeaways**:
1. **Cold polish (`P0`) is literally dead** (`0/8` perfected, `0/8` improved at `N = 36`, `8.81 -> 8.81`).
2. **Global uniform 3-edge cyclic / double-switch moves (`P5`–`P8`, `E2`) do NOT outperform pure 2-edge switches** — because uniform sampling over $O(m^3)$ triples / $O(m^4)$ pairs-of-pairs dilutes proposal density by `100x–10,000x` (`P6` gap `16.31` vs `P3` gap `13.31`). Only *localized* symmetric 2-hop multi-edge moves (if used at all) avoid combinatorial dilution.
3. **Constant single-rule `eta = 0.5` ALREADY CRYSTALLIZES `N = 48` (`3/8`, `mean_gap 16.81 -> 6.88`) once cyclic warm annealing replaces the dead cold polish (`E3`)!** Meanwhile at `N = 36`, combining `P2` (`s0, s3, s5`) and `P4` (`s1, s4, s5, s6`) crystallized **`6/8` (`75%`)** of `gentle N = 36`'s failed defect graphs! Notably, at `N = 48`, constant `eta = 0.5` (`3/8`, gap `6.88`) dramatically beat jumping to `eta = 2.0` (`1/8`, gap `13.56`) because `eta = 2.0` re-freezes non-$K_{2,3}$ dislocation dipoles at larger $N$.

### 4.4 Concrete, Falsifiable Engineering Recommendations for `EXP-040`

1. **Primary Single-Rule Arm (`cyclic_warm_eta05`, constant `J = -3.0, gamma = 16.0, lam = 7.5, eta = 0.50`) — ZERO parameter schedules, ZERO hard constraints, 100% Theorem 1**:
   - **Fix the `50/50` add/del proposal waste while preserving exact detailed balance**: Use a constant **`80%` 2-edge switch / `20%` exact-Hastings add-del** proposal mix (`p_switch = 0.80`, `p_add_del = 0.20`) at every step — this maintains exact detailed balance over all connected graphs, gives `1.6x` more defect-healing switches per step across the active window, and still easily reaches 4-regularity at high $T$.
   - **Replace premature geometric cooling + dead `T = 0.22` polish with 2-to-3-cycle Cyclic Warm Annealing (`320,000` steps/run)**:
     - Initial rapid bipartition & degree-4 condensation: `T = 6.50 -> 0.85` (`8` stages x `8,000` = `64,000` steps).
     - **3 cyclic defect-annihilation waves** across the proven saddle-crossing window `T in [0.80, 0.35]` followed by brief quench: e.g., `[0.80, 0.65, 0.52, 0.42, 0.32, 0.18, 0.06]` (`~85,000` steps/wave x `3` waves = `256,000` steps, concentrating **`>70%` of the entire budget** in `T in [0.32, 0.80]`!).
   - **Optional Secondary Comparison Arm (`cyclic_warm_eta05_to_20` or `cyclic_warm_eta10`)**: Test `eta = 1.0` (exact single-edge Ricci quantum threshold!) or a late single-step `eta = 0.5 -> 2.0` $K_{2,3}$ quench alongside constant `eta = 0.5` and a matched-budget `J = 0` spin ablation (`no_spin_cyclic_null`) on fresh disjoint seeds at `N in {36, 48}` (`10` seeds/cell for tighter CIs).
2. **Falsifiable Prediction for `EXP-040`**: Under `cyclic_warm_eta05` (`p_switch = 0.80`, `320k` steps, constant single-rule `eta = 0.5`), exact defect-free closed flat 2D manifold crystallization will jump from `EXP-038`'s `0/8` (`N = 36`) and `0/8` (`N = 48`) to **`>= 5/10` at `N = 36`** and **`>= 3/10` at `N = 48`**, driving `r3b` past `1.10 / 1.15` (since exact flat surfaces have `r3b ~ 1.14–1.18`), `rms_kappa <= 0.055`, and `gt2sq <= 0.03` — cleanly clearing the bar for Stage 2 **`SPACE: 2/4 -> 3/4`**.

---

## 5. Part 4 — Binding Verdict & Evidence Ledger Ruling

- **Formal Proof #12 (`mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md`, commit `23cd279`)**: **BINDING PASS — FORMALLY CERTIFIED `[DERIVED]`** (**`proved_theorems: 12 -> 13`**). Both `EXP-036` Proof item 3 fixes (`c = 1` contiguous split-layer block cut $\ge 2k + 6 \ge 10$ inside `bal_cut == 8`, and exact lazy-walk prefactor $\frac{1}{2\sqrt{\pi t}}$) are algebraically airtight and computationally verified.
- **`H079a` (`H079a_g1_multi_size_flat_manifold_crystallization`)**: **FAIL -> `H079a [REFUTED]`**.
- **`H079b` (`H079b_g2_non_pinched_2d_geometry_and_replication`)**: **FAIL -> `H079b [REFUTED]`** (prospective fresh-seed replication of `pure_3term_eta00` crystallization passed at `2/8` for `N = 36` — yielding `1` diagonal-glide $K^2$ + `1` new non-cyclic twisted $T^2$ — but `gentle_cn2_eta05` failed `dist_ratio_bip_3c` at both sizes).
- **Evidence Ledger**: **STAGE 2 `SPACE` STAYS `2/4`; TOTAL SCORE STAYS `13/28`** (`METRIC: 3/4`, `SPACE: 2/4`, `LOCALITY: 2/4`, `TIME: 2/4`, `OBJECTS: 2/4`, `SCALE: 2/4`, `REALITY: 0/4`; **`proved_theorems: 13`**).
