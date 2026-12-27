# Adversarial Audit (Role 6) — EXP-028 (`H074a–c`) & Derived Proof `ccm_hastings_and_flat_ricci.md`

**Reviewer**: Role 6 (Independent Skeptical Reviewer / Adversarial Auditor)  
**Date**: 2026-12-27  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp028-ccm-ricci-flat`)  
**Audited Theory & Specification**:
- `mathematics/proofs/ccm_hastings_and_flat_ricci.md` (Propositions 1 & 2, frozen at commit `97ac77d`)
- `experiments/EXP-028/SPECIFICATION.md` (pre-registered at commit `97ac77d`)
- `literature/bibliography.bib` & `literature/index.md` (`lamas2026coherence`, commit `97ac77d`)

**Audited Code, Tests & Verifier**:
- `experiments/EXP-028/run_exp028.py`, `tests/test_exp028.py`, `reports/verification/check_028.py`, `src/emergence/visualize_exp028.py`, `assets/render_exp028_movie.py` (commit `5030c38`)

**Audited Outputs**:
- `results/EXP-028/runs.csv` (`64` runs), `results/EXP-028/final_graphs.npz` (`64` adjacency arrays), `results/EXP-028/summary.json`, `results/EXP-028/ccm_movie_data.json`

---

## 1. Executive Summary & Binding Rulings

`EXP-028` satisfies strict Golden Library Rule #1 pre-registration chronology (`97ac77d -> 5030c38 -> results/EXP-028/`), uses a fresh disjoint seed stream (`np.random.SeedSequence([28028, 53])`), stays well inside both operational budgets (**`94.69 s <= 240 s`** runtime; **`0.113 MB <= 15 MB`** outputs), implements an exact integer-scaled min-cost-flow Ollivier–Ricci curvature solver and exact connected Metropolis–Hastings detailed-balance transitions (including tree and $K_N$ boundaries), passes all `3/3` unit tests and full independent zero-import SciPy HiGHS LP verification across **all `64/64` saved final graphs (`13,302` edges)** with **`0` integer mismatches** and **`max |diff| = 3.638e-12`**, and bit-matches `ccm_movie_data.json` on all three `seed = 0, N = 32` final frames.

However, our line-by-line mathematical audit uncovered **four concrete mathematical errors with explicit counterexamples** in `mathematics/proofs/ccm_hastings_and_flat_ricci.md` (two in Proposition 1, two in Proposition 2), requiring a **binding proof VETO / REVISION REQUIRED** before `proved_theorems` may advance. Empirically, all four pre-registered gates fail (`0/4` PASS), confirming **`H074a`, `H074b`, and `H074c` as `[REFUTED]`** while our forensic audits expose three critical physical mechanisms: (i) the exact $N = 32 \to 48$ missing-Hastings drift crossover in Lamas (`arXiv:2511.13423v3`); (ii) a severe **fixed-window $t \in [2, 16]$ spectral-dimension artifact** assigning $d_s = 2.01\text{--}2.46$ to diameter-2 near-cliques (and $d_s = 1.95\text{--}2.40$ to complete graphs $K_{32}, K_{48}$); and (iii) forensic proof that `ricci_flat_exact_mh` at `N = 48` yields defect-rich quasi-flat networks (**only `31.6%` flat edges and `2.6%` all-flat vertices**), with its `dist_ratio = 1.185` mean inflated above the `1.15` gate by a **single 1-vertex / 2-edge pinched dumbbell (`s2`, `dist_ratio = 1.509`)**.

| Audit Target | Outcome / Status | Binding Role 6 Ruling | Key Verified Evidence & Scope |
|---|---|---|---|
| **Proof: `ccm_hastings_and_flat_ricci.md`** (Propositions 1 & 2) | **4 concrete errors found** (explicit counterexamples verified) | **VETO / REVISION REQUIRED** (`proved_theorems` **HELD at `10`**) | (1) Prop 2 Case 2 claims $C_a \square C_b$ ($a, b \ge 5$) has $\kappa_{\mathrm{OR}} = 0$: **FALSE at $a = 5$** ($C_5 \square C_5$ has exact $\kappa_{\mathrm{OR}} = +1/8$ on every edge; requires $a, b \ge 6$). (2) Prop 2 Case 1 claims no $3$- or $4$-cycles implies $\kappa_{\mathrm{OR}} = -1/2$: **FALSE on girth-5 edges** (5-cycles give $d(x,y) = 2 < 3$, raising $\kappa_{\mathrm{OR}} \in [-3/8, -1/8]$ on 100% of edges in a verified 4-regular girth-5 graph; requires no $3$-, $4$-, or $5$-cycles). (3) Prop 1.2 statement writes $-2.5$ (inconsistent with proof's $-4.2\alpha$ and violated by $\lambda_2 = 3.0$ on $K_{5,5} \setminus M$) while proof writes $4N/(N-1) \le 4.2$ which is **FALSE for all $N \in [10, 20]$** (use Fiedler's $\lambda_2(G_4) \le \kappa_v(G_4) \le 4$). (4) Prop 1.3 writes $b(G')/a(G) \le 2|E|/(N(N-1)-2|E|)$: **FALSE** on every 2-edge-connected $G$ since $b(G') = |E|+1$ (off-by-one). All four fixes are clean and preserve the core physics. |
| **`H074a`** (`ccm_lamas_exact_mh` vs `no_hastings`) | `H074a_g1` **FAIL** (passes `N=48`, fails `N=32`) | **`[REFUTED]`** | Exact MH drives massive dense collapse at both sizes (`<d> = 18.73` at `N=32`, `25.56` at `N=48`, `diam = 2.0`, `H_ccm = -9.79 / -11.11`), strictly beating `no_hastings` on `H_ccm` and degree at both sizes. Gate failed solely because `ccm_lamas_no_hastings` ALSO collapsed dense at `N = 32` (`<d> = 11.67 > 7.0` ceiling). |
| **`H074b`** (Lamas small-world / zero-curv critique) | `H074b_g2` **FAIL** (fails `N=32` & `N=48`) | **`[REFUTED]`** | `ccm_lamas_no_hastings` shows **zero spatial extension** at both sizes (`dist_ratio = 0.998` at `N=32`, `0.988` at `N=48`, `8/8 < 1.000`). Failed `mean_kappa <= -0.05` at `N=32` (`+0.179` due to dense collapse) and `rel_dist <= 0.10` at `N=48` (`0.1141`, driven by one near-tree `zero_curv` seed `s0`). |
| **`H074c`** (`ricci_flat_exact_mh`) | `H074c_g3` **FAIL** (`N=48`), `H074c_g4` **FAIL** (`N=32`) | **`[REFUTED]`** | Escapes all `EXP-024/026` $O(1)$-island traps and keeps `<d> = 4.02 / 4.01`, `frac_deg4 = 0.96`. Passes `g3` at `N=32` (`rms_kappa = 0.108 <= 0.12`) and `g4` at `N=48` (`dist_ratio = 1.185`), but fails `g3` at `N=48` (`rms_kappa = 0.135 > 0.12`) and `g4` at `N=32` (`dist_ratio = 1.035 < 1.15`). Forensic audit shows `N=48` graphs are defect-rich (`31.6%` flat edges, `2.6%` flat vertices) with outlier `s2` (`1.509`) being a 1-vertex pinched dumbbell. |
| **Evidence Ledger & Counters** | `0/4` gates passed; `lamas2026coherence` live-verified | **Ledger UNCHANGED (`13/28`)**; `proved_theorems` **HELD at `10`**; `verified_papers` **`45 -> 46`** | `SPACE` stays `2/4`, `LOCALITY` stays `2/4`, `REALITY` stays `0/4`. `proved_theorems` awaits exact revision of the four proof errors above. `lamas2026coherence` (`arXiv:2511.13423v3`) is approved for `verified_papers: 45 -> 46`. |

---

## 2. Line-by-Line Mathematical Proof Audit (`ccm_hastings_and_flat_ricci.md`)

### 2.1 Proposition 1 Audit

1. **Part 1 (Exact $K_N$ Energy) — PASS (100% Exact)**:
   - On $K_N$ ($N \ge 3$), $L = N I - J$ has eigenvalues $0$ (multiplicity $1$) and $N$ (multiplicity $N - 1$), so $\lambda_2(K_N) = N$ and $|E(K_N)| = \frac{N(N-1)}{2}$.
   - For any edge $\{u, v\}$, $\mu_u - \mu_v$ vanishes identically on $V \setminus \{u, v\}$ and assigns $+\frac{N-2}{2(N-1)}$ to $u$ and $-\frac{N-2}{2(N-1)}$ to $v$ across $d_{K_N}(u, v) = 1$, giving $W_1(\mu_u, \mu_v) = \frac{N-2}{2(N-1)}$ and $\kappa_{\mathrm{OR}}(K_N) = \frac{N}{2(N-1)}$.
   - Summing $R_O(v) = \frac{N}{2(N-1)}$ over $N$ vertices gives $\sum_v R_O(v) = \frac{N^2}{2(N-1)}$ and
     $$H_{\mathrm{CCM}}(K_N) = -\alpha N + \beta \frac{N(N - 1)}{2} + \gamma \frac{N^2}{2(N - 1)}.$$
     Verified against exact SciPy HiGHS LP at $N = 5, 32, 48$ to `< 1e-14`.

2. **Part 2 (Clique Dominance on $N \in [10, 180]$) — FAIL / REVISION REQUIRED (Error #1)**:
   - **Statement–proof mismatch & false bound in statement**: Line 25 states `$H_{\mathrm{CCM}}(G_4) \ge -2.5 - 0.5\gamma N + 2\beta N$` (and states `H_CCM(G_4) >= -6.5` at $N=32$ and `>= -7.5` at $N=48$), whereas the proof on line 32 derives `$H_{\mathrm{CCM}}(G_4) \ge -4.2\alpha + 2\beta N - 0.5\gamma N$` (`-6.02` at $N=32$, `-6.93` at $N=48$). The constant `-2.5` is unsupported and $\lambda_2(G_4) \le 2.5$ is **false** for $N \in [10, 180]$: both the 10-vertex crown graph $K_{5,5} \setminus M$ and the circulant $C_{10}(1, 3)$ are simple $4$-regular graphs with exact **$\lambda_2 = 3.0000 > 2.5$**.
   - **False Fiedler inequality in proof for $N \in [10, 20]$**: Line 32 writes `$\lambda_2(G_4) \le \frac{N}{N-1}\cdot 4 \le 4.2$`. However, $\frac{4N}{N-1} \le 4.2 \iff N \ge 21$. For **every $N \in \{10, 11, \dots, 20\}$**, $\frac{4N}{N-1} > 4.2$ (at $N = 10$, $\frac{40}{9} = 4.4444$; at $N = 20$, $\frac{80}{19} = 4.2105$).
   - **Minor numerical precision & unquantified $c_0$**: At $(\alpha, \beta, \gamma) = (1.0, 0.0091, 0.15)$, $H_{\mathrm{CCM}}(K_{32}) = -25.008981 \approx \mathbf{-25.01}$ (not `-25.00`), $H_{\mathrm{CCM}}(K_{48}) = -34.058604 \approx -34.06$, and $H_{\mathrm{CCM}}(K_{180}) = -19.8236$ ($H_{\mathrm{CCM}}(K_{180})/180 = -0.1101$, so $c_0$ should be stated explicitly as e.g. $c_0 = 0.11$). Note also that $H_{\mathrm{CCM}}(K_N)$ crosses the lower bound $-4.0 + (2\beta - 0.5\gamma)N$ at **$N = 188$** (and crosses $0$ at $N = 205$; the `N ≈ 203` comment in line 32 refers to the crossing against typical $H_{\mathrm{CCM}}(G_4) \approx -2$, not the proven lower bound!).
   - **Exact curvature lower bound**: $\kappa_{\mathrm{OR}}(u, v) \ge -1/2$ for every edge of every simple $4$-regular graph (including edges with triangles, which only increase shared mass at distance $0$) is **100% sound**.
   - **Required Fix**: Replace $\frac{N}{N-1}\cdot 4 \le 4.2$ and `-2.5` in both statement and proof with Fiedler's exact vertex-connectivity bound **$\lambda_2(G_4) \le \kappa_v(G_4) \le \delta_{\min}(G_4) = 4$** for every non-complete simple $4$-regular graph ($N \ge 6$), yielding the uniform, exact bound
     $$H_{\mathrm{CCM}}(G_4) \ge -4\alpha + 2\beta N - \frac{1}{2}\gamma N \qquad (\forall N \ge 6),$$
     which evaluates to $-5.82$ at $N = 32$ (vs $H_{\mathrm{CCM}}(K_{32}) = -25.01$), $-6.73$ at $N = 48$ (vs $H_{\mathrm{CCM}}(K_{48}) = -34.06$), and $-14.22$ at $N = 180$ (vs $H_{\mathrm{CCM}}(K_{180}) = -19.82$), with strict dominance across all $N \in [10, 187]$ and explicit $c_0 = 0.11$ on $[10, 180]$.

3. **Part 3 (Omitted Hastings Factor Sparsity Bias) — FAIL / REVISION REQUIRED (Error #2)**:
   - **False off-by-one upper bound**: Line 26 claims `$b(G') / a(G) \le 2|E| / (N(N-1) - 2|E|)$`. Because $G' = G \cup \{e\}$ has $|E(G')| = |E| + 1$ edges, $b(G') \le |E| + 1$ (not $|E|$).
   - **Explicit counterexample**: On any $2$-edge-connected graph $G$ (e.g., $C_{10}$ with $N = 10, |E| = 10$), adding any non-edge produces a $2$-edge-connected $G'$ with $b(G') = |E| + 1 = 11$ non-bridges and $a(G) = 35$, so
     $$\frac{b(G')}{a(G)} = \frac{11}{35} = 0.3143 > \frac{2|E|}{N(N-1)-2|E|} = \frac{10}{35} = 0.2857.$$
   - **Required Fix**: Correct the upper bound to $\frac{b(G')}{a(G)} \le \frac{2(|E| + 1)}{N(N - 1) - 2|E|}$. Also clarify explicitly that the local transition-ratio bias $\frac{P(G \to G')}{P(G' \to G)} = e^{-(\Delta H + T\ln(a(G)/b(G')))/T}$ is path-dependent whenever bridge counts vary, and on the $2$-edge-connected sector ($b(G') = |E| + 1$) telescopes exactly to canceling the combinatorial edge-count entropy $\ln \binom{\binom{N}{2}}{|E|}$.

### 2.2 Proposition 2 Audit

1. **Cases 3 & 4 ($Q_4$, Heawood complement, $K_{4,4}$ giving $+\frac{1}{4}$; $K_5$ giving $+\frac{5}{8}$) — PASS (100% Rigorous)**:
   - Every triangle-free pair in $Q_4$, the $14$-vertex Heawood complement ($K_{7,7} \setminus \text{Heawood}$), and $K_{4,4}$ has $d(u, B_v) = d(A_u, v) = 2$ and admits a $3$-edge perfect matching between $A_u$ and $B_v$, giving $W_1 \le \frac{3}{4}$.
   - The dual witness $\phi(u) = 1, \phi(A_u) = 0, \phi(v) = 0, \phi(B_v) = -1$ is strictly $1$-Lipschitz on the full support $S = \{u, v\} \cup A_u \cup B_v$ under the graph metric $d_G$ (verified for all pair types, extending to all of $V$ by McShane–Whitney) and evaluates to $\frac{3}{8}(1) - 3\cdot\frac{1}{8}(-1) = \frac{3}{4}$, giving exact $\kappa_{\mathrm{OR}} = +\frac{1}{4}$. Verified numerically via SciPy HiGHS LP across all edges of $K_5$ (`+0.625`), $K_{4,4}$ (`+0.250`), $Q_4$ (`+0.250`), and $K_{7,7} \setminus \text{Heawood}$ (`+0.250`).

2. **Case 2 (Flat $2\text{D}$ Square Torus $C_a \square C_b$ with $a, b \ge 5$) — FAIL / REVISION REQUIRED (Error #3)**:
   - **Claimed condition $a, b \ge 5$ is FALSE**: Lines 41 and 56 claim that every edge of $C_a \square C_b$ with $a, b \ge 5$ has $\kappa_{\mathrm{OR}}(u, v) = 0$, claiming $\phi(x, y) := -x$ is $1$-Lipschitz on $x \in \{-1, 0, 1, 2\}$ for $a \ge 5$.
   - **Explicit counterexample**: On $C_5 \square C_5$, the wrap-around geodesic distance between $(-1, 0) \equiv (4, 0)$ and $(2, 0)$ is
     $$d_{C_5}(-1, 2) = \min(|2 - (-1)|,\ 5 - 3) = \mathbf{2} < 3.$$
     Consequently:
     - The dual witness $\phi(x, y) = -x$ **violates $1$-Lipschitzness**: $|\phi(-1, 0) - \phi(2, 0)| = 3 > 2 = d((-1,0), (2,0))$.
     - Primal transport from $(-1, 0)$ to $(2, 0)$ costs $2 \cdot \frac{1}{8}$ instead of $3 \cdot \frac{1}{8}$, giving $W_1 \le \frac{3}{8} + \frac{2}{8} + \frac{2}{8} = \frac{7}{8}$ and exact **$\kappa_{\mathrm{OR}}(u, v) = +\frac{1}{8} \ne 0$** on **100% of edges of $C_5 \square C_5$** (and on all $C_5$-direction edges of $C_5 \square C_6$)!
   - **Independent SciPy HiGHS LP Verification**:
     - $C_5 \square C_5$: unique $\kappa_{\mathrm{OR}} = \{+0.125\}$ (`rms = 0.1250`, NOT $0$).
     - $C_5 \square C_6$: unique $\kappa_{\mathrm{OR}} = \{0.0, +0.125\}$ (`rms = 0.0884`, NOT $0$).
     - $C_6 \square C_6$ and $C_6 \square C_8$: unique $\kappa_{\mathrm{OR}} = \{0.0\}$ (`rms = 0.0000`).
   - **Required Fix**: Replace $a, b \ge 5$ with **$a, b \ge 6$** everywhere in Statement, Proof, and Corollary (ensuring $d_{C_a}(-1, 2) = \min(3, a-3) = 3$ and symmetrically for $b$), and state explicitly that $\phi(x, y) = -x$ is $1$-Lipschitz on the local support $S = \{u, v\} \cup A_u \cup B_v$ and extends to $V$ via McShane–Whitney (since the raw torus coordinate $-x$ is not globally $1$-Lipschitz across the periodic wrap seam).

3. **Case 1 (Locally Tree-Like Expander, "no $3$- or $4$-cycles containing $\{u, v\}$") — FAIL / REVISION REQUIRED (Error #4)**:
   - **Claimed condition "no $3$- or $4$-cycles" is FALSE**: Lines 40 and 57 claim that excluding $3$- and $4$-cycles on $\{u, v\}$ implies $d(x, y) = 3$ for all $x \in A_u, y \in B_v$ and hence $\kappa_{\mathrm{OR}}(u, v) = -\frac{1}{2}$.
   - **Explicit counterexample**: Whenever $\{u, v\}$ lies in a **$5$-cycle** $u - x - z - y - v - u$, we have $x \in A_u, y \in B_v$ with **$d_G(x, y) = 2 < 3$**! This simultaneously breaks $1$-Lipschitzness of the dual witness $\phi(A_u) = +1, \phi(u) = 0, \phi(v) = -1, \phi(B_v) = -2$ ($|\phi(x) - \phi(y)| = 3 > 2$) and lowers $W_1$ to at most $\frac{11}{8}$ (or $\frac{9}{8}$ when all three pairs in $A_u \times B_v$ lie in $5$-cycles), raising $\kappa_{\mathrm{OR}} \in \{-\frac{3}{8}, -\frac{1}{4}, -\frac{1}{8}\} \ne -\frac{1}{2}$.
   - **Independent SciPy HiGHS LP Verification**:
     - On a constructed simple $4$-regular graph on $N = 32$ vertices with exact **girth $= 5$** (zero $3$-cycles, zero $4$-cycles), **100% of all `64` edges fail $\kappa_{\mathrm{OR}} = -1/2$**: exact curvature counts are $\{-3/8: 10,\ -1/4: 36,\ -1/8: 18\}$!
     - On the $26$-vertex $4$-regular **girth $= 6$** Levi graph of $\mathrm{PG}(2, 3)$ (zero $3$-, $4$-, or $5$-cycles), **100% of all `52` edges satisfy exact $\kappa_{\mathrm{OR}} = -0.500000000000$**.
   - **Required Fix**: Replace "no $3$- or $4$-cycles containing $\{u, v\}$" with **"no $3$-, $4$-, or $5$-cycles containing $\{u, v\}$"** in both Statement and Proof (and note McShane–Whitney extension of $\phi$ from $S$ to $V$).

**Binding Proof Verdict**: **VETO / REVISION REQUIRED**. `proved_theorems` remains **`10`** until these four exact fixes are applied to `mathematics/proofs/ccm_hastings_and_flat_ricci.md` and re-checked.

---

## 3. Pre-Registration, Detailed-Balance, Exact-LP & Permutation-Invariance Audit

1. **Git Pre-Registration Chronology (Golden Library Rule #1) — PASS**:
   - `97ac77d` (`2026-12-27 14:53:13 UTC`): Froze `experiments/EXP-028/SPECIFICATION.md` (`73` lines), `mathematics/proofs/ccm_hastings_and_flat_ricci.md` (`58` lines), and `lamas2026coherence` in `literature/bibliography.bib` and `literature/index.md` strictly before any code or results. `git diff 97ac77d..HEAD` on both `SPECIFICATION.md` and `ccm_hastings_and_flat_ricci.md` is empty.
   - `5030c38` (`14:56:42 UTC`): Committed `run_exp028.py`, `tests/test_exp028.py`, `reports/verification/check_028.py`, `src/emergence/visualize_exp028.py`, and `assets/render_exp028_movie.py`.
   - `results/EXP-028/*`: Generated strictly after `5030c38` (`runtime_seconds = 94.69 s <= 240 s`; total output size `0.113 MB <= 15 MB`).
   - **Language Hygiene**: `0` Cyrillic characters across all `7` EXP-028 proof, specification, code, test, verifier, and visualization files.

2. **Algorithmic & Detailed-Balance Audit (`experiments/EXP-028/run_exp028.py`) — PASS**:
   - **Exact Integer Min-Cost Flow (`_exact_orc_edge_int_mcf`, lines 142–265)**:
     - Scales $\mu_u - \mu_v$ by exact integer `scale = 2 * du * dv` into disjoint supply (`L_nodes`, `net > 0`) and demand (`R_nodes`, `net < 0`) sets. Since $L \cap R = \emptyset$ and $\{u, v\} \in E$, every pairwise distance $d_G(x, y) \in \{1, 2, 3\}$ is determined identically by `A[x, y]` and `A2[x, y]`.
     - Exact integer SPFA successive-shortest-augmenting-paths solver maintains reduced-cost non-negativity (zero negative cycles) and returns `1.0 - float(total_cost) / float(scale)`, which is **bit-for-bit vertex-permutation invariant** (`0.0` relabeling diff per edge; note that `_all_edge_orc_numba` accumulates sums of `float64` curvatures in index order, which can vary at the `~1e-15` ULP level on irregular graphs — harmless and verified `< 1e-14`).
   - **Iterative Tarjan Bridge Finder (`_list_non_bridges_numba`, lines 79–139)**:
     - Stack arrays (`n + 2`), discovery/lowlink updates, and `v != parent[u]` back-edge handling are exact for simple undirected graphs. Independently verified against `nx.bridges(G)` across `100` test graphs (Prüfer trees, $K_N$, lollipops, and $G(n, p)$): **`0/100` errors**.
   - **Exact Connected MH Add/Delete (`exact_connected_add_del_step`, lines 303–375)**:
     - Properly handles BOTH boundary cases: trees (`b_cur == 0 -> p_add_cur = 1.0`) and complete graphs $K_N$ (`a_cur == 0 -> p_del_cur = 1.0`), as well as transitions into/out of both boundaries (`p_del_new = 1.0 if a_new == 0 else 0.5`, `p_add_new = 1.0 if b_new == 0 else 0.5`). The ratio $\frac{q(G' \to G)}{q(G \to G')} = \frac{p_{\mathrm{rev}} \cdot c_{\mathrm{cur}}}{p_{\mathrm{fwd}} \cdot c_{\mathrm{new}}}$ satisfies exact detailed balance on the entire connected graph space $\mathcal{C}_N$ (verified empirically over all `38` connected simple graphs on $N = 4$).
   - **Exact Connected 2-Edge Switch (`exact_connected_switch_step`, lines 378–425)**:
     - Draws ordered distinct edges $(e_1, e_2)$ uniformly with a random orientation bit; every valid connected switch has identically $2$ forward and $2$ reverse draws out of $2M(M-1)$ (with $M$ conserved), giving strictly symmetric proposal probability $q(G \to G') = q(G' \to G)$.
   - **Zero Imposed Constraints**: Confirmed zero hard degree-4 constraint (empirical `deg` ranges `2..27` in CCM arms and `3..5` in `ricci_flat_exact_mh`), zero hard bipartition constraint, zero explicit square counting in any Hamiltonian, and zero spatial coordinates (`emergence.layout3d` is called strictly inside `_snap` for rendering).
   - **Test Suite & Built-in Verifier**: `pytest -q -p no:cacheprovider tests/test_exp028.py` passes **`3/3` tests in `6.37 s`**, and `reports/verification/check_028.py` passes with `max_raw_diff=3.638e-12, max_reagg=0.000e+00, mismatches=0`.

---

## 4. Independent Zero-Import Raw-Data, Gate & Movie Verification

A standalone zero-import script recomputed exact SciPy HiGHS LP Ollivier–Ricci curvature across **all `64/64` final graphs (`13,302` edges — 100% coverage, not just the 16-graph subset in `check_028.py`)**, alongside all topological, spectral, distance, and energy metrics:

1. **Full `64/64` Graph Verification (`13,302` Edges)**:
   - Symmetry, zero diagonal, binary adjacency, and connectivity: **`64/64` PASS**.
   - Integer/boolean columns (`n_edges`, `triangles`, `squares`, `odd_cycle_free`, `diam`): **`0` mismatches**.
   - Floating-point columns: **`max |diff| = 0.000e+00`** on `mean_deg`, `frac_deg4`, `edge_density`, `lambda_2`, `triangles_per_n`, `squares_per_n`, `mean_dist`, `d_s`, `d_h`; **`1.665e-16`** on `mean_kappa`; **`3.886e-16`** on `rms_kappa`; **`1.776e-15`** on `H_ccm`; **`7.105e-15`** on `sum_R_O`; and **`3.638e-12`** on `H_flat` (scaling with $H_{\mathrm{flat}} \sim 10^5$ on dense cliques, relative error `< 4e-17`).
2. **Movie Bit-Verification (`ccm_movie_data.json` vs `final_graphs.npz`, `N = 32, seed = 0`) — PASS**:
   - `ccm_lamas_no_hastings` (`9` frames, final `k = 2500`, `218` edges): **`bit_exact = True`**.
   - `ccm_lamas_exact_mh` (`9` frames, final `k = 2500`, `299` edges): **`bit_exact = True`**.
   - `ricci_flat_exact_mh` (`9` frames, final `s10`, `step = 4000`, `64` edges): **`bit_exact = True`**.
3. **Independent `10,000`-Resample Bootstrap Gate Audit (`0/4` PASS — Exact Match to `summary.json`)**:
   - **`H074a_g1_hastings_dense_collapse`: FAIL** (Passes `N = 48`: `exact_deg = 25.56 [25.02, 26.14]` vs `nohast_deg = 4.74 [4.38, 5.15]`, `H_ccm = -11.11 [-11.61, -10.66]` vs `-1.24 [-1.42, -1.07]`. Fails `N = 32` solely on `nohast_deg <= 7.0`: `exact_deg = 18.73 [18.29, 19.23]` still strictly beats `nohast_deg = 11.67 [8.95, 15.34]` and `H_ccm = -9.79` vs `-4.41` with non-overlapping 95% CIs).
   - **`H074b_g2_lamas_no_spatial_extension`: FAIL** (`dist_ratio` passes cleanly at both sizes: `0.9980` at `N=32`, `0.9885` at `N=48`; fails `mean_kappa <= -0.05` at `N=32` where dense collapse gave `+0.1790`; fails `rel_dist <= 0.10` at `N=48` at `0.1141`).
   - **`H074c_g3_ricci_flat_convergence`: FAIL** (Passes `N = 32`: `rms_kappa = 0.1082 [0.1022, 0.1144] <= 0.12`, `mean_deg = 4.023`. Fails `N = 48`: `rms_kappa = 0.1349 [0.1264, 0.1415] > 0.12`, though still strictly below `nohast` `[0.1974, 0.2435]` with `mean_deg = 4.005`).
   - **`H074c_g4_emergent_spatial_extension`: FAIL** (Fails `N = 32`: `dist_ratio = 1.0350 [1.0227, 1.0441] < 1.15`. Passes `N = 48`: `dist_ratio = 1.1852 [1.1246, 1.2833]`, `mean_dist = 3.441 [3.258, 3.736]` > `nohast` `[2.465, 2.703]`, `d_s = 1.923 >= 1.50`).
   - Confirmed exact pre-registered verdicts: **`H074a: REFUTED`**, **`H074b: REFUTED`**, **`H074c: REFUTED`**.

---

## 5. Forensic Audit #1 — Lamas (`arXiv:2511.13423v3`) Missing-Hastings Transition & Spectral Dimension Artifact

### 5.1 Quantitative Origin of the `N = 32` vs `N = 48` Missing-Hastings Transition
Why did `ccm_lamas_no_hastings` collapse dense at `N = 32` (`<d> = 11.67`, `7/8` seeds `>= 7.88`, `s2` reaching `23.19`) yet remain sparse at `N = 48` (`<d> = 4.74`, range `3.96–5.88`) while `ccm_lamas_exact_mh` collapsed dense at BOTH sizes (`18.73` and `25.56`)?

1. **Exact MH (`ccm_lamas_exact_mh`) restores the combinatorial edge-count entropy $\binom{M_{\max}}{m}$**:
   At sparse degrees ($d = 3\text{--}6$), the Hastings ratio is $a(G)/b(G') \in [4.4, 11.0]$ at `N = 32` and $[7.2, 15.8]$ at `N = 48`, producing a massive net positive drift of **`+0.37` to `+0.47` edges/step** right from the initial Prüfer tree. Within ~1,400 steps, `exact_mh` crosses half-density (`rho = 0.50`) and equilibrates where the finite-temperature combinatorial entropy $T_{\mathrm{fin}} \ln\frac{1-\rho}{\rho}$ balances the per-edge CCM energy gain $-\partial H_{\mathrm{CCM}}/\partial m$ (`rho = 0.604` at `N=32`, `0.544` at `N=48`, both with `diam = 2.0` and `dist_ratio = 1.000` identically because every diameter-2 graph satisfies $\bar{d} = 2 - \rho$).
2. **Omitting Hastings flattens the bare prior to a weakly biased 1D random walk in $|E|$ with $1/N$ Fiedler drift**:
   Dropping $a(G)/b(G')$ cancels the combinatorial entropy push toward $M_{\max}/2$. The remaining drift in $|E|$ is driven solely by $\Delta H_{\mathrm{CCM}} = -\Delta\lambda_2 + \beta + \gamma \Delta(\sum R_O)$:
   - Adding a single random edge increases mean degree by $\Delta d = \frac{2}{N}$, so the Fiedler gain $-\Delta \lambda_2$ scales as **$O(1/N)$** ($\frac{2}{32} = 0.0625$ vs $\frac{2}{48} = 0.0417$, a `33%` drop), whereas the edge penalty $\beta = 0.0091$ is $O(1)$ and the positive curvature increment $+\gamma \Delta(\sum R_O) \approx +0.003\text{ to }+0.014$ for $d \ge 5$ opposes addition at both sizes.
   - Measuring exact per-edge $\mathbb{E}[\Delta H_{\mathrm{add}}]$ and exact no-Hastings birth–death drift $\frac{1}{2}(p_{\mathrm{add}} - p_{\mathrm{del}})$ at $T_{\mathrm{mid}} = 0.167$ and $T_{\mathrm{fin}} = 0.091$:
     - At **`N = 32`**, $d = 3\text{--}5$ carries a steady positive no-Hastings drift (`+0.013` to `+0.045` edges/step; `movie s0` climbs from `d = 1.94` at `k = 0` to `4.75` at `k = 1000`, then accelerates to `13.62` at `k = 2500` once $T(k)$ cools below `0.20`).
     - At **`N = 48`**, the weaker $1/N$ Fiedler gain turns the no-Hastings drift **negative at $d = 5\text{--}6$** (`-0.027` to `-0.084` edges/step at $T_{\mathrm{fin}} = 0.091$), trapping `ccm_lamas_no_hastings` near `d = 4.74` (`m = 95..141`), while `ccm_lamas_zero_curv` ($\gamma = 0$) exhibits a wide unbiased random-walk spread (`d = 2.25..8.83`, mean `5.02`, median `mean_dist = 2.50` vs `2.54` for `no_hastings`).
   - **Verdict**: Lamas's apparent sparse phase at $N = 48$ is **purely an artifact of omitting the Hastings factor** combined with $O(1/N)$ finite-step drift attenuation — not an equilibrium of $H_{\mathrm{CCM}}$. Even in that sparse regime, `dist_ratio_vs_rewired = 0.988` (`8/8 < 1.000`) proves zero spatial extension.

### 5.2 Severe Fixed-Window $t \in [2, 16]$ Spectral Dimension Artifact
A striking anomaly in `EXP-028` is that **diameter-2 near-cliques** (`ccm_lamas_exact_mh`, `<d> = 25.56` at `N = 48`, `mean_dist = 1.456`) yield **`d_s = 2.456`** (`2.010` at `N = 32`) — higher than a flat 2D torus! Exact eigendecomposition of the lazy walk matrix $P = \frac{1}{2}(I + D^{-1}A)$ exposes why:

On a complete graph $K_N$ (or any dense diameter-2 graph), $\lambda_1(P) = 1$ while all $N - 1$ non-trivial eigenvalues cluster near $\frac{1}{2}$ ($\lambda_2(P) = \frac{N-2}{2(N-1)} \approx 0.489$ on $K_{48}$, `0.610` on `exact_mh_N48_s0`). Consequently, the return probability
$$P_{\mathrm{ret}}(t) \approx \frac{1}{N} + \frac{N-1}{N}\left(\frac{1}{2}\right)^t$$
decays **exponentially** over $t \in [2, 6]$ and hits the flat stationary floor $1/N$ by $t \approx 8$ (`(P(16) - 1/N)/(1/N) = 0.001–0.003`!). Fitting a straight log-log OLS line across $t \in [2, 16]$ merely measures $\approx 2 \ln(N/4) / \ln 8$, producing an illusory "manifold dimension" that grows with $N$ on graphs with zero geometry:

| Graph (`N`) | Fixed $d_s[2..16]$ | Log-Log $R^2$ | $\lambda_2(P)$ | Local $d_s(t)$ at $t = (2, 4, 8, 12, 15)$ | $(P(t) - 1/N)/(1/N)$ at $t = 8, 16$ |
|---|---:|---:|---:|---|---|
| **Complete $K_{32}$** | **`1.945`** | `0.8678` | `0.4839` | `(2.98, 3.52, 0.76, 0.07, 0.01)` | `0.09, 0.000` (saturated!) |
| **Complete $K_{48}$** | **`2.397`** | `0.8937` | `0.4894` | `(3.12, 4.18, 1.20, 0.11, 0.02)` | `0.15, 0.001` (saturated!) |
| **Complete $K_{100}$** | **`3.266`** | `0.9302` | `0.4949` | `(3.27, 5.07, 2.42, 0.27, 0.04)` | `0.36, 0.001` (saturated!) |
| `ccm_lamas_exact_mh` `N=48 s0` | **`2.460`** | `0.9201` | `0.6099` | `(2.96, 3.95, 1.60, 0.26, 0.06)` | `0.25, 0.003` (saturated!) |
| `ccm_lamas_no_hastings` `N=48 s0` | `2.415` | `0.9978` | `0.8675` | `(1.95, 2.46, 2.65, 2.15, 1.61)` | `1.86, 0.309` |
| `RRG-4` (`N = 48`) | `2.163` | `0.9978` | `0.8994` | `(1.73, 2.10, 2.35, 2.23, 1.99)` | `2.70, 0.702` |
| **Flat Torus $6 \times 8$** (`N = 48`) | `1.991` | `0.9996` | `0.9268` | `(1.76, 2.05, 2.04, 1.93, 1.81)` | `2.88, 0.969` |
| **Tube Torus $4 \times 12$** (`N = 48`) | `1.767` | `0.9958` | `0.9665` | `(1.76, 1.99, 1.71, 1.36, 1.20)` | `3.07, 1.459` |
| `ricci_flat_exact_mh` `N=48 s0` | `1.910` | `0.9996` | `0.9470` | `(1.71, 1.97, 1.96, 1.81, 1.68)` | `3.06, 1.141` |
| `ricci_flat_exact_mh` `N=48 s2` | `1.809` | `0.9965` | `0.9932` | `(1.73, 2.01, 1.81, 1.41, 1.13)` | `3.04, 1.398` (drops to 1D!) |
| **1D Cycle $C_{48}$** (`N = 48`) | `0.954` | `0.9998` | `0.9957` | `(0.90, 0.94, 0.97, 0.98, 0.98)` | `8.43, 5.718` |

**Methodological Ruling**: Raw fixed-window $d_s[2..16]$ is **completely invalid as a standalone manifold-dimension test** on small graphs (`K_48`, `RRG-4`, and `6x8` torus all score `1.99–2.40`!). Future experiments MUST require: (i) local plateau stability of $d_s(t)$ strictly inside the pre-mixing window where $P_{\mathrm{ret}}(t) - 1/N \gg 1/N$, AND (ii) strict separation from matched degree-preserving rewired nulls.

---

## 6. Forensic Audit #2 — Geometric Anatomy of `ricci_flat_exact_mh` at `N = 48`

`ricci_flat_exact_mh` at `N = 48` produced `mean dist_ratio = 1.1852` (`7/8` seeds strictly `>= 1.100`, with `s6 = 1.099975`, so `8/8 >= 1.09997`), `mean_deg = 4.005`, `frac_deg4 = 0.958`, and `d_s = 1.923`. Are these genuine 2D flat sheets, 1D tubes (as in `EXP-012`), or defect-rich hybrids?

| Graph / Seed (`N = 48`) | `dist_ratio` | `mean_d` | `rad/diam` | $\lambda_2$ ($\lambda_3/\lambda_2$) | `|k|=0` (%) | `k<0 / k>0` (%) | All-Flat Vertices | `tri / sq / c5` | `sq=2` Edges (%) | `node_conn / bal_cut` | `V(1..4)` |
|---|---:|---:|---|---:|---:|---|---:|---|---:|---|---|
| **Flat Torus $6\times 8$** | `n/a` | `3.574` | `7/7` | `0.586 (1.00)` | **`100.0%`** | `0.0 / 0.0` | **`48/48`** | `0 / 48 / 0` | **`100.0%`** | `4 / 12` | `[5.0, 13.0, 24.0, 35.0]` |
| **Tube Torus $4\times 12$** | `n/a` | `4.085` | `8/8` | `0.268 (1.00)` | `50.0%` | `0.0 / 50.0` | `0/48` | `0 / 60 / 0` | `50.0%` | `4 / 8` | `[5.0, 12.0, 20.0, 28.0]` |
| **`RRG-4` (control)** | `~1.00` | `2.921` | `4/5` | `0.805 (1.05)` | `9.4%` | `84.4 / 6.2` | `0/48` | `6 / 9 / 29` | `3.1%` | `4 / 14` | `[5.0, 15.5, 34.1, 47.1]` |
| **`s2` (OUTLIER)** | **`1.509`** | **`4.434`** | **`5/10`** | **`0.054 (12.44)`** | `36.8%` | `45.3 / 17.9` | `2/48` | `3 / 34 / 54` | `37.9%` | **`1 / 2` (PINCH!)** | `[5.0, 13.8, 22.8, 27.5]` |
| `s0` | `1.138` | `3.290` | `5/6` | `0.422 (1.18)` | `26.0%` | `54.2 / 19.8` | `0/48` | `9 / 28 / 34` | `26.0%` | `3 / 12` | `[5.0, 13.8, 26.6, 39.9]` |
| `s1` | `1.182` | `3.434` | `5/7` | `0.294 (2.16)` | `38.5%` | `42.7 / 18.8` | `5/48` | `8 / 31 / 36` | `36.5%` | `3 / 8` | `[5.0, 13.6, 25.5, 36.8]` |
| `s3` | `1.129` | `3.259` | `4/6` | `0.355 (1.84)` | `31.2%` | `58.3 / 10.4` | `2/48` | `6 / 27 / 39` | `22.9%` | `3 / 10` | `[5.0, 14.2, 27.2, 40.1]` |
| `s4` (exact 4-reg) | `1.107` | `3.229` | `4/6` | `0.386 (1.90)` | `33.3%` | `54.2 / 12.5` | `0/48` | `3 / 31 / 36` | `25.0%` | `4 / 10` | `[5.0, 14.2, 27.7, 41.0]` |
| `s5` | `1.161` | `3.344` | `5/7` | `0.303 (2.71)` | `37.5%` | `47.9 / 14.6` | `1/48` | `5 / 27 / 45` | `27.1%` | `3 / 10` | `[5.0, 14.2, 27.0, 38.6]` |
| `s6` | `1.100` | `3.172` | `4/6` | `0.560 (1.34)` | `29.9%` | `59.8 / 10.3` | `0/48` | `4 / 31 / 31` | `23.7%` | `4 / 12` | `[5.0, 14.4, 28.6, 42.2]` |
| `s7` | `1.156` | `3.370` | `5/6` | `0.307 (1.94)` | `19.6%` | `54.6 / 25.8` | `0/48` | `7 / 34 / 49` | `35.1%` | `4 / 9` | `[5.0, 13.8, 25.7, 37.8]` |

Three decisive forensic conclusions follow:

1. **Not genuine 2D flat sheets**: Across all `8` seeds (`769` edges, `384` vertices), only **`31.6%` (`243/769`) of edges are Ricci-flat** (`|kappa| < 1e-9`), while **`52.1%` remain negatively curved** (peaked at `-1/8` and `-1/4`) and **`16.3%` positively curved** (`+1/8, +1/4`). Only **`29.3%` (`225/769`) of edges lie in exactly 2 squares** (vs `100%` on a flat torus), every seed is non-bipartite (`odd_girth = 3`, `3–9` triangles, `31–54` pentagons), and only **`10/384 = 2.6%` of vertices** (`0/48` in 4 seeds!) have `deg = 4` with all four incident edges flat (`|kappa| = 0`).
2. **Outlier `s2` (`dist_ratio = 1.509`) is a pinched 1-vertex / 2-edge dumbbell, NOT a flat sheet**:
   Vertex `35` (`deg = 4`) is an exact **articulation point** whose removal splits `s2` into two compact lobes of sizes **`27` and `20`** (biconnected components `28` and `21`, Fiedler 2-edge cut `[(2, 35), (35, 43)]` with conductance `0.0238`, `lambda_2 = 0.0537`, `lambda_3 / lambda_2 = 12.44`). Each lobe individually is compact (`n = 27: mean_d = 2.56, diam = 5`; `n = 21: mean_d = 2.25, diam = 4`), so `s2`'s large diameter (`10`), low `d_h = 1.167`, and late-time `d_s(t=15) = 1.13` are **pure dumbbell-pinch geometry**. Excluding `s2`, the remaining `7` seeds average **`dist_ratio = 1.1390`** (`range [1.1000, 1.1822]`, median `1.1376`) — strictly **below** the pre-registered `1.15` gate!
3. **What the 7 non-`s2` seeds actually are (honest credit + honest limit)**:
   Unlike `s2` or `EXP-012`'s extreme 1D tubes, the 7 non-`s2` seeds are **3- to 4-connected, defect-rich quasi-flat networks** (`bal_cut = 8–12`, `antipodal_mincut = 4`, `V(1..4) = [5.0, 14.0, 26.8, 39.5]` strictly shifted from `RRG-4` `[5.0, 15.5, 34.1, 47.1]` toward the $6 \times 8$ torus `[5.0, 13.0, 24.0, 35.0]`, and `d_s(t)` remaining `1.68–1.79` at `t = 15`). Thus exact Ollivier–Ricci flatness genuinely escapes ALL `EXP-024/026` $O(1)$ island traps ($K_5, K_{4,4}, Q_4$, Heawood complement) AND random expanders without hard degree-4, bipartition, or square rules — **yet** at `4,000` MC steps it freezes into defect-rich, odd-cycle-laden quasi-flat graphs (`rms_kappa = 0.135`) and cannot prevent topological 1-vertex dumbbell pinches (`s2`) without either slower annealing/global width control or an explicit topological bottleneck penalty.

---

## 7. Binding Evidence Ledger Ruling

1. **Credited Evidence Ledger**: **UNCHANGED at `13/28`** (`Metric 3, Space 2, Locality 2, Time 2, Objects 2, Scale 2, Reality 0`). `SPACE` remains `2/4`, `LOCALITY` remains `2/4`, and `REALITY` remains `0/4` (`0/4` pre-registered gates passed; `H074a`, `H074b`, `H074c` all `[REFUTED]`).
2. **Proved Theorems Counter (`proved_theorems`)**: **HELD at `10` (DOES NOT advance `10 -> 11`)** due to the binding **VETO / REVISION REQUIRED** on `mathematics/proofs/ccm_hastings_and_flat_ricci.md` (four concrete errors with verified counterexamples: $C_5 \square C_5$, girth-5 4-regular graphs, $4N/(N-1) \le 4.2$ on $N \in [10, 20]$ plus inconsistent `-2.5`, and $b(G') \le |E|+1$ off-by-one). Once all four exact fixes are applied and re-verified, Propositions 1 & 2 will qualify cleanly for `[DERIVED]` (`10 -> 11`).
3. **Verified Papers Counter (`verified_papers`)**: **APPROVED to advance `45 -> 46`** for live-verified `lamas2026coherence` (Jorge Lamas, `arXiv:2511.13423v3`, revised 2026-12-09; remember to update the `Total verified primary references` header line in `literature/index.md` from `45` to `46` alongside `assets/progress.json`).
