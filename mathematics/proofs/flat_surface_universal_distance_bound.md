# Universal Mean-Distance Lower Bound for Flat Two-Dimensional Square Surfaces

**Author:** Aleksandr Safronov, in collaboration with AI  
**Status:** `[FORMALLY VERIFIED]` discrete packing/rearrangement core in pure Lean 4.37.1 (`mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean`, 8 kernel-audited statements, zero `sorry`, zero `native_decide`, standard axioms only); `[DERIVED]` graph-covering bridge (1-Lipschitz $\mathbb{Z}^2$ quotient projection and vertex averaging for flat tori and Klein bottles). Recorded in the Lean inventory as an elementary discrete packing/rearrangement corollary without adding a new credited theorem.

---

## Setting and Motivation

Let $G = (V, E)$ be a finite connected graph on $N = |V| \ge 2$ vertices. Fix any base vertex $u \in V$, let $d(u, v) \in \mathbb{N}$ denote the shortest-path graph distance from $u$ to $v$, and let

$$B_G(u, k) = \{v \in V : d(u, v) \le k\}, \qquad S(u) = \sum_{v \in V} d(u, v), \qquad \langle \ell \rangle_u = \frac{S(u)}{N - 1}.$$

Every flat two-dimensional closed square surface — that is, every finite 4-regular graph whose vertices and edges tile a torus or Klein bottle by four squares meeting at every vertex, **regardless of aspect ratio, shear, or twist** — is a quotient of the square lattice $\mathbb{Z}^2$ by a discrete group of isometries acting freely on vertices. Since quotient projections are 1-Lipschitz and surjective onto every vertex neighborhood, every closed metric ball in $G$ is dominated in cardinality by the $\ell_1$ ball of $\mathbb{Z}^2$:

$$|B_G(u, k)| \le B_{\mathbb{Z}^2}(k) := 1 + 2k(k + 1) \qquad \text{for all } k \ge 0.$$

Aspect-ratio changes (such as elongating a square torus into a thin tube) can shift spectral slopes and push mean distances **upward** above square-torus values. The theorem below proves that **no aspect ratio, shear, or twist of any flat two-dimensional square surface can ever push the mean shortest-path distance downward below the universal square-root floor $\frac{\sqrt{2}}{3}\sqrt{N - 1}$**. Consequently, any finite graph whose mean distance falls strictly below this bound is **mathematically guaranteed** to violate the $\mathbb{Z}^2$ ball-volume ceiling — i.e., to contain genuine non-flat shortcut defects or higher-dimensional branching.

---

## Main Results

Define the $\mathbb{Z}^2$ ball size $B(r) = 1 + 2r(r+1)$ and cumulative $\mathbb{Z}^2$ ball distance sum

$$S_{\mathrm{ball}}(r) := \sum_{k=1}^{r} 4k^2 = \frac{2r(r+1)(2r+1)}{3}.$$

### Lemma 1 (Discrete Layer-Cake Lower Bound)
For every finite list of nonnegative integer distances $ds = [d_1, \dots, d_N]$ and every integer radius $R \ge 0$ with $B(R) \le N$, if $|B(k)| := |\{i : d_i \le k\}| \le B(k)$ for all $0 \le k \le R$, then

$$\sum_{i=1}^N d_i \ge \sum_{k=0}^R (N - |B(k)|) \ge \sum_{k=0}^R (N - B(k)) = S_{\mathrm{ball}}(R) + (R + 1)\big(N - B(R)\big).$$

*Proof.* For each $d \in \mathbb{N}$ and $m = R + 1$, $\sum_{k=0}^{m-1} \mathbf{1}_{k < d} = \min(d, m) \le d$. Summing over $i = 1, \dots, N$ yields $\sum_{k=0}^R |\{i : d_i > k\}| \le \sum_i d_i$. Since $|\{i : d_i \le k\}| + |\{i : d_i > k\}| = N$ and $|\{i : d_i \le k\}| \le B(k)$, each summand is bounded below by $N - B(k)$. By induction on $R$ using $B(r+1) - B(r) = 4(r+1)$,

$$\sum_{k=0}^R (N - B(k)) = S_{\mathrm{ball}}(R) + (R + 1)\big(N - B(R)\big). \qquad \square$$

*(Formalized in Lean 4 as `sumDistBall_closed_form`, `sumTailCounts_le_sumDist`, `sumBallDeficit_exact`, and `flat_2d_universal_sumDist_lower_bound`.)*

---

### Theorem 2 (Exact Universal $\sqrt{N}$ Floor Across All $N \ge 1$)
For **every** integer $N \ge 1$ and **every** vertex distance list $ds$ of length $N$ satisfying $|\{i : d_i \le k\}| \le 1 + 2k(k+1)$ for all $k \ge 0$,

$$9 \left(\sum_{i=1}^N d_i\right)^2 \ge 2 (N - 1)^3.$$

In particular, for every $N \ge 2$ and every vertex $u$ of any flat 2D square surface (torus or Klein bottle of any aspect ratio or twist),

