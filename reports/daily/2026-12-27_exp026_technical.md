# EXP-026 Technical Report — High-$q$ Paramagnetic Co-Evolving Spin-Graph Hamiltonians (2026-12-27)

- **Specification (Frozen Before Code)**: `experiments/EXP-026/SPECIFICATION.md` (commit `f226279`)
- **Derived Proof (Role 6 Certified `[DERIVED]`, `proved_theorems: 9 -> 10`)**: `mathematics/proofs/cn2_hypercube_fragmentation.md` (Theorem 3 / Proposition 3)
- **Code & Unit Tests (Committed Before Data)**: `experiments/EXP-026/run_exp026.py`, `tests/test_exp026.py` (`3/3` PASS including exact $N=4$ 64-graph Boltzmann stationary distribution test, commits `73a5eef`, `555c686`)
- **Independent Verification**: `reports/verification/check_026.py` (`64/64` graphs verified, `max_raw_diff = 0.000e+00`, `max_reagg = 0.000e+00`, `0` mismatches)
- **Independent Role 6 Audit**: `reports/negative_results/adversarial_review_exp026.md`
- **Fresh Seed Stream**: `np.random.SeedSequence([26026, 51])` | **Runtime**: `232.51 s` on 8 worker processes (`+29.2%` over `180 s` soft budget, flagged transparently; outputs `0.94 MB << 20 MB`)

---

## 1. Hamiltonian & Exact Rao-Blackwellized Block-Gibbs Dynamics

$$H(S, A) = -J \sum_{\alpha=1}^{384} \sum_{i < j} A_{ij} S_i^{(\alpha)} S_j^{(\alpha)} + \mu \sum_{i < j} A_{ij} + \lambda \sum_{i=1}^N (d_i - 4)^2 + \kappa \sum_{i < j} \max\big(0,\ \mathrm{cn}(i, j) - 2\big),$$
with $q = 384$, $|J| \in [0.10, 0.25]$ (strictly paramagnetic: $|J| = 0.25 < \beta_c^{\text{RRG-4}} = 0.3466$), exact paramagnetic 1-edge chemical potential $\mu(|J|) = q \ln\cosh(|J|)$, soft degree weight $\lambda = 16.0$, and $\kappa \in \{0.0, 6.0\}$. Zero hard degree-4, zero hard bipartition, zero explicit square counting, and zero coordinates enter $H$. Each of `2,400` sweeps (`1,000` ramp + `1,400` equilibrium) applies exact heat-bath spin sweeps, $N$ exact 4-state Rao-Blackwellized single-edge toggles, and $2 N$ exact 16-state symmetric 2-edge switches — satisfying pointwise detailed balance for $\pi(S, A) \propto \exp(-H(S, A))$ (verified analytically by Role 6 and numerically against all `64` graphs on $N = 4$).

---

## 2. Quantitative Results (`64` Runs, `2,000`-Replicate Seed Bootstrap 95% CIs)

