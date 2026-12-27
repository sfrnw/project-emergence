# Adversarial Audit (Role 6) — EXP-024 (`H072a–c`) & Derived Clique/Biclique Fragmentation Proof

**Reviewer**: Role 6 (Independent Skeptical Reviewer / Adversarial Auditor)  
**Date**: 2026-12-27  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp024-coevolving`)  
**Audited Theory & Specification**:
- `mathematics/proofs/coevolving_spin_graph_fragmentation.md` (frozen at commit `3f62ab0`)
- `experiments/EXP-024/SPECIFICATION.md` (pre-registered at commit `3f62ab0`)

**Audited Code, Tests & Verifier**:
- `experiments/EXP-024/run_exp024.py`, `tests/test_exp024.py`, `reports/verification/check_024.py`, `src/emergence/visualize_exp024.py`, `assets/render_exp024_movie.py` (commits `092a294`, `894f744`, `8fa4916`)

**Audited Outputs**:
- `results/EXP-024/runs.csv` (`96` runs), `results/EXP-024/final_graphs.npz` (`192` arrays), `results/EXP-024/summary.json`, `results/EXP-024/coevolving_movie_data.json`

---

## 1. Executive Summary & Binding Rulings

`EXP-024` satisfies strict Golden Library Rule #1 pre-registration chronology (`3f62ab0 -> 092a294 -> 894f744 -> 8fa4916 -> results/EXP-024/`), uses a fresh disjoint seed stream (`np.random.SeedSequence([24024, 47])`), passes all `4/4` unit tests and standalone raw-array verification with **`0` integer mismatches** and **`max |err| = 1.222e-12`** across all `96` saved final graphs, and matches `coevolving_movie_data.json` bit-for-bit on all three `seed = 0, N = 40` final states.

Our independent audit yields two sharply distinct binding rulings — one **positive** on the mathematical proof (with an essential statistical-mechanics scope boundary) and one **strictly negative** on the empirical hypotheses (preserving `13/28` unchanged):

| Audit Target | Outcome / Status | Binding Role 6 Ruling | Key Verified Evidence & Scope |
|---|---|---|---|
| **Proof: `coevolving_spin_graph_fragmentation.md`** (Propositions 1 & 2) | Every theorem statement, expansion term (`\|F\| <= 4`), wedge-counting inequality, and uniqueness step verified algebraically and via exhaustive exact $2^N$ enumeration | **ACCEPT `[DERIVED]`** (`proved_theorems: 8 -> 9`, with explicit scope boundary & minor prose erratum) | Exhaustive $2^N$ checks over all simple regular graphs at $(N, d_0) \in \{(6,2),(6,3),(6,4),(8,2),(8,3),(8,4)\}$ plus $(10,4)$ and $(12,3)$ confirm unique maximization of $W^{(q)}(G; \beta J)$ by disjoint $K_{d_0+1}$ ($J>0$) and $K_{d_0, d_0}$ ($J<0$) in both temperature limits. **Two required caveats**: (1) minor prose sign slip in Prop. 1 item 1 (`+J/-J` refers to $-H$, not $H$); (2) Section 4's corollary holds for the **maximum-weight individual graph (MAP mode) or $q = \Omega(\ln N)$ equilibrium**, NOT fixed small $q = 4$ canonical Gibbs sampling where combinatorial graph entropy dominates by `86–217` nats. |
| **`H072a` (`ferro_soft_deg`)** | `H072a_g1` **FAIL** (`0/1`) | **`[REFUTED]`** | `lcc_frac = 1.000` (`24/24` connected), `triangles_per_n = 0.1438` (`N=40`) and `0.1016` (`N=64`) vs pre-registered floor `>= 0.80`; `0/24` bipartite, `0.0000` frustrated edges. |
| **`H072b` (`antiferro_soft_deg`)** | `H072b_g2` **PASS** (`24/24`), `H072b_g3` **FAIL** (`1/2`) | **`[REFUTED]`** (with `H072b_g2` strictly **PASSED**) | Spontaneous exact bipartition succeeds cleanly in **`24/24` runs** (`0` triangles, `0.0000` frustrated edges, `nx.is_bipartite == True`, vs `0/24` ferro and `0/24` null). Fails `g3` decisively: `lcc_frac = 1.000` (no fragmentation) and `squares_per_n = 0.6479` (`N=40`) / `0.3789` (`N=64`) vs `>= 2.00` — fully explained by matched-degree random bipartite null (`0.6348` / `0.3975`). |
| **`H072c` (`antiferro_cn2_soft_deg`)** | `H072c_g4` **FAIL**, `H072c_g5` **FAIL** (`0/2`) | **`[REFUTED]`** | Stays `24/24` connected (`lcc_frac = 1.000`) and `24/24` strictly bipartite (`0` triangles, `0.0000` frustration) while suppressing `cn > 2` pairs (`2.83 -> 0.08` at `N=40`, `1.75 -> 0.08` at `N=64`), yet produces **random bipartite expanders** with **zero emergent spatial extension**: `dist_ratio_vs_rewired = 1.0244` (`N=40`) and `1.0299` (`N=64`) vs `>= 1.15`, and **`0.989` / `0.994`** relative to matched-degree **bipartite** random rewires. |
| **Evidence Ledger** (`LOCALITY`, `REALITY`, Total) | `1/5` gates passed (`H072a/b/c REFUTED`) | **UNCHANGED at `13/28`** (`LOCALITY = 2/4`, `REALITY = 0/4`); `proved_theorems` advances **`8 -> 9`** | `EXP-024` genuinely establishes spontaneous exact bipartition without imposed bipartition rules and quantitatively diagnoses why finite-$q$ single-rule co-evolution remains in the connected expander phase, but delivers no spatial geometry and no stage-credit promotion. |

---

## 2. Line-by-Line Mathematical Proof Audit (`coevolving_spin_graph_fragmentation.md`)

### 2.1 Algebraic & Structural Verification

We audited every definition, divisibility condition, asymptotic expansion, combinatorial inequality, and uniqueness argument in `mathematics/proofs/coevolving_spin_graph_fragmentation.md`:

1. **Setup & Parity / Divisibility**:
   - Factoring $q$ independent spin copies gives $W^{(q)}(G; \beta J) = \sum_{S^{(1)},\dots,S^{(q)}} e^{-\beta H^{(q)}(S, G)} = (Z_{\mathrm{Ising}}(G; \beta J))^q$ exactly.
   - For Proposition 1, $(d_0 + 1) \mid N$ implies $N d_0$ is always even (if $d_0$ is odd, $d_0 + 1$ is even so $N$ is even), guaranteeing $\frac{N}{d_0+1} K_{d_0+1} \in \mathcal{G}_{N, d_0}$ for all $d_0 \ge 2$.
   - For Proposition 2, $(2 d_0) \mid N$ implies $N$ is even and $\frac{N}{2 d_0} K_{d_0, d_0} \in \mathcal{G}_{N, d_0}$ exists for all $d_0 \ge 2$ (including $d_0 = 2$, where $K_{2,2} \cong C_4$).

2. **Proposition 1 (Ferromagnetic $J > 0$)**:
   - *Low temperature ($\beta J \to \infty$)*: Ground states are spin-constant on each connected component, giving exact ground-state energy $-J M$, degeneracy $2^{c(G)}$ per copy, and energy gap $\ge 2 J$ (tight for regular graphs with bridges, e.g., $d_0 = 3$). Because $\mathcal{G}_{N, d_0}$ is finite for fixed $(N, d_0)$, the $O(e^{-2\beta J})$ remainder is uniform across $\mathcal{G}_{N, d_0}$. Every connected component of a simple $d_0$-regular graph has $\ge d_0 + 1$ vertices with unique equality iff it is $K_{d_0 + 1}$, so $c(G) \le N / (d_0 + 1)$ with unique equality iff $G \cong \frac{N}{d_0 + 1} K_{d_0 + 1}$.
   - *Minor prose sign slip (non-fatal)*: Section 2 item 1 states *"every edge contributes $+J$ if its endpoints agree and $-J$ if they disagree. Minimum energy $-J M$ is achieved..."* Under $H^{(q)} = -J \sum S_i S_j$, agreeing edges contribute **$-J$** to $H^{(q)}$ (and $+J$ to $-H^{(q)}$). The immediately following energy $-JM$, gap $\ge 2J$, and formula for $W^{(q)}$ are exact; correcting the prose sign on a future touch is recommended.
   - *High temperature ($\beta J \to 0^+$)*: Exact Van der Waerden expansion with $t = \tanh(\beta J) > 0$. In any simple graph, non-empty even-degree subgraphs $F \subseteq E(G)$ with $|F| \le 4$ must have degree sum $2|F| \in \{2, 4, 6, 8\}$ partitioned into even integers $\ge 2$: none exist for $|F| \in \{1, 2\}$ (no loops or parallel edges); the unique realization for $|F| = 3$ is $(2,2,2) \cong K_3$ ($N_\triangle(G)$); the unique realization for $|F| = 4$ is $(2,2,2,2) \cong C_4$ ($N_\square(G)$). Raising $(1 + N_\triangle t^3 + O(t^4))^q$ yields $1 + q N_\triangle t^3 + O(t^4)$ exactly. Summing local triangle counts over $N$ vertices gives $3 N_\triangle(G) \le N \binom{d_0}{2} \implies N_\triangle(G) \le \frac{N}{3}\binom{d_0}{2} = \frac{N}{d_0+1}\binom{d_0+1}{3}$. Equality forces $N(v)$ to induce $K_{d_0}$ for every $v$, so $\{v\} \cup N(v)$ induces $K_{d_0 + 1}$ with all vertices saturated at degree $d_0$ and zero outgoing edges — uniquely forcing $G \cong \frac{N}{d_0+1} K_{d_0+1}$.

3. **Proposition 2 (Antiferromagnetic $J < 0$)**:
   - *Low temperature ($\beta |J| \to \infty$)*: Energy $-|J| M$ is attained iff every component is 2-colorable (bipartite), yielding exact degeneracy $2^{c(G)}$ per copy; every non-bipartite graph has $\ge 1$ frustrated edge per copy, hence $W^{(q)}(G; -\beta |J|) \le 2^{qN} e^{q\beta |J| M} e^{-2 q \beta |J|}$, exponentially suppressed relative to any bipartite graph. Every connected bipartite simple $d_0$-regular component has $\ge d_0$ vertices on each side ($\ge 2 d_0$ total), with equality iff the component is $K_{d_0, d_0}$. Thus $c(G) \le N / (2 d_0)$ with unique equality iff $G \cong \frac{N}{2 d_0} K_{d_0, d_0}$.
   - *High temperature ($\beta |J| \to 0^+$)*: Setting $t = -\tau$ ($\tau = \tanh(\beta |J|) > 0$) gives $Z_{\mathrm{Ising}}(G; -\beta |J|) = 2^N (\cosh \beta |J|)^M (1 - N_\triangle \tau^3 + N_\square \tau^4 + O(\tau^5))$. Because the leading non-constant power is $\tau^3$, its square enters only at $O(\tau^6)$, so raising to the $q$-th power preserves **exact** coefficients $-q N_\triangle \tau^3 + q N_\square \tau^4 + O(\tau^5)$ with zero cross-term contamination at $O(\tau^4)$!
   - *Wedge-counting bound & uniqueness (verified against non-bipartite triangle-free competitors)*: At $O(\tau^3)$, $N_\triangle(G) = 0$ is uniquely optimal (realized by $\frac{N}{2 d_0} K_{d_0, d_0}$). Among all triangle-free simple $d_0$-regular graphs (without assuming bipartiteness), each of the $N \binom{d_0}{2}$ unordered wedges $\{u, w, v\}$ centered at $w$ has $u \not\sim v$ (by triangle-freeness) and $u$ has $d_0 - 1$ neighbors other than $w$, so at most $d_0 - 1$ distinct 4-cycles contain $\{u, w, v\}$. Because each 4-cycle contains $4$ unordered wedges,
     $$N_\square(G) \le \frac{N \binom{d_0}{2} (d_0 - 1)}{4} = \frac{N d_0 (d_0 - 1)^2}{8} = \frac{N}{2 d_0}\binom{d_0}{2}^2.$$
     Equality holds iff $N(u) = N(v)$ for every distance-2 pair $(u, v)$ sharing a neighbor $w$. Picking any edge $\{a, b\}$ in a connected component $C$ gives $N(u) = N(a)$ for all $u \in N(b)$ and $N(v) = N(b)$ for all $v \in N(a)$; triangle-freeness forces $N(a) \cap N(b) = \emptyset$, so $N(a) \sqcup N(b)$ is a closed $K_{d_0, d_0}$ component with zero edges leaving it. Thus no non-bipartite triangle-free graph can tie or beat $\frac{N}{2 d_0} K_{d_0, d_0}$.

### 2.2 Independent Exhaustive Exact $2^N$ Partition-Function Verification

A standalone script enumerated all non-isomorphic simple $d_0$-regular graphs (via the NetworkX Graph Atlas for $N = 6$ and an exact backtracking generator for $N = 8$, plus targeted larger stress tests at $N = 10, 12$) and evaluated the exact $2^N$ Ising partition function $Z_{\mathrm{Ising}}(G; \beta J)$ and $W^{(4)} = Z^4$:

| Exact Test Class | Graphs Checked | Exact $O(t^3), O(\tau^4)$ Check ($\beta\|J\| = 10^{-3}$) | Prop. 1 Maximizer ($J > 0$, $\beta J \in \{0.05, 2.5\}$) | Prop. 2 Maximizer ($J < 0$, $\beta\|J\| \in \{0.05, 2.5\}$) |
|---|---|---|---|---|
| $N=6, d_0=2$ (exhaustive) | All `2` (`2*K3`, `C6`) | Exact (`tri`, `sq` match to `< 1e-3`) | **`2*K3`** unique (`64.498 > 64.482`; `1.308e7 > 6.542e6`) | n/a ($4 \nmid 6$) |
| $N=6, d_0=3$ (exhaustive) | All `2` (`K_{3,3}`, prism) | Exact (`tri`, `sq` match to `< 2e-3`) | n/a ($4 \nmid 6$) | **`K_{3,3}`** unique (`64.727 > 64.709`; `1.182e10 > 1.632e6`) |
| $N=8, d_0=2$ (exhaustive) | All `3` (`2*C4`, `C8`, `C5+C3`) | Exact | n/a ($3 \nmid 8$) | **`2*K_{2,2}`** unique (`W4` ratio `1.000050`, `15.95x`) |
| $N=8, d_0=3$ (exhaustive) | All `6` (`2*K4` + `5` connected incl. `Q3` & non-bipartite tri-free) | Exact | **`2*K4`** unique (`W4` ratio `1.002096`, `16.00x`) | n/a ($6 \nmid 8$) |
| $N=8, d_0=4$ (exhaustive) | All `6` (`K_{4,4}` + `5` non-bipartite competitors) | Exact | n/a ($5 \nmid 8$) | **`K_{4,4}`** unique (`W4` ratio `1.002435`, `2.35e17x`) |
| $N=10, d_0=4$ (stress) | `2*K5` vs `K_{5,5}-M`, `Circ(10;1,2)`, `Circ(10;1,3)` | Exact (`2*K5`: `tri=20`) | **`2*K5`** strictly beats all (`1052.74 > 1051.29`, `2.00x` low-$T$) | n/a ($8 \nmid 10$) |
| $N=12, d_0=3$ (stress) | `3*K4`, `2*K_{3,3}` vs `Prism_6`, non-bipartite tri-free `Mobius_M12`, `Frucht` | Exact (`Mobius_M12`: `tri=0, sq=6`) | **`3*K4`** strictly beats all (`4195.67 > 4190.76`, `2.00x`–`4.00x`) | **`2*K_{3,3}`** strictly beats all (`4189.64 > 4189.32`, `2.00x`–`7.24e3x`) |

### 2.3 Essential Scope Boundary on Section 4 (MAP Mode vs. Fixed-$q$ Canonical Ensemble)

Propositions 1 and 2 rigorously characterize the **maximum-weight individual graph** $G^* = \arg\max_{G \in \mathcal{G}_{N, d_0}} W^{(q)}(G; \beta J)$, which governs the Gibbs ensemble $P(G) \propto W^{(q)}(G; \beta J)$ when $q$ grows fast enough with $N$ to beat graph combinatorial entropy (specifically $q = \Omega(\ln N)$). However, at **fixed small $q$** (such as $q = 4$ in `EXP-024`), the number of labelled connected $d_0$-regular graphs scales as $|\mathcal{G}_{N, d_0}| \sim \exp(\frac{d_0}{2} N \ln N)$, whereas labelled disjoint cliques and bicliques scale only as $\exp(\frac{d_0}{d_0+1} N \ln N)$ and $\exp(\frac{2 d_0 - 1}{2 d_0} N \ln N)$, creating a **super-extensive $\Theta(N \ln N)$ entropy barrier** against an $O(q N)$ spin free-energy gain. Section 4's physical corollary must therefore be read as an individual-graph / large-$q$ ($q = \Omega(\ln N)$) equilibrium obstruction, not a prediction of fixed-$q$ fragmentation at large $N$.

**Binding Proof Verdict**: **ACCEPT `[DERIVED]`** (`proved_theorems: 8 -> 9`), subject to documenting the Section 4 fixed-$q$ vs. $q = \Omega(\ln N)$ scope boundary and noting the minor $+J/-J$ prose sign slip in Proposition 1 item 1.

---

## 3. Pre-Registration Chronology & Code Integrity Audit

1. **Git Pre-Registration Chronology (Golden Library Rule #1) — PASS**:
   - `3f62ab0` (`2026-12-27 14:00:13 UTC`): Froze `experiments/EXP-024/SPECIFICATION.md` (`68` lines) and `mathematics/proofs/coevolving_spin_graph_fragmentation.md` (`55` lines) strictly before any code or data.
   - `092a294` (`14:03:27 UTC`): Committed `experiments/EXP-024/run_exp024.py`, `tests/test_exp024.py`, `reports/verification/check_024.py`, `src/emergence/visualize_exp024.py`, and `assets/render_exp024_movie.py`.
   - `894f744` (`14:04:06 UTC`) & `8fa4916` (`14:04:32 UTC`): Fixed Numba `int64` index cast and `np.uint64` chained PRNG state cast, with regression coverage in `tests/test_exp024.py`.
   - `results/EXP-024/*`: Generated at `14:05:08` (`runtime_seconds = 33.98 s <= 180 s` budget; output size `~156 KB << 15 MB` budget), strictly after `8fa4916`.
   - Minor non-blocking note: `src/emergence/visualize_exp024.py` has unstaged cosmetic legend/y-limit edits in the working tree; no simulation code, specification, or numerical result files were altered.

2. **Detailed Balance, Incremental $\Delta H$/`cn`, PRNG Hygiene & Specification Parity — PASS**:
   - **Exact Detailed Balance**: Spin-flip proposals sample `i` uniformly in $\{0, \dots, N-1\}$ (`_delta_spin = 2 J S[alpha, i] * sum_k A[i, k] S[alpha, k]`); edge-toggle proposals sample an unordered pair `{i, j}` uniformly over all $\binom{N}{2}$ pairs (symmetric involution $A_{ij} \leftrightarrow 1 - A_{ij}$). Composing the spin Metropolis sweep and edge Metropolis sweep leaves $P_\beta(S, A) \propto e^{-\beta H(S, A)}$ strictly invariant at every fixed-$\beta$ stage.
   - **Incremental `dH` and `cn` Correctness**: `_delta_edge` and `_apply_edge_toggle` update only pairs `{i, w}` (where `A[j, w] != 0`) and `{j, w}` (where `A[i, w] != 0`) for `w != i, j`, which are disjoint and exhaustive (toggling $A_{ij}$ leaves $\mathrm{cn}(i, j)$ unchanged since $A_{ii} = A_{jj} = 0$). End-of-run assertions verify zero drift in `cn` and `deg`; `pytest -q -p no:cacheprovider tests/test_exp024.py` passes **`4/4` tests in `3.56s`** (including 500 spin + 500 edge toggles matching brute-force $H$ to `< 1e-12`).
   - **PRNG & Specification Parity**: Fresh disjoint `np.random.SeedSequence([24024, 47])` spawns `98` child streams (`96` runs + bootstrap RNG); inline 64-bit `xorshift64*` has modulo bias $\le 64/2^{64} < 4 \times 10^{-18}$. All parameters (`Q_SPINS=4`, `N_LIST=(40, 64)`, `N_SEEDS=12`, `N_STAGES=20`, `SWEEPS_PER_STAGE=600`, `BETA_MIN=0.25`, `BETA_MAX=2.20`, `BOOT_REPS=2000`, all 4 arm tuples) match `SPECIFICATION.md` verbatim.
   - **Language Hygiene**: `0` Cyrillic characters across all `7` audited EXP-024 specification, proof, code, test, verifier, and visualization files.

---

## 4. Independent Raw-Data Verification (Zero Imports from `run_exp024.py`)

A standalone Python/NumPy/NetworkX verification script independently loaded `results/EXP-024/final_graphs.npz` (`192` arrays), `runs.csv` (`96` rows), `summary.json`, and `coevolving_movie_data.json` with zero imports from `run_exp024.py` or `check_024.py`:

1. **Per-Graph Raw Array Verification (`96/96` graphs)**:
   - Symmetry, zero diagonal, binary `A`, and `S in {-1, +1}`: **`96/96` PASS**.
   - Integer fields (`n_edges`, `triangles` via `nx.triangles`, `squares` via pairwise neighbor intersections $\frac{1}{2}\sum_{u<v}\binom{\mathrm{cn}(u,v)}{2}$, `odd_cycle_free` via `nx.is_bipartite`, `n_components`, `lcc_size`, `diam_lcc`, `cn_excess_pairs`): **`0` mismatches across all `96 x 8 = 768` integer checks**.
   - Floating-point fields: `max |err| = 0.000e+00` on `mean_deg`, `frac_deg4`, `triangles_per_n`, `squares_per_n`, `frustrated_edge_frac`, `lcc_frac`, and `mean_dist_lcc`; `max |err| = 1.222e-12` on `final_energy`. (Independently, `reports/verification/check_024.py` also passed with `max_raw_diff=0.000e+00, max_reagg=0.000e+00, mismatches=0`.)
   - All `summary.json` cell means and bipartite counts match `runs.csv` to `< 1e-12`.

2. **Independent `10,000`-Resample Gate Verification (`1/5` Passed — Exact Match to `summary.json`)**:
   - **`H072a_g1_ferro_clique_collapse`: FAIL** (`N=40`: `tri/N = 0.1438` vs `>= 0.80`, `lcc = 1.000` vs `<= 0.45`; `N=64`: `tri/N = 0.1016`, `lcc = 1.000`; `0/24` bipartite).
   - **`H072b_g2_spontaneous_bipartition`: PASS** (`N=40`: `af_tri = 0.0000`, `af_bip = 12/12`, `f_bip = 0/12`, `null_bip = 0/12`, `af_frust = 0.0000`; `N=64`: `af_tri = 0.0000`, `af_bip = 12/12`, `f_bip = 0/12`, `null_bip = 0/12`, `af_frust = 0.0000`).
   - **`H072b_g3_biclique_condensation`: FAIL** (`N=40`: `af_sq = 0.6479` (`2.802x` null), `af_lcc = 1.000`; `N=64`: `af_sq = 0.3789` (`2.079x` null), `af_lcc = 1.000`; fails both `>= 2.00` / `>= 5x` and `<= 0.55`).
   - **`H072c_g4_connected_spontaneously_bipartite`: FAIL** (`conn_ok = False` at both `N=40, 64` because `antiferro_soft_deg` also stays at `lcc_frac = 1.000`; `bip_ok = True` at both sizes (`12/12`, `tri/N = 0.0000`); `sq_ok` passes CI separation at `N=40` `[ci_hi=0.525 < af_ci_lo=0.602]` and overlaps at `N=64` `[0.372 > 0.335]`, though mean `0.353 < 0.379`).
   - **`H072c_g5_emergent_spatial_extension`: FAIL** (`N=40`: `dist_ratio = 1.0244 [ci_lo=1.017]` vs `>= 1.15`; `N=64`: `dist_ratio = 1.0299 [ci_lo=1.027]` and `cn2_dist_lo = 3.177 < null_dist_hi = 3.181`).
   - Confirmed exact hypothesis verdicts: **`H072a: REFUTED`, `H072b: REFUTED`, `H072c: REFUTED`** (`1/5` gates passed).

3. **Movie Data Bit-Consistency (`coevolving_movie_data.json` vs `final_graphs.npz`) — PASS**:
   - All `3` arms (`ferro_soft_deg`, `antiferro_soft_deg`, `antiferro_cn2_soft_deg`) have `9` frames ending at `stage = s20` (`beta = 2.2`, `sweep = 12000`), with **`edges_bit_exact = True`** (`83`, `83`, `81` edges respectively) and **`spin0_bit_exact = True`** against `A_*_N40_s0` and `S_*_N40_s0` in `final_graphs.npz`, and exact match on `triangles_per_n` and `is_bipartite`.

---

## 5. Forensic Diagnosis: Why `EXP-024` Did Not Fragment AND Produced Zero Spatial Extension

Inspecting combinatorial entropy, acceptance rates, degree histograms, final spin order parameters, and a matched-degree **bipartite** null control cleanly exposes **four quantitative mechanisms**:

| Arm (`N`) | `mean_deg` (`deg=4` / `deg=5` counts) | `e_acc_total` / `e_acc_final` | `s_acc_total` | Min Spin Order Param | `sq/N` (vs Bipartite Null) | `dist_ratio` vs Unconstrained (vs Bipartite Null) |
|---|---|---|---|---|---|---|
| `ferro_soft_deg` (`40`) | `4.1208` (`422` / `58`) | `0.0968` / `0.0048` | `0.2446` | `1.0000` | `0.3208` (n/a) | `1.0008` (n/a) |
| `ferro_soft_deg` (`64`) | `4.1589` (`646` / `122`) | `0.0701` / `0.0045` | `0.2409` | `1.0000` | `0.2109` (n/a) | `1.0016` (n/a) |
| `antiferro_soft_deg` (`40`) | `4.0833` (`440` / `40`) | `0.0915` / `0.0023` | `0.3306` | `1.0000` | `0.6479` (`0.6348`) | `1.0420` (`1.0036`) |
| `antiferro_soft_deg` (`64`) | `4.1016` (`690` / `78`) | `0.0658` / `0.0025` | `0.3273` | `1.0000` | `0.3789` (`0.3975`) | `1.0348` (`0.9967`) |
| `antiferro_cn2_soft_deg` (`40`) | `4.0708` (`446` / `34`) | `0.0892` / `0.0018` | `0.3370` | `1.0000` | `0.4875` (`0.6348`) | `1.0244` (`0.9886`) |
| `antiferro_cn2_soft_deg` (`64`) | `4.1068` (`686` / `82`) | `0.0649` / `0.0021` | `0.3300` | `1.0000` | `0.3529` (`0.3975`) | `1.0299` (`0.9940`) |
| `null_topo_only` (`40`) | `4.0042` (`476` / `3`, `deg=3`: `1`) | `0.1101` / `0.0022` | `1.0000` | `0.0625` | `0.2312` (n/a) | `0.9900` (n/a) |
| `null_topo_only` (`64`) | `4.0078` (`762` / `6`) | `0.0784` / `0.0046` | `1.0000` | `0.0234` | `0.1823` (n/a) | `1.0022` (n/a) |

1. **Equilibrium Combinatorial Graph Entropy Overwhelms $q = 4$ Spin Bias**:
   - Using Bender–Canfield asymptotics for $\mathcal{G}_{N, 4}$ and balanced bipartite 4-regular graphs against exact labelled counts of $\frac{N}{5} K_5$ and $\frac{N}{8} K_{4,4}$:
     - At `N = 40`: `ferro` entropy deficit $\Delta S = 134.1$ nats vs. maximum $T \to 0$ spin-degeneracy gain $q (8 - 1) \ln 2 = 19.4$ nats (deficit **`114.7` nats**; requires **$q^* > 27.6$** even at $T \to 0$, and at $\beta = 0.25..2.20$ the exact Bethe vs. $K_5$ spin free-energy gain is only `+1.30` to `+22.18` nats). For `antiferro` $K_{4,4}$ vs. connected bipartite 4-regular graphs, $\Delta S_{\mathrm{bip}} = 96.7$ nats vs. $q(5 - 1)\ln 2 = 11.1$ nats (deficit **`85.6` nats**; requires **$q^* > 34.9$**).
     - At `N = 64`: deficits widen to **`216.8` nats** ($q^* > 32.4$) for $K_5$ and **`172.3` nats** ($q^* > 39.5$) for $K_{4,4}$.
   - Thus, even under perfect infinite-time equilibrium sampling, $q = 4$ lies deep inside the connected entropy-dominated phase, NOT the fragmented phase of Propositions 1 & 2.

2. **Low-$T$ Global Spin Ordering + Single-Edge Energetic Arrest**:
   - In **`72/72`** spin-coupled runs (`ferro_soft_deg`, `antiferro_soft_deg`, `antiferro_cn2_soft_deg`), every single one of the $q = 4$ spin copies freezes into a **100% globally ordered single domain** (`min_order_param = 1.0000`, `frustrated_edge_frac = 0.0000`, and `12/12` balanced bipartitions $|L - N/2| \le 4$ in every antiferromagnetic cell).
   - Once globally ordered, **every aligned edge has identical spin energy $-q |J| = -2.40$**, making the graph blind to cycle structure at low $T$ (single-domain blindness). Simultaneously, deleting any edge between two degree-4 vertices incurs $\Delta E = 2\lambda + q|J| = 5.0 + 2.4 = +7.4$ ($e^{-\beta \Delta E} \approx 8.5 \times 10^{-8}$ at $\beta = 2.20$), collapsing `edge_acc_rate_final` to `0.0018–0.0048` and kinetically arresting topology reorganization.

3. **Spin Chemical Potential Shifts Degree Distribution Above `4`**:
   - Unlike `null_topo_only` (`mean_deg = 4.004–4.008`, `frac_deg4 = 0.992`), the aligned spin energy $-q |J| M$ acts as a positive edge chemical potential $\mu = q |J| = 2.40$, shifting the soft-degree optimum to $d^* = 4 + \frac{q|J|}{4\lambda} = 4.24$. Adding an aligned edge between two degree-4 vertices costs only $\Delta E = 5.0 - 2.4 = +2.6$ (vs $+7.4$ to delete), producing `100%` of degree defects as `deg = 5` (`mean_deg = 4.07–4.16`, zero `deg = 3` vertices across all `72` spin-coupled runs).

4. **Matched-Degree Bipartite Null Exposes Zero Incipient Bicliques and Zero Spatial Extension**:
   - Generating `120` degree-matched **random bipartite** rewires per size directly from `antiferro_soft_deg` final graphs yields `sq/N = 0.6348` (`N = 40`) and `0.3975` (`N = 64`), matching `antiferro_soft_deg` (`0.6479` and `0.3789`) — proving the `2.08x–2.80x` 4-cycle elevation over `null_topo_only` is a trivial consequence of bipartiteness halving the 2-hop target pool (plus `deg = 5` excess), NOT incipient $K_{4,4}$ condensation.
   - Similarly, random bipartite graphs already have `mean_dist` `1.0362x` (`N = 40`) and `1.0390x` (`N = 64`) larger than unconstrained non-bipartite rewires simply because odd-length shortcuts are absent. Measured against matched-degree **bipartite** rewires, `antiferro_cn2_soft_deg` has distance ratio **`0.989` (`N = 40`) and `0.994` (`N = 64`)** — confirming **zero emergent spatial extension**.

---

## 6. Binding Evidence Ledger Ruling

1. **Credited Evidence Ledger**: **UNCHANGED at `13/28`** (`Metric 3, Space 2, Locality 2, Time 2, Objects 2, Scale 2, Reality 0`). `LOCALITY` remains `2/4` and `REALITY` remains `0/4`.
2. **Proved Theorems Counter**: **APPROVED to advance `8 -> 9`** (`mathematics/proofs/coevolving_spin_graph_fragmentation.md` certified `[DERIVED]` with the Section 4 MAP-mode / $q = \Omega(\ln N)$ scope boundary and Proposition 1 prose sign note).
3. **What `EXP-024` Genuinely Establishes vs. Does Not Establish**:
   - **Genuinely establishes**: (a) Exact asymptotic clique ($K_{d_0+1}$) and biclique ($K_{d_0, d_0}$) maximization theorems for pure co-evolving Ising spin-graph weights $W^{(q)}(G; \beta J)$ on $\mathcal{G}_{N, d_0}$ (`[DERIVED]`); (b) **spontaneous exact bipartition (`48/48` antiferromagnetic runs vs. `0/24` ferro and `0/24` null)** from a single coordinate-free Hamiltonian with zero imposed bipartition, degree-4, or square constraints (`H072b_g2` strictly PASSED); and (c) quantitative identification of the `q = Omega(ln N)` combinatorial-entropy threshold (`q* > 28–40` at `N = 40–64`), single-domain energetic arrest, and bipartite-expander null baseline governing single-rule spin-graph co-evolution.
   - **Does NOT establish**: Empirical clique/biclique fragmentation at `q = 4` (`H072a`, `H072b` refuted), or emergent spatial geometry / non-expander distance growth via local `cn <= 2` congestion (`H072c` refuted).