$$\langle \ell \rangle_u = \frac{1}{N - 1}\sum_{v \ne u} d(u, v) \ge \frac{\sqrt{2}}{3}\sqrt{N - 1} \approx 0.4714045\,\sqrt{N - 1},$$

and averaging over all $u \in V$ gives the same universal lower bound for the graph's global mean shortest-path distance $\langle \ell \rangle_G$.

*Proof.* Since $B(0) = 1$ and $B(r)$ increases strictly without bound, there exists $R \ge 0$ with $B(R) \le N \le B(R+1)$. Write $t = N - B(R) \in [0, 4(R+1)]$ and $u = 4(R+1) - t \ge 0$, so $N - 1 = 2R(R+1) + t$.
- For $R = 0$: $0 \le t \le 4$, $S_{\mathrm{ball}}(0) = 0$, and $9 t^2 - 2 t^3 = t^2(9 - 2t) \ge 0$.
- For $R = r + 1 \ge 1$: using $3 S_{\mathrm{ball}}(R) = 2R(R+1)(2R+1)$, direct algebraic expansion yields the **exact nonnegative identity**

$$\big(3 S_{\mathrm{ball}}(R) + 3(R+1)t\big)^2 = 2\big(2R(R+1) + t\big)^3 + 4R^2(R+1)^2 + 4(R+1)^2 t + t\,u\,\big((R+1)(3r + 2) + 2t\big).$$

Every remainder term on the right-hand side is manifestly nonnegative in $\mathbb{N}$ (and strictly positive whenever $R \ge 1$). Applying Lemma 1 gives $9(\sum d_i)^2 \ge 9(S_{\mathrm{ball}}(R) + (R+1)t)^2 \ge 2(N-1)^3$. $\square$

*(Formalized in Lean 4 as `flat_2d_sqrt_scaling_identity`, `flat_2d_piecewise_cube_square_le`, and `flat_2d_universal_sqrt_bound`.)*

---

### Corollary 3 (Exact Sharp Concrete Thresholds)
Evaluating Lemma 1 at the optimal shell radius $R(N)$ gives sharp exact integer lower bounds on the per-vertex distance sum $S(u)$ — and hence on the global mean shortest-path distance $\langle \ell \rangle_G$ — for every flat 2D square surface at standard multi-size benchmarks:

| Size $N$ | Shell radius $R$ | $B(R)$ | $S_{\mathrm{ball}}(R)$ | Sharp floor $S(u) \ge$ | Sharp mean-distance floor $\langle \ell \rangle_G \ge$ | Attaining Ricci-flat torus (HNF) | Square torus $\langle \ell \rangle$ |
|---:|---:|---:|---:|---:|---:|---|---:|
| $64$ | $5$ | $61$ | $220$ | **$238$** | $238 / 63 \approx \mathbf{3.7778}$ | `(64, 14, 1)` | $4.0635$ |
| $100$ | $6$ | $85$ | $364$ | **$469$** | $469 / 99 \approx \mathbf{4.7374}$ | `(100, 18, 1)` | $5.0505$ |
| $144$ | $7$ | $113$ | $560$ | **$808$** | $808 / 143 \approx \mathbf{5.6503}$ | `(18, 9, 8)` | $6.0420$ |
| $256$ | $10$ | $221$ | $1540$ | **$1925$** | $1925 / 255 \approx \mathbf{7.5490}$ | `(256, 92, 1)` | $8.0314$ |

All four concrete floors are literally attained (not merely lower bounds) by exact 4-regular Ricci-flat twisted tori, confirmed by exhaustive enumeration over all flat-torus Hermite normal forms (`HNF (a, b, d)`). *(Formalized in Lean 4 as `flat_2d_concrete_size_bounds`.)*

---

## Scope, Boundaries, and Prior Art

- **Elementary combinatorial character**: The layer-cake rearrangement bound for $\mathbb{Z}^2$-covered graphs is an elementary discrete isoperimetric/packing inequality (analogous to the standard Moore bound for regular graphs, specialized to $\mathbb{Z}^2$ growth). We claim no novelty in the general rearrangement method; what is established here is the exact all-$N$ algebraic identity $9 S^2 - 2(N-1)^3 \ge 0$ and its zero-dependency Lean 4 machine verification for direct use as a shape-independent refutation criterion in emergent-geometry experiments.
- **One-sided diagnostic**: Falling strictly below the Corollary 3 floor **certifies** that a graph cannot be a flat 2D square surface of *any* aspect ratio or twist. Staying above the floor does **not** certify flatness (for example, a thin tube with shortcuts or a high-diameter tree can exceed the floor).
- **Exact formalization**: `mathematics/lean/EmergenceProofs/FlatSurfaceDistanceBound.lean` (8 audited theorems in `CheckAxioms.lean`: `sumDistBall_closed_form`, `flat_2d_sqrt_scaling_identity`, `sumTailCounts_le_sumDist`, `sumBallDeficit_exact`, `flat_2d_universal_sumDist_lower_bound`, `flat_2d_piecewise_cube_square_le`, `flat_2d_universal_sqrt_bound`, `flat_2d_concrete_size_bounds`).
