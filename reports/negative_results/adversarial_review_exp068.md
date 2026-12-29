# Adversarial Audit (Role 6) — Proof Referee Report on Proposed Theorem #25 (Lean 4.37.1 Formalization) & Independent Skeptical Verification of EXP-068 (`H097a`, `H097b`, `H097c`)

**Reviewer**: Role 6 (Hostile Independent Skeptical Referee & Lean 4 Proof Auditor)  
**Date**: 2026-12-29  
**Audited Commits & Immutable Artifacts**:
- **Commit 1 — Pre-Registration, Proposed Theorem #25, Lean 4 Core & Theorem #18 Sharpness Patch**: `b3fa27b` (`2026-12-29 04:03:52 UTC`) — `experiments/EXP-068/SPECIFICATION.md`, `mathematics/proofs/universal_magnetization_gap_pt_theorem.md`, `mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean`, `mathematics/lean/CheckAxioms.lean`, `mathematics/lean/EmergenceProofs.lean`, `mathematics/lean/README.md`, `mathematics/proofs/unconstrained_flat_surface_fission_theorem.md`
- **Commit 2 — Runner, Pre-Data Tests, Verifier & Visualizers**: `4e22260` (`2026-12-29 04:06:33 UTC`) — `experiments/EXP-068/run_exp068.py`, `tests/test_exp068.py`, `reports/verification/check_068.py`, `src/emergence/visualize_exp068.py`, `assets/render_exp068_movie.py`
- **Commit 3 — Primary Data, Visuals & Two Disclosed Post-Run Hygiene Patches**: `bf4f37c` (`2026-12-29 04:40:50 UTC`) — `results/EXP-068/*`, `assets/exp068-hremd-wedge-local.png`, `assets/exp068-hremd-crystallization.gif`, plus narrow disclosed updates to `src/emergence/visualize_exp068.py` (honest suptitle) and `reports/verification/check_068.py` (interval-consistent MILP timeout handling)

---

## 1. Executive Summary & Binding Verdicts

1. **Proposed Theorem #25 Certification Verdict — `ACCEPT WITH PATCHES` (`[FORMALLY VERIFIED]` Lean 4.37.1 Core across `7` new theorems, advancing total verified Lean 4 core theorems `24 -> 31`; advances `proved_theorems: 24 -> 25` strictly upon applying the three mandatory prose patches below at merge time)**:
   - **Independent Lean 4.37.1 Kernel Audit**: `pytest -v tests/test_lean_proofs.py tests/test_exp068.py` passed **`6/6` (`10.65 s`)**, `lake build` succeeded cleanly, and direct execution of `lake env lean CheckAxioms.lean` audited all **`31`** theorems across `7` modules with **zero `sorry`**, **zero `admit`**, **zero `native_decide`**, and **zero custom axioms**. All `7` theorems in `MagnetizationEnergyGap.lean` rely exclusively on standard Lean 4 core axioms `[propext, Classical.choice, Quot.sound]`.
   - **Core Mathematics Verified Airtight**: Part 1's vertexwise discrete-convex bound $2(f(d)-f(4)) \ge \Delta|d-4|$, Part 2's universal non-bipartite magnetization energy gap $H(G, S) - N f(4) \ge 2\Delta|M| + (2|J|-\Delta)E_{\mathrm{frust}}(G, S) \ge 2\Delta|M|$ (with $2|J| - \Delta > 12\alpha > 11\alpha > 0$, holding for all finite simple graphs including $N = 3, 4$, odd $N$, disconnected graphs, and isolated vertices $d_v = 0$), and the exact H-REMD swap log-weight identities in Parts 3 and 4 are mathematically exact.
   - **Three Genuine Prose/Boundary Bugs Caught (Mandatory Patches Before Merge Certification)**:
     1. **Part 2 Item 2 (`even N >= 12` threshold bug)**: Claims the balanced $M = 0$ flat 2D ground manifold ($H = N f(4)$) exists at *every even $N \ge 12$*. **False for $\gamma, \eta > 0$**: no bipartite Ricci-flat 2D ground state exists at $N \in \{12, 14, 16\}$ (verified directly: even $C_4 \times C_4$ at $N = 16$ has $\kappa_{\mathrm{OR}}^{(1/2)} = +1/4 \neq 0$, $\sum \kappa^2 = 2.0$). By Theorems 18 and 24, the true threshold for Ricci-flat 2D ground manifolds is **`even N >= 18`** (whereas for $\gamma = \eta = 0$, 4-regular bipartite graphs already exist from `even N >= 8` via $K_{4,4}$).
     2. **Part 2 Item 3 bullet 1 (infeasible symmetric sharpness witness on $N/5 < |M| \le N/4$)**: Claims that for every even $N$ and even $2 \le |M| \le N/4$, equality $2\alpha|M|$ is attained by placing $2|M|$ vertices of degree $3$ in $V_+$ and $2|M|$ vertices of degree $5$ in $V_-$. **Refuted whenever $N/5 < |M| \le N/4$** (e.g., $N = 8, |M| = 2$ has $|V_-| = 3 < 4 = 2|M|$; $N = 16, |M| = 4$ has $|V_-| = 6 < 8$; $N = 36, |M| = 8$ has $|V_-| = 14 < 16$). The symmetric $(2|M|, 2|M|)$ witness holds on **`2 <= |M| <= N/5`**; across the full sharp range $2 \le |M| \le N/4$, equality requires an asymmetric split $a_3 \le |V_+|, b_5 \le |V_-|$ with $a_3 + b_5 = 4|M|$ (e.g., $K_{5,3}$ at $N = 8, |M| = 2$ with $a_3 = 5, b_5 = 3$, exact slack `0.0`).
     3. **Part 4 structural & physics corrections**: Part 4 is an **alternative / companion** H-REMD family, not a literal "specialization" of Part 3 (it keeps $\alpha$ unscaled, introduces the undefined symbol $\mu_r := (1 - \lambda_r)|J|$, and uses a single common $\beta$ rather than strictly increasing $T_0 < \dots < T_{R-1}$); Section 3 lacks a `Proof of Part 4` subsection; and Part 4 item 2's claim that unit bipartite swap rate *"enables rapid spin-magnetization ($M \to 0$) transport from the low-$\lambda$ paramagnetic replica straight to $r = 0$"* overstates the mechanism because exact $H_{\mathrm{base}}$ cancellation removes the thermodynamic swap bias favoring $M = 0$ over $|M| = 2$ between bipartite replicas (refuted empirically by `EXP-068`).
   - **Theorem #18 Sharpness Patch (`b3fa27b`)**: Audited and **`APPROVED`**.

