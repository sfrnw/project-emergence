# Adversarial Audit (Role 6) — Proof Referee Report on Proposed Theorem #18 & Independent Skeptical Verification of EXP-052 (`H088a`, `H088b`, `H088c`)

**Reviewer**: Role 6 (Hostile Independent Skeptical Reviewer & Proof Referee)  
**Date**: 2026-12-28  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration & Proposed Proof**: `experiments/EXP-052/SPECIFICATION.md`, `mathematics/proofs/unconstrained_flat_surface_fission_theorem.md` (commit `58e4d43`, `2026-12-28 19:08:55 UTC`)
- **Runner, Pre-Data Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-052/run_exp052.py`, `tests/test_exp052.py`, `reports/verification/check_052.py`, `src/emergence/visualize_exp052.py`, `assets/render_exp052_movie.py` (commit `f7e0a6f`, `2026-12-28 19:12:15 UTC`)
- **Primary Data, Visuals & Proof Cleanup**: `results/EXP-052/runs.csv`, `results/EXP-052/summary.json`, `results/EXP-052/final_graphs.npz`, `results/EXP-052/theorem18_egf_table.csv`, `results/EXP-052/pt_fusion_movie_data.json`, `visualizations/figures/exp052_free_topology_pt_fission.png`, `assets/exp052-macro-fusion-vs-two-tori.gif`, `visualizations/interactive/exp052_macro_fusion_vs_two_tori_live.html`, plus prose cleanup of `mathematics/proofs/unconstrained_flat_surface_fission_theorem.md` and worker-count adjustment in `reports/verification/check_052.py` (commit `ed37b2f`, `2026-12-28 19:23:20 UTC`)

---

## 1. Executive Summary & Binding Verdicts

1. **Theorem #18 Certification Verdict — `ACCEPT WITH MINOR NON-BLOCKING EXPOSITIONAL PATCHES` (`[DERIVED]`, `proved_theorems: 17 -> 18`)**:
   - Every mathematical claim, algebraic bound, asymptotic rate, and finite-$N$ exact count in Parts 1, 2, 3, and 4 of `mathematics/proofs/unconstrained_flat_surface_fission_theorem.md` was audited line-by-line and independently verified from scratch.
   - All four parts are **mathematically sound and gap-free**. In particular, we independently proved that centered-rectangular (rhombic) translation lattices cannot yield torsion-free glide-reflection quotients, constructed `diagonal(6, q, 0)` from scratch in $(u, v)$ coordinates for $q = 3 \dots 12$ (confirming $|\mathrm{Aut}| = 24$ via exhaustive NetworkX `GraphMatcher` on $q = 3, 4, 5, 6$, including the square-period $q = 6$ case), verified all exact rational values $a_N$ against `research/astra/A01/census.py`'s independent `checkerboard_masses(N)` across `100%` of even $N \in [18, 120]$, and verified every Stirling, binomial, exponential, and series-tail inequality in Steps 2.3 and Section 4.
   - Four minor non-blocking expositional polish items are recorded in Section 3.5 for editorial tidiness (a $(x, y)$ vs $(u, v)$ coordinate typo in $\gamma(0,0)$, an explicit two-line remark on rhombic lattice exclusion and $z_N > 0$ on $36 \le N \le 308$, noting that the Part 3 prefactor can be tightened $6\times$ from $100$ to $50/3$, and writing $H_0 = -cN$ in Part 4 to distinguish the unperturbed ground-state manifold from $H_\alpha$). None affects proof validity.

2. **EXP-052 Pre-Registered Gate Verdicts — `H088a [OBSERVED]`, `H088b [OBSERVED]`, `H088c [OBSERVED]` (`3/3 PASS`)**:
   - **`H088a` (`OBSERVED`)**: Exact `N = 18..120` bipartite Theorem 1 census & EGF recursion verified with `max_egf_diff = 0.000e+00`, `mismatches = 0`: `P_eq(conn) = 1.0` at `N = 18, 24, 32`; `0.853410` at `N = 48` (`[0.85, 0.86]`); `0.621400` at `N = 64` (`[0.62, 0.63]`); majority-disconnected crossover confirmed (`0.360769 < 0.40` at `N = 96`, `0.245045 < 0.30` at `N = 120`); Part 1 upper bound and `diagonal-6-q-0` exact properties hold across `100%` of tested sizes.
   - **`H088b` (`OBSERVED`)**: All `14/14` atomic inequalities pass across `N = 48` and `N = 64`: balanced disjoint two-lobe ER starts (`init_lcc_frac <= 0.50`) achieve `100%` (`6/6`) spontaneous macro-component fusion (`cold_conn_frac.mean = 1.00`) at both sizes, matching unconstrained ER starts (`|diff| = 0.00 <= 0.05` on connectivity, `2.00` and `0.69 <= 3.0` on `cold_mean_gap`), with healthy replica-exchange round trips (`4.0–5.5 >= 3.0`) and 2D flat-sheet geometry (`bipartite = 6/6`, `frac_flat_edges = 0.981 / 0.891 >= 0.85`, `d_s_loc_15 = 1.792 / 1.827 >= 1.70`, `reeb_1width = 6.00 / 5.67 >= 5.50`).
   - **`H088c` (`OBSERVED`)**: All `9/9` atomic inequalities pass across `N = 48` and `N = 64`: exact two-tori starts remain locked in two zero-energy flat components (`cold_conn_frac = 0.00 <= 0.15`, `final_two_comp_count = 6/6 >= 5/6`, `cold_mean_gap = 0.00 <= 1.0`), round trips collapse relative to disordered starts (`0.33` vs `4.00` at `N = 48`; `0.00` vs `5.50` at `N = 64`), and the pooled paired hysteresis sign test yields `12/12` splits (`n10 = 12, n01 = 0`, exact one-sided `p = 2.441e-04 < 0.001`).

3. **Binding Ledger Ruling & Scope Discipline**:
   - **Evidence Ledger**: Unchanged at **`14/28`** (Stage 2 `SPACE` stays strictly at **`3/4`**).
   - **Proofs Counter**: Certified for increment **`proved_theorems: 17 -> 18`**.
   - **Critical Physical Scope Caveats** (Section 5.4): `EXP-052` proves (a) spontaneous macro-fusion from disordered two-lobe ER starts, (b) a severe first-order crystal-fluid hysteresis barrier locking `two_tori` starts in `2` components, and (c) exact $T \to 0$ asymptotic fission via Theorem 18. It does **NOT** equilibrate across the crystal-fluid barrier from `two_tori`, achieves **`0/12` exact flat crystals at `N = 64`** (and still exhibits pinched connected-sum dumbbells in `pt_from_er_N64_s2` and `pt_from_two_lobe_er_N64_s1`), does **NOT** remove the soft valence prior $\lambda \sum (d_i - 4)^2$, and slightly exceeded its soft wall-clock target (`262.76 s` vs `240 s`, `+9.5%`).

---

## 2. Check 1 — Git Provenance, Diff Integrity, Code Hygiene & Pre-Data Tests

### 2.1 Chronological Git Ancestry & Post-Code Immutability

Strict linear ancestry was verified directly with `git merge-base --is-ancestor`:
- `58e4d43 < f7e0a6f`: exit code `0` (`PASS`)
- `f7e0a6f < ed37b2f`: exit code `0` (`PASS`)

| Stage | Commit | Exact UTC Timestamp | Unix Epoch | Scope | Audit Verdict |
|---|---|---|---:|---|---|
| 1. Pre-Registration & Proof | `58e4d43` | `2026-12-28 19:08:55 UTC` | `1798484935` | `SPECIFICATION.md` (`77` lines), `unconstrained_flat_surface_fission_theorem.md` (`192` lines) | Frozen strictly before code & primary data |
| 2. Runner, Tests & Verifier | `f7e0a6f` | `2026-12-28 19:12:15 UTC` | `1798485135` | `run_exp052.py` (`605` lines), `test_exp052.py` (`142`), `check_052.py` (`208`), visualizers | Strictly after spec (`+3m 20s`) & before primary data |
| 3. Primary Data & Visuals | `ed37b2f` | `2026-12-28 19:23:20 UTC` | `1798485800` | `results/EXP-052/*`, visuals, proof prose cleanup, `check_052.py` worker count (`8 -> 4`) | Strictly after code (`+11m 05s`); zero tampering |

- **Post-code immutability**: `git diff --stat f7e0a6f..ed37b2f -- experiments/EXP-052/SPECIFICATION.md experiments/EXP-052/run_exp052.py tests/test_exp052.py` returned empty output (`0` lines modified).
- **Shared-library immutability**: `git diff --stat 58e4d43..ed37b2f -- src/emergence/compute.py src/emergence/layout3d.py research/astra/A01/surface.py experiments/EXP-050/run_exp050.py` returned empty output (`0` files modified).
- **Seed stream disjointness**: Full scan of `experiments/EXP-*/run_exp*.py` confirms `np.random.SeedSequence([52052, 109])` is strictly disjoint from every prior stream (`EXP-001e..050`, including `EXP-050 [50050, 107]`).

### 2.2 Diff Audit of Commit `ed37b2f` on Theorem 18 & `check_052.py`

1. **`mathematics/proofs/unconstrained_flat_surface_fission_theorem.md` (`+16/-51` lines)**:
   - Direct inspection of `git show ed37b2f -- mathematics/proofs/unconstrained_flat_surface_fission_theorem.md` confirms the pre-data commit (`58e4d43`) already contained the exact four-part theorem statement, exact constants, exact $(u, v)$ normalizer derivation, exact `diagonal-6-q-0` construction, exact `N = 18, 20, 22` anchors, and exact verification table.
   - Commit `ed37b2f` solely removed inline scratch-pad working notes from Case 1B(2), Step 2.1(3), and Step 2.3 and restated the identical mathematical arguments in clean proof prose. **Zero theorem statements, hypotheses, or constants were altered.**
2. **`reports/verification/check_052.py` (`+1/-1` line)**:
   - The sole diff in `ed37b2f` changes `ProcessPoolExecutor(max_workers=8)` to `ProcessPoolExecutor(max_workers=4)` (line 140). Zero numerical tolerances, assertions, EGF checks, or gate formulas were modified. **Verdict: CLEAN.**

### 2.3 Detailed-Balance & Zero-Connectivity-Guard Code Audit

- **Zero connectivity guards in MC dynamics**: `experiments/EXP-052/run_exp052.py` delegates all within-replica graph and spin updates to `_run_stage_free_numba` (`experiments/EXP-050/run_exp050.py`, lines 535–929), which operates on all $2^{\binom{N}{2}}$ simple graphs with **zero** Tarjan bridge DFS, BFS connectivity check, or component-count filter. All `nx.is_connected` / `nx.connected_components` calls in `run_exp052.py` are strictly read-only telemetry (`init_*`, second-half `cold_conn_frac`/`t052_conn_frac`, movie snapshots, and post-quench summary).
- **Exact detailed balance in within-replica moves**: At every replica temperature $T_r$, the per-replica move probabilities `(p_add_del, p_local_sw, p_global_sw)` depend strictly on the fixed replica slot temperature $T_r$ (independent of the configuration $(S_r, G_r)$), edge add/delete uses exact boundary Hastings ratios (`m=0 <-> 1` and `a=1 <-> 0`), local $z$-switch and global 2-switch are exactly symmetric on connected and disconnected simple graphs, and single-spin heat-bath + AF Wolff cluster flips preserve exact detailed balance component-wise.
- **Exact detailed balance in PT replica exchange**: Lines 306–313 evaluate exact total energies `Es[r]` from `exact_energy(...)` (verified against `_compute_full_state`) and propose alternating even/odd adjacent swaps `(r, r+1)` with acceptance probability $\min\!\big(1, \exp((\beta_r - \beta_{r+1})(E_r - E_{r+1}))\big)$, swapping all configuration and auxiliary state arrays (`As, Ss, A2s, adjs, degs, kmats, sk2s, scs, mes, Es, rep_id`) atomically while keeping each slot's fixed temperature `TEMPS[r]` and RNG stream `sts[r]` decoupled from configuration state. This strictly satisfies joint Boltzmann detailed balance $\pi(\mathbf{x}) P(\mathbf{x} \to \mathbf{x}') = \pi(\mathbf{x}') P(\mathbf{x}' \to \mathbf{x})$ for $\pi \propto \prod_{r=0}^{R-1} \exp(-\beta_r H(x_r))$.

### 2.4 Independent Pre-Data Unit Test Execution

Command: `..\project-emergence\.venv\Scripts\python.exe -m pytest -v tests/test_exp052.py`

| Test Name | Scope | Outcome |
|---|---|---|
| `test_exp052_two_tori_exact_ground_state_lock` | Exact `H = -6N`, `gap == 0.0`, `n_components == 2`, `sk2 == 0`, `sc == 0` on `N = 48, 64` | **PASSED** |
| `test_exp052_two_lobe_er_starts_balanced_disconnected` | Disjoint balanced `init_n_components >= 2`, `lcc <= N/2` | **PASSED** |
| `test_exp052_theorem18_diagonal6_family_and_bounds` | `diagonal-6-q-0` (`q = 3..12`) exact `|Aut| = 24`, bipartite, `sk2 = sc = 0`, Part 1 bound | **PASSED** |
| `test_exp052_n5_all1024_two_replica_pt_boltzmann_exact` | Exact all-1,024-graph `N = 5` 2-replica PT (`T = [2.60, 3.20]`) Boltzmann marginals (`|E|`, `cong`, `P(conn)`) | **PASSED** |

Result: **`4 passed in 22.71s`** (exit code `0`).

---

## 3. Check 2 — Hostile Line-by-Line Audit of Proposed Theorem #18

### 3.1 Setup & Exponential Formula (Section 1)

- **Theorem 1 ground-state equivalence**: Verified directly against `mathematics/proofs/cn2_ricci_flat_surface_theorem.md` (Theorem 1). For $J < 0, \gamma, \eta > 0, 2\lambda > |J|$, each connected component $G_j$ on $k_j$ vertices satisfies $\min_{S_j} H(S_j, G_j) \ge -2|J|k_j$ with equality iff $G_j$ is a connected bipartite simple 4-regular flat Euclidean square 2-manifold (`deg = 4`, `(A^2)_uv <= 2`, `kappa_OR = 0`, every edge in 2 induced 4-cycles, vertex link $C_4$) and $S_j$ is one of its $2$ proper alternating spin colorings.
- **Labelled EGF identity**: Every labelled ground state on $V = \{1, \dots, N\}$ decomposes uniquely into a set partition of $V$ with a connected ground state on each block, giving $a_k = Z_{\mathrm{conn}}(k)/k! = 2 \sum_{[G] \in \mathcal{S}_k^{\mathrm{bip}}} |\mathrm{Aut}(G)|^{-1}$ and $z_N = Z_{\mathrm{tot}}(N)/N! = [x^N]\exp(\sum_{k \ge 1} a_k x^k)$ identically. At $T \to 0$, all ground states are iso-energetic ($H = -cN$), so $P_{\mathrm{eq}}(\text{connected} \mid H = -cN) = a_N / z_N$ whenever $z_N > 0$.

### 3.2 Part 1 Audit — Universal Single-Component Upper Bound

- **Universal cover & torsion-freeness**: Every $[G] \in \mathcal{S}_N^{\mathrm{bip}}$ defines a closed connected flat square 2-manifold $X(G)$ whose universal cover is $\mathbb{R}^2$ tiled by $\mathbb{Z}^2$, so the deck group $\Gamma \cong \pi_1(X(G)) \le \mathrm{Isom}(\mathbb{Z}^2) = \mathbb{Z}^2 \rtimes D_4$ acts freely on $\mathbb{R}^2$ (hence is torsion-free) with index $N$.
- **Case 1A (Flat Tori, $\Gamma \le \mathbb{Z}^2$)**: Unique HNF basis $\{(a, 0), (b, c)\}$ with $ac = N, 0 \le b < a$ yields at most $\sum_{a|N} a = \sigma_1(N)$ isomorphism classes. Translations $\mathbb{Z}^2/\Gamma$ ($N$ elements) and central inversion $\iota(x, y) = (-x, -y) \pmod\Gamma$ ($\iota \neq \mathrm{id}$ by simplicity/degree 4, fixing $(0, 0)$) generate a subgroup of order $2N \le |\mathrm{Aut}(G)|$. Thus $m_1^{\mathrm{torus}}(N) \le \sigma_1(N)/(2N)$. **VERIFIED.**
- **Case 1B (Flat Klein Bottles, $\Gamma \not\le \mathbb{Z}^2$)**:
  - *Exhaustiveness & rhombic-lattice exclusion (hostile gap check)*: Any torsion-free $\Gamma \not\le \mathbb{Z}^2$ cannot have a nontrivial rotation in its linear part $\pi(\Gamma) \le D_4$ (since $I - R$ is invertible, forcing a fixed point in $\mathbb{R}^2$), nor two distinct reflections (whose product is a rotation). Hence $|\pi(\Gamma)| = 2$, generated by a single reflection $f$ conjugate in $D_4$ to either $(x, -y)$ (axial) or $(y, x)$ (diagonal). We independently checked whether the $f$-invariant translation sublattice $\Lambda = \Gamma \cap \mathbb{Z}^2$ could be **centered rectangular (rhombic)**:
    - *Axial rhombic*: $\Lambda = \langle (2p', 0), (p', q') \rangle$. Since $\gamma^2 = (2t_x, 0) \in \Lambda$ forces $p' \mid t_x$, either $2p' \mid t_x$ (subtracting $(t_x, 0) \in \Lambda$ gives a pure reflection) or $t_x \equiv p' \pmod{2p'}$ (subtracting $(p', q') \in \Lambda$ gives $(x, y) \mapsto (x, -y + t_y - q')$, also a pure reflection of order 2). **Impossible.**
    - *Diagonal rhombic*: In $(u, v) = (x+y, x-y)$ coordinates, $\Lambda = \langle (2p, 0), (p, q) \rangle$ ($p \equiv q \pmod 2$). Again $\gamma^2 = (2t_u, 0) \in \Lambda$ forces $p \mid t_u$; subtracting either $(t_u, 0)$ or $(p, q)$ reduces $\gamma$ to a pure reflection. **Impossible.**
    Therefore every torsion-free Klein-bottle subgroup has rectangular $\Lambda$ and falls exclusively into `axial(p, q, k)` ($\le 2$ classes per $p \mid N$) or `diagonal(p, q, 0)` ($1$ class per $p \mid N$).
  - *Axial edge cases (`p = 1, 2` check)*: For bipartite `axial(p, q, k)`, $\gamma(x, y) = (x+p, -y+k)$ must preserve $x+y \pmod 2$, forcing $p + k$ even, and $(0, q) \in \Lambda$ forces $q$ even. Moreover, any non-contractible loop of length $2$ produces parallel edges and length $4$ creates extra 4-cycles / link $\neq C_4$ / $(A^2)_{uv} > 2$, violating Theorem 1 (`systole >= 6`). Evaluating $(x, y) = (0, 0) \mapsto (p, k)$ gives $\ell_1$-displacement $p + k$, which for even $p + k$ and $p \le 4$ is $\le 4$ (contradiction). Thus every bipartite admissible axial Klein bottle satisfies $p \ge 5, q \ge 6$ (confirmed numerically: $\min(p, q) = (5, 6)$ across $N \le 120$), so $T_s$ ($0 \le s < 2p$) and $R(x, y) = (-x, y)$ generate $4p$ strictly distinct automorphisms (in fact $|\mathrm{Aut}| = 8p$ since $q$ is even, making $|\mathrm{Aut}| \ge 4p$ conservative by $2\times$). **VERIFIED.**
  - *Diagonal $(u, v)$ normalizer proof*: With $u = x+y, v = x-y$ ($u \equiv v \pmod 2$), $\Lambda = \langle (2p, 0), (0, 2q) \rangle$, $\gamma(u, v) = (u+p, -v+p)$, and $\gamma^{\epsilon_1}(U, V) = (U + \epsilon_1 p, -V + p)$ for both $\epsilon_1 \in \{\pm 1\}$. Conjugating $\gamma$ by $\phi_{\epsilon_1, \epsilon_2, c_1, c_2}(u, v) = (\epsilon_1 u + c_1, \epsilon_2 v + c_2)$ ($c_1 \equiv c_2 \pmod 2$) gives the exact normalizer condition $2c_2 + (\epsilon_2 - 1)p \equiv 0 \pmod{2q}$. Setting $\epsilon_2 = +1$ gives $c_2 \in \{0, q\} \pmod{2q}$ for **both odd and even $q$**, paired with $\epsilon_1 \in \{\pm 1\}$ and $p$ parity-matched residues $c_1 \in \{0, \dots, 2p-1\}$, yielding $4p$ cosets. Distinctness modulo $\Gamma$ holds strictly since bipartite admissibility requires $p \ge 6$ and $q \ge 3$ (confirmed numerically: $\min(p, q) = (6, 3)$). **VERIFIED.**
- **Combined bound**: $a_N = 2(m_1^{\mathrm{torus}} + m_1^{\mathrm{Klein}}) \le 2(\frac{1}{2} + \frac{2+1}{4})\frac{\sigma_1(N)}{N} = \frac{5}{2}\frac{\sigma_1(N)}{N} \le \frac{5}{2}H_N \le \frac{5}{2}(1 + \ln N)$ for all $N \ge 1$.
- **Exhaustive numerical verification (`N = 16..120`, plus odd `N = 1..61`)**: Independently verified against `research/astra/A01/surface.py` and `research/astra/A01/census.py` (including `1,230` non-bipartite surfaces and independent `checkerboard_masses(N)`):
  - `0` bipartite surfaces for all odd $N \in [1, 61]$ and $N = 16$;
  - Exact rational agreement on `100%` of even $N \in [18, 120]$ (`a_N` matches `checkerboard_masses` and `theorem18_egf_table.csv` identically);
  - Maximum bound tightness ratios across $N \in [18, 120]$: torus `0.1071`, axial `0.0556`, diagonal `0.2083`, total `0.1061` (nearly $10\times$ safety margin).

### 3.3 Part 2 & Part 3 Audit — Infinite Family, Anchors, Stirling Bound & Asymptotic Fission

- **Independent from-scratch construction of `diagonal(6, q, 0)` ($q = 3 \dots 12$)**: Constructed directly from $(u, v) \in \mathbb{Z}_{12} \times \mathbb{Z}_{2q}$ with $u \equiv v \pmod 2$ and $\gamma(u, v) = (u+6, -v+6)$ without calling `surface.py` or `census.py`:

| $q$ | $N = 6q$ | Bipartite | $|E|$ | Triangles | $\max(A^2)$ | $\sum \kappa_{\mathrm{OR}}^2$ | `sum_cong` | $|\mathrm{Aut}|$ (`bliss`) | $|\mathrm{Aut}|$ (NetworkX `GraphMatcher`) | Iso to `A01` |
|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| 3 | 18 | True | 36 | 0 | 2 | `0.0` | 0 | 24 | **24** | True |
| 4 | 24 | True | 48 | 0 | 2 | `0.0` | 0 | 24 | **24** | True |
| 5 | 30 | True | 60 | 0 | 2 | `0.0` | 0 | 24 | **24** | True |
| 6 | 36 | True | 72 | 0 | 2 | `0.0` | 0 | 24 | **24** | True |
| 7..12 | 42..72 | True (6/6) | $12q$ | 0 (6/6) | 2 (6/6) | `0.0` (6/6) | 0 (6/6) | 24 (6/6) | — | True (6/6) |

- **Metric & curvature check in Step 2.1**: In $(u, v)$ coordinates, the $\mathbb{Z}^2$ $\ell_1$-norm is $|x|+|y| = \max(|u|, |v|)$, so every nonzero element of $\Lambda = \langle (12, 0), (0, 2q) \rangle$ has length $\ge \min(12, 2q) \ge 6$ and every glide shifts $u$ by $\ge 6$, guaranteeing systole $\ge 6$ and injectivity radius $\ge 3$. Because $G_q$ is bipartite, non-common neighbors across any edge have odd distance $\in \{1, 3\}$; systole $\ge 6$ forbids any new distance-$1$ shortcut (which would create a non-contractible 4-cycle), so pairwise distances in the Wasserstein-1 transport problem match $\mathbb{Z}^2$ identically, giving $\kappa_{\mathrm{OR}} \equiv 0$. Since $\Gamma_q$ has glides exclusively along $u$, no $90^\circ$ rotation normalizes $\Gamma_q$ even at $q = 6$, fixing $|\mathrm{Aut}(G_q)| = 24$ for all $q \ge 3$ and $a_{6q} \ge 2/24 = 1/12$. **VERIFIED.**
- **Residue anchors**: Independently confirmed:
  - $N = 18$: `torus-6-3-3` (`144`), `torus-18-5-1` (`36`), `diagonal-6-3-0` (`24`) $\implies a_{18} = 2(\frac{1}{144}+\frac{1}{36}+\frac{1}{24}) = \frac{11}{72}$.
  - $N = 20$: `torus-10-4-2` (`80`) $\implies a_{20} = \frac{1}{40}$.
  - $N = 22$: `torus-22-5-1` (`44`) $\implies a_{22} = \frac{1}{22}$.
- **Step 2.3 Stirling & convolution inequalities (every constant checked)**:
  - Negative binomial coefficient: $[y^M] \frac{c_0^r y^{3r}}{r!(1-y)^r} = \frac{c_0^r}{r!}\binom{M-2r-1}{r-1} \ge \frac{c_0^r(M-3r)^{r-1}}{r!(r-1)!}$. Exact.
  - With $c_0 = 1/12$, $M \ge 48$, $r = \lfloor \sqrt{M/12} \rfloor \ge 2$: $3r \le \frac{\sqrt{3}}{2}\sqrt{M} \le \frac{M}{8} < \frac{M}{2}$. Exact.
  - Stirling upper bounds: By Robbins' bound, $r! \le \sqrt{2\pi} e^{1/(12r)} r^{r+1/2} e^{-r} \le e\, r^{r+1/2} e^{-r}$ for all $r \ge 1$ ($\sqrt{2\pi} e^{1/24} \approx 2.613 < e \approx 2.718$), and dividing by $r$ gives $(r-1)! \le e\, r^{r-1/2} e^{-r}$; their product is $r!(r-1)! \le e^2 r^{2r} e^{-2r}$. Exact.
  - Exponential factor: $1 - u \ge e^{-2u}$ holds for all $u \in [0, 1/2]$ (derivative of $\ln(1-u)+2u$ is $(1-2u)/(1-u) \ge 0$), so $(1 - 3r/M)^r \ge e^{-6r^2/M} \ge e^{-6c_0} = e^{-1/2}$. Combined with $e^{-2}$ gives $e^{-5/2}$; replacing $2\lfloor\sqrt{M/12}\rfloor > 2\sqrt{M/12} - 2 = \frac{\sqrt{6M}}{3\sqrt{2}} - 2$ gives $e^{-9/2}$. Exact.
  - Residue-class convolution for even $N \ge 310$: $r_0 \in \{0, 20, 22\}$ gives $M = (N - r_0)/6 \ge (310 - 22)/6 = 48$, and since $20, 22 \notin 6\mathbb{Z}$, $\exp(F) \ge a_{r_0} x^{r_0}\exp(F - a_{r_0} x^{r_0})$ retains all $6q$ terms, yielding $z_N \ge \frac{1}{40}\frac{e^{-9/2}}{N/6}\exp(\frac{\sqrt{N-22}}{3\sqrt{2}}) = \frac{3}{20}\frac{e^{-9/2}}{N}\exp(\frac{\sqrt{N-22}}{3\sqrt{2}})$. Exact.
  - Part 3 ratio: $a_N / z_N \le \frac{5/2}{3/20} e^{9/2} N(1+\ln N)\exp(-\frac{\sqrt{N-22}}{3\sqrt{2}}) = \frac{50}{3} e^{9/2} N(1+\ln N)\exp(-\frac{\sqrt{N-22}}{3\sqrt{2}})$. Theorem 18 writes $100\, e^{9/2}$ (strictly valid since $50/3 < 100$, conservative by $6\times$). **VERIFIED.**

### 3.4 Part 4 Audit — Sub-Extensive Topological Selection Cure

- Each $r$-component ground state on $N$ labelled vertices contributes $\frac{\varepsilon^{r-1}}{r!} \sum_{k_1+\dots+k_r=N} a_{k_1}\cdots a_{k_r}$, giving $z_N(\varepsilon) = \varepsilon^{-1}[x^N]\exp(\varepsilon F(x))$. Exact.
- Using $a_k \le U_N = \frac{5}{2}(1+\ln N)$ and $\binom{N-1}{r-1} \le \frac{N^{r-1}}{(r-1)!}$ yields $z_N(\varepsilon) - a_N \le U_N \sum_{r \ge 2} \frac{\xi^{r-1}}{r!(r-1)!}$ where $\xi = \varepsilon N U_N$. Exact.
- Since $\frac{1}{r!(r-1)!} \le \frac{1}{2}$ for all $r \ge 2$, whenever $\xi \le 1/2$ the series is bounded by $\frac{\xi}{2}\sum_{j \ge 0} \xi^j = \frac{\xi}{2(1-\xi)} \le \xi$. Exact.
- Dividing by $z_N(\varepsilon) \ge a_N \ge c_{\min}$ yields $1 - P_{\mathrm{eq},\alpha}(\text{connected}) \le \frac{U_N \xi}{c_{\min}} = \frac{25}{4 c_{\min}} N (1 + \ln N)^2 e^{-\beta\alpha(N)}$, which vanishes (along with $\xi \to 0$) whenever $\beta\alpha(N) - \ln N - 2\ln(1+\ln N) \to +\infty$. Notice why $\beta\alpha(N) \sim \ln N$ beats $\ln z_N(1) \sim \sqrt{N}$: the dominant $r \sim \sqrt{N}$ multi-component configurations pay $(r-1)\beta\alpha(N) \sim \sqrt{N}\ln N \gg \sqrt{N}$, while the hardest competitor is the $r = 2$ sector whose weight is $O(N (\ln N)^2)$. **VERIFIED — ZERO HIDDEN ASSUMPTIONS.**

### 3.5 Minor Non-Blocking Expositional Polish Items (Recommended for Next Editorial Pass)

1. **Case 1B(2) coordinate typo**: Line 70 writes "$\gamma(0, 0) = (p, 0)$ must preserve $u \bmod 2$" inside the $(u, v)$-coordinate paragraph; in $(u, v)$ coordinates $\gamma(0, 0) = (p, p)$ (it is $(p, 0)$ in $(x, y)$ coordinates).
2. **Explicit exclusion of rhombic $\Lambda$ & positivity on $36 \le N \le 308$**: Adding two sentences noting (a) centered-rectangular translation sublattices force pure reflections (torsion) and (b) $z_N > 0$ for all even $N \in [36, 308]$ (since $N - r_0 \in 6\mathbb{Z}_{\ge 3}$ for $r_0 \in \{0, 20, 22\}$) makes the transition from $N \ge 310$ to $N \ge 36$ completely self-contained.
3. **Part 3 constant**: $\frac{5/2}{3/20} = \frac{50}{3}$ can replace the conservative $100$ (tightening the prefactor by $6\times$).
4. **Part 4 conditioning notation**: Writing $P_{\mathrm{eq},\alpha}(\text{connected} \mid H_0 = -cN)$ clarifies that one conditions on the unperturbed flat-surface ground-state manifold $H_0 = -cN$ at finite effective fugacity $\varepsilon_N = e^{-\beta\alpha(N)}$ (conditioning on $H_\alpha = -cN$ would trivially force $c(G) = 1$).

---

## 4. Check 3 — Independent Verification, Bit-Exact Replays & Artifact Audit

### 4.1 Standalone 36/36 + EGF Verification (`reports/verification/check_052.py`)

Command: `..\project-emergence\.venv\Scripts\python.exe reports/verification/check_052.py`  
Exact output (`87.8 s`, exit code `0`):
```text
EXP-052 FULL 36/36 + Theorem 18 EGF standalone check (87.8s): max_raw_diff=0.000e+00 | max_egf_diff=0.000e+00 | max_reagg=0.000e+00 | hysteresis_p=2.441e-04 | mismatches=0
```

### 4.2 From-Scratch Bit-Exact Trajectory Replays (`SeedSequence([52052, 109])`)

Two primary `N = 48` PT trajectories (`240` rounds $\times$ `12` replicas $\times$ `1,200` steps/round + `20,000`-step quench = `3,476,000` MC steps each) were replayed independently from scratch directly from `SeedSequence([52052, 109])` without reading `final_graphs.npz` until final assertion:

| Replayed Trajectory | Replay Time | `A` Bit-Exact | `S` Bit-Exact | `final_energy` | `cold_conn_frac` | `round_trips` | `cold_mean_gap` | Terminal `a01_key` |
|---|---:|:---:|:---:|---:|---:|---:|---:|---|
| `pt_from_two_lobe_er_N48_s0` | `43.4 s` | **`True`** | **`True`** | `-288.0` (exact) | `1.0` (exact) | `5` (exact) | `3.145833` (exact) | `torus-16-7-3` (compact) |
| `pt_from_two_tori_N48_s0` | `21.4 s` | **`True`** | **`True`** | `-288.0` (exact) | `0.0` (exact) | `0` (exact) | `0.000000` (exact) | `''` (`2` exact `N=24` components) |

Additionally, `results/EXP-052/pt_fusion_movie_data.json` (`10` frames/arm for `N = 48, s0`) was verified against `final_graphs.npz`: `n_components` evolves as `[2, 1, 1, 1, 1, 1, 1, 1, 1, 1]` for `pt_from_two_lobe_er` (fusing by round `10`) and `[2, 2, 2, 2, 2, 2, 2, 2, 2, 2]` for `pt_from_two_tori`, with terminal `quench` frames matching `final_graphs.npz` bit-for-bit (`A_eq = S_eq = True` on both arms).

### 4.3 Budgets & Visual Inspection

- **Output size budget**: All `8` saved artifacts (`final_graphs.npz` `26.8 KB`, `pt_fusion_movie_data.json` `280.5 KB`, `runs.csv` `13.2 KB`, `summary.json` `7.0 KB`, `theorem18_egf_table.csv` `5.1 KB`, `exp052_free_topology_pt_fission.png` `280.8 KB`, `exp052-macro-fusion-vs-two-tori.gif` `522.5 KB`, `exp052_macro_fusion_vs_two_tori_live.html` `53.2 KB`) total **`1,189,084` bytes (`1.134 MB <= 15 MB`, `7.6%` of budget — PASS)**.
- **Wall-clock budget (minor overrun flagged)**: `summary.json["runtime_seconds"] = 262.76 s` vs `SPECIFICATION.md`'s soft `<= 240 s` target (`+22.76 s` / `+9.5%`). Flagged transparently; does not affect scientific validity or any pre-registered gate.
- **Visual inspection of `visualizations/figures/exp052_free_topology_pt_fission.png`**: Banner accurately reflects `H088a: PASS | H088b: PASS | H088c: PASS`, Panel A clearly displays the exact Theorem 18 curve alongside the `T = 0.28` PT endpoints, Panel D honestly displays the single `rw = 4` outlier (`pt_from_two_lobe_er_N64_s1`) alongside reference markers with zero clipping. Minor cosmetic nit: in Panel C, two `round_trips = 8` markers (`ER N=64 s3` and `Two-lobe ER N=64 s4`) slightly overlap the top-center legend text.

---

## 5. Forensic Inspection of Anomalies, Convergence & Physical Scope

### 5.1 Structural Dissection of the Two Pinched `N = 64` Runs (`pt_from_er_N64_s2` & `pt_from_two_lobe_er_N64_s1`)

Exact spectral Fiedler partitioning, defect-distance localization, and BFS shell forensics reveal that **both** sub-threshold / narrow-width `N = 64` PT runs are genuine **two-lobe connected-sum dumbbells ($M_{N_1} \# M_{N_2}$)**—the exact same free-topology kinetic trap discovered in `EXP-050`:

| Forensic Metric | `pt_from_er_N64_s2` (`bal_cut = 8`) | `pt_from_two_lobe_er_N64_s1` (`reeb_1width = 4`) |
|---|---|---|
| Exact `32 + 32` MILP `bal_cut / dual_lb` | **`8 / 8`** (`min_bal_cut_dual_lb = 8`) | `10 / 10` (bisection cuts across 40-vertex lobe) |
| Exact `reeb_1width` / `d_s_loc_15` / `diam` | `6` / `1.6258` / `9` | **`4`** / `1.6483` / `8` |
| **Fiedler Spectral Neck (`k, 64 - k`)** | **`(30, 34)` with `6` cut edges** | **`(40, 24)` with `4` cut edges** |
| Cut Edges | `[(6,62),(10,34),(14,38),(17,32),(18,47),(33,39)]` | `[(8,47),(18,42),(22,56),(23,51)]` |
| Laplacian Gap ($\lambda_2$, $\lambda_3$, ratio $\lambda_3/\lambda_2$) | `0.1607`, `0.4896` (**`3.05x`**) | `0.1259`, `0.5748` (**`4.57x`**) |
| Induced Lobes (`|E|_L, |E|_R`, `diam_L, diam_R`) | Both connected (`57, 65`, `diam = 6, 6`) | Both connected (`78, 46`, `diam = 8, 6`) |
| Non-Flat Defect Edges (`kappa` histogram) | `16` (`16x -0.25`, `H_gap = 10.00`) | `8` (`4x -0.25, 4x +0.25`, `H_gap = 5.00`) |
| **Defect Distance to Fiedler Cut (`d=0 / d=1 / d>=2`)** | **`12 / 4 / 0` (`100%` within `d <= 1` of neck!)** | **`8 / 0 / 0` (`100%` directly on the 4-edge neck!)** |
| BFS Shell Profile (witness root) | `[1, 4, 8, 9, 7, 7, 10, 10, 6, 2]` (root `23`) | `[1, 4, 8, 12, 11, 6, 6, 10, 6]` (root `11`) |
| **Diagnosis** | **Connected-sum `30 + 34` dumbbell** | **Asymmetric `40 + 24` umbilical dumbbell** |

### 5.2 Intra-Component Topological Metamorphosis Inside `pt_from_two_tori`

Inspecting the exact `A01` isomorphism classes of all `24` terminal components across the `12` `pt_from_two_tori` ladders reveals a striking non-trivial finding: **the two-tori replicas are NOT statically frozen in their initial adjacency matrices.**

- At **`N = 48`** (all `6` seeds initialized in `torus-6-2-4` $\sqcup$ `torus-6-2-4`): `9/12` individual 24-vertex components mutated into **different** exact flat-surface classes (`torus-24-5-1` x2, `torus-24-7-1` x2, `torus-8-3-3` x2, `diagonal-6-4-0` x2, `diagonal-8-3-0` x1 — including **orientability-flipping transitions from tori $T^2$ to Klein bottles $K^2$**!).
- At **`N = 64`** (all `6` seeds initialized in `torus-8-2-4` $\sqcup$ `torus-8-2-4`): `4/12` individual 32-vertex components mutated (`diagonal-8-4-0` x2, `torus-32-7-1` x1, `torus-32-5-1` x1).
- In `pt_from_two_tori_N48_s3`, the ladder even completed **`round_trips = 2`** (ending in `['torus-24-7-1', 'torus-8-3-3']`) while still remaining `cold_conn_frac = 0.0`. Thus individual components can remodel internally via intermediate-temperature exchanges (`med_swap_acc = 0.50–0.61`), yet the two-component sector remains separated from the single-component fluid sector by the first-order crystal-fluid latent-heat barrier (`round_trips` collapsed `12x` at `N = 48` and completely to `0/6` at `N = 64`).

### 5.3 Convergence, Crystal Yield & Mixing Bottlenecks (`pt_from_er` vs `pt_from_two_lobe_er`)

| Arm & Size | `cold_mean_gap` (Per-Seed) | Mean Gap | Terminal Exact Crystals | `round_trips` (Per-Seed) | `min_swap_acc` (Per-Seed) |
|---|---|---:|---:|---|---|
| `pt_from_er_N48` | `[0.00, 0.00, 0.00, 0.63, 4.58, 0.00]` | `0.87` | `5/6` (`83.3%`) | `[4, 4, 6, 5, 5, 3]` (`4.50`) | `[0.192, 0.217, 0.150, 0.233, 0.383, 0.125]` |
| `pt_from_two_lobe_er_N48` | `[3.15, 4.90, 4.06, 0.00, 5.10, 0.00]` | `2.87` | `4/6` (`66.7%`) | `[5, 4, 2, 4, 4, 5]` (`4.00`) | `[0.433, 0.400, 0.408, 0.258, 0.450, 0.392]` |
| `pt_from_er_N64` | `[7.60, 11.67, 11.77, 8.54, 13.81, 12.29]` | `10.95` | **`0/6` (`0.0%`)** | `[4, 6, 3, 8, 6, 3]` (`5.00`) | `[0.283, 0.333, 0.292, 0.350, 0.383, 0.267]` |
| `pt_from_two_lobe_er_N64` | `[14.69, 5.00, 10.83, 12.08, 12.40, 6.56]` | `10.26` | **`0/6` (`0.0%`)** | `[5, 7, 5, 4, 8, 4]` (`5.50`) | `[0.392, 0.158, 0.358, 0.367, 0.325, 0.142]` |

Key convergence observations:
1. At `N = 48`, `pt_from_two_lobe_er` has a `2.00` higher `cold_mean_gap` than `pt_from_er` (`2.87` vs `0.87`, inside the `<= 3.0` gate), reflecting a residual finite-time annealing lag after macro-fusion (though after the 20,000-step quench both arms reach high crystal yield: `5/6` vs `4/6`).
2. At `N = 64`, both arms converge closely in energy (`10.95` vs `10.26`, diff `0.69`), but **neither arm produces an exact `H = -384` crystal (`0/12` vs `2/12` in `EXP-050`)** because each PT replica runs only `288,000` steps (`~6.7x` shorter than `EXP-050`'s `2.07M`-step annealing schedule), and `min_swap_acc` dips to `0.14–0.16` on individual `N = 64` seeds at the melting crossover.

### 5.4 Strict Physical Scope Boundaries (What `EXP-052` Proves vs Does NOT Prove)

- **What `EXP-052` + Theorem #18 PROVE**:
  1. Exact $T \to 0$ Boltzmann equilibrium under ANY purely additive extensive flat-manifold Hamiltonian shatters asymptotically into disconnected components as $P_{\mathrm{eq}}(\text{connected}) = O(N(1+\ln N)e^{-\sqrt{N-22}/(3\sqrt{2})}) \to 0$ (already flipping to `63.9%` disconnected at `N = 96` and `75.5%` at `N = 120`), while a sub-extensive component penalty $\beta\alpha(N) = \ln N + 2\ln(1+\ln N) + \omega(1)$ restores $P_{\mathrm{eq},\alpha} \to 1$.
  2. Under unconstrained finite-temperature PT (`T in [0.28, 1.35]`), balanced disjoint two-lobe ER graphs (`N/2 + N/2`) spontaneously fuse into a single connected 2D sheet (`12/12` across `N = 48, 64`, matching ER starts), proving macro-component fusion occurs dynamically in the disordered phase without any connectivity guard.
  3. Starting from exact zero-energy `two_tori` exposes a severe first-order crystal-fluid latent-heat hysteresis barrier (`0/12` fused, `p = 2.441e-04`, collapsed round trips), proving that `240`-round PT at `T_max = 1.35` cannot freely equilibrate across the crystal-fluid coexistence barrier between the 1-component and 2-component ground-state sectors.
- **What `EXP-052` does NOT prove**:
  1. It does **NOT** measure the equilibrated finite-$T$ Boltzmann ratio between 1-component and 2-component sectors (since `er`/`two_lobe_er` sit at `100%` connected while `two_tori` sits at `0%` connected — pure hysteresis, not equilibrium ergodicity across the barrier).
  2. It does **NOT** solve `N = 64` exact crystallization (`0/12` exact flat manifolds at `N = 64`, and connected-sum dumbbells still appear).
  3. It does **NOT** remove the explicit soft valence prior $\lambda \sum_i (d_i - 4)^2$ or nonlocal global 2-switch / Wolff moves.
  4. It does **NOT** justify promoting Stage 2 `SPACE` beyond **`3/4`**.

---

## 6. Final Binding Certification Table

| Item / Hypothesis | Binding Verdict | Key Verified Quantitative Evidence |
|---|---|---|
| **Proposed Theorem #18** (`unconstrained_flat_surface_fission_theorem.md`) | **`ACCEPT WITH MINOR PATCHES` (`[DERIVED]`, `proved_theorems: 17 -> 18`)** | Parts 1–4 mathematically rigorous; `diagonal(6,q,0)` from-scratch `|Aut|=24` (`q=3..6` NetworkX `GraphMatcher`); `100%` match with `checkerboard_masses(N)` on `N=18..120`; 4 minor non-blocking expositional polish notes |
| **`H088a`** (`exact_equilibrium_fission_theorem18_table`) | **`OBSERVED` (`PASS`)** | `6/6` checks pass; `max_egf_diff = 0.000e+00`; `P_eq(conn)`: `100%` (`N=18,24,32`), `85.34%` (`48`), `62.14%` (`64`), `36.08%` (`96`), `24.50%` (`120`) |
| **`H088b`** (`spontaneous_macro_fusion_and_pt_mixing_from_two_lobe_er`) | **`OBSERVED` (`PASS`)** | `14/14` checks pass; `12/12` balanced two-lobe ER macro-fused (`cold_conn_frac = 1.00`), `rt = 4.0–5.5`, `frac_flat = 0.981 / 0.891`, `d_s_loc_15 = 1.792 / 1.827`, `rw = 6.00 / 5.67` |
| **`H088c`** (`first_order_two_universe_hysteresis_vs_disordered_fusion`) | **`OBSERVED` (`PASS`)** | `9/9` checks pass; `12/12` two-tori locked (`cold_conn_frac = 0.00`, `gap = 0.00`), `rt = 0.33 / 0.00`, paired sign test `12/12` (`p = 2.441e-04 < 0.001`) |
| **Standalone Verification & Bit-Exact Replays** | **`PASS`** | `pytest`: `4/4`; `check_052.py`: `max_raw_diff = 0`, `max_egf_diff = 0`, `max_reagg = 0`, `mismatches = 0`; `2/2` bit-exact PT replays (`A_eq = S_eq = True`); runtime `262.76 s` (`+9.5%` soft overrun flagged) |
| **Evidence Ledger (`Stage 2 SPACE`)** | **Unchanged: `14/28` (`SPACE: 3/4`)** | Conservative governance strictly upheld |