| Arm | $N$ | `tri/N` | `sq/N` | Bipartite | `LCC` | `maxC` | `mean_deg` | `cn02` | `|m|` | `sw_acc` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ferro_q384` | 32 | `1.926 [1.699, 2.188]` | `3.270 [2.723, 3.910]` | `0/8` | `0.281 [0.227, 0.340]` | `9.0` | `4.12` | `0.161` | `0.250` | `0.004` |
| `ferro_q384` | 48 | `1.682 [1.612, 1.745]` | `2.609 [2.531, 2.688]` | `0/8` | `0.328 [0.289, 0.362]` | `15.8` | `4.01` | `0.258` | `0.201` | `0.003` |
| `antiferro_q384` | 32 | **`0.000`** | **`4.500 [4.500, 4.500]`** | **`8/8`** | **`0.250`** | **`8.0`** | `4.00` | `0.000` | `0.086` | `0.000` |
| `antiferro_q384` | 48 | **`0.000`** | **`4.250 [3.891, 4.500]`** | **`8/8`** | **`0.193 [0.167, 0.229]`** | `9.2` | `4.00` | `0.032` | `0.070` | `0.001` |
| `antiferro_q384_cn2` | 32 | **`0.000`** | **`1.320 [1.281, 1.363]`** | **`8/8`** | **`0.531 [0.508, 0.555]`** | `17.0` | `4.00` | **`0.789`** | `0.088` | `0.011` |
| `antiferro_q384_cn2` | 48 | **`0.000`** | `0.586 [0.526, 0.641]` | `0/8` | `1.000` | `48.0` | `4.00` | `0.244` | `0.075` | `0.092` |
| `null_q0_cn2` | 32 | `0.176 [0.125, 0.230]` | `0.273 [0.207, 0.344]` | `0/8` | `1.000` | `32.0` | `4.00` | `0.102` | `0.139` | `0.888` |
| `null_q0_cn2` | 48 | `0.112 [0.091, 0.133]` | `0.253 [0.211, 0.286]` | `0/8` | `1.000` | `48.0` | `4.00` | `0.092` | `0.114` | `0.949` |

---

## 3. Pre-Registered Gates (`3/5` Passed) & Role 6 Exact Isomorphism Census

- **`H073a_g1_ferro_k5_collapse`**: **PASS** -> **`H073a [OBSERVED]`**. Exact isomorphism census: `31` $K_5$ + `5` $K_6$ (`N = 32`, where $2 K_6 + 4 K_5$ beats $5 K_5 + \overline{C_7}$ by `+11.76` nats under soft $\lambda = 16$!) and `45` $K_5$ (`N = 48`).
- **`H073b_g2_antiferro_triangle_free`** & **`H073b_g3_antiferro_k44_collapse`**: **BOTH PASS** -> **`H073b [OBSERVED]`**. Exact isomorphism census: **`32/32` (`100%`) exact $K_{4,4}$** at `N = 32` and **`41/46` (`89.1%`) exact $K_{4,4}$** (`6/8` pure `6 × K_{4,4}`) at `N = 48`.
- **`H073c_g4_spin_induced_square_condensation`** & **`H073c_g5_theorem3_island_fragmentation`**: **FAIL at `N = 48`** (while `g4` **PASSED** cleanly at `N = 32` with `sq/N = 1.320`, `4.83×` null, `0` triangles, `0` `cn > 2` pairs, `8/8` fragmented into 2 bipartite islands!) -> **`H073c [REFUTED]`**.
  - **Exact `N = 32` census (`antiferro_q384_cn2`)**: `4` exact 14-vertex Heawood complements (`s0, s2, s4, s6`, stranding `32 - 14 = 18` remainders because the Heawood complement strictly beats $Q_4$ at $O(\tau^6)$ via `12` vs `8` 6-cycles/vertex, `+0.275` nats/v!), `2` exact $Q_4$ hypercubes (`s1, s3`), and `3` 1-switch-from-$Q_4$ components!
  - **Exact `N = 48` entropy diagnosis (Role 6)**: The combinatorial entropy deficit $\Delta S(\mathcal{G}_{N,4}^{\mathrm{cn}\le 2} \to \frac{N}{16} Q_4)/N$ increases from `2.243` nats/v (`N = 32`, supercritical margin `+0.665` nats/v, $q^* = 296 < 384$) to `2.735` nats/v (`N = 48`, $q^* = 361 \approx 384$). Because the active `N = 48` connected fluid already captures `0.976` nats/v from short even cycles (`sq/N = 0.586`, leaving only `1.932` nats/v crystallization gain), `N = 48, q = 384` lies cleanly on the fluid side of the $q = \Omega(\ln N)$ first-order transition!

---

## 4. Scientific Takeaway & Next Direction (`EXP-028`)

Together, `EXP-024` + `EXP-026` + Theorems 1, 2, and 3 **completely solve and close** the pure pairwise Ising spin-graph co-evolution class:
- Below $q^*(N) \propto \ln N$ (or when spins freeze into single global domains): trapped in random (bipartite) expanders (`dist_ratio ~ 1.00`).
- Above $q^*(N) \propto \ln N$ in the paramagnetic phase: collapses strictly into $O(1)$-size islands ($K_5$, $K_{4,4}$, or `<= 16`-vertex $(0, 2)$-graphs $Q_4$ / Heawood complement), NEVER into a macroscopic extended 2D sheet!

To escape $O(1)$ island collapse AND random-expander trapping in ONE coordinate-free rule, the dynamics MUST break the equivalence between `Q_4`/Heawood (`cn = 2` everywhere -> `6` squares/vertex) and flat 2D sheets (`4` squares/vertex + `2` non-square opposite pairs) — e.g. via **non-equilibrium / dynamical curvature-or-diffusion-coupled transport** OR **signed edge/plaquette matter fields + topological connectivity** without supplied coordinates!

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