2. **EXP-068 Pre-Registered Gate Verdicts — `H097a [REFUTED]`, `H097b [REFUTED]`, `H097c [REFUTED]` (`0/3 PASS`)**:
   - **`H097a` (`REFUTED`)**: Passes `H097a.1` (`42/42` single-component conservation with zero Tarjan/BFS, zero Wolff, zero target-4, zero global moves; `42/42` exact Lean 4 universal energy gap compliance with `0` violations) and passes all `7` swap-pair connectivity thresholds (`17.2%–46.3% > 2%`), `16/16` exact bipartition (`frust = 0`), and four of five $N = 48$ intrinsic-geometry gates (`frac_d4 = 0.9444 >= 0.93`, `rms_kappa = 0.0690 <= 0.09`, `d_s_loc_15 = 1.6864 >= 1.65`, `reeb_1width = 6.00 >= 5.50`). **Fails** `H097a.2` on `|M| == 0` (`10/16` vs `>= 14/16`), **fails** `H097a.3` on $N = 36$ crystals (`3/10` vs `>= 5/10`), $N = 36$ `frac_d4` (`0.9000` vs `>= 0.94`), and archived $N = 48$ MILP `opt >= 10` (`4/6` vs `6/6` due to 30s timeouts under 4-worker contention on `s0, s1`; standalone `check_068.py` certifies exact `13, 13, 12, 12, 12, 12` — all `6/6 >= 10`).
   - **`H097b` (`REFUTED`)**: Paired against `single_replica_wedge_local_ref` (`16` runs), Frustration-H-REMD fails every paired superiority criterion: `|M| == 0` is `10/16` vs `8/16` (`5` wins, `3` losses, one-sided sign test `p = 0.36328 >= 0.05`); `frac_d4` is `5` wins vs `5` losses (`p = 0.62305 >= 0.05`); and exact non-thin flat 2D crystals are `3/10` vs `5/10` at $N = 36$ and `4/16` vs `5/16` pooled.
   - **`H097c` (`REFUTED` — narrow 1-seed miss)**: Spinless control produces `0/10` crystals and `0/10` bipartite graphs (`PASS`), and paired bipartition passes decisively (`10/10` wins, `p = 0.000977 < 0.002`), with H-REMD mean `rms_kappa = 0.0583` vs control `0.0933`, **but** paired `rms_kappa` wins are `8/10` (`p = 0.05469 >= 0.05`), missing `< 0.05` by a single seed because `2` `|M|=2`-frozen runs (`N=36 s=3` and `N=48 s=1`) incur forced curvature distortion from their `8` degree defects.

3. **Landmark Authenticated Positive Discovery & Forensic Physics Verification**:
   - **Standalone verification**: `reports/verification/check_068.py` passed with **`0` mismatches across all `42/42` graphs**, exact independent HiGHS LP curvatures, `6/6` certified-optimal $N = 48$ MILPs (`13, 13, 12, 12, 12, 12`), and **`2/2` bit-exact full replays** (`max_raw_diff = 7.772e-16`, `209.0 s`).
   - **First-ever zero-target-4 + zero-Wolff + zero-Tarjan $N = 48$ flat 2D crystal (`hremd_wedge_local_2d_N48_s5`)**: Independently verified directly from `final_graphs.npz` as exact `48/48` degree `4`, connected, bipartite, `|M| = 0`, `frust = 0`, `sum_cong = 0`, `max |kappa| = 0.000e+00`, exact graph-isomorphic to first-principles **`diagonal-6-8-0`** (`systole = 6`), with certified optimal MILP min-bisection `12`.
   - **Exact `14/14` Lean 4 gap saturation**: All `14/14` (`100%`) imbalanced AF runs (`6` H-REMD, `8` single-replica) saturated $H_{\mathrm{ws}} - N f(4) = 2\Delta|M|$ with exact zero slack (`16.0` for `|M|=2`, `32.0` for `|M|=4`).
   - **Evidence Ledger Ruling**: **HELD UNCHANGED at `14/28`** (`SPACE = 3/4`, zero pillar upgrades). Certified theorems advance **`proved_theorems: 24 -> 25`** (and Lean 4 core theorems **`24 -> 31`**) upon applying the mandatory patches to Proposed Theorem #25 at merge time.

