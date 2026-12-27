# Adversarial Audit (Role 6) — Formal Proofs (#12 Re-Audit & #13 Audit), EXP-036 (`H078a`, `H078b`), and Secondary Flat-Manifold Crystallization Forensics

**Reviewer**: Role 6 (Independent Skeptical Reviewer / Adversarial Auditor)  
**Date**: 2026-12-27  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp036-cn2-ricci-crystallization`)  
**Audited Formal Proofs & Specification**:
- **Candidate #12 (Formal Re-Audit)**: `mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md` (patched in commit `769ef37`)
- **Candidate #13 (New Proof Audit)**: `mathematics/proofs/cn2_ricci_flat_surface_theorem.md` (Theorem 1, frozen in commit `820d52f`)
- **Pre-Registration & Code**: `experiments/EXP-036/SPECIFICATION.md` (`820d52f`); `experiments/EXP-036/run_exp036.py`, `tests/test_exp036.py`, `reports/verification/check_036.py`, `src/emergence/visualize_exp036.py`, `assets/render_exp036_movie.py` (`a6b712a`)

**Audited Outputs**:
- `results/EXP-036/runs.csv` (`64` runs), `results/EXP-036/final_graphs.npz` (`64` adjacency + spin arrays), `results/EXP-036/summary.json`, `results/EXP-036/cn2_ricci_movie_data.json`

---

## 1. Executive Summary & Binding Rulings

1. **Formal Re-Audit of Proof #12 (`mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md`) — BINDING VETO (Narrow 2-Line Surgical Fix in Proof Item 3 of Proposition 3)**:
   - Every defect cited in our `EXP-034` veto was correctly repaired in `769ef37`: (i) Claims 3 & 4 now carry the sharp even-side hypothesis ($a, b \ge 6$ both even) with the exact $C_7 \square C_8$ ($N = 56$, $\min|E_{\mathrm{frust}}| = 8$, $+16|J|$) caveat; (ii) Proof item 2 replaces the broken length-3 walk argument with the airtight graph-homomorphism proof $\pi: G_m \to C_m$ excluding all 3- and 5-cycles for $m \ge 6$; and (iii) the Reeb 1-width $= 4$ ($L \ge 4$), $|\mathrm{Aut}(C_a \square C_b)| \le 8N$, and factor-of-2 Néel cancellation proofs are all airtight.
   - **However**, line-by-line adversarial verification of the **newly added** lines in Proof item 3 uncovered **two concrete analytical errors**:
     1. **False intermediate inequality in the balanced bisection cut proof**: Proof item 3 asserts that for $k \ge 2$ split layers, *"each of the $\ge 2$ split layers has $2$ incident boundaries contributing $\ge 4$ cut edges each (shared boundaries between two adjacent split layers contribute $2$ each), summing to at least $2k + 4 \ge 8$"*. **Explicit counterexample**: $k = 2$ **adjacent** split layers ($c = 1$ contiguous block), e.g., layer occupancies $s = (2, 2, 1, 1, 0, 0)$ on $G_6$ ($L = 3, |U| = 6 = 2L$). The split-incident boundaries contribute $2 + 2 + 2 = \mathbf{6 < 8 = 2k + 4}$ (verified exhaustively across $L = 2, 3, 4$: minimum split-incident-only cut at $k = 2$ is **`6`**). The claim $\mathrm{bal\_cut}(G_{2L}) = 8$ IS true, but closing the $c = 1, k < 2L$ case strictly requires noting that the remaining $2L - k$ homogeneous layers contain $(2L - k)/2 \ge 1$ layers each of $s_t = 2$ and $s_t = 0$, forcing at least one homogeneous $(2, 0)$ transition ($+4$ cut edges) for a total of $2(k + 1) + 4 = 2k + 6 \ge 10 > 8$ (while $c \ge 2$ split blocks give $2(k + c) \ge 2k + 4 \ge 8$).
     2. **$\sqrt{2}$ prefactor error in the lazy-walk return probability**: Proof item 3 writes $P_{G_{2L}}(t) \sim \frac{1}{2\sqrt{2\pi t}}$, whereas the $\alpha = 1/2$ lazy walk on $C_{2L}$ has step variance $\sigma^2 = 1/2$ and exact return probability $P_{C_{2L}}(t) = 2^{-2t}\binom{2t}{t} \sim \frac{1}{\sqrt{\pi t}}$, giving $P_{G_{2L}}(t) \sim \frac{1}{2\sqrt{\pi t}}$ (exact numeric check at $L = 200, t = 100$: $P(100) = 0.028174$ vs $\frac{1}{2\sqrt{\pi \cdot 100}} = 0.028209$, compared to $\frac{1}{2\sqrt{2\pi \cdot 100}} = 0.019947$). Although $d_s \to 1$ is unaffected, the printed prefactor is analytically wrong by $\sqrt{2}$.
   - Because Role 6 never certifies a proof containing a falsified explicit inequality in its text, Candidate #12 stays held for this 2-line surgical patch.

2. **Formal Audit of Proof #13 (`mathematics/proofs/cn2_ricci_flat_surface_theorem.md`) — BINDING ACCEPT `[DERIVED]` (`proved_theorems: 11 -> 12`)**:
   - Line-by-line audit of Theorem 1 Claims 1–5 and Proof items 1–4 confirms **zero logical gaps, zero algebraic errors, and zero counterexamples**.
   - Its sole external prerequisite is Proposition 1 of `ricci_flat_quantization_and_k23_nonmanifolds.md`, which already passed exhaustive verification (`32,768` local configurations + `191` external graphs + `2,585` empirical edges, `0` failures) in `EXP-034` and was untouched in `769ef37`.
   - Independently verified sharpness of $2\lambda > |J|$ at $k = 1$ ($2\lambda = |J|$ boundary), $\Delta(H_e) \le 1 \implies M(e) = |E(H_e)|$, regular cubical intersection of 4-cycles (no two distinct 4-cycles can share two opposite edges by bipartiteness or two adjacent edges by $(A^2)_{ac} \le 2$), embedded $2 \times 2$ closed vertex stars ($N \ge 10$ necessary), proper exclusion of $C_4 \square C_6$ via $\kappa_{\mathrm{OR}} = +1/4$ despite $\mathrm{sum\_cong} = 0$, inclusion of twisted flat tori (e.g., $\mathbb{Z}^2 / \langle (4, 2), (-2, 4) \rangle$ at $N = 20$) and diagonal-glide Klein bottles, and exact $E_{\mathrm{cong}}(C_{2L}[2K_1]) = 2\eta N$ for $L \in \{3, 4, 5, 9, 12\}$.

3. **Pre-Registration, Code Exactness & 100% Zero-Import Raw-Data Verification (`EXP-036`) — PASS**:
   - Strict chronological hygiene: `820d52f` (`20:40:01 UTC`, proof + `SPECIFICATION.md`) $\to$ `a6b712a` (`20:43:54 UTC`, code, `0` uncommitted diffs) $\to$ `results/EXP-036/*` (`20:46:25 UTC`).
   - Budgets and hygiene: runtime **`149.29 s <= 240 s`**, outputs **`183,311 bytes = 0.1748 MB <= 15 MB`**, disjoint seed stream `[36036, 71]` (`77` total `SeedSequence` occurrences across `experiments/`), **`0` Cyrillic characters**.
   - `pytest -q -p no:cacheprovider tests/test_exp036.py` passes **`3/3` in `12.88 s`**; `reports/verification/check_036.py` passes (`64 graphs, mismatches = 0`); full **100% zero-import SciPy HiGHS LP audit across all `64/64` saved final graphs (`5,382` edges)** yields **`0` integer/boolean mismatches** and **`max |diff| = 2.842e-14`** (`final_energy`), with **`3/3` movie final frames (`N = 48, s = 0`) bit-exact** against `final_graphs.npz`.

4. **Pre-Registered Gate Outcomes (`0/2` PASS: `H078a [REFUTED]`, `H078b [REFUTED]`) & Secondary Crystallization Discovery (Forensically Verified)**:
   - Independent `10,000`-resample bootstrap confirms `summary.json` verbatim (`0/2` PASS).
   - **Verified Breakthrough Secondary Discovery**: Two random connected Erdős–Rényi graphs in the `eta = 0.0` ablation arm (`no_cn2_af_ricci_sa_wolff`, `N = 36`, seeds `s1` and `s4`) **spontaneously crystallized to exact `rms_kappa = 0.000`, `H = -216.000000 = -2|J|N`, `max_cn = 2`, `72/72` exact HiGHS LP Ricci-flat edges, `V = 36, E = 72, F = 36, chi = 0`** with **ZERO hard degree-4, ZERO hard bipartition, ZERO explicit square counting, ZERO `cn <= 2` congestion term, and ZERO coordinates**:
     - **`s1`** is **literally isomorphic** to the **twisted circulant flat 2-torus** $\mathrm{Cay}(\mathbb{Z}_{36}, \{\pm 1, \pm 5\}) \cong \mathbb{Z}^2 / \langle (5, 1), (-1, 7) \rangle$ (`|Aut| = 72 = 2N`, $4\times$ higher labelled entropy than $C_6 \square C_6$).
     - **`s4`** is **literally isomorphic** to the **diagonal-glide flat Klein bottle** $\mathbb{Z}^2 / \langle g(x, y) = (-y - 3, -x + 3),\; t(x, y) = (x + 6, y + 6) \rangle$ (`|Aut| = 24`, $12\times$ higher labelled entropy than $C_6 \square C_6$).
   - **Exact Kinetic Diagnosis of `eta = 4.0` vs `eta = 0.0`**: While `eta = 4.0` completely eradicated $K_{2,3}$ pairs (`0/16` `cn > 2` pairs across all `cn2_af_ricci_sa_wolff` runs; `100%` of its residual `2.3% / 4.4%` `gt2sq` edges are pure `3`-matching `+0.25` cube/short-wrap edges!) and lifted `N = 48` `d_s_loc_15` to **`1.809`** (`1.822` in PT with `1.06–1.12` genuine round trips), `eta = 4.0` equals **`4x` the single-edge Ricci quantum (`1.0`) and `2x` the pair-healing quantum (`2.0`)**, erecting `+4.0..+20.0` transition-state walls on transient `cn = 3` 2-edge switch intermediates (`5/7` downhill-in-$\kappa^2$ switches flipped uphill on `cn2 N = 36 s1` & `N = 48 s7`, vs `0/7` blocked at `eta = 0.5`; `46/104 = 44.2%` of iso-curvature defect-diffusion moves penalized by `+4.0..+20.0`). Even `cn2 N = 36 s6` finished literally **one single `d_k2 = -0.5, d_cong = 0` switch away** from a perfect `|Aut| = 48` flat 2D manifold!

| Audit Target | Gate / Check Outcome | Binding Role 6 Ruling | Key Verified Evidence |
|---|---|---|---|
| **Proof #12 (`ricci_flat_quantization_and_k23_nonmanifolds.md`)** | All `EXP-034` fixes verified; 2 new errors in Proof item 3 | **VETO** (2-line surgical fix) | Contiguous $k = 2$ split block gives split-incident cut `6 < 2k+4 = 8` (missing $+4$ from homogeneous $(2,0)$ transition); lazy-walk prefactor $\frac{1}{2\sqrt{2\pi t}}$ off by $\sqrt{2}$ (exact $\frac{1}{2\sqrt{\pi t}}$). |
| **Proof #13 (`cn2_ricci_flat_surface_theorem.md`)** | Claims 1–5 & Proof items 1–4 airtight | **ACCEPT `[DERIVED]` (`proved_theorems: 11 -> 12`)** | Exact $2\lambda > |J|$ sharpness, $\Delta(H_e) \le 1$, regular cubical 4-cycle complex, $\chi = 0 \implies T^2/K^2$, $E_{\mathrm{cong}}(C_{2L}[2K_1]) = 2\eta N$ ($L \in \{3,4,5,9,12\}$), $C_4 \square C_6$ excluded, twisted $N = 20$ torus verified. |
| **Pre-Registration, Code & Raw Data (`EXP-036`)** | `820d52f -> a6b712a -> data`; `3/3` tests; `64/64` HiGHS LP (`5,382` edges) | **PASS** | `149.29 s <= 240 s`, `0.1748 MB <= 15 MB`, `0` Cyrillic, `0` integer mismatches, `max |diff| = 2.842e-14`, `3/3` movie final frames bit-exact. |
| **`H078a`** (`cn <= 2` eliminates $K_{2,3}$ & deepens flatness) | `H078a_g1` **FAIL** (`N = 36` & `N = 48`) | **`[REFUTED]`** | Passes `bip = 6/8`, `zmag = 8/8`, `deg = 4.00/4.01`, `0` `cn>2` pairs (`100%` $K_{2,3}$ eliminated), `N = 36` `flat = 85.8%`, `2sq = 86.1%`; fails `gt2sq <= 0.02` (`0.023 / 0.044` via `3`-matching `+0.25` edges) and `rms <= 0.075` (`0.0845 / 0.1178`). |
| **`H078b`** (Single-rule perfect flat 2D crystallization) | `H078b_g2` **FAIL** (`N = 36` & `N = 48`) | **`[REFUTED]`** | Primary `eta = 4.0` arm gets `0/8` & `0/8` perfect flat surfaces (`min_bal = 8` at `N = 36`, `r3b = 1.081 / 1.122`), while `eta = 0.0` ablation achieves **`2/8` (`1` twisted $T^2$ + `1` diagonal $K^2$)** at `N = 36`. |
| **Evidence Ledger & Counters** | `0/2` pre-registered gates; Proof #13 accepted | **Ledger UNCHANGED (`13/28`); `proved_theorems: 11 -> 12`** | `METRIC: 3/4`, `SPACE: 2/4`, `LOCALITY: 2/4`, `TIME: 2/4`, `OBJECTS: 2/4`, `SCALE: 2/4`, `REALITY: 0/4`. |

---

## 2. Formal Re-Audit of Proof #12 (`ricci_flat_quantization_and_k23_nonmanifolds.md`)

Comparing commit `769ef37` against `debbe6e` confirms Propositions 1 and 2 were untouched (already certified airtight in `EXP-034`) and every fix requested in `adversarial_review_exp034.md` was addressed in Proposition 3:

1. **Verified Repairs (PASS)**:
   - *Even-side parity condition (Claims 3 & 4)*: Restricting $C_a \square C_b$ to **$a, b \ge 6$ both even** resolves the $C_7 \square C_8$ ($N = 56$) counterexample completely; the added caveat ($\min|E_{\mathrm{frust}}| = 8$, energy $-2|J|N + 16|J|$) is exact.
   - *Odd-(3,5)-cycle exclusion (Proof item 2)*: The graph homomorphism $\pi : G_m \to C_m$, $\pi(t, i) = t$, maps any $k$-cycle ($k \in \{3, 5\}$) to a closed walk of odd length $k$ on $\mathbb{Z}_m$ stepping by $\pm 1$. Its net shift is an odd integer in $[-k, k]$ (hence nonzero and strictly bounded by $m$ for $m \ge 6$), which cannot be $0 \pmod m$ for any $m \ge 6$ (even or odd). The $H_e$ edge count ($5$ edges), induced $K_{2,3}$ check ($d_{C_m}(t-1, t+1) = 2$ for $m \ge 6$), and $M(e) = 2 \implies \kappa_{\mathrm{OR}} = 0$ derivation are airtight.
   - *Reeb 1-width $= 4$ for $L \ge 4$ (Proof item 3)*: Layer-by-layer analysis around $s = (0, 0)$ correctly tracks $L_0, L_1, L_2$ (where $(0, 1)$ bridges $(-2, j)$ and $(+2, j)$ into one 2-step component of diameter $d((-2, 0), (+2, 0)) = \min(4, 2L - 4) = 4$ for all $L \ge 4$, whereas $L = 3$ gives $2$), intermediate layers $3 \le r \le L - 2$ (cross-distance $\delta_r \ge 4 > 2$, splitting into two components of diameter $2$), $L_{L-1}$ ($\delta_{L-1} = 2$, merging into diameter $2$), and $L_L$ (diameter $2$). Airtight.
   - *Automorphism bound & Néel factor-of-2 cancellation (Proof item 4)*: Twin-partition invariance for $m \ge 5$ gives $|\mathrm{Aut}(G_m)| = 2m \cdot 2^m = N \cdot 2^{N/2}$; fixing a base vertex ($N$ choices) and the $D_4$ axis-preserving action on its 4 neighbors ($\le 8$ choices, uniquely extending by unique 4-cycle opposite corners for $a, b \ge 6$) gives $|\mathrm{Aut}(C_a \square C_b)| \le 8N$; both connected bipartite ground states carry exactly $2$ Néel spin configurations ($\pm S_{\text{Néel}}$), cancelling in the $T \to 0^+$ labelled Boltzmann ratio $\ge 2^{N/2 - 3}$. Airtight.

2. **Two Concrete Errors Caught in Newly Added Proof Item 3 Lines (VETO Trigger)**:
   - **Error 1 (False inequality in balanced bisection cut lower bound)**: For a balanced partition $(U, V \setminus U)$ with $|U| = 2L$ and $k \in \{2, 4, \dots, 2L\}$ split layers ($s_t = 1$), every boundary $(t, t+1)$ incident to at least one split layer contributes exactly $2$ cut edges. Proof item 3 states that the split-incident boundaries sum *"to at least $2k + 4 \ge 8$"*. Exhaustive enumeration over all layer occupancy vectors $s \in \{0, 1, 2\}^{2L}$ with $\sum s_t = 2L$ for $L \in \{2, 3, 4\}$ confirms exact $\mathrm{bal\_cut}(G_{2L}) = 8$, **but** when $k = 2$ split layers are **adjacent** (e.g., $s = (2, 2, 1, 1, 0, 0)$ on $G_6$), there are only $k + 1 = 3$ split-incident boundaries contributing **$2(k + 1) = 6 < 8 = 2k + 4$**!
     - *Exact 1-line fix*: Partition the $k$ split layers ($2 \le k < 2L$) into $c \ge 1$ contiguous blocks on $C_{2L}$, which touch $k + c$ boundaries contributing $2(k + c)$ cut edges: if $c \ge 2$, then $2(k + c) \ge 2k + 4 \ge 8$; if $c = 1$, the remaining $2L - k$ homogeneous layers contain $(2L - k)/2 \ge 1$ layers each with $s_t = 2$ and $s_t = 0$, forcing at least one homogeneous $(2, 0)$ transition ($+4$ cut edges) and total cut $\ge 2(k + 1) + 4 = 2k + 6 \ge 10 > 8$.
   - **Error 2 ($\sqrt{2}$ prefactor error in lazy-walk return probability)**: Proof item 3 writes $P_{G_{2L}}(t) \sim \frac{1}{2\sqrt{2\pi t}}$. Because $M_{G_{2L}} = \frac{1}{2}(I + \frac{1}{4} A_{C_{2L}} \otimes J_2)$ has exact return probability $P_{G_{2L}}(t) = \frac{1}{2} P_{C_{2L}}(t) + \frac{1}{2} (1/2)^t$ where the $\alpha = 1/2$ lazy walk on $C_{2L}$ has step variance $\sigma^2 = 1/2$ and exact $1 \ll t \ll L^2$ return probability $P_{C_{2L}}(t) = \frac{1}{2^{2t}}\binom{2t}{t} \sim \frac{1}{\sqrt{\pi t}}$, the true asymptotic formula is $P_{G_{2L}}(t) \sim \frac{1}{2\sqrt{\pi t}}$ (exact eigenspectrum verification at $L = 200, t = 100$: $P_{G_{400}}(100) = 0.028174$ vs $\frac{1}{2\sqrt{\pi \cdot 100}} = 0.028209$, whereas $\frac{1}{2\sqrt{2\pi \cdot 100}} = 0.019947$).
     - *Exact 1-line fix*: Replace $\frac{1}{2\sqrt{2\pi t}}$ with $\frac{1}{2\sqrt{\pi t}}$.

**Binding Ruling on Proof #12**: **VETO** (hold pending the 2-line surgical fix above; upon re-verification, `proved_theorems` will advance `+1`).

---

## 3. Formal Audit of Proof #13 (`cn2_ricci_flat_surface_theorem.md`)

Line-by-line adversarial verification of Theorem 1 (Claims 1–5, Proof items 1–4):

1. **Claims 1 & 2 (Lower Bound & Exact Ground-State Conditions) — PASS**:
   - With $J = -|J| < 0$ and $k_i := d_i - 4 \in \mathbb{Z}$, $E_{\mathrm{spin}} + E_{\mathrm{deg}} \ge -2|J|N + \sum_{i=1}^N (\lambda k_i^2 - \frac{|J|}{2} k_i)$.
   - Sharpness check at the boundary $2\lambda = |J|$: at $k = 1$ ($d_i = 5$), $\lambda k^2 - \frac{|J|}{2} k = \lambda - \frac{|J|}{2} = 0$, losing strict positivity of the per-vertex penalty (and for $2\lambda < |J|$, degree-5 vertices go strictly negative). Thus $2\lambda > |J|$ is exact and sharp for integer $k \in \mathbb{Z}$. Combined with $\gamma, \eta > 0$, equality $H(S, G) = -2|J|N$ holds iff (i) $d_i \equiv 4$, (ii) $G$ bipartite with Néel spin $S_u S_v \equiv -1$, (iii) $(A^2)_{uv} \le 2$ for all $u \neq v$, and (iv) $\kappa_{\mathrm{OR}}(e) \equiv 0$.
2. **Claim 3 (Exact Local 2-Square Equivalence) — PASS**:
   - Bipartiteness forbids all 3- and 5-cycles, making Proposition 1 of `ricci_flat_quantization_and_k23_nonmanifolds.md` (already exhaustively certified in `EXP-034`) applicable to every edge $e = \{u, v\} \in E(G)$.
   - For $x \in A_u = N(u) \setminus \{v\}$, $u$ is already a common neighbor of $x$ and $v$, so $(A^2)_{xv} \le 2 \implies \deg_{H_e}(x) \le 1$; symmetrically $\deg_{H_e}(y) \le 1$ for $y \in B_v$. Hence $\Delta(H_e) \le 1$, so $E(H_e)$ is itself a matching, $M(e) = |E(H_e)|$, and $\kappa_{\mathrm{OR}}(e) = \frac{|E(H_e)| - 2}{4} = 0 \iff |E(H_e)| = 2$.
3. **Claim 4 (Closed Flat 2-Manifold Classification $T^2$ or $K^2$ & Blow-Up Exclusion) — PASS**:
   - **Adversarial Stress Tests of Edge Cases**:
     - *Non-facial short 4-cycles*: Tested on $C_4 \square C_6$ ($N = 24$), which satisfies (i), (ii), and (iii) (`sum_cong = 0`), yet every $C_4$-fiber edge lies in $3$ distinct 4-cycles forming a $3$-matching in $H_e$, giving $\kappa_{\mathrm{OR}} = +1/4 \neq 0$ — properly excluded by (iv).
     - *Regular cell-complex intersection check*: Can two distinct 4-cycles in $\mathcal{F}$ share two adjacent edges $(a, b, c)$? No — that forces $3$ common neighbors of $a$ and $c$, contradicting $(A^2)_{ac} \le 2$. Can they share two opposite edges $\{a, b\}$ and $\{c, d\}$ (forming $(a, b, c, d)$ and $(a, b, d, c)$)? No — that forces a triangle $(b, c, d)$, contradicting bipartiteness. Can they share two opposite vertices $a, c$ without sharing an edge? No — that forces $\ge 3$ common neighbors of $a$ and $c$, contradicting $(A^2)_{ac} \le 2$. Thus any two distinct 4-cycles intersect in $\emptyset$, a single vertex, or a single edge; every interior edge point sits on the shared boundary of exactly $2$ distinct embedded squares with an $\mathbb{R}^2$ neighborhood.
     - *Vertex link $L(v) \cong C_4$ and closed star*: For any unordered pair $\{x_i, x_j\} \subset N(v)$, $v$ is already a common neighbor, so $(A^2)_{x_i x_j} \le 2$ permits at most one fourth vertex $w \neq v$, making $L(v)$ a simple 2-regular 4-vertex graph ($C_4$). Pairwise distinctness of the four opposite corners $w_0, w_1, w_2, w_3$ (any collision forces $(A^2)_{v, w_r} \ge 3 > 2$) plus bipartiteness ($w_r \notin N(v)$, no edges among $x_i$ or among $w_r$) and $(A^2)_{v, w_r} \le 2$ (no cross-edge from $w_r$ to non-adjacent $x_j$) guarantee that every vertex's closed star in $\mathcal{K}(G)$ is an induced embedded $2 \times 2$ flat square patch $[-1, 1]^2$ on $9$ distinct vertices (implying $N \ge 10$ even for any ground state!).
     - *Global topology*: Compactness (finite complex), connectedness ($G$ connected), local $\mathbb{R}^2$ Euclidean flatness (angle sum $4 \cdot \pi/2 = 2\pi$ at every vertex), and Euler characteristic $\chi = N - 2N + N = 0$ classify $\mathcal{K}(G)$ as homeomorphic to $T^2$ or $K^2$.
     - *Twisted tori & Klein bottles*: Verified explicitly on the twisted $N = 20$ torus $\mathbb{Z}^2 / \langle (4, 2), (-2, 4) \rangle$ (`bip = True, sum_cong = 0, max|kappa| = 0.0, chi = 0, orientable = True`) as well as `EXP-036`'s crystallized twisted $N = 36$ torus `s1` and diagonal-glide Klein bottle `s4`.
     - *Exact blow-up excess energy*: Verified $E_{\mathrm{cong}}(C_{2L}[2K_1]) = 2\eta N$ (`sum_cong == 2*N`) for all $L \in \{3, 4, 5, 9, 12\}$ (the $L \ge 3$ threshold is exact because $m = 2L \ge 6 > 4$ ensures distance-2 layers share only 1 intermediate layer of 2 vertices, leaving excess solely on the $2L$ twin pairs with $(A^2) = 4 \implies 2L \cdot (4 - 2)^2 = 8L = 2N$).
4. **Claim 5 (Non-Emptiness) — PASS**: For even $a, b \ge 6$, $C_a \square C_b$ satisfies (i)–(iv) with Néel spins $S(x, y) = (-1)^{x+y}$ and achieves $H = -2|J|N$.

**Binding Ruling on Proof #13**: **ACCEPT `[DERIVED]`** (**`proved_theorems` advances `11 -> 12`**).

---

## 4. Git Pre-Registration, Hygiene & Code Exactness Audit (`EXP-036`)

1. **Git Chronology & Clean Working Tree — PASS**:
   - `820d52f` (`2026-12-27 20:40:01 UTC`): Froze `experiments/EXP-036/SPECIFICATION.md` and `mathematics/proofs/cn2_ricci_flat_surface_theorem.md` strictly before any code.
   - `a6b712a` (`2026-12-27 20:43:54 UTC`): Committed `run_exp036.py`, `test_exp036.py`, `check_036.py`, `visualize_exp036.py`, `render_exp036_movie.py` (`git diff a6b712a` is empty: `0` uncommitted code changes).
   - `results/EXP-036/*`: All four primary output files carry UTC timestamp `2026-12-27 20:46:25 UTC`, strictly after `a6b712a`.
2. **Budgets, Seed Stream & Language Hygiene — PASS**:
   - **Runtime**: `149.29 s <= 240 s`.
   - **Storage**: `183,311 bytes = 0.1748 MB <= 15 MB` (`cn2_ricci_movie_data.json` `56,982 B`, `summary.json` `47,639 B`, `final_graphs.npz` `44,762 B`, `runs.csv` `33,928 B`).
   - **Seed stream**: `np.random.SeedSequence([36036, 71])` is unique across all `77` `SeedSequence` occurrences in `experiments/`.
   - **Language hygiene**: `0` Cyrillic characters across all `9` EXP-036 and proof files.
3. **Code Exactness & Zero-Leakage Audit — PASS**:
   - **`_toggle_edge_A2_deg_cong`** (`run_exp036.py` lines 298–331): Updates `A[u,v]`, `deg[u]`, `deg[v]`, `A2[u,u]`, `A2[v,v]`, and for every $w \notin \{u, v\}$ adjusts `A2[u,w]` (when $A[v,w] \neq 0$) and `A2[v,w]` (when $A[u,w] \neq 0$) by `delta`, accumulating exact integer `d_cong = max(0, nw - 2)^2 - max(0, old - 2)^2` on each unordered pair once (since $u \neq v$ and $w \notin \{u, v\}$, `{u, w}` and `{v, w}` are distinct unordered pairs!). Verified to `0` integer drift across `200` toggles + `200` switches in `tests/test_exp036.py` and at the end of all `64/64` runs.
   - **`_run_stage_numba`** (`run_exp036.py` lines 421–808): Exact detailed balance verified analytically and via exact `N = 4` (`38` connected graphs) Boltzmann test with `J = -1.0, gamma = 2.0, lam = 0.5, eta = 2.5` + AF Wolff. Confirmed **ZERO hard degree-4, ZERO hard bipartition, ZERO explicit square counting, and ZERO coordinates** anywhere in $H(S, G)$ or the transition kernel.
   - **`run_pt_ladder`** (`run_exp036.py` lines 1043–1140): Alternating even/odd Metropolis replica swaps with exact exponent `(betas[r] - betas[r + 1]) * (H_r - H_p)`, atomic swap of all state arrays including `cong_list` and `walker_tag`, exact half-trip tracking (`walker_tag = 0` at `r = 0`, `1` at `r = R - 1`, `pt_round_trips = 0.5 * half_trips`), and unbiased cold readout `A_list[0], S_list[0]`.
   - **`classify_flat_surface_orientable`** (`run_exp036.py` lines 851–905): Enumerates all undirected 4-cycles canonically, enforces exact 2-face incidence per edge, builds signed face-adjacency graph (`rel = -1` if both faces traverse shared edge in the same direction, `+1` if opposite), and runs 2-coloring DFS over all components. Exact topological orientability test ($T^2$ vs $K^2$).
   - **Tests & Verifier**: `pytest -q -p no:cacheprovider tests/test_exp036.py` passes **`3/3` in `12.88 s`**; `reports/verification/check_036.py` passes (`64 graphs verified (17 full SciPy HiGHS LP + Reeb 1-width) | max_raw_diff=2.842e-14 | max_reagg=0.000e+00 | mismatches=0`).

---

## 5. Full 100% Zero-Import Raw-Data, Movie & Bootstrap Audit

1. **All `64/64` Saved Final Graphs (`5,382` Edges, 100% SciPy HiGHS LP Coverage) — PASS**:
   - Independently verified symmetry, zero diagonal, binary adjacency, `S in {-1, +1}^(1 x N)`, and connectivity on all `64/64` graphs.
   - Independently recomputed exact SciPy HiGHS LP Ollivier–Ricci curvature on **all `5,382 / 5,382` edges**, plus `sum_cong`, `max_cn`, `n_cn_gt2_pairs`, `frac_edges_in_2sq`, `frac_edges_in_gt2_sq`, `reeb_1width`, `bal_cut`, `sweep_cut_min`, `d_s_loc_15`, `p6_over_inv_n`, `mean_dist`, `diam`, `node_connectivity`, `odd_cycle_free`, `abs_magnetization`, `perfect_flat_surface`, and `final_energy`.
   - **`0` integer/boolean mismatches**; **`max |diff| = 2.842e-14`** (`final_energy`), `2.776e-17` (`rms_kappa`), `1.388e-17` (`mean_kappa`), and **`0.000e+00`** on `e_cong`, `frac_flat_edges`, `frac_edges_in_2sq`, `frac_edges_in_gt2_sq`, `mean_dist`, `d_s_loc_15`, and `p6_over_inv_n`.
2. **Movie Bit-Exact Verification (`cn2_ricci_movie_data.json` vs `final_graphs.npz`, `N = 48, s = 0`) — PASS**:
   - `cn2_af_ricci_sa_wolff` (`9` frames, `s20`, `step = 160000`, `T = 0.06`): `edges = True, flat = True, spin0 = True, sum_cong = True (0), rms = 0.120, fl = 0.771, bip = True`.
   - `no_cn2_af_ricci_sa_wolff` (`9` frames, `s20`, `step = 160000`, `T = 0.06`): `edges = True, flat = True, spin0 = True, sum_cong = True (5), rms = 0.119, fl = 0.701, bip = True`.
   - `cn2_pure_ricci_sa` (`9` frames, `s20`, `step = 160000`, `T = 0.06`): `edges = True, flat = True, spin0 = True, sum_cong = True (0), rms = 0.094, fl = 0.594, bip = False`.
3. **Independent `10,000`-Resample Bootstrap & Pre-Registered Gate Audit (`0/2` PASS — Verbatim Match to `summary.json`)**:

| Arm | `N` | `|M|=0` | `bip` | `3c` | `min_bal` | `perf (T/K)` | `rms_kappa` | `flat` | `2sq` | `gt2sq` | `r3b` [95% CI] | `ds15` | `rw` | `rt` | `H` |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| `cn2_af_ricci_sa_wolff` | `36` | `8/8` | `6/8` | `8/8` | `8` | `0/8 (0/0)` | `0.0845` | `0.858` | `0.861` | `0.023` | `1.081 [1.071, 1.091]` | `1.621` | `4.25` | — | `-204.44` |
| `cn2_af_ricci_sa_wolff` | `48` | `8/8` | `6/8` | `8/8` | `13` | `0/8 (0/0)` | `0.1178` | `0.755` | `0.770` | `0.044` | `1.122 [1.111, 1.132]` | **`1.809`** | `5.50` | — | `-261.28` |
| `no_cn2_af_ricci_sa_wolff` | `36` | `8/8` | **`8/8`** | `8/8` | `6` | **`2/8 (1/1)`** | **`0.0694`** | **`0.896`** | `0.727` | `0.215` | `1.132 [1.107, 1.158]` | `1.480` | `4.75` | — | **`-208.50`** |
| `no_cn2_af_ricci_sa_wolff` | `48` | `8/8` | **`7/8`** | `8/8` | `10` | `0/8 (0/0)` | **`0.1021`** | **`0.792`** | `0.723` | `0.178` | `1.153 [1.134, 1.177]` | `1.698` | `5.75` | — | **`-265.57`** |
| `cn2_pure_ricci_sa` | `36` | `1/8` | `0/8` | `8/8` | `8` | `0/8 (0/0)` | `0.0895` | `0.547` | `0.354` | `0.000` | `null` | `1.626` | `4.00` | — | `+9.28` |
| `cn2_pure_ricci_sa` | `48` | `2/8` | `0/8` | `8/8` | `6` | `0/8 (0/0)` | `0.0949` | `0.547` | `0.410` | `0.000` | `null` | `1.692` | `5.00` | — | `+13.88` |
| `cn2_af_ricci_pt_wolff` | `36` | `8/8` | `6/8` | `8/8` | `12` | `0/8 (0/0)` | `0.1189` | `0.745` | `0.755` | `0.040` | `1.060 [1.050, 1.070]` | `1.640` | `4.00` | `1.12` | `-196.56` |
| `cn2_af_ricci_pt_wolff` | `48` | `6/8` | `1/8` | `8/8` | `12` | `0/8 (0/0)` | `0.1399` | `0.585` | `0.623` | `0.021` | `1.107 [1.107, 1.107]` | **`1.822`** | `5.25` | `1.06` | `-241.70` |

- **`H078a_g1_cn2_eliminates_k23_and_deepens_flatness` -> FAIL (`H078a [REFUTED]`)**: `cn2_af_ricci_sa_wolff` passes `bip >= 6` (`6/8` at both sizes), `zmag >= 7` (`8/8` at both sizes), `mean_deg in [3.95, 4.05]` (`4.000 / 4.010`), CI separation on `gt2sq` vs `no_cn2` (`0.033 < 0.104` at `N = 36`; `0.060 < 0.113` at `N = 48`), and `N = 36` `flat >= 0.85` (`0.858`) / `2sq >= 0.85` (`0.861`), **but fails** `gt2sq <= 0.02` (`0.0226` at `N = 36`, `0.0441` at `N = 48`), `rms_kappa <= 0.075` (`0.0845 / 0.1178`), `rms_kappa.ci_hi < pure.ci_lo`, and `N = 48` `flat / 2sq >= 0.85` (`0.755 / 0.770`).
- **`H078b_g2_perfect_flat_2d_crystallization` -> FAIL (`H078b [REFUTED]`)**: `cn2_af_ricci_sa_wolff` passes `N = 48` `3c` & `min_bal >= 10` (`8/8`, `13`), size growth (`mean_dist: 2.958 [2.933, 2.983] -> 3.346 [3.318, 3.375]`), and all `N = 48` anti-1D checks (`d_s_loc_15 = 1.809 >= 1.65`, `p6_over_inv_n = 5.179 >= 2.0`, `reeb_1width = 5.50 >= 5.5`), **but fails** crystallization (`0/8` and `0/8` vs `no_cn2`'s `2/8` at `N = 36`), `N = 36` `min_bal >= 10` (`8` on seed `s7`), and `r3b` (`1.081 < 1.10`, `1.122 < 1.16`).

---

## 6. Deep Forensic Verification: The Two Crystallized Flat 2D Manifolds (`no_cn2 N = 36 s1 & s4`) & the `eta = 4.0` vs `eta = 0.0` Kinetic Tradeoff

### 6.1 Exact Cell-Complex & Isomorphism Verification of `s1` and `s4`

Independently reconstructing the full 4-cycle complex $\mathcal{K}(G)$ and lifting it onto its universal cover $\mathbb{Z}^2$ proves beyond doubt that **BOTH** random Erdős–Rényi runs in `no_cn2_af_ricci_sa_wolff` (`eta = 0.0`, `N = 36`, `s1` and `s4`) spontaneously crystallized into **exact, defect-free closed flat Euclidean 2-manifolds** with **ZERO hard degree-4, ZERO hard bipartition, ZERO explicit square counting, ZERO `cn <= 2` term, and ZERO coordinates**:

| Property | Ideal Reference $C_6 \square C_6$ | `no_cn2_af_ricci_sa_wolff_N36_s1` | `no_cn2_af_ricci_sa_wolff_N36_s4` |
|---|---|---|---|
| **Cell Complex $(V, E, F, \chi)$** | `(36, 72, 36, 0)` | **`(36, 72, 36, 0)`** | **`(36, 72, 36, 0)`** |
| **Every Edge in 2 Faces / Every Link $C_4$ / Distinct Opp. Corners** | `True / True / True` | **`True / True / True`** | **`True / True / True`** |
| **Exact HiGHS LP `max|kappa|` (`flat / 72`)** | `0.000e+00 (72/72)` | **`0.000e+00 (72/72)`** | **`0.000e+00 (72/72)`** |
| **`max_cn` / `H` (`H_min = -216.0`) / Bipartite** | `2 / -216.0 / True` | **`2 / -216.000000 / True`** | **`2 / -216.000000 / True`** |
| **Topology (Orientability)** | Flat Torus $T^2$ (`True`) | **Flat Torus $T^2$ (`True`)** | **Flat Klein Bottle $K^2$ (`False`)** |
| **Exact Isomorphism Type** | $C_6 \square C_6 = \mathbb{Z}^2 / \langle (6, 0), (0, 6) \rangle$ | **$\mathrm{Cay}(\mathbb{Z}_{36}, \{\pm 1, \pm 5\}) \cong \mathbb{Z}^2 / \langle (5, 1), (-1, 7) \rangle$** | **$\mathbb{Z}^2 / \langle g(x,y) = (-y - 3, -x + 3),\; t(x,y) = (x + 6, y + 6) \rangle$** |
| **Automorphism Order $|\mathrm{Aut}(G)|$ (Entropy vs $C_6 \square C_6$)** | `288 = 8N` (`1x`) | **`72 = 2N` (`4x` larger)** | **`24` (`12x` larger)** |
| **Straight Lattice Geodesics (Count $\times$ Length)** | `12 x 6` | **`2 x 36`** (two Hamiltonian geodesics) | **`6 x 12`** (`6` axis vertices self-intersect) |
| **`diam` / `mean_dist` / `bal_cut` / `reeb_1w` / `ds15` / `r3b`** | `6 / 3.0857 / 12 / 6 / 1.678 / 1.120` | **`6 / 3.0857 / 12 / 6 / 1.564 / 1.128`** | **`6 / 3.1429 / 12 / 6 / 1.457 / 1.142`** |

- **Why neither crystallized surface is untwisted $C_6 \square C_6$**: Labelled graph entropy favors lower-symmetry flat manifolds! Because $|\mathrm{Aut}(s_1)| = 72$ and $|\mathrm{Aut}(s_4)| = 24$ vs $|\mathrm{Aut}(C_6 \square C_6)| = 288$, the twisted circulant torus $\mathrm{Cay}(\mathbb{Z}_{36}, \{\pm 1, \pm 5\})$ has **$4\times$** the labelled multiplicity of $C_6 \square C_6$, and the diagonal-glide Klein bottle (whose orientation-preserving index-2 torus cover is $\Lambda^+ = \langle (6, 6), (-6, 6) \rangle$ of area $72$, quotiented by reflection across $x + y = 0$ plus diagonal glide $(-3, +3)$) has **$12\times$** the labelled multiplicity of $C_6 \square C_6$!

### 6.2 Quantitative Explanation of the `eta = 4.0` vs `eta = 0.0` Kinetic Tradeoff

Why did `eta = 4.0` (`cn2_af_ricci_sa_wolff`) eliminate **`100%` of $K_{2,3}$ pairs (`0/16` runs had a single `cn > 2` pair!)**, slash `gt2sq` nearly `10x` at `N = 36` (`21.5% -> 2.3%`, where **100% of remaining bipartite `gt2sq` edges — `11/11` at `N = 36` and `23/23` at `N = 48` — are pure `3`-matching `+0.25` cube/short-wrap edges with `cn <= 2`, ZERO $K_{2,3}$!**), and lift `N = 48` `d_s_loc_15` to **`1.809`** (`1.822` in PT with `1.06–1.12` genuine round trips), **YET** yield `0/16` perfect flat surfaces vs `2/8` at `eta = 0.0`?

Exhaustively enumerating **all connected bipartite 2-edge switches** on every 4-regular bipartite SA-Wolff final graph (`22` graphs total) plus all single-switch excitations around $C_6 \square C_6$, `s1`, and `s4` reveals the exact quantitative mechanism:

1. **Barrier Scale Mismatch (`eta = 4.0` = `4x` the Single-Edge Ricci Quantum)**: At $\gamma = 16.0$, healing a single $|\kappa| = 1/4$ edge yields $\Delta E_{\mathrm{ric}} = -1.0$ (`d_k2 = -1/16`), and healing a pair (`d_k2 = -1/8`) yields $\Delta E_{\mathrm{ric}} = -2.0$. By contrast, creating a single transient `cn = 3` pair (`d_cong = +1`) during a 2-edge switch costs **`+4.0`** at `eta = 4.0` (`+8.0` for `d_cong = +2`), **4x larger than the single-edge Ricci quantum and 2x larger than the pair-healing quantum**!
2. **Direct Blocking of Downhill-in-$\kappa^2$ & Defect-Diffusion Switches**:
   - **Downhill-in-$\kappa^2$ switches flipped uphill**: On `cn2 N = 36 s1` (`91.7%` flat, `k2 = 0.750`, `cong = 0`), its sole downhill-in-$\kappa^2$ switch (`d_k2 = -0.125`, `dE_ric = -2.0`) incurs `d_cong = +2` (`+8.0` at `eta = 4.0`), flipping a `-2.0` downhill move into a **`+6.0` uphill wall** (whereas at `eta = 0.5` it stays downhill at `-1.0`!). On `cn2 N = 48 s7` (`87.5%` flat, `k2 = 1.125`, `cong = 0`), **`4/6` (`66.7%`)** of its downhill-in-$\kappa^2$ switches (`d_k2 = -0.125`) incur `d_cong = +1..+3` (`+4.0..+12.0` at `eta = 4.0`), flipping **`4/6` uphill at `eta = 4.0`**, vs **`2/6` at `eta = 1.0`** and **`0/6` blocked at `eta = 0.5`**!
   - **Iso-curvature (`d_k2 == 0`) defect diffusion crippled**: Across all `11` bipartite 4-regular `cn2_af_ricci_sa_wolff` runs, **`46 / 104` (`44.2%`)** of iso-curvature defect-migration switches incur `d_cong >= +1` (`+4.0..+20.0` at `eta = 4.0`), including **`3/3` (`100%`)** of neutral and **`12/12` (`100%`)** of small-uphill (`dE_ric <= 2.0`) moves on `cn2 N = 36 s7`, **`8/12` (`66.7%`)** on `N = 36 s2`, **`4/5` (`80%`)** on `N = 48 s7`, and **`8/11` (`72.7%`)** on `N = 48 s3`.
   - **Final annihilation funnels into `s1` and `s4` obstructed**: In `s4` (diagonal Klein bottle), `12/36` (`33.3%`) of lowest-shell (`d_k2 = 0.250`) and `96/96` (`100%`) of third-shell (`d_k2 = 0.625`) single-switch excitations carry `d_cong = +1..+3` (`+4.0..+12.0` at `eta = 4.0`); in `s1` (twisted torus), `252/432` (`58.3%`) of `d_k2 = 0.750` switches carry `d_cong = +2..+4` (`+8.0..+16.0` at `eta = 4.0`).
   - **High-temperature bipartition stiffening**: `eta = 4.0` also slowed odd-cycle annealing in `T in [1.0, 4.0]`, dropping bipartition from `15/16` (`no_cn2`) to `12/16` (`cn2`), and leaving **`cn2 N = 36 s6`** (`k2 = 0.500`, `k = {-0.25: 8, 0: 64}`, `cong = 0`) literally **1 single `d_k2 = -0.500, d_cong = 0` switch away** from a perfect `|Aut| = 48` flat 2D surface (`diam = 6, md = 3.0095`, missed only due to the `2/2556` proposal probability in the final cold stage!).
3. **Forensic Profile of Near-Flat Benchmark Runs**:
   - **`cn2_af_ricci_sa_wolff N = 36 s3`** (`rms = 0.0722`, `91.7%` flat, `cong = 0`, `rw = 6, bal_cut = 12, ds15 = 1.633`): `k = {-0.25: 5, 0.0: 66, +0.25: 1}` (`sum_k2 = 0.375`, `0` downhill 1-switches, `4` neutral `dc = 0` switches) — a clean `cn <= 2` 2-step disclination-dipole local minimum.
   - **`no_cn2_af_ricci_sa_wolff N = 48 s4`** (`rms = 0.0722`, `91.7%` flat, `r3b = 1.213`, `ds15 = 1.609`): `k = {0.0: 88, +0.25: 8}` (**ZERO negative-curvature edges**!), locked in `8` `cn > 2` $K_{2,3}$ pairs (`33.3%` `gt2sq`, `down_k2 = 0`) — confirming that at `eta = 0.0`, $K_{2,3}$ traps STILL capture `N = 48` runs!
   - **`no_cn2_af_ricci_sa_wolff N = 48 s5`** (`rms = 0.0884`, `87.5%` flat, **`cong = 0`**, `ds15 = 1.900`, `bal_cut = 18`, `rw = 6`): spontaneously reached **`cn > 2 = 0`**, `87.5%` 2-square flat edges, and `k = {-0.25: 10, 0.0: 84, +0.25: 2}` (`0` downhill 1-switches) even at `eta = 0.0`.
   - **`cn2_af_ricci_pt_wolff`**: Transition-concentrated `R = 12` ladder genuinely fixed `EXP-034`'s `0` round-trip bottleneck (**`1.12` round trips at `N = 36`, `1.06` at `N = 48`**, `min_adj_swap_rate = 0.03–0.09`, `N = 48 ds15 = 1.822`), yet still lagged SA-Wolff (`16,000` steps/replica vs SA's `160,000` steps = `10x` shorter annealing budget per replica, plus `eta = 4.0` stiffening).

---

## 7. Actionable Recommendation for Prospective `EXP-038` & Path to `SPACE: 2/4 -> 3/4`

`EXP-036` has proven for the first time that **single-rule, coordinate-free, zero-square-counting, zero-hard-constraint spin–Ricci dynamics CAN spontaneously crystallize random graphs into exact closed flat 2D Euclidean manifolds ($T^2$ and $K^2$)** — and our kinetic barrier audit identifies the exact parameter sweet spot to scale this crystallization reliably to `N = 36` AND `N = 48`:

1. **Gentle Congestion Sweet Spot (`eta in {0.0, 0.5, 1.0}`)**:
   - Theorem 1 holds **identically** for every $\eta > 0$: at **`eta = 0.5`** (half the single-edge Ricci quantum `1.0`), $C_{2L}[2K_1]$ still pays massive excess energy `36` (`N = 36`) / `48` (`N = 48`), every $K_{2,3}$ pair is thermodynamically suppressed by `>4,000x` at `T = 0.06` (`exp(-0.5/0.06) = 2.4e-4`), YET **`0/7`** downhill-in-$\kappa^2$ switches are blocked (`blk@0.5 = 0` across all `11` runs) and transient `cn = 3` defect-annihilation intermediates pass **`20x–1,100x` faster** in the critical annealing window `T in [0.5, 1.0]`!
2. **Deeper SA + Exact AF Wolff Budget (`320,000–400,000` Steps, Concentrated in `T in [0.25, 2.5]` + Cold Polish)**:
   - Recall `cn2 N = 36 s6` missed exact crystallization purely because `8,000` cold-stage steps wasn't enough to hit its `2/2556` exact defect-annihilating switch! Doubling SA steps (`320k–400k`, spending more time across `T in [0.15, 2.0]` plus an extra cold-polish stage, or a slightly higher switch fraction `0.7` vs add/del `0.3` once degree-4 is near-exact — while preserving exact detailed balance!) directly resolves cold-stage proposal starvation.
3. **Pre-Registration & Ledger Upgrade Path (`SPACE: 2/4 -> 3/4`)**:
   - Run a clean 3-arm comparison (`eta = 0.0`, `eta = 0.5`, `eta = 1.0`) with deeper SA-Wolff at `N = 36, 48` (`8–12` seeds/cell) plus a `J = 0` control.
   - Patch the 2 lines in Proof #12 (`ricci_flat_quantization_and_k23_nonmanifolds.md`) in the pre-registration commit so `proved_theorems` advances `12 -> 13` simultaneously!
   - **Condition for `SPACE: 2/4 -> 3/4`**: If a pre-registered **single-rule, coordinate-free, zero-hard-constraint, zero-square-counting** arm (`eta = 0.5` or `1.0` under Theorem 1) prospectively passes strict crystallization gates at **BOTH `N = 36` AND `N = 48`** (e.g., `>= 4/10` exact `rms_kappa == 0, H = -2|J|N` closed flat 2D manifolds at `N = 36` and `>= 2/10` at `N = 48`, strictly beating `J = 0` and with benchmark-calibrated 2D `bal_cut >= 10`, `reeb_1width >= 5.5`, `d_s_loc_15 >= 1.60`, and verified exact $T^2/K^2$ complexes), that will directly remove the Week 1 `SPACE` hard-coded-input / defect-rich-patch obstruction and merit formal consideration for advancing **`SPACE: 2/4 -> 3/4`**!

---

## 8. Binding Verdict & Evidence Ledger Ruling

- **Formal Proof #12 (`mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md`)**: **VETO** — Propositions 1, 2, and all claims of Proposition 3 are true and every `EXP-034` defect was fixed, but two newly added lines in Proof item 3 require a 2-line surgical fix (`c = 1` contiguous split-block homogeneous $(2, 0)$ transition $+4$ in `bal_cut`, and $\frac{1}{2\sqrt{2\pi t}} \to \frac{1}{2\sqrt{\pi t}}$ in the lazy-walk prefactor).
- **Formal Proof #13 (`mathematics/proofs/cn2_ricci_flat_surface_theorem.md`)**: **ACCEPT `[DERIVED]`** — Theorem 1 (Claims 1–5, Proof items 1–4) is mathematically airtight. **`proved_theorems` advances `11 -> 12`**.
- **`H078a` (`H078a_g1_cn2_eliminates_k23_and_deepens_flatness`)**: **FAIL -> `H078a [REFUTED]`**.
- **`H078b` (`H078b_g2_perfect_flat_2d_crystallization`)**: **FAIL -> `H078b [REFUTED]`**.
- **Evidence Ledger**: **UNCHANGED at `13/28`** (`METRIC: 3/4`, `SPACE: 2/4`, `LOCALITY: 2/4`, `TIME: 2/4`, `OBJECTS: 2/4`, `SCALE: 2/4`, `REALITY: 0/4`; **`proved_theorems: 12`**) — `0/2` pre-registered gates passed and the verified `2/8` exact flat 2D crystallization (`1` twisted $T^2$ + `1` diagonal-glide $K^2$) occurred post-hoc in the `eta = 0.0` ablation arm at `N = 36` only (`0/8` at `N = 48`).
