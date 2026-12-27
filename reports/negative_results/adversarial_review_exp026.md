# Adversarial Audit (Role 6) — EXP-026 (`H073a–c`) & Derived Theorem 3 ($\mathrm{cn} \le 2$ Bounded-Component Collapse)

**Reviewer**: Role 6 (Independent Skeptical Reviewer / Adversarial Auditor)  
**Date**: 2026-12-27  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp026-highq-paramagnetic`)  
**Audited Theory & Specification**:
- `mathematics/proofs/cn2_hypercube_fragmentation.md` (Theorem 3 / Proposition 3, frozen at commit `f226279`)
- `experiments/EXP-026/SPECIFICATION.md` (pre-registered at commit `f226279`)

**Audited Code, Tests & Verifier**:
- `experiments/EXP-026/run_exp026.py`, `tests/test_exp026.py`, `reports/verification/check_026.py`, `src/emergence/visualize_exp026.py`, `assets/render_exp026_movie.py` (commits `73a5eef`, `555c686`)

**Audited Outputs**:
- `results/EXP-026/runs.csv` (`64` runs), `results/EXP-026/final_graphs.npz` (`128` arrays), `results/EXP-026/summary.json`, `results/EXP-026/coevolving_movie_data.json`

---

## 1. Executive Summary & Binding Rulings

`EXP-026` satisfies strict Golden Library Rule #1 pre-registration chronology (`f226279 -> 73a5eef -> 555c686 -> results/EXP-026/`), uses a fresh disjoint seed stream (`np.random.SeedSequence([26026, 51])`), implements an exact pointwise detailed-balance 3-move Rao-Blackwellized Block-Gibbs sampler with zero imposed degree-4, bipartition, square-counting, or coordinate constraints, passes all `3/3` unit tests and independent zero-import verification across all `64/64` saved final graphs with **`0` integer mismatches** and **`max |err| = 0.000e+00`**, and bit-matches `coevolving_movie_data.json` on all three `seed = 0, N = 32` final frames. One non-fatal operational overrun is flagged transparently: wall-clock runtime was **`232.51 s` vs. the `180 s` soft budget** in `SPECIFICATION.md` Section 4 (`+29.2%`), while total generated outputs are **`0.94 MB << 20 MB`**.

Our independent audit delivers the following binding rulings:

| Audit Target | Outcome / Status | Binding Role 6 Ruling | Key Verified Evidence & Scope |
|---|---|---|---|
| **Proof: `cn2_hypercube_fragmentation.md`** (Theorem 3 / Proposition 3) | Every step of Parts 1, 2, and 3 verified algebraically and via exact $2^N$ & backtracking checks | **ACCEPT `[DERIVED]`** (`proved_theorems: 9 -> 10`, with two explicit annotations & lineage note) | Part 1's $N_\square \le \frac{3}{2} N$ bound, Part 2's 6-step distance-layer bound $|V(C)| \le 16$ (verified completely robust against internal edges in $N_2$ and $N_3$, without assuming bipartiteness), and Part 3's Frobenius set $N = 14a + 16b$ (all even $N \ge 84$) are 100% sound. Extends `bits_count_squares.md` (Session 36) by removing its hard bipartition assumption. **Two required annotations**: (1) $Q_4$ (`16`) and Heawood complement (`14`) tie at $O(\tau^4)$ and $O(\tau^5)$ (both bipartite) and **split strictly at $O(\tau^6)$** via $6$-cycles ($N_6/N = 12.0$ vs $8.0$), so the 14-vertex Heawood complement strictly beats $Q_4$ per vertex at every $\beta|J|>0$; (2) Part 3 governs the MAP / $q = \Omega(\ln N)$ equilibrium, not fixed-$q$ large-$N$ ensembles. |
| **`H073a` (`ferro_q384`)** | `H073a_g1` **PASS** (`1/1`) | **`[OBSERVED]`** | Crosses the entropy barrier dynamically in the paramagnetic phase (`|m| = 0.250 / 0.201`): `tri/N = 1.926` (`N=32`) and `1.682` (`N=48`), `0/16` bipartite, `lcc_frac = 0.281` / `0.328`, `mean_deg = 4.117` / `4.005`. Exact isomorphism census finds **`31` $K_5$ + `5` $K_6$** at `N=32` and **`45` $K_5$** at `N=48`. |
| **`H073b` (`antiferro_q384`)** | `H073b_g2` **PASS**, `H073b_g3` **PASS** (`2/2`) | **`[OBSERVED]`** | `16/16` strictly bipartite (`tri/N = 0.0000`, `|m| = 0.086 / 0.070`), `sq/N = 4.500` (`16.46×` null) and `4.250` (`16.82×` null), `lcc_frac = 0.250` / `0.193`, `frac_deg4 = 1.000`. Exact isomorphism census confirms **`32/32` (`100%`) exact $K_{4,4}$** at `N=32` and **`41/46` (`89.1%`) exact $K_{4,4}$** (`6/8` pure `6*K_{4,4}`) at `N=48`. |
| **`H073c` (`antiferro_q384_cn2`)** | `H073c_g4` **FAIL** (passes `N=32`, fails `N=48`), `H073c_g5` **FAIL** (`0/2`) | **`[REFUTED]`** | Striking size-dependent phase crossover: at **`N=32`**, **`8/8` runs fragment** into 2 bipartite components (`tri=0`, `cn_ex=0`, `sq/N=1.320`, `4.83×` null, `frac_cn_in_02=0.789`) yielding **`4` exact Heawood complements (`N=14`) + `2` exact $Q_4$ (`N=16`) + `3` 1-switch-from-$Q_4$** islands. At **`N=48`**, **`8/8` stay single connected non-bipartite fluid graphs** (`lcc=1.000`, `bip=0/8`, `sq/N=0.586`, `sw_acc_final=0.092`), quantitatively explained by the `q = Omega(ln N)` entropy threshold crossing right between `N=32` and `N=48` at `q=384`. |
| **Evidence Ledger** (`SPACE`, `LOCALITY`, `REALITY`, Total) | `3/5` gates passed (`H073a/b OBSERVED`, `H073c REFUTED`) | **UNCHANGED at `13/28`**; `proved_theorems` advances **`9 -> 10`** | `EXP-026` dynamically validates the paramagnetic no-go fragmentation hierarchy (`K_5`, `K_{4,4}`, and at `N=32` exact $Q_4$ & Heawood-complement islands) with zero imposed topological constraints, but produces no extended connected spatial geometry; no stage-credit promotion is warranted. |

---

## 2. Line-by-Line Mathematical Proof Audit (`cn2_hypercube_fragmentation.md`, Theorem 3 / Proposition 3)

### 2.1 Setup & Part 1 (Sharp 4-Cycle Upper Bound)
- **High-temperature expansion**: For any $G \in \mathcal{G}_{N, 4}^{\mathrm{cn}\le 2}$, $M = 2N$ edges, so $Z_{\mathrm{Ising}}(G; -\beta|J|) = 2^N (\cosh \beta|J|)^{2N} (1 - N_\triangle \tau^3 + N_\square \tau^4 + O(\tau^5))$ because no nonempty even-degree simple subgraph has $1$ or $2$ edges, $K_3$ is unique at $|F|=3$, and $C_4$ is unique at $|F|=4$. Raising to the $q$-th power introduces cross-terms only at $O(\tau^6)$, so $(1 - N_\triangle \tau^3 + N_\square \tau^4 + O(\tau^5))^q = 1 - q N_\triangle \tau^3 + q N_\square \tau^4 + O(\tau^5)$ is exact.
- **Part 1 bound**: In any simple graph, $N_\square(G) = \frac{1}{2}\sum_{\{u, v\} \in \binom{V}{2}} \binom{\mathrm{cn}(u, v)}{2}$ (each simple $4$-cycle has exactly two unordered pairs of opposite vertices). For $c \in \{0, 1, 2\}$, $\binom{c}{2} \le c/2$ with equality iff $c \in \{0, 2\}$. Summing over all unordered pairs and double-counting $2$-edge wedges gives
  $$N_\square(G) \le \frac{1}{4}\sum_{\{u,v\}} \mathrm{cn}(u,v) = \frac{1}{4}\sum_{w \in V}\binom{\deg(w)}{2} = \frac{1}{4}N\binom{4}{2} = \frac{3}{2}N.$$
  Equality holds iff $\mathrm{cn}(u, v) \in \{0, 2\}$ for every pair $u \ne v$ in $V$. Because vertices in distinct connected components automatically have $\mathrm{cn}(u, v) = 0 \in \{0, 2\}$, this holds iff every connected component $C$ of $G$ is a triangle-free $4$-regular $(0,2)$-graph. *(Note: Proposition 3's top-level hypothesis $N_\triangle(G) = 0$ is essential for Parts 2–3, since e.g. $K_4 \square K_2$ on 8 vertices is a 4-regular $(0,2)$-graph with triangles that attains $N_\square = 12 = 1.5 N$ but is penalized at $O(\tau^3)$.)* **Part 1 is 100% sound.**

### 2.2 Part 2 (6-Step Elementary Distance-Layer Proof of $|V(C)| \le 16$ — Adversarial Internal-Edge Audit)
We specifically audited every step of Part 2 against the possibility of **internal edges inside $N_2$ or $N_3$** (because Part 2 does **not** assume $C$ is bipartite):
1. **Step 1 ($|N_0| = 1, |N_1| = 4$)**: Triangle-freeness forces $N_1$ to be an independent set, so all $4 \times 3 = 12$ edges leaving $N_1$ away from $v$ enter $N_2$. Airtight.
2. **Step 2 ($|N_2| = 6$)**: Every $u \in N_2$ has $\mathrm{cn}(v, u) \ge 1 \implies \mathrm{cn}(v, u) = 2$, and since $N(v) = N_1$, $\deg_{N_1}(u) = 2$. Double-counting $e(N_1, N_2) = 12 = 2|N_2| \implies |N_2| = 6$. Airtight.
3. **Step 3 ($\deg_{N_2}(x) \ge 3$ for every $x \in N_3$)**: Take $x \in N_3$ with neighbor $u_0 \in N_2$, which has distinct neighbors $w_1, w_2 \in N_1$. Because $N(w_1) \subseteq N_0 \cup N_2$ (no neighbors in $N_3$ or beyond) and $N(x) \subseteq N_2 \cup N_3 \cup N_4$ (no neighbors in $N_0 \cup N_1$), their intersection satisfies $N(w_1) \cap N(x) \subseteq N_2$ **unconditionally, regardless of any internal edges inside $N_2$ or $N_3$**. Thus $\mathrm{cn}(w_1, x) = 2$ forces a second common neighbor $u_1 \in N_2 \setminus \{u_0\}$, and symmetrically $u_2 \in N_2 \setminus \{u_0\}$. Distinctness $u_1 \ne u_2$ holds because $w_1, w_2 \in N_1$ and $x \in N_3$ are three distinct vertices (disjoint geodesic layers), so $u_1 = u_2$ would yield $\mathrm{cn}(u_0, u_1) \ge 3$. **Step 3 is 100% airtight even with arbitrary $N_2/N_3$ internal edges.**
4. **Step 4 ($|N_3| \le 4$)**: Every $u \in N_2$ satisfies $\deg_{N_3}(u) = 4 - 2 - \deg_{N_2}(u) \le 2$; any internal edge in $N_2$ only tightens the upper bound. Hence $3|N_3| \le e(N_2, N_3) \le 2|N_2| = 12 \implies |N_3| \le 4$. Airtight.
5. **Step 5 ($|N_4| \le 1$ and $N_r = \emptyset$ for $r \ge 5$)**: Every $x \in N_3$ satisfies $\deg_{N_4}(x) = 4 - \deg_{N_2}(x) - \deg_{N_3}(x) \le 1$; any internal edge in $N_3$ only tightens $e(N_3, N_4) \le |N_3| \le 4$. If $N_4 = \emptyset$, trivially $|N_4| = 0 \le 1$ and $N_r = \emptyset$ for $r \ge 5$. If $y \in N_4$ with neighbor $x_0 \in N_3$, Step 3 yields three distinct neighbors $u_0, u_1, u_2 \in N_2$ of $x_0$. For each $j \in \{0, 1, 2\}$, $N(u_j) \subseteq N_1 \cup N_2 \cup N_3$ and $N(y) \subseteq N_3 \cup N_4 \cup N_5$, so $N(u_j) \cap N(y) \subseteq N_3$ **unconditionally, regardless of any internal edges inside $N_3$**. Hence $\mathrm{cn}(u_j, y) = 2$ yields $x_j' \in N_3 \setminus \{x_0\}$; $x_a' \ne x_b'$ for $a \ne b$ because $u_a, u_b \in N_2$ and $y \in N_4$ are three distinct vertices (disjoint layers), so $x_a' = x_b'$ would yield $\mathrm{cn}(x_0, x_a') \ge 3$. Thus $\deg_{N_3}(y) = 4$, leaving $0$ edges from $N_4$ to $N_5$ ($N_r = \emptyset$ for all $r \ge 5$) and forcing $4|N_4| = e(N_3, N_4) \le |N_3| \le 4 \implies |N_4| \le 1$. **Step 5 is 100% airtight.**
6. **Step 6**: $|V(C)| = \sum_{r=0}^4 |N_r| \le 1 + 4 + 6 + 4 + 1 = 16$. **Part 2 is completely rigorous.**

**Independent Bonus Classification (Exact Backtracking Verification)**: We further proved that in any connected triangle-free $4$-regular $(0,2)$-graph: (i) the $6$ vertices of $N_2$ must map bijectively to the $\binom{4}{2} = 6$ pairs of $N_1$ (else two vertices in $N_1$ share $\ge 3$ neighbors); (ii) $N_2$ must be strictly independent (if $u=\{1,2\} \sim u'=\{3,4\}$ in $N_2$, then $u$ and $3 \in N_1$ share $u'$, but $u$ cannot connect to any other neighbor of $3$ without violating distance or creating a triangle, forcing $\mathrm{cn}(u, 3) = 1$, contradiction); hence $e(N_2, N_3) = 12$ exactly and $|N_3| \in \{3, 4\}$. Exhaustive backtracking over all valid $N_2$-neighborhoods confirms **zero** solutions at $|V| = 15$ (no internal matching in $N_3$ works), **one** unique isomorphism class at $|V| = 14$ (**Heawood complement** $K_{7,7} \setminus \text{Heawood}$), and **one** unique isomorphism class at $|V| = 16$ (**$4$-cube $Q_4$**). Thus $Q_4$ and the Heawood complement are not merely examples — they are the **exhaustive list** of connected triangle-free $4$-regular $(0,2)$-graphs (consistent with Mulder 1979).

### 2.3 Part 3: Expressibility, $O(\tau^4) / O(\tau^5) / O(\tau^6)$ Exact Splitting & Scope Boundary
- **Frobenius expressibility $N = 14a + 16b$**: Dividing by $\gcd(14, 16) = 2$ gives $\{7, 8\}$, whose Frobenius number is $7 \cdot 8 - 7 - 8 = 41$. Thus every even $N \ge 2 \cdot 42 = 84$, plus $\{14, 16, 28, 30, 32, 42, 44, 46, 48, \dots\}$, is expressible as $14a + 16b$ ($a, b \in \mathbb{Z}_{\ge 0}$). Exact.
- **Exact $2^N$ verification & $O(\tau^6)$ tie-breaking between $Q_4$ and Heawood complement**:
  Both $Q_4$ and $K_{7,7} \setminus \text{Heawood}$ (independently constructed via `nx.heawood_graph()` and verified `nx.is_isomorphic == True` to `test_exp026.py`'s layer construction) are **bipartite** ($N_\triangle = N_5 = 0$) and attain $N_\square / N = 1.5000$, so they are **tied at both $O(\tau^4)$ and $O(\tau^5)$**. In any triangle-free graph, the sole $6$-edge even-degree subgraph is $C_6$, so they **split strictly at $O(\tau^6)$** via simple $6$-cycles:

| Graph | $N$ | $M$ | Bipartite | $\mathrm{cn}$ set | $N_\square / N$ | $N_5 / N$ | $N_6 / N$ | Exact $f_{\mathrm{ex}}$ ($J = -0.25$) | $q \cdot f_{\mathrm{ex}}$ ($q = 384$) |
|---|---:|---:|:---:|---|---:|---:|---:|---:|---:|
| **Heawood Comp** ($K_{7,7}\setminus\text{Heawood}$) | `14` | `28` | Yes | `{0, 2}` | **`1.5000`** | `0.0000` | **`12.0000`** | **`0.00828888`** | **`3.1829` nats/v** |
| **$4$-Hypercube $Q_4$** | `16` | `32` | Yes | `{0, 2}` | **`1.5000`** | `0.0000` | `8.0000` | `0.00757265` | `2.9079` nats/v |
| **Flat Torus $6\times 6$** ($C_6 \square C_6$) | `36` | `72` | Yes | `{0, 1, 2}` | `1.0000` | `0.0000` | `2.3333` | — | — |
| **Biclique $K_{4,4}$** (violates $\mathrm{cn}\le 2$) | `8` | `16` | Yes | `{0, 4}` | `4.5000` | `0.0000` | `12.0000` | `0.01785202` | `6.8552` nats/v |

  Exact $2^N$ Ising free-energy evaluation across $|J| \in \{0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.50, 1.00\}$ confirms that **the 14-vertex Heawood complement strictly beats $Q_4$ per vertex at every coupling** ($\Delta f_{\mathrm{ex}} = +3.86\times 10^{-6}$ at $|J|=0.10$, $+7.16\times 10^{-4}$ = **$+0.2750$ nats/v at $q = 384, |J| = 0.25$**, and $+6.19\times 10^{-3}$ at $|J|=1.00$).
- **Lineage & Scope Boundary**: `cn2_hypercube_fragmentation.md` directly extends `mathematics/proofs/bits_count_squares.md` (Session 36, which assumed hard bipartition and took $J \to 0, M t^4 \to \beta$) by dropping hard bipartition, proving $|V(C)| \le 16$ without assuming independent geodesic layers, adding Frobenius expressibility, and closing the three-tier antiferromagnetic no-go hierarchy. As with Propositions 1 & 2, Part 3 characterizes the **individual-graph MAP maximizer / $q = \Omega(\ln N)$ equilibrium**, not fixed-$q$ canonical sampling as $N \to \infty$ (directly illustrated by `EXP-026`'s `N=32` vs `N=48` transition).

**Binding Proof Verdict**: **ACCEPT `[DERIVED]`** (`proved_theorems: 9 -> 10`), subject to documenting the $O(\tau^6)$ Heawood-complement tie-breaker ($12.0$ vs $8.0$ $6$-cycles/vertex), its lineage from `bits_count_squares.md` / Mulder (1979), and the $q = \Omega(\ln N)$ scope boundary.

---

## 3. Pre-Registration, Detailed-Balance & Code Audit

1. **Git Pre-Registration Chronology (Golden Library Rule #1) — PASS**:
   - `f226279` (`2026-12-27 14:22:29 UTC`): Froze `experiments/EXP-026/SPECIFICATION.md` (`74` lines) and `mathematics/proofs/cn2_hypercube_fragmentation.md` (`70` lines) strictly before any code or data. `git diff f226279..HEAD` on both files is empty (zero post-freeze edits).
   - `73a5eef` (`14:26:03 UTC`): Committed `experiments/EXP-026/run_exp026.py`, `tests/test_exp026.py`, `reports/verification/check_026.py`, `src/emergence/visualize_exp026.py`, and `assets/render_exp026_movie.py`.
   - `555c686` (`14:31:39 UTC`): Parallelized independent seed jobs across 8 workers via `ProcessPoolExecutor` while preserving bit-identical per-job `SeedSequence([26026, 51])` child streams.
   - `results/EXP-026/*`: Generated at `14:35:33`, strictly after `555c686`.
   - **Budget Check**: Output size **`0.94 MB << 20 MB`** (PASS). Wall-clock runtime **`232.51 s` vs. `180 s` soft budget** in `SPECIFICATION.md` Section 4 (**`+52.51 s` / `+29.2%` overrun — flagged transparently**; non-fatal because all hyperparameters, sweep counts, and gates remained strictly untouched).
   - **Language Hygiene**: `0` Cyrillic characters across all `7` EXP-026 proof, specification, code, test, verifier, and visualization files.

2. **Exact Detailed-Balance Audit of the 3-Move Rao-Blackwellized Block-Gibbs Sampler — PASS**:
   Target joint Boltzmann distribution at $\beta = 1.0$: $\pi(S, A) \propto \exp(-H(S, A))$ with $\mu = q \ln \cosh(|J|)$.
   - **Move 1 (Heat-Bath Spin Sweep, lines 469–483)**: Draws $S_i^{(\alpha)} \sim \pi(S_i^{(\alpha)} \mid S_{-i}^{(\alpha)}, A)$ via $p_+ = (1 + e^{-2Jh_i^{(\alpha)}})^{-1}$. Exact full-conditional Gibbs update; leaves $\pi(S, A)$ strictly invariant.
   - **Move 2 (4-State Single-Edge Block-Gibbs Toggle, lines 486–533)**:
     - Proposes an unordered pair $\{i, j\}$ uniformly with exact probability $1/\binom{N}{2}$ (symmetric).
     - Exact marginalized conditional ratio over $S_B = \{(S_i^{(\alpha)}, S_j^{(\alpha)})\}_{\alpha=1}^q$ satisfies $z_\alpha(A_{ij}=1)/z_\alpha(A_{ij}=0) = \cosh(J)\big(1 + \tanh(J)\tanh(J h_i^{(\alpha)})\tanh(J h_j^{(\alpha)})\big)$, where $\cosh(J) = \cosh(|J|)$ cancels $\mu = q \ln \cosh(|J|)$ identically. Thus `log_alpha = log_spin - d_deg - d_cn` equals $\ln[\pi(A' \mid S_{-B})/\pi(A \mid S_{-B})]$ exactly.
     - **Pointwise detailed balance with keep-spins-on-reject**: Because $\alpha(A \to A') = \min(1, \pi(A'\mid S_{-B})/\pi(A\mid S_{-B}))$ is independent of $S_B$, resampling $S'_B \sim \pi(S_B \mid A', S_{-B})$ on accept and keeping $(A, S_B)$ unchanged on reject satisfies
       $$\pi(S_B, A \mid S_{-B})\,\alpha(A \to A')\,\pi(S'_B \mid A', S_{-B}) = \min\big(\pi(A\mid S_{-B}), \pi(A'\mid S_{-B})\big)\,\pi(S_B\mid A, S_{-B})\,\pi(S'_B\mid A', S_{-B}),$$
       which is strictly symmetric under $(S_B, A) \leftrightarrow (S'_B, A')$!
   - **Move 3 (16-State 2-Edge Block-Gibbs Switch, lines 536–609)**:
     - Picks ordered distinct edges $(e_1, e_2)$ uniformly from $M(M-1)$ pairs and flips orientation of $e_2$ with probability $1/2$. For any valid switch $\{u,v\},\{x,y\} \to \{u,x\},\{v,y\}$ on $4$ distinct vertices, exactly $2$ of the $2 M(M-1)$ draws realize $A \to A'$ (either order of $(e_1, e_2)$, each with one unique orientation bit), giving symmetric proposal probability $q(A \to A') = \frac{1}{M(M-1)} = \frac{1}{2\binom{M}{2}} = q(A' \to A)$ because $M$ is conserved.
     - `_block_gibbs_switch_logratio` sums over all $16$ spin states of $B = \{u,v,x,y\}$, correctly retaining intact cross-edges `A[u, y]` and `A[v, x]` inside `base`. Degrees and $M$ are unchanged ($\Delta H_{\mathrm{deg}} = \Delta(\mu M) = 0$), and $\Delta H_{\mathrm{cn}}$ is computed by exact telescoping sequential apply (`d1+d2+d3+d4`) with exact reverse undo on reject. Resampling $(S_u,S_v,S_x,S_y)$ from the exact 16-state conditional on accept and keeping spins on reject satisfies strict pointwise detailed balance by the same collapsed-MH proof.
   - **Zero Imposed Constraints**: Verified zero hard degree-4 constraint (empirically confirmed by `deg = 5` $K_6$ cliques in `ferro_q384`), zero hard bipartition constraint, zero explicit square counting in $H$, and zero spatial coordinates (`emergence.layout3d` is used solely inside `_snap` for rendering).
   - **Test Suite Verification**: `pytest -q -p no:cacheprovider tests/test_exp026.py` passes **`3/3` tests in `8.56 s`** (brute-force 4-state/16-state parity `< 1e-11`, exact $N=4$ all-$64$-graphs Boltzmann stationary distribution within `< 0.04`, Theorem 3 check), and `reports/verification/check_026.py` passes with `max_raw_diff=0.000e+00, max_reagg=0.000e+00, mismatches=0`.

---

## 4. Independent Zero-Import Raw-Data, Gate & Movie Verification

A standalone script (`0` imports from `run_exp026.py` or `check_026.py`) verified `final_graphs.npz` (`128` arrays), `runs.csv` (`64` rows), `summary.json`, and `coevolving_movie_data.json`:

1. **Raw Graph Arrays (`64/64` runs)**: Symmetry, zero diagonal, binary $A$, $S_{16} \in \{-1, +1\}$: **`64/64` PASS**. All `64 x 9 = 576` integer/string checks (`n_edges`, `triangles`, `squares`, `odd_cycle_free`, `n_components`, `max_comp_size`, `cn_excess_pairs`, `diam_lcc`, `comp_sizes`): **`0` mismatches**. All floating-point fields (`mean_deg`, `frac_deg4`, `triangles_per_n`, `squares_per_n`, `lcc_frac`, `frac_cn_in_02`, `mean_dist_lcc`) and `summary.json` cell re-aggregations: **`max |err| = 0.000e+00`**.
2. **Independent `10,000`-Resample Bootstrap Gate Check (`3/5` PASS — Exact Match to `summary.json`)**:
   - **`H073a_g1_ferro_k5_collapse`: PASS** (`N=32`: `tri/N=1.9258 [1.6953, 2.1836]` vs null `hi=0.2305`, `bip=0/8`, `lcc=0.2812 [0.2227, 0.3359]`, `deg=4.1172`; `N=48`: `tri/N=1.6823 [1.6120, 1.7448]` vs null `hi=0.1354`, `bip=0/8`, `lcc=0.3281 [0.2865, 0.3620]`, `deg=4.0052`).
   - **`H073b_g2_antiferro_triangle_free`: PASS** (`N=32` & `N=48`: `af_tri=0.0000`, `af_bip=8/8` vs `ferro=0/8` and `null=0/8`).
   - **`H073b_g3_antiferro_k44_collapse`: PASS** (`N=32`: `sq/N=4.5000 [4.5000, 4.5000]` = `16.46×` null, `lcc=0.2500`, `deg=4.000`; `N=48`: `sq/N=4.2500 [3.9219, 4.5000]` = `16.82×` null, `lcc=0.1927 [0.1667, 0.2292]`, `deg=4.000`).
   - **`H073c_g4_spin_induced_square_condensation`: FAIL** (passes `N=32` cleanly: `tri=0`, `cn_ex=0`, `sq/N=1.3203 [1.2812, 1.3633]` = `4.83×` null `[0.2070, 0.3477]`, strictly below `af_lo=4.5000`; **fails `N=48`**: `sq/N=0.5859 [0.5286, 0.6380]` < `1.00` floor and `2.32×` < `3.0×` null ratio).
   - **`H073c_g5_theorem3_island_fragmentation`: FAIL** (`N=48`: `cn2_lcc = 1.0000 [1.0000, 1.0000]` vs `<= 0.65`, `bip = 0/8`, `dist_ratio_vs_bipartite_rewired = NaN`).
   - Confirmed exact hypothesis verdicts: **`H073a: OBSERVED`**, **`H073b: OBSERVED`**, **`H073c: REFUTED`**.
3. **Movie Bit-Verification (`coevolving_movie_data.json` vs `final_graphs.npz`, `N = 32, seed = 0`) — PASS**:
   - All `3` arms (`ferro_q384`, `antiferro_q384`, `antiferro_q384_cn2`) have `9` frames ending at `stage = eq4` (`sweep = 2400`) with **`bit_exact = True`** on all edges (`70`, `64`, `64` edges respectively).

---

## 5. Exact Component Isomorphism Census & Physical Diagnosis

### 5.1 Complete `nx.is_isomorphic` Component Classification Across All Spin-Coupled Runs

| Arm (`N`) | Total Comps | Exact Target Islands | Other Components & Structural Diagnosis |
|---|---:|---|---|
| `ferro_q384` (`32`) | `43` | **`31` exact $K_5$**, **`5` exact $K_6$** | `s0, s6`: pure `2*K_6 + 4*K_5`; `s1, s7`: `5*K_5 +` exact $\overline{C_7}$ (`n=7`, 4-reg, `7` tri); `s2..s5`: `2–4*K_5` (+ `1*K_6` in `s2`) + `5` bridged near-clique chains (`n=11, 12`, `edge_conn=2`). |
| `ferro_q384` (`48`) | `56` | **`45` exact $K_5$**, `0` $K_6$ | `11` bridged near-clique remainders (`n=11, 13, 17, 18`; `48 mod 5 = 3` prevents pure $K_5$ tiling; only `s6` retains 2 `deg=5` vertices). |
| `antiferro_q384` (`32`) | `32` | **`32/32` (`100%`) exact $K_{4,4}$** | Zero defects across all `8/8` seeds (`4*K_{4,4}` every run; `sw_acc_final = 0.000`). |
| `antiferro_q384` (`48`) | `46` | **`41/46` (`89.1%`) exact $K_{4,4}$** | `6/8` seeds pure `6*K_{4,4}`; `s1` (`2*K_{4,4} + 2*(K_{5,5}\setminus M) + n12`) & `s6` (`3*K_{4,4} + 1*(K_{5,5}\setminus M) + n14`) contain **`3` exact crown graphs $K_{5,5}\setminus M$** (all bipartite). |
| `antiferro_q384_cn2` (`32`) | `16` | **`4` exact Heawood Comp (`14`)**, **`2` exact $Q_4$ (`16`)**, **`3` 1-switch from $Q_4$ (`16`)** | **`8/8` fragmented into 2 bipartite components (`tri=0, cn_ex=0`)**: `s0, s2, s4, s6` formed exact `HeawoodComp(14)` + `18`-vertex remainder (`sq=19–20`); `s1, s3` formed exact `Q_4` + near-$Q_4$ (`sq=20, 22`); `s5, s7` formed pairs of near-$Q_4$ (`sq=20–22`, with both `s7` components and `s3 comp#0` literally **one single 2-edge switch** from exact $Q_4$). |
| `antiferro_q384_cn2` (`48`) | `8` | `0` $Q_4$, `0` Heawood Comp | **`8/8` single connected non-bipartite graphs `[48]`** (`tri=0, cn_ex=0`, `sq=22..33`, `c5=0..9` (mean `5.25`; `s4` has `c5=0` but `c7=37`), `c6=91..161`, `c7=37..109`). |

### 5.2 Why `ferro_q384` (`N = 32`) Formed `[6, 6, 5, 5, 5, 5]` in `s0, s6`
Although per-vertex $q(f_{\mathrm{ex}}(K_6) - f_{\mathrm{ex}}(K_5)) = 13.874 < \lambda = 16.0$ (so $K_5$ beats $K_6$ whenever $5 \mid N$), $32 \equiv 2 \pmod 5$ cannot be tiled by $K_5$. The best $4$-regular partition is `5*K_5 + \overline{C_7}` (`s1, s7`), whose total effective log-weight above $\mu M$ is $25 \times 14.9709 + 67.5294 = \mathbf{441.80}$ nats. Converting `1*K_5 + \overline{C_7}` (12 vertices, `142.38` nats) into `2*K_6` (12 vertices, `346.14` nats spin free energy minus $12 \times 16.0 = 192.00$ nats degree penalty $= 154.14$ nats) yields **`453.56` nats — a net `+11.76`-nat equilibrium advantage** for `2*K_6 + 4*K_5`! This both explains `s0, s6` (`mean_deg = 4.375`) and provides direct empirical proof that degrees are genuinely soft.

### 5.3 Why `antiferro_q384_cn2` Fragmented at `N = 32` (`8/8`) Yet Stayed Connected Fluid at `N = 48` (`8/8`)
Combining Bender–Canfield asymptotics for $|\mathcal{G}_{N, 4}|$, Monte Carlo $\ln P(\mathrm{cn}\le 2 \mid G \in \mathcal{G}_{N,4})/N$ (`-0.0217` at `N=32`, `-0.0097` at `N=48` from `2,000` random 4-regular graphs), exact automorphism orders ($|\mathrm{Aut}(Q_4)| = 384$, $|\mathrm{Aut}(K_{4,4})| = 1152$), and exact $2^N$ spin free-energy excess $q \cdot f_{\mathrm{ex}}$ at $q = 384, |J| = 0.25$:

| System | Target Phase | $\Delta S_{\text{rand}\to\text{target}} / N$ (nats/v) | $\mathrm{cn}\le 2$-Adjusted $\Delta S / N$ | Exact $q \cdot f_{\mathrm{ex}}$ (nats/v) | Net Margin vs Tree Baseline (nats/v) | $q^*$ (Tree Baseline) | Observed Outcome |
|---|---|---:|---:|---:|---:|---:|---|
| `N = 32` | `2*Q_4` | `2.2645` | `2.2428` | `2.9079` | **`+0.6651`** (`+21.3` nats) | `296` | **`8/8` fragmented** (`sw_acc=0.011`) |
| `N = 48` | `3*Q_4` | `2.7446` | `2.7349` | `2.9079` | **`+0.1730`** (`+8.3` nats) | `361` | **`0/8` fragmented** (`sw_acc=0.092`) |
| `N = 32` | `4*K_{4,4}` | `2.8514` | n/a | `6.8552` | **`+4.0038`** (`+128.1` nats) | `160` | **`8/8` pure `4*K_{4,4}`** (`sw_acc=0.000`) |
| `N = 48` | `6*K_{4,4}` | `3.3535` | n/a | `6.8552` | **`+3.5016`** (`+168.1` nats) | `188` | **`8/8` fragmented** (`41/46` $K_{4,4}$) |

Two interlocked effects explain `antiferro_q384_cn2` at `N = 48`:
1. **Thermodynamic Phase Boundary Crossing**: Between `N = 32` and `N = 48`, the $O(\ln N)$ combinatorial entropy cost of island condensation jumps by $+0.492$ nats/v (`2.243 -> 2.735` nats/v), shrinking $Q_4$'s raw margin above a tree-like random graph to a razor-thin `+0.173` nats/v ($q^* = 361 \approx 384$). Crucially, the **empirical connected `N = 48` correlated fluid** (`sq/N = 0.586, c5/N = 0.109, c6/N = 2.448`) already harvests **$q \cdot f_{\mathrm{ex}}^{\mathrm{fluid}} \approx 0.976$ nats/v** from short even cycles while retaining almost all of its graph entropy! Relative to this correlated fluid, `3*Q_4` gains only $\Delta(q f_{\mathrm{ex}}) \approx 2.908 - 0.976 = \mathbf{1.932}$ nats/v — insufficient to pay the remaining crystallization entropy cost ($\sim 2.2\text{--}2.5$ nats/v).
2. **Active Liquid Mixing (Not Kinetic Freezing)**: `switch_acc_rate_final = 0.0917` (`~15,000` accepted 2-edge switches per run in the final 350 sweeps, `8×` higher than `N = 32`'s `0.0115` and `80×` higher than `antiferro_q384`'s `0.0012`) confirms that `N = 48` is actively mixing inside the connected correlated-fluid phase rather than kinetically frozen.
3. **Why `N = 32` Frequently Formed `[18, 14]` Instead of `[16, 16]`**: Because the 14-vertex Heawood complement carries a $+0.2750$ nats/v higher spin free-energy density than $Q_4$ (`3.1829` vs `2.9079` nats/v via $N_6/N = 12$ vs $8$), it nucleates readily first in `4/8` runs (`s0, s2, s4, s6`), stranding the remaining $32 - 14 = 18$ vertices in a non-$(0,2)$ component (`sq/N = 1.056–1.111`, since Theorem 3 forbids any connected triangle-free 4-regular $(0,2)$-graph on $18 > 16$ vertices).

---

## 6. Binding Evidence Ledger Ruling

1. **Credited Evidence Ledger**: **UNCHANGED at `13/28`** (`Metric 3, Space 2, Locality 2, Time 2, Objects 2, Scale 2, Reality 0`). `SPACE` remains `2/4`, `LOCALITY` remains `2/4`, and `REALITY` remains `0/4`.
2. **Proved Theorems Counter**: **APPROVED to advance `9 -> 10`** (`mathematics/proofs/cn2_hypercube_fragmentation.md` certified `[DERIVED]` with the $O(\tau^6)$ Heawood-complement tie-breaker, lineage from `bits_count_squares.md` / Mulder 1979, and $q = \Omega(\ln N)$ scope boundary).
3. **What `EXP-026` Genuinely Establishes vs. Does Not Establish**:
   - **Genuinely establishes**: (a) Rigorous proof of Theorem 3 (`|V(C)| <= 16` without hard bipartition, `[DERIVED]`); (b) the first dynamic, strictly paramagnetic (`|m| = 0.07–0.25`, zero single-domain freezing), single-rule realization of all three fragmentation tiers — exact $K_5$ cliques (`H073a [OBSERVED]`), `100%` (`32/32`) exact $K_{4,4}$ bicliques (`H073b [OBSERVED]`), and at `N = 32` exact $Q_4$ hypercubes and 14-vertex Heawood complements (`8/8` fragmented) with zero imposed degree-4, bipartition, or square constraints; and (c) quantitative observation of the $q = \Omega(\ln N)$ fluid–island phase boundary between `N = 32` and `N = 48` under $\mathrm{cn} \le 2$ (`H073c [REFUTED]`).
   - **Does NOT establish**: `N = 48` island condensation at `q = 384` (`H073c_g4/g5` failed) or emergent extended connected spatial geometry (`SPACE`, `LOCALITY`, `REALITY` unchanged).