---

## 2. Check 1 — Git Chronology, Immutability, Disclosed Commit-3 Patches & Seed Provenance

### 2.1 Strict Pre-Registration Chronology

Linear git ancestry verified via `git log` and commit diffs on the clean working tree:

| Stage | Commit | Exact UTC Timestamp | Files Added / Changed | Audit Verdict |
|---|---|---|---|---|
| 1. Pre-Registration, Proposed Theorem #25, Lean 4 Core & Theorem #18 Note | `b3fa27b` | `2026-12-29 04:03:52 UTC` | `SPECIFICATION.md` (`77` lines), `universal_magnetization_gap_pt_theorem.md` (`111`), `MagnetizationEnergyGap.lean` (`199`), `CheckAxioms.lean` (`+7`), `EmergenceProofs.lean` (`+1`), `mathematics/lean/README.md`, `unconstrained_flat_surface_fission_theorem.md` (`1` paragraph refined) | Strictly before code & data |
| 2. Runner, Pre-Data Unit Tests, Verifier & Visualizers | `4e22260` | `2026-12-29 04:06:33 UTC` | `run_exp068.py` (`722` lines), `test_exp068.py` (`199`), `check_068.py` (`205`), `visualize_exp068.py` (`161`), `render_exp068_movie.py` (`100`) | Strictly after spec (`+2m 41s`) & before data |
| 3. Primary Data, Warm-Paper Visuals & Two Disclosed Hygiene Patches | `bf4f37c` | `2026-12-29 04:40:50 UTC` | `results/EXP-068/*` (`94.1 KB`), `assets/exp068-hremd-wedge-local.png` (`293.8 KB`), `assets/exp068-hremd-crystallization.gif` (`986.9 KB`), plus disclosed patches in `visualize_exp068.py` (`4` lines) & `check_068.py` (`16` lines) | Strictly after code (`+34m 17s`) |

### 2.2 Post-Code Immutability & Audit of Disclosed Commit-3 Patches

- **Immutable core verified**: `git diff 4e22260..bf4f37c` on `experiments/EXP-068/SPECIFICATION.md`, `experiments/EXP-068/run_exp068.py`, `tests/test_exp068.py`, `mathematics/proofs/universal_magnetization_gap_pt_theorem.md`, `mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean`, and `mathematics/lean/CheckAxioms.lean` returned **empty output (`0` lines changed)**.
- **Disclosed Commit-3 Patch 1 (`src/emergence/visualize_exp068.py`)**: Replaced the pre-data aspirational suptitle (`"EXP-068: Strictly Local Frustration-H-REMD Breaks the Magnetization-Defect Bottleneck"`) with the accurate empirical headline (`"EXP-068: Frustration-H-REMD vs Single-Replica Strictly Local Crystallization (0/3 Gates; 1st N=48 Crystal)"`). **Ruled strictly legitimate and scientifically necessary.**
- **Disclosed Commit-3 Patch 2 (`reports/verification/check_068.py`)**: On `arch_opt == True` runs, the verifier still demands exact `(ub, lb, opt)` agreement; on `arch_opt == False` runs (the two `N = 48` runs `s0, s1` whose 30s MILP timed out under 4-worker CPU contention during the primary sweep), it verifies rigorous interval containment `arch_lb <= indep_lb <= indep_ub <= arch_ub` and prints `MILP_INFO`. Crucially, neither `runs.csv` nor `summary.json` was altered (retaining the honest primary score `n48_milp_opt_ge_10 = 4`). **Ruled strictly legitimate.**
- **Disjoint RNG seed stream**: Repository-wide scan of `experiments/EXP-*/` confirms `np.random.SeedSequence([68068, 139])` is strictly disjoint from every prior experiment (`EXP-001e..064`, including `EXP-064 [64064, 137]`).
- **Minor prose typo caught in `SPECIFICATION.md` (line 45)**: Arm 3 (`hremd_wedge_spinless_ctrl`) is described as having *"identical `-56N` flat ground-state energy"*. In fact, `-56N` is only the edge term $-\mu|E| = -28(2N)$; adding the wedge term $+\alpha N \binom{4}{2} = +24N$ yields the true flat ground-state energy $N f(4) = -32N$ (correctly coded in `run_exp068.py` as `f4 = -32.0`, matching `final_energy = -1152.0 = -32 * 36` and `-1536.0 = -32 * 48`).
- **Resource budgets**: Primary archive `results/EXP-068/` totals `96,365` bytes (`94.1 KB << 15 MB` budget). Wall time was `1776.66 s` (`4` workers) vs the `<= 1500 s` target (`1.18x` minor overrun, disclosed honestly in `summary.json`).
- **Prose hygiene**: Automated scan across all `9` `EXP-068` spec, proof, Lean, runner, test, verifier, and visualizer files confirms `0` Cyrillic characters and `0` forbidden model names.

---

## 3. Check 2 — Hostile Line-by-Line Audit of Proposed Theorem #25, Lean 4.37.1 Formalization & Theorem #18 Patch

### 3.1 Lean 4.37.1 Verification & Definition-Fidelity Audit

Running `pytest -v tests/test_lean_proofs.py tests/test_exp068.py` passed **`6/6` (`10.65 s`)**, and direct `lake env lean CheckAxioms.lean` audited all **`31`** theorems across `7` modules with zero `sorry` and zero custom axioms:

| Lean 4 Theorem (`MagnetizationEnergyGap.lean`) | Kernel Axioms | Definition Fidelity vs Prose (`universal_magnetization_gap_pt_theorem.md`) |
|---|---|---|
| `twoWedgeExcess_factored` | `propext`, `Classical.choice`, `Quot.sound` | Exact algebraic factorization $2(f(d)-f(4)) = (d-4)(\alpha(d-4) + 7\alpha - |J|)$ over `alpha J : Int`, `d : Nat`. |
| `vertex_wedge_excess_lower_bound` | `propext`, `Classical.choice`, `Quot.sound` | Exact discrete-convex bound $\Delta |d-4| \le 2(f(d)-f(4))$ over `Int` for $0 < \alpha, 6\alpha < |J| < 8\alpha$. Because the inequality is homogeneous of degree 1 in $(\alpha, |J|)$, `Int` $\implies \mathbb{Q} \implies \mathbb{R}$ automatically, matching the real-parameter prose proof. |
| `sum_wedge_excess_ge_delta_sumAbsDiff` | `propext`, `Classical.choice`, `Quot.sound` | Exact inductive list-sum lift of Part 1 over arbitrary finite degree lists `List Nat`. |
| `general_graph_magnetization_energy_gap` | `propext`, `Classical.choice`, `Quot.sound` | **High-fidelity universal bound**: proves both signs of $4\Delta(|V_+|-|V_-|) + (4|J|-2\Delta)(e_{++}+e_{--}) \le 2(H_{\mathrm{ws}} - N f(4))$ and $\ge 4\Delta||V_+|-|V_-||$ for arbitrary degree lists `dPlus, dMinus` and `ePM, ePP, eMM : Nat` satisfying handshaking. Holds for ALL finite simple graphs (connected/disconnected, bipartite/non-bipartite, $N \ge 0$, isolated vertices $d_v = 0$). |
| `pt_swap_log_weight_delta_exact` | `propext`, `Classical.choice`, `Quot.sound` | Exact antisymmetric PT swap exponent identity over `Int`. |
| `hremd_swap_log_weight_delta_exact` | `propext`, `Classical.choice`, `Quot.sound` | Exact antisymmetric H-REMD swap exponent identity for $H_r = \lambda_r E_{\mathrm{ws}} + E_{\mathrm{geom}}$ over `Int`. |
| `frust_hremd_decomposition_and_swap` | `propext`, `Classical.choice`, `Quot.sound` | Exact base-energy decoupling $H_r = (E_{\mathrm{base}} - |J||E|) + 2|J|\lambda_r E_{\mathrm{frust}}$ and exact swap cancellation $2\beta|J|(\lambda_0 - \lambda_1)(E_{\mathrm{frust},0} - E_{\mathrm{frust},1})$ over `Int`. |

- **Axiom-list inaccuracy in Section 4 (line 111)**: The prose claims *"standard Lean core `propext` / `Quot.sound` only"*, omitting **`Classical.choice`**, which `CheckAxioms.lean` reports on all `7` theorems in `MagnetizationEnergyGap` (introduced by `grind`/`omega`). `Classical.choice` is a standard Lean 4 core axiom permitted by `tests/test_lean_proofs.py`, so this is purely a prose omission to fix.
- **Scope boundary of Lean 4 vs prose**: As expected in dependency-free Lean 4 core, real-valued parameters $(\alpha, |J|, \beta, \lambda_r)$ and Markov-chain ergodicity/irreducibility/aperiodicity (Parts 3–4) are proved in prose (relying on Theorem 20) while all discrete-convex, combinatorial, and swap-exponent algebra is machine-checked in Lean 4.

### 3.2 Hostile Line-by-Line Audit of Parts 1–4 (Three Genuine Bugs Caught)

1. **Part 1 (Algebra & Equality Cases)**:
   - Algebra verified exact for all $\alpha > 0$, $|J| \in (6\alpha, 8\alpha)$, $d \in \mathbb{N}$. Note that one-sided equality also holds at $d = 3$ whenever $|J| \in (6\alpha, 7\alpha]$ and at $d = 5$ whenever $|J| \in [7\alpha, 8\alpha)$ (the prose sentence is strictly true as written since it does not say "only", though slightly incomplete).
2. **Part 2 Core Inequality & Edge Cases (`N = 3, 4`, disconnected graphs, `E_frust > 0`, non-integer $\alpha, |J|$)**:
   - Verified exact across every edge case: $N = 3, 4$, odd $N$, disconnected graphs, isolated vertices ($d_v = 0$ where $\binom{0}{2} = 0, f(0) = 0$), non-bipartite graphs with $E_{\mathrm{frust}} > 0$, and arbitrary real $\alpha > 0, |J| \in (6\alpha, 8\alpha)$ (since the proof relies solely on $d \in \mathbb{N}$). Moreover, the frustration coefficient actually satisfies the slightly stronger lower bound $2|J| - \Delta > 12\alpha > 11\alpha > 0$ (since $\Delta = |J| - 6\alpha$ on $(6\alpha, 7\alpha]$ gives $|J| + 6\alpha > 12\alpha$, and $\Delta = 8\alpha - |J|$ on $[7\alpha, 8\alpha)$ gives $3|J| - 8\alpha \ge 13\alpha$).
