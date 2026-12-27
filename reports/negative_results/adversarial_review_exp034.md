# Adversarial Audit (Role 6) — Formal Proof (`ricci_flat_quantization_and_k23_nonmanifolds.md`) & EXP-034 (`H077a`, `H077b`)

**Reviewer**: Role 6 (Independent Skeptical Reviewer / Adversarial Auditor)  
**Date**: 2026-12-27  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp034-pt-wolff-ricci-flat`)  
**Audited Formal Proof & Specification**:
- `mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md` (Propositions 1–3, frozen at commit `debbe6e`)
- `experiments/EXP-034/SPECIFICATION.md` (pre-registered at commit `debbe6e`)
- `experiments/EXP-034/run_exp034.py`, `tests/test_exp034.py`, `reports/verification/check_034.py`, `src/emergence/visualize_exp034.py`, `assets/render_exp034_movie.py` (commit `c027957`)

**Audited Outputs**:
- `results/EXP-034/runs.csv` (`48` runs), `results/EXP-034/final_graphs.npz` (`48` adjacency + spin arrays), `results/EXP-034/summary.json`, `results/EXP-034/pt_wolff_movie_data.json`

---

## 1. Executive Summary & Binding Rulings

1. **Formal Proof Audit (`mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md`) — BINDING VETO (`proved_theorems` REMAINS `11`, NOT `12`)**:
   - **Proposition 1 (Odd-(3,5)-Free 4-Regular Curvature Quantization) & Corollary 1.1 — PASS**: Exhaustively stress-tested across all `32,768` local 8-vertex configurations (`512` bipartite $H_e$ $\times$ `64` internal edge configurations inside $A_u$ and $B_v$, yielding `626` valid odd-(3,5)-free neighborhoods of which `114` contain internal triangles at $u$ or $v$ not containing $e$), plus `191` valid random 14-vertex external-graph instances (`57` with triangles at $u$ or $v$), plus all `2,585` odd-(3,5)-free degree-4 edges across `EXP-034`: **`0` LP counterexamples, `0` Step-4 adjacency failures, `0` dual-potential $\phi$ 1-Lipschitz failures** across every minimum vertex cover.
   - **Proposition 2 (Exact Sublattice Magnetization Conservation Law) — PASS**: Line-by-line algebra ($|E_{++}| - |E_{--}| = \frac{d}{2} M$, $|E_{\mathrm{frust}}| \ge \frac{d}{2}|M|$) and exhaustive 2-edge-switch case analysis over $k \in \{0,1,2,3,4\}$ positive spins confirm every claim with zero gaps.
   - **Proposition 3 ($C_m[2K_1]$ Infinite Ricci-Flat 1D Non-Manifold Family) — VETO ON TWO CONCRETE MATHEMATICAL DEFECTS (+ PROOF COMPLETENESS GAPS)**:
     - **Defect 1 (False Statement in Claims 3 & 4 — Missing Parity Hypothesis `$a, b$ both even`)**: Claims 3 and 4 assert ground-state energy degeneracy $H(S, G) = -2|J|N$ and $T \to 0^+$ labelled Boltzmann dominance $\ge 2^{N/2 - 3}$ for *"any 2D flat square torus $C_a \square C_b$ ($ab = N, a, b \ge 6$)"*. **Explicit counterexample**: $N = 56 = 4 \cdot 14$ ($L = 14$, even $m = 28 \ge 6$), $a = 7 \ge 6, b = 8 \ge 6$ ($ab = 56 = N$, and infinitely many $N = 4L$ with odd $a \ge 7, 4 \mid b$). $C_7 \square C_8$ is exact Ricci-flat ($\kappa_{\mathrm{OR}} \equiv 0$) **but non-bipartite**, so its AF Ising minimum energy is $-2|J|N + 16|J| > -2|J|N$ and its $T \to 0^+$ Boltzmann weight relative to $G_{28}$ is **$0$**, not $\ge 2^{N/2 - 3}$.
     - **Defect 2 (Self-Contradictory Proof Step in Proof Item 2)**: Proof item 2 claims *"any $5$-cycle through $e$ would require a walk of length $3$ from $t-1$ to $t+2$ in $C_m$ not using $t, t+1$ — impossible for $m \ge 6$ since the complementary arc has length $m - 3 \ge 3$"*. This is doubly broken: (i) a length-$3$ walk from $t-1$ to $t+2$ closes a **$6$-cycle**, not a $5$-cycle (and at $m = 6$, the complementary arc literally has length $3$, contradicting "impossible since $m - 3 \ge 3$"); (ii) a $5$-cycle through $e$ need not enter $t-1$ and $t+2$ at all. The clean proof uses the graph homomorphism $\pi: C_m[2K_1] \to C_m$, $(t, i) \mapsto t$, which maps any odd cycle of length $k \in \{3, 5\}$ to a closed odd walk of length $k$ in $C_m$ (impossible for $m \ge 6$).
     - **Minor Completeness Gaps**: Proof items 3–4 state without proof `bal_cut = 8`, `Reeb 1-width = 4` for $L \ge 4$, `d_s -> 1`, the factor-of-2 Néel spin-degeneracy cancellation in the labelled $(S, G)$ Boltzmann ratio, and $|\mathrm{Aut}(C_a \square C_b)| \le 8N$ for $a, b \ge 5$ (all numerically verified true once $a, b$ are even). Patching these in a follow-up commit will allow clean re-certification to `[DERIVED]` (`11 -> 12`).
2. **Pre-Registration, Code Exactness & Zero-Import Raw-Data Verification (`EXP-034`) — PASS**:
   - Strictly obeys Golden Library Rule #1 (`debbe6e` `20:16:08 UTC` $\to$ `c027957` `20:19:51 UTC` $\to$ `results/EXP-034/*` `20:22:15 UTC`, `0` uncommitted code diffs), disjoint seed stream `[34034, 67]`, budgets satisfied (**`141.64 s <= 240 s`**; **`161,326 bytes = 0.1539 MB <= 15 MB`**), and **`0` Cyrillic characters**.
   - Exact detailed balance of `_wolff_af_step_numba` on arbitrary non-bipartite frustrated graphs and `run_pt_ladder` alternating even/odd Metropolis swaps `(betas[r] - betas[r+1]) * (H_r - H_p)` with unbiased coldest-replica readout (`r = 0`) are analytically verified.
   - `pytest -q -p no:cacheprovider tests/test_exp034.py` passes **`4/4` in `11.97 s`**; `reports/verification/check_034.py` passes (`mismatches = 0`); full **100% zero-import SciPy HiGHS LP audit across all `48/48` saved graphs (`4,041` edges)** yields **`0` integer/boolean mismatches** and **`max |diff| = 2.842e-14`** (`final_energy`), with `3/3` movie final frames (`N = 48, s0`) bit-exact against `final_graphs.npz`.
3. **Pre-Registered Gate Outcomes — `0/2` PASS (`H077a [REFUTED]`, `H077b [REFUTED]`)**:
   - Independent `10,000`-resample bootstrap confirms `summary.json` verbatim.
   - **Forensic Diagnosis #1 (Why SA beat PT-Wolff at equal `180,000` steps)**: Instrumenting the exact `R = 10` geometric ladder (`T = 0.12 .. 7.50`) reveals **`Hot -> Cold round trips = 0`** across all tested ladders (`pt_wolff_af_ricci` at `N = 36, 48` and `pt_wolff_balanced` at `N = 48`). Geometric spacing wastes `5` replicas (`r = 0..4`) inside the frozen low-$C_v$ phase (`move_acc <= 1.2%`) while spanning the massive degree/spin-ordering heat-capacity cliff (`T in [1.19, 7.50]`) with only `4` wide gaps (`dBeta * d<H> = -10.8` to `-22.3`, crushing adjacent swap rates to **`1.0%–3.7%`**). Cold replicas were thermally decoupled from hot mixing while receiving **`10x` fewer MC steps per replica (`18,000` vs SA's `180,000`)**.
   - **Forensic Diagnosis #2 ($K_{2,3}$ Local-Minimum Traps & Gate Calibration Finding)**:
     - Top `93%–94.4%` flat bipartite runs (`sa_af_ricci_ctrl N = 36 s3`, `pt_wolff_balanced N = 36 s0`) are **strict 1-switch local minima (`0` downhill bipartite 2-edge switches!)** locked around `4–6` $K_{2,3}$ motifs (`+0.25` 4-square cores cushioned by `12–20` exact-flat `3`-square edges).
     - Across bipartite runs, $K_{2,3}$ branching correlates **positively** with `dist_ratio_bip_3c` (`r = +0.643` at `N = 36`, `+0.774` at `N = 48`, because $K_{2,3}$ doubling elongates graphs toward 1D $C_{2L}[2K_1]$ with `r_bip = 1.71–2.05`) while **strongly suppressing 2D spectral dimension `d_s_loc_15`** (`r = -0.472` at `N = 36`, **`-0.840`** at `N = 48`). Meanwhile, `pt_wolff_balanced N = 36` (`r_bip = 1.099`) actually sits within `1.8%` of the **ideal flat torus $C_6 \square C_6$ (`r_bip = 1.120 < 1.15`!)** — uncovering that `H077b`'s `N = 36` `r_bip >= 1.15` sub-threshold was unsatisfiable even by a perfect $C_6 \square C_6$ torus; at `N = 48`, `r_bip = 1.129` falls short of $C_6 \square C_8$ (`1.189`) due to `17–20` residual `-0.25 / -0.50` shortcut edges per graph left by the decoupled PT ladder.

| Audit Target | Gate / Check Outcome | Binding Role 6 Ruling | Key Verified Evidence |
|---|---|---|---|
| **Formal Proof (`ricci_flat_quantization_and_k23_nonmanifolds.md`)** | Prop 1–2 **PASS**; Prop 3 **FAIL** (2 math defects) | **VETO (`proved_theorems: 11` unchanged)** | Prop 1 verified on `32,768` configs (`0` failures); Prop 3 Claims 3–4 fail on non-bipartite $C_7 \square C_8$ ($N = 56$) & Proof item 2 has self-contradictory length-$3$ walk argument. |
| **Pre-Registration, Code & Raw Data (`EXP-034`)** | `debbe6e -> c027957 -> data`; `4/4` tests; `48/48` HiGHS LP (`4,041` edges) | **PASS** | `141.64 s <= 240 s`, `0.1539 MB <= 15 MB`, `0` Cyrillic, `0` integer mismatches, `max |diff| = 2.842e-14`, `3/3` movie final frames bit-exact. |
| **`H077a`** (PT + AF Wolff vs matched-compute SA) | `H077a_g1` **FAIL** (`N = 36` & `N = 48`) | **`[REFUTED]`** | Breaks `|M| = 2` (`11/12` `|M| = 0`), but `1/6` & `0/6` bip (vs SA `5/6` & `1/6`), worse $H$ (`-146.9 / -180.4` vs `-156.4 / -186.0`), `rms = 0.091 / 0.117 > 0.085`, `0` PT round trips. |
| **`H077b`** (Balanced $\gamma/|J| = 4$ PT + AF Wolff 2D extension) | `H077b_g2` **FAIL** (`N = 36` & `N = 48`) | **`[REFUTED]`** | Passes `11/12` bip, `12/12` 4-conn, `min_bal = 10`, `flat = 83.6% / 69.0%`, growing `md`, `N = 48` `ds15 = 1.720`, `rw = 5.67`; fails `rms_kappa = 0.107 / 0.136 > 0.090` & `r3b = 1.099 / 1.129 < 1.15`. |
| **Evidence Ledger & Counters** | `0/2` gates; proof vetoed | **UNCHANGED (`13/28`, `proved_theorems: 11`)** | `METRIC: 3/4`, `SPACE: 2/4`, `LOCALITY: 2/4`, `TIME: 2/4`, `OBJECTS: 2/4`, `SCALE: 2/4`, `REALITY: 0/4`. |

---

## 2. Formal Proof Adversarial Audit (`mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md`)

### 2.1 Proposition 1 & Corollary 1.1 — PASS (Airtight)
1. **Line-by-Line Verification**:
   - Step 1 (disjointness and $d_G(x, y) \in \{1, 3\}$ for $(x, y) \in A_u \times B_v$): Valid. Any common neighbor $z$ of $x \in A_u$ and $y \in B_v$ yields either a $3$-cycle through $e$ ($z \in \{u, v\}$) or a simple $5$-cycle $u - x - z - y - v - u$ through $e$ ($z \notin \{u, v\}$, including $z \in A_u \cup B_v$ since $x \neq y$ and $A_u \cap B_v = \emptyset$).
   - Steps 2–3 (signed measure $\nu$ and primal transport plan): Valid. Total cost $(3 \cdot 1 + M(e) \cdot 1 + (3 - M(e)) \cdot 3)/8 = (6 - M(e))/4$.
   - Step 4 (dual potential $\phi$ via König minimum vertex cover $C = C_A \cup C_B$ and McShane–Whitney extension): **Adversarially tested for internal triangles inside $A_u$ and $B_v$**. By minimality of $C$, every $x_1 \in C_A$ has an incident edge $\{x_1, y_1\} \in E(H_e)$, so any internal edge $\{x_1, x_2\}$ with $x_2 \in A_u \setminus \{x_1\}$ closes the simple $5$-cycle $u - x_2 - x_1 - y_1 - v - u$ through $e$ (forbidden). Internal edges inside $A_u \setminus C_A$ or $B_v \setminus C_B$ ARE permitted by the hypothesis (triangles at $u$ or $v$ not containing $e$), and on every such pair $\phi$ takes the identical value ($+1$ on $A_u \setminus C_A$, $-2$ on $B_v \setminus C_B$), giving $|\phi(a) - \phi(b)| = 0 \le 1 = d_G(a, b)$! All remaining pairs $(x, y) \in A_u \times B_v$ satisfy $|\phi(x) - \phi(y)| = 1 \le d_G(x, y)$ whenever $x \in C_A$ or $y \in C_B$, and $|1 - (-2)| = 3 = d_G(x, y)$ when $x \in A_u \setminus C_A, y \in B_v \setminus C_B$. McShane–Whitney extension preserves $1$-Lipschitzness globally on $(V, d_G)$ without modifying $\phi|_S$.
   - Corollary 1.1: Valid. Because $\nu(w) \in \frac{1}{8}\mathbb{Z}$ for every $w \in V$ on any degree-4 edge and $d_G$ is integer-valued, $W_1(\mu_u, \mu_v) \in \frac{1}{8}\mathbb{Z}$ always, so the minimum nonzero $|\kappa_{\mathrm{OR}}|$ jumps strictly from $1/8$ to $1/4$ ($4\times$ jump in $\kappa^2$).
2. **Exhaustive Computational Counterexample Search — `0` Failures**:
   - All `512` bipartite $H_e$ $\times$ all `64` internal edge subsets of $A_u$ and $B_v$ (`32,768` total 8-vertex neighborhoods): `626` valid odd-(3,5)-free configurations (`114` WITH internal triangles at $u$ or $v$). Result: **`LP_counterexamples = 0`, `step4_adj_failures = 0`, `phi_lip_failures = 0`** across every minimum vertex cover.
   - Random 14-vertex external-graph stress test (external vertices allowed arbitrary edges not touching $u, v$): `191` valid odd-(3,5)-free instances (`57` with triangles at $u/v$), **`0` failures**.
   - Empirical verification across all `48` `EXP-034` final graphs: **`2,585 / 2,585` (`100%`, `0` exceptions)**.

### 2.2 Proposition 2 — PASS (Airtight)
- Exact double counting $2|E_{++}| + |E_{+-}| = d|V_+| = \frac{d(N + M)}{2}$ and $2|E_{--}| + |E_{+-}| = d|V_-| = \frac{d(N - M)}{2}$ yields $|E_{++}| - |E_{--}| = \frac{d}{2} M$ and $|E_{\mathrm{frust}}| \ge \frac{d}{2}|M|$.
- Exhaustive check over $k \in \{0, 1, 2, 3, 4\}$ positive spins among the $4$ distinct endpoints of a degree-preserving 2-edge switch confirms that $\Delta |E_{\mathrm{frust}}| < 0$ occurs if and only if $k = 2$ and the switch replaces one $E_{++}$ edge and one $E_{--}$ edge with two $E_{+-}$ edges ($\Delta |E_{\mathrm{frust}}| = -2$). Hence $\min(|E_{++}|, |E_{--}|) = 0 \implies$ zero spin-improving 2-edge switches exist.

### 2.3 Proposition 3 — VETO (Two Concrete Mathematical Defects + Completeness Gaps)

Independent numerical verification on $G_m = C_m[2K_1]$ ($m = 4..24$) via SciPy HiGHS LP and exact `nx.algorithms.isomorphism.GraphMatcher`:

| $m$ | $N$ | $\kappa_v$ | Bip | Exact $\kappa_{\mathrm{OR}}$ | Squares / Edge | `diam` | `reeb_1w` | `bal_cut` | `d_s_loc(15)` | Exact $|\mathrm{Aut}(G_m)|$ vs $2m \cdot 2^m$ |
|---:|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---|
| `4` | `8` | `4` | True | `+0.2500` | `9` | `2` | `2` | `8` | `0.004` | **`1152 != 128`** ($K_{4,4}$, confirms $m \ge 5$ threshold) |
| `5` | `10` | `4` | False | `+0.1250` | `5` | `2` | `2` | — | `0.049` | **`320 == 320`** (EXACT) |
| `6` | `12` | `4` | True | **`0.0000`** | `5` | `3` | `2` | `8`* | `0.231` | **`768 == 768`** (EXACT) |
| `7` | `14` | `4` | False | **`0.0000`** | `5` | `3` | `3` | — | `0.510` | **`1792 == 1792`** (EXACT) |
| `8` | `16` | `4` | True | **`0.0000`** | `5` | `4` | **`4`** | `8` | `0.751` | — |
| `12` | `24` | `4` | True | **`0.0000`** | `5` | `6` | **`4`** | `8` | `0.986` | — |
| `18` | `36` | `4` | True | **`0.0000`** | `5` | `9` | **`4`** | `8` | `0.988` | — |
| `24` | `48` | `4` | True | **`0.0000`** | `5` | `12` | **`4`** | `8` | `0.988` | — |

*\*Exact brute-force over all $\binom{12}{6} = 924$ bisections of $C_6[2K_1]$ confirms exact min-bisection $= 8$. Exact `GraphMatcher` confirms $|\mathrm{Aut}(C_6 \square C_6)| = 288 = 8N$ and $|\mathrm{Aut}(C_6 \square C_8)| = 192 = 4N \le 8N$.*

Despite the underlying construction being sound, **two concrete mathematical defects** in the frozen text (`debbe6e`) require a **VETO** prior to `[DERIVED]` certification:

1. **Defect 1 (False Statement in Proposition 3 Claims 3 & 4 — Omitted Even-Parity Hypothesis on $C_a \square C_b$)**:
   - Claims 3 and 4 state that $G_{2L}$ attains the exact same global minimum energy $H = -2|J|N$ as *"any 2D flat square torus $C_a \square C_b$ ($ab = N, a, b \ge 6$)"*, and that whenever $N = ab = 4L$ admits such a torus, its $T \to 0^+$ labelled Boltzmann weight exceeds $G_{2L}$'s by at least $2^{N/2 - 3}$.
   - **Explicit Counterexample**: $N = 56 = 4 \cdot 14$ ($L = 14, m = 28 \ge 6$), $a = 7 \ge 6, b = 8 \ge 6$ ($ab = 56 = N$). Verified numerically: $C_7 \square C_8$ has $\max|\kappa_{\mathrm{OR}}| = 0$, **but `is_bipartite = False`**. Under the AF Ising coupling $J < 0$, every $C_7$ fiber contains $\ge 1$ frustrated edge ($\min |E_{\mathrm{frust}}| = 8$), raising its minimum energy to $-2|J|N + 16|J| > -2|J|N$. Its $T \to 0^+$ Boltzmann weight relative to $G_{28}$ is **$0$**, not $\ge 2^{25}$. (Infinitely many counterexamples exist whenever $4 \mid b$ and $a \ge 7$ is odd: $N = 56, 72, 84, 88, \dots$.)
   - **Required Fix**: Restrict Claims 3 and 4 explicitly to **even $a, b \ge 6$** (bipartite flat tori $C_a \square C_b$).
2. **Defect 2 (Broken / Self-Contradictory Proof Step in Proposition 3, Proof Item 2)**:
   - Proof item 2 states: *"any $5$-cycle through $e$ would require a walk of length $3$ from $t-1$ to $t+2$ in $C_m$ not using $t, t+1$ — impossible for $m \ge 6$ since the complementary arc has length $m - 3 \ge 3$ (while $m = 5$ has arc length $2$, creating $5$-cycles and $\kappa = +1/8$)."*
   - A walk of length $3$ from $t-1$ to $t+2$ closes a **$6$-cycle**, NOT a $5$-cycle (and at $m = 6$ the complementary arc has length $m - 3 = 3$, directly contradicting the sentence's own claim!). Moreover, a $5$-cycle through $e = \{(t,0),(t+1,0)\}$ need not visit layers $t-1$ and $t+2$ at all.
   - **Required Fix**: Replace with the clean homomorphism proof: $\pi: G_m \to C_m$, $(t, i) \mapsto t$, is a graph homomorphism; any $3$- or $5$-cycle in $G_m$ maps to a closed walk of odd length $k \in \{3, 5\}$ in $C_m$, whose $\pm 1$ step sum is odd (hence nonzero) and bounded in magnitude by $k \le 5$, impossible modulo $m$ for $m \ge 6$.
3. **Minor Proof Completeness Gaps to Patch Simultaneously**:
   - Proof item 3 proves only $\mathrm{diam}(G_{2L}) = L = N/4$, leaving `bal_cut = 8`, `Reeb 1-width = 4` for $L \ge 4$, and $d_s \to 1$ unproved (each requires 2–3 lines: splitting $C_{2L}$ into two $L$-arcs gives cut $8$; layer $d$ from $(0,0)$ for $1 \le d \le L - 1$ consists of the two pairs $\{(d, 0), (d, 1)\}$ and $\{(-d, 0), (-d, 1)\}$ which for $L \ge 4$ have intra-pair distance $2$ and cross-pair distance $\min(2d, 2L - 2d) = 2$ at $d = 1, L-1$ giving 2-step-connected diameter $4$; lazy walk spectrum on $G_{2L}$ equals the $C_{2L}$ spectrum plus $2L$ degenerate eigenvalues at $\frac{1}{2}$, giving 1D diffusive scaling $d_s \to 1$).
   - Proof item 4 should state explicitly that both connected bipartite ground states ($G_{2L}$ and even $C_a \square C_b$) have exact spin degeneracy $2$ ($\pm S$), which cancels in the labelled $(S, G)$ Boltzmann ratio, and briefly justify $|\mathrm{Aut}(C_a \square C_b)| \le 8N$ for $a, b \ge 5$ (unique prime Cartesian factorization / unique pairing of opposite edges in local $4$-cycles).

**Binding Formal-Proof Ruling**: **VETO** (`proved_theorems` stays at **`11`**). Once the 10-line patch above is committed and re-verified, all three propositions will certify cleanly to `[DERIVED]` (`11 -> 12`).

---

## 3. Git Pre-Registration, Hygiene & Code Exactness Audit (`EXP-034`)

1. **Git Chronology & Clean Working Tree — PASS**:
   - `debbe6e` (`2026-12-27 20:16:08 UTC`): Froze `experiments/EXP-034/SPECIFICATION.md` and `mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md` strictly before any code (`0` diffs between `debbe6e` and `HEAD`).
   - `c027957` (`2026-12-27 20:19:51 UTC`): Committed `run_exp034.py`, `test_exp034.py`, `check_034.py`, `visualize_exp034.py`, `render_exp034_movie.py` (`0` uncommitted diffs in tracked code).
   - `results/EXP-034/*`: All four primary data files carry UTC timestamp `2026-12-27 20:22:15 UTC`, strictly after `c027957`.
2. **Budgets, Seed Stream & Language Hygiene — PASS**:
   - **Runtime**: `141.64 s <= 240 s`.
   - **Storage**: `161,326 bytes = 0.1539 MB <= 15 MB` (`final_graphs.npz` `32,641 B`, `pt_wolff_movie_data.json` `56,823 B`, `runs.csv` `26,184 B`, `summary.json` `45,678 B`).
   - **Seed stream**: `np.random.SeedSequence([34034, 67])` is strictly disjoint across all `75` `SeedSequence` occurrences in `experiments/`.
   - **Language hygiene**: `0` Cyrillic characters across all `10` EXP-034 and proof files.
3. **Kernel Detailed-Balance & Unbiased Readout Audit — PASS**:
   - **`_wolff_af_step_numba`** (`run_exp034.py` lines 371–409): For any simple graph $G$ (bipartite OR frustrated) and $J < 0$, flipping a BFS cluster $C$ leaves all internal edge products $S_u S_v$ unchanged, swaps satisfied/frustrated boundary sets ($\partial C'_{\mathrm{sat}} = \partial C_{\mathrm{frust}}$, $\partial C'_{\mathrm{frust}} = \partial C_{\mathrm{sat}}$), and tests each boundary edge in $\partial C_{\mathrm{sat}}$ **exactly once** (when its endpoint in $C$ is popped from `queue` while the exterior endpoint has `in_c == 0`), failing with probability $1 - p_{\mathrm{add}} = e^{-2|J|/T}$. Since internal cluster-growth probability from seed $v_0 \in C$ depends solely on internal satisfied edges (identical in $S$ and $S'$), the proposal ratio equals $(1 - p_{\mathrm{add}})^{|\partial C_{\mathrm{sat}}| - |\partial C_{\mathrm{frust}}|} = e^{-\Delta H / T} = \pi(S')/\pi(S)$ identically with acceptance probability $1$.
   - **`run_pt_ladder`** (`run_exp034.py` lines 997–1091): Alternating even/odd pair sweeps compose two reversible kernels invariant under $\prod_r \pi_{\beta_r}$; swap exponent `log_acc = (betas[r] - betas[r + 1]) * (H_r - H_p)` matches $\ln \frac{\pi_{\beta_r}(x_{r+1})\pi_{\beta_{r+1}}(x_r)}{\pi_{\beta_r}(x_r)\pi_{\beta_{r+1}}(x_{r+1})}$ with exact sign ($\beta_r > \beta_{r+1}$); all incremental state arrays (`A, S, A2, deg, kmat, sk2`) swap atomically and pass exact recomputation assertions; readout strictly takes `A_list[0], S_list[0]` (`T_0 = 0.12`) at round `600` with zero cherry-picking.
   - **Tests & Verifier**: `pytest -q -p no:cacheprovider tests/test_exp034.py` passes **`4/4` in `11.97 s`**; `reports/verification/check_034.py` passes cleanly (`48 graphs verified (16 full SciPy HiGHS LP + Reeb 1-width) | max_raw_diff=2.842e-14 | max_reagg=0.000e+00 | mismatches=0`).

---

## 4. Full 100% Zero-Import Raw-Data, Movie & Bootstrap Audit

1. **All `48/48` Final Graphs (`4,041` Edges, 100% SciPy HiGHS LP Coverage) — PASS**:
   - Independently verified symmetry, zero diagonal, binary adjacency, `S in {-1, +1}^(1 x N)`, and connectivity on all `48/48` graphs.
   - Independently recomputed every single edge's exact Ollivier–Ricci curvature via SciPy HiGHS LP (`4,041 / 4,041` edges), plus `reeb_1width`, `bal_cut`, `sweep_cut_min`, `frac_edges_in_2sq`, `frac_edges_in_gt2_sq`, `abs_magnetization`, `zero_mag`, `d_s_loc_4..15`, `p6_over_inv_n`, `triangles`, `squares`, `pentagons`, `odd_cycle_free`, `frustrated_edge_frac`, `node_connectivity`, `lambda_2`, `mean_dist`, `diam`, `final_energy`, and both discovery flags.
   - **`0` integer/boolean mismatches**; **`max |diff| = 2.842e-14`** (`final_energy`), `1.388e-17` (`rms_kappa`), `1.041e-17` (`mean_kappa`), and `0.000e+00` across all remaining 19 floating-point columns.
2. **Movie Bit-Exact Verification (`pt_wolff_movie_data.json` vs `final_graphs.npz`, `N = 48, s = 0`) — PASS**:
   - `pt_wolff_af_ricci` (`9` frames, `r600`, `step = 180000`, `T = 0.12`): `edges_exact = True`, `flat_exact = True`, `spin0_exact = True`, `rms_k = 0.124`, `fl = 0.510`, `M = 0`, `bip = False`.
   - `pt_wolff_balanced` (`9` frames, `r600`, `step = 180000`, `T = 0.12`): `edges_exact = True`, `flat_exact = True`, `spin0_exact = True`, `rms_k = 0.144`, `fl = 0.760`, `M = 0`, `bip = True` (turns bipartite at `r525` and continues refining through `r600`: `fl = 0.656 -> 0.760`).
   - `sa_af_ricci_ctrl` (`9` frames, `s16`, `step = 180000`, `T = 0.12`): `edges_exact = True`, `flat_exact = True`, `spin0_exact = True`, `rms_k = 0.096`, `fl = 0.660`, `M = 0`, `bip = False` (frozen between `s14` and `s16`).
3. **Independent `10,000`-Resample Bootstrap & Pre-Registered Gate Audit (`0/2` PASS — Verbatim Match to `SPECIFICATION.md` & `summary.json`)**:

| Arm | `N` | `|M|=0` | `bip` | `3c` | `min_bal` | `H` [95% CI] | `rms_kappa` | `frac_flat` | `r3b` [95% CI] | `ds15` | `rw` | `swap (min)` |
|---|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---:|---|
| `pt_wolff_af_ricci` | `36` | `6/6` | `1/6` | `6/6` | `12` | `-146.94 [-153.77, -140.10]` | `0.0911` | `0.709` | `1.0809 [1.081, 1.081]` | `1.582` | `4.33` | `0.139 (0.015)` |
| `pt_wolff_af_ricci` | `48` | `5/6` | `0/6` | `6/6` | `8` | `-180.36 [-185.35, -174.00]` | `0.1169` | `0.610` | `null` | `1.686` | `5.33` | `0.107 (0.010)` |
| `pt_wolff_balanced` | `36` | **`6/6`** | **`6/6`** | `6/6` | `10` | `-206.00 [-208.00, -204.25]` | `0.1067` | **`0.836`** | `1.0993 [1.085, 1.114]` | `1.560` | `4.00` | `0.107 (0.020)` |
| `pt_wolff_balanced` | `48` | **`6/6`** | **`5/6`** | `6/6` | `10` | `-263.55 [-267.00, -259.65]` | `0.1357` | `0.690` | `1.1295 [1.108, 1.151]` | **`1.720`** | **`5.67`** | `0.097 (0.012)` |
| `pt_pure_ricci` | `36` | `0/6` | `0/6` | `6/6` | `10` | `+13.00 [+11.06, +14.94]` | `0.0863` | `0.567` | `null` | `1.519` | `4.17` | `0.149 (0.032)` |
| `pt_pure_ricci` | `48` | `0/6` | `0/6` | `6/6` | `12` | `+25.50 [+21.31, +29.75]` | `0.1046` | `0.484` | `null` | `1.714` | `5.00` | `0.118 (0.012)` |
| `sa_af_ricci_ctrl` | `36` | `6/6` | `5/6` | `6/6` | `11` | **`-156.38 [-161.80, -150.89]`** | **`0.0864`** | **`0.822`** | `1.1130 [1.107, 1.119]` | `1.521` | `4.67` | N/A |
| `sa_af_ricci_ctrl` | `48` | `5/6` | `1/6` | `6/6` | `7` | **`-185.96 [-193.62, -178.26]`** | **`0.1023`** | **`0.632`** | `1.2382 [1.238, 1.238]` | `1.668` | `5.67` | N/A |

- **`H077a_g1_pt_wolff_vs_sa` -> FAIL (`H077a [REFUTED]`)**: Although `pt_wolff_af_ricci` passes `pt_swap_rate >= 0.10`, `zero_mag >= 5` (`6/6` and `5/6`), and `mean_deg in [3.90, 4.10]`, it fails `bipartite_count >= 4` (`1/6` and `0/6` vs SA's `5/6` and `1/6`), fails energy superiority (`-146.94 / -180.36` vs SA's `-156.38 / -185.96`), fails `rms_kappa <= 0.085` (`0.0911 / 0.1169`), and fails `N = 48` `frac_flat >= 0.70` (`0.610`).
- **`H077b_g2_balanced_bipartite_2d_extension` -> FAIL (`H077b [REFUTED]`)**: `pt_wolff_balanced` passes **`bipartite_count >= 5`** (`6/6` and `5/6`), `n_3c >= 5` (`6/6` 4-connected at both sizes), `min_bal_cut_3c >= 8` (`10` at both sizes), `frac_flat >= 0.65` (`0.836 / 0.690`), size growth (`mean_dist: 3.015 [2.985, 3.050] -> 3.394 [3.336, 3.450]`), and all `N = 48` anti-1D checks (`d_s_loc_15 = 1.720 >= 1.50`, `p6_over_inv_n = 5.216 >= 2.0`, `reeb_1width = 5.667 >= 5.0`); it fails specifically on `rms_kappa <= 0.090` (`0.1067 / 0.1357`) and `dist_ratio_bip_3c >= 1.15` (`1.0993 / 1.1295`, though both `ci_lo` exceed `1.08`).

---

## 5. Deep Forensic Diagnosis

### 5.1 Why `sa_af_ricci_ctrl` Beat `pt_wolff_af_ricci` at Matched `180,000` Total Steps: Complete Thermal Decoupling (`0` Hot-to-Cold Round Trips)

Instrumenting the exact `R = 10` geometric ladder (`T = [0.120, 0.190, 0.301, 0.476, 0.754, 1.194, 1.890, 2.992, 4.737, 7.500]`) across `600` rounds reveals a textbook Parallel Tempering temperature-allocation failure:

| Replica `r` | `T_r` | `pt_wolff_af_ricci (N=48)` `<H>` (`<E_spin> / <E_ric> / <E_deg>`) | `move_acc` | `swap(r, r+1)` | `dBeta * d<H>` | `pt_wolff_balanced (N=48)` `swap(r, r+1)` | `pt_wolff_af_ricci (N=36)` `swap(r, r+1)` |
|---:|---:|---|---:|---:|---:|---:|---:|
| `0` | `0.120` | `-174.25` (`-208.5 / 34.2 / 0.0`) | `0.0085` | `0.0600` | `-34.75` | `0.0700` | `0.1300` |
| `1` | `0.190` | `-162.93` (`-218.2 / 43.3 / 12.0`) | `0.0104` | `0.1133` | `-10.19` | `0.1533` | `0.2300` |
| `2` | `0.301` | `-157.67` (`-213.3 / 43.4 / 12.2`) | `0.0109` | `0.1033` | `-5.48` | `0.1767` | `0.3233` |
| `3` | `0.476` | `-153.20` (`-213.1 / 40.9 / 19.0`) | `0.0135` | `0.1967` | `-4.22` | `0.0967` | `0.3033` |
| `4` | `0.754` | `-147.74` (`-215.7 / 47.4 / 20.5`) | `0.0123` | `0.3267` | `-2.23` | `0.1200` | `0.2100` |
| `5` | `1.194` | `-143.17` (`-214.3 / 49.8 / 21.3`) | `0.0172` | **`0.0267`** | **`-17.02`** | `0.0900` | **`0.0367`** |
| `6` | `1.890` | `-88.01` (`-189.9 / 68.4 / 33.4`) | `0.0435` | **`0.0167`** | **`-22.32`** | **`0.0167`** | **`0.0300`** |
| `7` | `2.992` | `+26.52` (`-154.8 / 94.2 / 87.2`) | `0.1293` | **`0.0133`** | **`-19.89`** | **`0.0200`** | **`0.0167`** |
| `8` | `4.737` | `+188.06` (`-114.8 / 126.2 / 176.7`) | `0.2876` | **`0.0100`** | **`-12.73`** | **`0.0100`** | **`0.0433`** |
| `9` | `7.500` | `+351.77` (`-82.2 / 134.4 / 299.6`) | `0.4559` | — | — | — | — |

**Exact Mechanistic Diagnosis**:
1. **Zero Round Trips (`Hot -> Cold round trips = 0` in all 3 ladders)**: Geometric spacing with `R = 10` over `T_hot / T_cold = 62.5` (`1.583x` per step) concentrates `5` replicas (`T = 0.12 .. 0.754`) inside the frozen low-heat-capacity solid phase (`move_acc <= 1.2%`), where replicas swap briskly (`10%–33%`) **only among already-frozen graphs**. Meanwhile, the entire degree-4 + spin-ordering heat-capacity cliff sits in `T in [1.19, 7.50]` — where `<H>` explodes by `+495` energy units (`<E_deg>: 21 -> 300`, `<E_spin>: -214 -> -82`, `<E_ric>: 50 -> 134`). Crossing that cliff with only `4` gaps yields `dBeta * d<H> = -12.7` to `-22.3`, collapsing all four upper swap rates `(5,6)..(8,9)` to **`1.0%–3.7%`** (`3–11` swaps in `300` attempts) and sealing the cold basin completely off from hot topological mixing!
2. **`10x` Shorter Relaxation Time Per Replica**: At matched `180,000` total MC steps, `sa_af_ricci_ctrl` gives its single chain all `180,000` steps — spending `~90,000` steps gliding continuously through the active ordering window `T in [0.5, 4.0]`. By contrast, `pt_wolff_af_ricci` allocates only **`18,000` steps per replica** (`10x` fewer), and its cold replicas `r = 0..4` undergo an instant cold quench from random ER graphs with zero hot-to-cold round trips!
3. **Why `pt_wolff_balanced` Still Achieved `11/12` Bipartition & `12/12` `|M| = 0`**: Even with `0` PT round trips, reducing $\gamma / |J|$ from `10` (`24 / 2.4`) to `4` (`12 / 3.0`) cuts curvature-barrier resistance by `2.5x` relative to spin ordering, while AF Wolff cluster flips directly break the $|M| = 2$ conservation barrier (`12/12` `|M| = 0`), allowing bipartition to complete inside the `r = 0..5` sub-ladder in just `18,000` steps/replica.

### 5.2 Anatomy of the `93%–94.4%` Ricci-Flat Runs & True Role of $K_{2,3}$ Branching

Inspecting all `18` spontaneously bipartite final graphs across `EXP-034`, plus exact 1-switch local-minimum exhaustion and ideal reference benchmarks:

| Graph / Run | `flat` (`%`) | `flat 2-sq` | `flat >=3-sq` | Non-flat (`sum_k2`) | $K_{2,3}$ pairs | Planar `[2,2,2,2]` V | Downhill bip 2-switches | `r_bip` | `rw` | `ds15` |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| **`C6 x C6` (`N=36` ref)** | `72/72 (100%)` | `72` | `0` | `0 (0.000)` | `0` | `36/36` | `0` | **`1.120`** | `6` | `1.678` |
| **`C18[2K1]` (`N=36` ref)** | `72/72 (100%)` | `0` | `72` | `0 (0.000)` | `18` | `0/36` | `0` | **`1.708`** | `4` | `0.988` |
| `sa_af_ricci_ctrl N36 s3` | `68/72 (94.4%)` | `56` | **`12`** | `4` all `+0.25` (`0.250`) | **`4`** | `24/36` | **`0`** | `1.111` | `4` | `1.563` |
| `pt_wolff_balanced N36 s1` | `67/72 (93.1%)` | `61` | `6` | `5`: `3*(-0.5), 2*(+0.25)` (`0.875`) | `2` | `24/36` | `1` | `1.094` | `4` | `1.580` |
| `pt_wolff_balanced N36 s0` | `64/72 (88.9%)` | `44` | **`20`** | `8`: `4*(-0.25), 4*(+0.25)` (`0.500`) | **`6`** | `16/36` | **`0`** | `1.130` | `4` | `1.540` |
| `pt_wolff_af_ricci N36 s4` | `62/72 (86.1%)` | `62` | `0` | `10` (`0.625`) | `0` | `26/36` | **`0`** | `1.081` | `4` | `1.635` |
| **`C6 x C8` (`N=48` ref)** | `96/96 (100%)` | `96` | `0` | `0 (0.000)` | `0` | `48/48` | `0` | **`1.189`** | `6` | `1.834` |
| **`C24[2K1]` (`N=48` ref)** | `96/96 (100%)` | `0` | `96` | `0 (0.000)` | `24` | `0/48` | `0` | **`2.050`** | `4` | `0.988` |
| `pt_wolff_balanced N48 s0` | `73/96 (76.0%)` | `48` | **`25`** | `23`: `3*(-0.5), 16*(-0.25), 4*(+0.25)` (`2.000`) | **`7`** | `12/48` | `15` | `1.131` | `6` | `1.650` |
| `pt_wolff_balanced N48 s5` | `72/96 (75.0%)` | `63` | `9` | `24`: `20*(-0.25), 4*(+0.25)` (`1.500`) | `2` | `22/48` | `7` | `1.129` | `6` | `1.737` |
| `sa_af_ricci_ctrl N48 s1` | `71/97 (73.2%)` | `46` | **`25`** | `26` (`1.085`, `m=97`) | **`9`** (`1` cn4) | `12/48` | — | **`1.238`** | `6` | **`1.463`** |

**Three Critical Forensic Discoveries**:
1. **$K_{2,3}$ Branching Forms Strict 1-Switch Local-Minimum Traps**: In `sa_af_ricci_ctrl N = 36 s3` (`94.4%` flat, `E_ricci = +6.0`, **zero negative-curvature edges!**), the ONLY `4` non-flat edges are four `4`-square `+0.25` edges whose `8` endpoints form `4` $K_{2,3}$ vertex pairs cushioned by `12` exact-flat (`kappa = 0`) `3`-square edges — and **ZERO** bipartite-preserving connected 2-edge switches can reduce $\sum \kappa^2$ (`bip_switch_improving_k2 = 0`). Identically, `pt_wolff_balanced N = 36 s0` (`20` flat `3`-square edges, `6` $K_{2,3}$ pairs) has `bip_switch_improving_k2 = 0`. Because Proposition 1 grants zero curvature penalty to `3`-square edges whenever $M(e) = 2$, $K_{2,3}$ pockets are kinetically and energetically protected against single-switch healing!
2. **What Actually Suppresses `dist_ratio_bip_3c` vs `d_s_loc_15` (Surprise Data Finding!)**:
   - Across the bipartite runs, `frac_edges_in_gt2_sq` and $K_{2,3}$ pair count correlate **POSITIVELY** with `dist_ratio_bip_3c` (`r = +0.643 / +0.592` at `N = 36`; **`r = +0.774 / +0.740`** at `N = 48`), NOT negatively — because $K_{2,3}$ doubling elongates graphs toward 1D $C_{2L}[2K_1]$ (`r_bip = 1.71–2.05`). Conversely, $K_{2,3}$ branching **strongly suppresses 2D spectral dimension `d_s_loc_15`** (`r = -0.472` at `N = 36`; **`r = -0.840`** at `N = 48`, dragging `sa N = 48 s1` with `9` $K_{2,3}$ pairs down to `ds15 = 1.463, bal_cut = 7`).
   - **Important Gate Calibration Discovery at `N = 36`**: The ideal 2D flat torus **$C_6 \square C_6$ itself only achieves `dist_ratio_vs_bipartite_rewired = 1.1198 < 1.15`**! Thus `pt_wolff_balanced N = 36` (`1.0993`) is already within `1.8%` of $C_6 \square C_6$, whereas `H077b`'s `N = 36` `>= 1.15` threshold could only be beaten by 1D-elongated non-torus graphs. At `N = 48`, ideal $C_6 \square C_8$ DOES reach `1.1892`, and `pt_wolff_balanced N = 48` (`1.1295`) falls short because of its **`17–20` residual `-0.25 / -0.50` shortcut edges per graph** (`15` and `7` downhill 2-switches still unrelaxed in `s0` and `s5` due to the decoupled `R = 10` PT ladder!).
3. **Both Ingredients Are Needed**: Even `K23 = 0` alone is not enough if sampling is frozen (`pt_wolff_af_ricci N = 36 s4` has `0` $K_{2,3}$ pairs and `26/36` planar vertices yet sits in a `0`-downhill-switch disclination minimum at `sum_k2 = 0.625`). Unlocking defect-free 2D flat surfaces requires **BOTH** eliminating $K_{2,3}$ branching locally AND restoring genuine hot-to-cold PT round-trip mixing.

---

## 6. Minimal Strictly-Local Coordinate-Free Next-Step Mechanism (`EXP-035` Recommendation)

To test whether eliminating $K_{2,3}$ non-manifold branching unlocks **exact defect-free 2D flat surfaces (`rms_kappa = 0`, `perfect_flat_surface > 0`)** without coordinates, without hard constraints, and without explicit square counting, we recommend a clean 2-factor test:

1. **Strictly Local 2-Hop Common-Neighbor Congestion Term (`cn <= 2`)**:
   Add the soft, 100% coordinate-free, zero-square-counting 2-hop congestion penalty
   $$E_{\mathrm{cong}}(G) := \eta \sum_{\substack{u < v \\ A_{uv} = 0}} \max\!\big(0,\; (A^2)_{uv} - 2\big)^2$$
   to the exact same spin–Ricci Hamiltonian $H(S, G)$:
   - **Zero overhead & exact locality**: Uses the exact 2-hop matrix `A2` already maintained incrementally in $O(d)$ per graph move (same 2-hop locality radius as Ollivier–Ricci curvature!).
   - **Exact zero on ALL 2D flat tori**: Verified `E_cong = 0` identically on $C_6 \square C_6$, $C_6 \square C_8$, $C_8 \square C_8$ (in fact every $C_a \square C_b$ with $a, b \ge 5$ has $(A^2)_{uv} \le 2$ for every non-adjacent pair!).
   - **Strictly kills $K_{2,3}$ and $C_{2L}[2K_1]$**: Every $K_{2,3}$ pair pays $\ge \eta$, and every $C_{2L}[2K_1]$ twin pair has $(A^2)_{uv} = 4$ giving $E_{\mathrm{cong}}(C_{2L}[2K_1]) = 2 \eta N$ (`72 * eta` at `N = 36`, `96 * eta` at `N = 48`), completely lifting the ground-state degeneracy of Proposition 3 while turning `pt_wolff_balanced`'s `3.2–4.8` $K_{2,3}$ traps uphill!
2. **Adaptive Equal-Swap-Rate PT Temperature Ladder (Fixing the `0` Round-Trip Bottleneck)**:
   Replace the fixed `R = 10` geometric ladder over `[0.12, 7.50]` with an **adaptive equal-swap-rate (`25%–40%` across EVERY adjacent pair)** temperature schedule (`R = 12–16`, concentrating temperatures across the `T in [0.8, 5.5]` ordering cliff and trimming wasteful frozen replicas below `T = 0.25`, with a pre-registered `round_trips >= 1` mixing gate!), and run a clean $2 \times 2$ ablation (`eta = 0` vs `eta > 0` $\times$ balanced $\gamma/|J| = 4$ adaptive PT+Wolff) at `N = 36, 48` (remembering to calibrate any `N = 36` `dist_ratio_bip_3c` gate strictly below $C_6 \square C_6$'s exact ceiling `1.120`!).

---

## 7. Binding Verdict & Evidence Ledger Ruling

- **Formal Proof (`mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md`)**: **VETO** — Propositions 1 and 2 pass completely; Proposition 3 requires fixing Defect 1 (add `$a, b$ even` to Claims 3–4), Defect 2 (replace broken length-3 walk argument in Proof item 2 with homomorphism $\pi: G_m \to C_m$), and Proof items 3–4 completeness gaps before certification. **`proved_theorems` remains `11`** (do NOT increment to `12` until patched and re-audited).
- **`H077a` (`H077a_g1_pt_wolff_vs_sa`)**: **FAIL -> `H077a [REFUTED]`**.
- **`H077b` (`H077b_g2_balanced_bipartite_2d_extension`)**: **FAIL -> `H077b [REFUTED]`**.
- **Evidence Ledger**: **UNCHANGED at `13/28`** (`METRIC: 3/4`, `SPACE: 2/4`, `LOCALITY: 2/4`, `TIME: 2/4`, `OBJECTS: 2/4`, `SCALE: 2/4`, `REALITY: 0/4`; `proved_theorems: 11`).