3. **MANDATORY CATCH 1 — Part 2 Item 2 (Line 36: False `even N >= 12` Threshold for Flat 2D Ground Manifolds)**:
   - The prose asserts: *"At $|J| = 7\alpha$, every minimally imbalanced even-$N$ configuration ($|M| = 2$) lies at least $+4\alpha$ above the balanced $M = 0$ flat 2D ground manifold at **every even $N \ge 12$**."*
   - **Refutation**: Under full $H(G, S)$ with $\gamma > 0, \eta > 0$, no bipartite Ricci-flat 2D ground manifold attaining $H = N f(4)$ exists for even $N \in \{12, 14, 16\}$. Even on $C_4 \times C_4$ ($N = 16$, bipartite, 4-regular, $\mathrm{sc} = 0$), every edge lies in a non-contractible 4-cycle giving exact HiGHS LP curvature $\kappa_{\mathrm{OR}}^{(1/2)}(e) = +1/4 \neq 0$ and $\sum \kappa^2 = 2.0 > 0$. By Theorems 18 and 24, the true minimum size for connected bipartite Ricci-flat 2D ground states is **`even N >= 18`** (while for $\gamma = \eta = 0$, 4-regular bipartite graphs already attain $N f(4)$ starting at `even N >= 8` via $K_{4,4}$). **Mandatory patch**: change `every even N >= 12` to **`every even N >= 18`**.
4. **MANDATORY CATCH 2 — Part 2 Item 3 Bullet 1 (Line 39: Infeasible Symmetric Sharpness Witness on $N/5 < |M| \le N/4$)**:
   - The prose asserts that for even $N$ and even $2 \le |M| \le N/4$ at $|J| = 7\alpha$, exact equality $2\alpha|M|$ is attained by bipartite graphs with *"$2|M|$ vertices of degree $3$ in the majority class, $2|M|$ vertices of degree $5$ in the minority class, and all remaining $N - 4|M|$ vertices of degree $4$."*
   - **Counterexample**: The minority class has $|V_-| = (N - |M|)/2$ vertices. Placing $2|M|$ degree-5 vertices in $V_-$ requires $2|M| \le (N - |M|)/2 \iff |M| \le N/5$. For every pair in $N/5 < |M| \le N/4$ — e.g. $(N, |M|) = (8, 2)$ ($|V_-| = 3 < 4$), $(16, 4)$ ($|V_-| = 6 < 8$), $(24, 6)$ ($|V_-| = 9 < 12$), or $(36, 8)$ ($|V_-| = 14 < 16$) — the stated witness is **combinatorially impossible**.
   - **Exact Resolution**: Sharpness of $2\alpha|M|$ DOES hold across the entire range $2 \le |M| \le N/4$, because equality requires only $d_v \in \{3, 4\}$ on $V_+$, $d_w \in \{4, 5\}$ on $V_-$, and $a_3 + b_5 = 4|M|$ with $a_3 \le |V_+|, b_5 \le |V_-|$ (feasible whenever $4|M| \le N$; verified explicitly on $K_{5,3}$ at $N = 8, |M| = 2$ with $a_3 = 5, b_5 = 3$, yielding exact slack `0.0`). **Mandatory patch**: restrict the symmetric $(2|M|, 2|M|)$ witness to $2 \le |M| \le N/5$, or state the general $(a_3, b_5)$ witness ($a_3 \le |V_+|, b_5 \le |V_-|, a_3 + b_5 = 4|M|$) for $2 \le |M| \le N/4$.
5. **Minor Catch — Part 2 Item 3 Bullet 2 (Line 40: $K_5$ Scope Under $\gamma, \eta > 0$)**:
   - $K_5$ with all spins $+1$ attains zero slack for $H_{\mathrm{wedge+spin}}$ ($\gamma = \eta = 0$, verified `20|J| == 20|J|`), but incurs $E_{\mathrm{geom}} > 0$ when $\gamma > 0$ or $\eta > 0$ ($\kappa = +1/4$, $(A^2)_{uv} = 3$). Clarify that $K_5$ witnesses zero slack for $H_{\mathrm{wedge+spin}}$ (and note that for full $H$ with arbitrary $\gamma, \eta \ge 0$, a Ricci-flat non-bipartite torus such as $C_7 \times C_7$ at $N = 49$ with all spins $+1$ achieves exact `sk2 = 0`, `sc = 0`, and `slack = 0.00e+00`, verified numerically across $(\alpha, |J|) \in \{(4, 28), (2, 13), (1, 7.5)\}$).
6. **Part 3 Detailed Balance & Ergodicity Audit**:
   - Swap acceptance exponent sign is exact. Irreducibility and aperiodicity on $\Omega_N^R$ hold rigorously (every replica's local kernel is irreducible and aperiodic on $\Omega_N$ by Theorem 20 Part 3 with strictly positive self-loops at $K_{1, N-1}$, every swap probability $\min(1, e^{\Delta}) > 0$ is strictly positive, and diagonal states $(X, \dots, X)$ are fixed by both even and odd swap sweeps with probability $1$).
   - **Minor expositional patch**: Consistent with Theorem 20 Part 3, distinguish factor-wise detailed balance (satisfied by each individual spin heat-bath step, each individual local graph move, and each even or odd disjoint-pair swap sweep) from global invariance of $\Pi$ under the asymmetric deterministic local sweeps and alternating even/odd swap rounds implemented in `run_exp068.py`.
7. **MANDATORY CATCH 3 — Part 4 Structural, Proof, and Physics Fixes**:
   - **Not a specialization of Part 3**: Part 4 keeps $\alpha$ unscaled (instead of $\lambda_r \alpha$), introduces $-\mu_r|E| = -(1-\lambda_r)|J||E|$ (and references `$\mu_0 = 0$` without defining $\mu_r$), and fixes a single common $\beta$ (violating Part 3's $T_0 < T_1 < \dots < T_{R-1}$). Reword as an **alternative / companion** H-REMD family, define $\mu_r := (1 - \lambda_r)|J|$ explicitly, add a `Proof of Part 4` subsection in Section 3, and change `"Parts 1–3"` to `"Parts 1–4"` in Section 4.
   - **Physics overclaim in Part 4 item 2**: Remove or qualify *"enabling rapid spin-magnetization ($M \to 0$) transport from the low-$\lambda$ paramagnetic replica straight to $r = 0$!"* Because $H_{\mathrm{base}}(G)$ cancels identically from $\Delta_{\mathrm{swap}}$, swaps between two bipartite states ($E_{\mathrm{frust}} = 0$) accept with probability $1$ symmetrically in both directions — providing **zero energetic swap bias** in favor of $|M| = 0$ over $|M| = 2$.

### 3.3 Audit of Theorem #18 Sharpness Patch (`b3fa27b`)

Inspecting `git show b3fa27b -- mathematics/proofs/unconstrained_flat_surface_fission_theorem.md` confirms the single-paragraph refinement cleanly clarifies that:
1. Part 4's $\beta\alpha(N) \ge \ln N + 2\ln(1 + \ln N) + \omega(1)$ is a **sufficient** condition (not necessary: exact-sector convergence for eventually nondecreasing $s_m = \beta\alpha(2m)$ holds iff $s_m - \ln N \to +\infty$, so $\ln N + \ln\ln N$ suffices);
2. Sub-extensive per-component penalties $s_m \sim \ln N$ still yield a $\Theta(N \ln N)$ worst-case total penalty $(c(G) - 1)s_m$ on maximally fragmented unions of 18-vertex sheets; and
3. Strictly local topology-conserving dynamics (Theorem 20) provide a third mechanism alongside kinetic freezing and global penalties.  
**Verdict on Theorem #18 patch: `APPROVED`.**

---

## 4. Check 3 — Independent Verification, First $N = 48$ Crystal & Forensic Physics Audit of `EXP-068`

### 4.1 Standalone Verifier (`check_068.py`) & Exact MILP Certification

Executing `reports/verification/check_068.py` independently confirmed:
- **`42/42` archived graphs verified (`0` mismatches, `max_raw_diff = 7.772e-16`, `209.0 s`)**: exact independent HiGHS LP curvatures, `sum_cong`, Hamiltonian energies, bipartition, frustrated edges, magnetization, Lean 4 universal gap bounds, `A01` classifications, `d_s_loc_15`, `reeb_1width`, and full gate re-aggregation matching `summary.json`.
- **`2/2` bit-exact full replays verified (`0` mismatches)**: both `hremd_wedge_local_2d_N36_s0` and `single_replica_wedge_local_ref_N36_s0` reproduced archived `(A, S)` bit-for-bit from scratch.
- **Exact `6/6` certified-optimal HiGHS MILP min-bisections on $N = 48$ `hremd_wedge_local_2d`**:
  - `s0`: archived timeout `[7, 16]` (`opt=False`) $\to$ independent exact optimum **`13`** (`opt=True`)
  - `s1`: archived timeout `[9, 13]` (`opt=False`) $\to$ independent exact optimum **`13`** (`opt=True`)
  - `s2, s3, s4, s5`: archived & independent exact optima **`12, 12, 12, 12`** (`opt=True`)
  - All `6/6` graphs strictly satisfy $b(G) \in \{12, 13\} \ge 10$; the archived gate failure (`4/6` vs `6/6`) is purely a 4-worker CPU-contention timeout artifact on `s0, s1` (honestly preserved in `runs.csv` and `summary.json`).

### 4.2 Independent Verification of the First-Ever Zero-Target-4 + Zero-Wolff + Zero-Tarjan $N = 48$ Flat 2D Crystal

Directly inspecting `A_hremd_wedge_local_2d_N48_s5` and `S_hremd_wedge_local_2d_N48_s5` from `results/EXP-068/final_graphs.npz`:
- `N = 48`, `|E| = 96`, `connected = True`, `bipartite = True`, exact `48/48` vertices of degree `4`.
- `max_{u < v} (A^2)_{uv} = 2`, `sum_cong = 0`, `frust = 0`, `M = 0`, exact `H = -1536.0 = 48 f(4)`.
- Independent HiGHS LP Ollivier–Ricci curvature across all `96` edges: **`max |kappa| = 0.000e+00`** (`96/96` flat edges).
- `A01` Deck classification: **`diagonal-6-8-0`** (`systole = 6`, `intermediate` shape).
- **First-principles graph isomorphism check**: Constructing the canonical diagonal-glide Klein bottle $\mathbb{Z}^2 / \Gamma$ directly in parity-locked $(u, v)$ coordinates ($\Lambda = \langle(12, 0), (0, 16)\rangle$, $\gamma(u, v) = (u + 6, -v + 6)$) yields **`nx.is_isomorphic == True`**, and independent HiGHS MILP certifies exact minimum balanced bisection **`12 == 12` (`opt = True`)**.
- **Verdict**: 100% authentic, zero-target-4, zero-Wolff, zero-Tarjan, strictly local $N = 48$ flat 2D crystal milestone.

### 4.3 Forensic Physics Root-Cause Analysis of `EXP-068`'s Negative Gate Outcomes

#### (a) Why Frustration-H-REMD (`10/16` `|M|=0`) Failed to Statistically Beat Single-Replica (`8/16`, `p = 0.363`) Despite `17%–46%` Swap Rates

Forensic inspection of `runs.csv` exposes a decisive three-part mechanism:
1. **`100%` Stage-A Magnetization Lock-In (`32/32` AF runs)**: Across every single run in both `hremd_wedge_local_2d` (`16/16`) and `single_replica_wedge_local_ref` (`16/16`), **`stage_a_abs_mag == abs_magnetization` identically**. At Stage B temperatures $T \le 0.70$, a degree-4 spin flip carries barrier $8|J|/T \ge 320$, completely freezing $|M|$ after Stage A.
2. **Zero $H_{\mathrm{base}}$ Swap Bias Combined With Paramagnetic Binomial Odds**:
   - At replica $r = 7$ ($\lambda_7 = 0.012, T_{\mathrm{pt}} = 0.65$), the frustration penalty is $2\beta\lambda_7|J| = 1.03$ (degree-4 flip barrier $4.14$), so spins relax near a paramagnetic ensemble where $|M| = 2$ is roughly **twice as probable** as $|M| = 0$ (unbiased binomial odds: $P(|M|=0) = 13.2\%$ vs $P(|M|=2) = 25.0\%$ at $N = 36$; $11.5\%$ vs $22.0\%$ at $N = 48$).
   - Crucially, **because $H_{\mathrm{base}}(G)$ cancels identically out of $\Delta_{\mathrm{swap}} = 2\beta|J|(\lambda_r - \lambda_{r+1})(E_{\mathrm{frust}}(X_r) - E_{\mathrm{frust}}(X_{r+1}))$**, swaps among low-frustration states have **zero thermodynamic bias** favoring $|M| = 0$ ($H_{\mathrm{base}}$ excess `0`) over $|M| = 2$ ($H_{\mathrm{base}}$ excess `+16`)! An $|M| = 2$ state with $E_{\mathrm{frust}} = 0$ swaps straight down into replica $r = 0$ with exact probability `1.0` just as easily as an $|M| = 0$ state!
3. **Insufficient Round-Trip Equilibration (`65` Rounds) & Residual Stage-A Frustration**:
   - With `65` alternating even/odd rounds (`32–33` swap attempts per pair) and `17.2%–46.3%` acceptance rates (`~5–15` accepted swaps per pair), replicas complete barely `~1` diffusive round-trip across the `8`-replica ladder. Consequently, **`13/16` H-REMD runs exited Stage A at $r = 0$ still carrying `stage_a_frust = 1..3` frustrated edges** (versus `0/16` in single-replica Phase 0!), showing that Stage A mixed $|M| = 0$ and $|M| = 2$ configurations rather than equilibrating $H_{\mathrm{base}}$ in $r = 0$.
   - Note the size contrast: at $N = 36$, H-REMD merely tied single-replica on `|M|=0` (`6/10` vs `6/10`), whereas at $N = 48$ it improved `|M|=0` from `2/6` to `4/6` (and produced `1/6` crystal vs `0/6`), suggesting modest large-$N$ help that was severely underpowered (`5` wins vs `3` losses, `p = 0.363`).

#### (b) Why `5/10` Single-Replica $N = 36$ Runs Crystallized (Outperforming Both `EXP-064`'s `3/10` and `EXP-068` H-REMD's `3/10`)

Comparing `run_exp064.py` and `run_exp068.py` Stage B schedules resolves this immediately:
- In `EXP-064`, single-replica $N = 36$ used `5` annealing waves with `p3 = 0.04` (high-$T$) and `p3 = 0.010` (cool substages), achieving `6/10` `|M|=0` and `3/6` (`50%`) crystallization among balanced runs (`3/10` overall).
- In `EXP-068`, Stage B was upgraded for both arms to **`7` waves** plus **`2.5x` higher 3-hop `L3` move frequency** (`p3 = 0.06` high-$T$, `p3 = 0.025` cool substages) and two cleanup stages. Single-replica Phase 0 delivered `6/10` `|M|=0` runs with **`stage_a_frust = 0` on all `10/10` runs**, allowing Stage B to crystallize **`5/6` (`83.3%`)** of its balanced $N = 36$ runs (`diagonal-6-6-0` ×2, `axial-6-6-0`, `torus-12-5-3`, `torus-36-5-1`). By contrast, `9/10` H-REMD $N = 36$ runs entered Stage B with `stage_a_frust = 1` (requiring early Stage B frustration cleanup and leaving two balanced runs `s6, s8` trapped with `2` residual degree defects, capping H-REMD at `3/6` balanced crystallization).

#### (c) Why `H097c` Missed `p < 0.05` by One Single Seed (`8/10` `rms_kappa` Wins, `p = 0.05469`)

Spinless controls produced `0/10` crystals and `0/10` bipartite graphs (`10/10` paired bipartition wins, `p = 0.000977 < 0.002`), and H-REMD achieved substantially lower mean curvature (`rms_kappa = 0.0583` vs `0.0933`). On the `10` paired seeds, H-REMD won `5/5` balanced (`|M| = 0`) seeds and `3/5` imbalanced (`|M| = 2`) seeds; **both** losses (`N=36 s=3`: `0.0913` vs `0.0896`; `N=48 s=1`: `0.1012` vs `0.0902`) occurred exclusively on `|M| = 2`-frozen runs where `8` forced degree defects (`d4 = 0.778` and `0.833`) inflated curvature relative to the 4-regular (`d4 = 1.000`) non-bipartite spinless controls.

#### (d) Exact `14/14` Lean 4 Universal Energy Gap Saturation

Every single imbalanced AF run across the entire experiment (`6` H-REMD runs with `|M| = 2`; `7` single-replica runs with `|M| = 2`; `1` single-replica run `N=36 s=2` with `|M| = 4`) attained **`mag_gap_lhs == mag_gap_rhs`** (`16.0 == 16.0` and `32.0 == 32.0`) with **exact zero slack**, directly demonstrating the physical sharpness of Proposed Theorem #25 Part 2 in self-organized zero-target-4 dynamics.

### 4.4 Visual Asset Audit (`PNG` + `GIF`)

- **`assets/exp068-hremd-wedge-local.png`** (`2080x1408`, `293.8 KB`): Warm-paper background `RGB=(250, 247, 240)` (`#FAF7F0`), `min_corner_luma = 247.10 >= 210`, honest suptitle reflecting `0/3 Gates; 1st N=48 Crystal`, Panel D scorecard matching `summary.json` verbatim, zero text overlap/clipping, zero Cyrillic.
- **`assets/exp068-hremd-crystallization.gif`** (`877x335`, `36` frames, `986.9 KB`): Inspected across extracted start/middle/final frames (`0, 18, 35`); warm-paper `#FAF7F0` background with `min_corner_luma = 246.10 >= 210` across all `36` frames, zero overlap/clipping, zero Cyrillic, transparently displaying the pre-registered `N = 36, s = 0` trajectory where single-replica crystallizes (`|M|=0, d4=100%, rms=0.000`) while H-REMD freezes at `|M|=2, d4=78%, rms=0.080` and spinless stalls non-bipartite at `rms=0.093`.

---

## 5. Final Binding Rulings & Evidence Ledger Summary

| Item | Binding Audit Verdict | Ledger Impact |
|---|---|---|
| **Proposed Theorem #25** (`universal_magnetization_gap_pt_theorem.md` + `MagnetizationEnergyGap.lean`) | **`ACCEPT WITH PATCHES`** (`[FORMALLY VERIFIED]` Lean 4.37.1 core across `7` theorems; requires Mandatory Patches 1–3 and minor expositional fixes at merge time) | **`proved_theorems: 24 -> 25`** and **Lean 4 core proofs `24 -> 31`** (upon merge with patches) |
| **Theorem #18 Sharpness Patch** (`unconstrained_flat_surface_fission_theorem.md`, `b3fa27b`) | **`APPROVED`** | Clean expositional refinement |
| **`H097a`** (H-REMD `|M|=0` recovery & zero-target-4 2D crystallization) | **`REFUTED`** (`H097a.1` PASS `42/42`; `H097a.2` FAIL `|M|=0` `10/16 < 14/16`; `H097a.3` FAIL $N=36$ crystals `3/10 < 5/10`, `d4 = 0.900 < 0.94`, archived $N=48$ MILP `4/6 < 6/6` [standalone `6/6 >= 10`]; authentic 1st $N=48$ crystal `diagonal-6-8-0` verified) | No pillar upgrade |
| **`H097b`** (Paired superiority over single-replica strictly local annealing) | **`REFUTED`** (`|M|=0` `10/16` vs `8/16`, `p = 0.363`; `d4` `5` vs `5`, `p = 0.623`; crystals `3` vs `5` at $N=36$ and `4` vs `5` pooled) | No pillar upgrade |
| **`H097c`** (Causal necessity of AF spins under H-REMD wedge-local dynamics) | **`REFUTED`** (`0/10` ctrl crystals & `0/10` bip PASS; `10/10` bip wins `p = 0.000977` PASS; `rms_kappa` `8/10` wins, `p = 0.05469 >= 0.05` FAIL by 1 seed) | No pillar upgrade |
| **Evidence Ledger (`SPACE`, Total)** | **HELD UNCHANGED** | **`SPACE = 3/4`**, **Total `14/28`** |
| **Actionable Next-Step Recommendations (Non-Retroactive)** | (1) Apply Mandatory Patches 1–3 + minor expositional fixes to `universal_magnetization_gap_pt_theorem.md` at merge time; (2) To make strictly local H-REMD genuinely pump $M = 0$ into $r = 0$, combine mild **temperature tempering** ($\beta_0 > \beta_1 > \dots > \beta_{R-1}$) with $\lambda_r$ scaling (Part 3 rather than pure constant-$\beta$ Part 4) so swaps explicitly reward lower $H_{\mathrm{base}}$ (driving the $+16$ $|M|=2$ gap upward and $M = 0$ downward into $r = 0$), and run $\ge 250$ exchange rounds; (3) Keep the upgraded `p3 = 0.025` + `7–8` wave Stage B schedule that lifted balanced $N = 36$ crystallization to `83.3%` (`5/6`) and enabled the first $N = 48$ zero-target-4 + zero-Wolff crystal. | Do not mutate archived `EXP-068` data |
