# EXP-058 & Theorem 21: Coordinate-Free Reversible Waves, Solitons, Breathers, and Topological Holonomy on All 47 Self-Grown Flat 2D Surfaces

**Date**: 2026-12-28  
**Topic**: Unified Coordinate-Free Dynamics on Emergent Space (Static-Substrate Milestone; `REALITY` Held at `0/4`)  
**Pre-Registration**: [experiments/EXP-058/SPECIFICATION.md](../../experiments/EXP-058/SPECIFICATION.md) (frozen commit `97a48f9`, strictly prior to code `c63c531` and primary data `2f12d17`)  
**Certified Theorem #21**: [mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md](../../mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md) (`[DERIVED]`, post-patch certified after fixing 3 textual defects caught by Role 6; certified theorems `20 -> 21`)  
**Independent Role 6 Audit**: [reports/negative_results/adversarial_review_exp058.md](../negative_results/adversarial_review_exp058.md)  
**Standalone Verifier**: [reports/verification/check_058.py](../verification/check_058.py) (`100/100` graphs + `4/4` bit-exact `N=64` movie replays, `max_num_diff = 0.000e+00`)  
**Evidence Ledger**: Held strictly at **`14/28`** (**`REALITY: 0/4`** by binding Role 6 ruling — static graphs with zero matter-geometry back-reaction); certified theorems **`20 -> 21`**.

---

## Executive Summary

Can strictly local, **100% coordinate-free reversible dynamical laws** — defined solely from an unweighted adjacency matrix $A$ with zero coordinates, face lists, or global orientations — sustain exact microscopic reversibility, macroscopic Loschmidt echo amplification, discrete Lieb–Robinson causal cones, and coherent localized excitations simultaneously on the **actual self-grown flat 2D manifolds** produced by `EXP-046`, `EXP-048`, `EXP-050`, and `EXP-054`?

**Theorem 21 (`[DERIVED]`)** analyzes two complementary coordinate-free laws — **Intrinsic Square-Link Port-Matched Elastic Gas (`ISPG`)** on $4N$ directed ports and **Coordinate-Free Bipartite Q2R (`CF-Q2R`)** on $N$ spins — proving:
1. Exact bijectivity, momentum-inversion time-reversal symmetry ($R T_+ R = T_-$), and exact conservation laws on every simple graph;
2. Exact vertex-permutation equivariance (zero coordinate or index dependence);
3. Exact unit-speed discrete Lieb–Robinson lightcone bounds ($c = 1$ edge per tick/half-step);
4. On every bipartite closed flat unit-square 2D surface (off-diagonal $(A^2)_{uw} \le 2$, $\mathrm{sys}(G) \ge 6$): `100%` geometric activation, unit-speed ballistic fronts, **dispersionless collision-free 2-particle parallel plaquette solitons** ($d_G(u_t, v_t) \equiv 1$ for all $t$), and **exact period-6 half-step (period-3 full-tick, $U^3(\mathbf{1}_Q) = \mathbf{1}_Q$) `CF-Q2R` localized square breathers** with zero leakage (whereas $K_{2,3}$ congestion leaks on half-step 1);
5. **Chiral obstruction & exact 3-way intrinsic holonomy trichotomy**: $w_1(G) \neq 0$ forbids global orientations on all non-orientable Klein bottles (requiring universal laws to be locally achiral), while intrinsic `ISPG` dynamics alone separates all `1,048/1,048` `A01` flat surfaces (`526` bipartite + `522` non-bipartite, `0` exceptions) into orientable tori (`F_bip=True, self_cross=0, mu_Mob=0`), axial Klein bottles (`F_bip=True, self_cross=0, mu_Mob=1/q` exactly), and diagonal Klein bottles (`F_bip=False, self_cross >= 1, mu_Mob=0`).

In **`EXP-058`**, we tested both laws across **`100` graphs** = all **`47` archived self-grown flat 2D surfaces** (`16` orientable tori, `8` axial Klein bottles, `23` diagonal Klein bottles across `N = 36, 48, 64`) + `6` canonical flat grids + `47` paired bipartite 4-regular shuffled random controls (`bip_rrg4_ctrl`, plus a 100%-active random-matched port control `R-PG`).

![EXP-058 Unified Reality Summary](../../assets/exp058-unified-reality.png)

![EXP-058 Real-Data N=64 Wave & Soliton Animation](../../assets/exp058-unified-reality-wave.gif)

---

## Pre-Registered Gate Outcomes (`2/3` Passed, `15/16` Sub-Checks)

- **`H091a` (`[OBSERVED]`, `6/6` sub-checks)**: `0` reversibility, `0` momentum-inversion, `0` permutation-equivariance, `0` mass/geodesic-current (`ISPG`), and `0` Ising bond-energy (`CF-Q2R`) errors across all `100` graphs; `ISPG` low-entropy disk ($r=2, T=16$) gives `21.3x / 15.0x / 11.6x` 1-bit Loschmidt echo amplification (`dS_fwd = 0.232 / 0.159 / 0.094`, `dS_echo = 0.105 / 0.056 / 0.037`) and `CF-Q2R` gives `0.498 / 0.504 / 0.505` echo Hamming distance. *(Honest Role 6 confound note: literal `ISPG` echo wins `46/47` over `bip_rrg4_ctrl` reflect control inactivity `active_frac = 0.363`; under 100%-active `R-PG`, random controls produce larger `28.0–32.2` bit echoes.)*
- **`H091b` (`[OBSERVED]`, `5/5` sub-checks)**: `0` Lieb–Robinson lightcone violations across all `100` graphs and both laws; unit-speed ballistic single-particle front `E_3 = 1.0000` on `47/47` self-grown surfaces; fair 100%-active `CF-Q2R` suppresses small-world flood at every size (`f_dmg(t=4) = 0.315 -> 0.244 -> 0.183` vs control `0.378 -> 0.324 -> 0.257`, paired `46/47, p = 3.41e-13`) and delays the causal horizon `t_25` (`3.88 / 4.67 / 5.39` vs `3.63 / 3.99 / 4.50`, paired `45/47, p = 8.02e-12`).
- **`H091c` (`[REFUTED]`, `4/5` sub-checks, zero goalpost moving)**: Passed `47/47` dispersionless 2-particle parallel solitons (`C_pair(t=12) = 1.0000` vs `0.170` on 100%-active `R-PG` controls, **`47/47, p = 7.11e-15`**), `47/47` exact 6-half-step `CF-Q2R` breathers (`100.0%` vs `73.1%`, **`41/41` non-tied, `p = 4.55e-13`**), `53/53` (`100%`) exact coordinate-free holonomy trichotomy matching `A01`, and `6/6` canonical parity — missing ONLY the single finite-size control threshold `active_frac = 0.363` vs `< 0.35` (driven by accidental 4-cycles at `N = 36/48`, dropping to `0.213` at `N = 64`).

---

## Binding Role 6 Rubric Ruling: Why `REALITY` Stays Strictly `0/4`

Independent audit explicitly vetoed advancing Stage 7 `REALITY` from `0/4` to `1/4` for four decisive reasons:
1. **Static substrate (zero matter-geometry back-reaction)**: Both `ISPG` and `CF-Q2R` run on frozen pre-grown graphs with an external discrete clock — excitations never deform or rewire the graph.
2. **Separate rules**: Surface generation (non-reversible SA/Wolff) and dynamical probes (`ISPG` + `CF-Q2R`) are distinct algorithms rather than one unified coordinate-free law.
3. **Strict pre-registered miss & echo confound**: `H091c` missed `active_frac < 0.35`, and literal `ISPG` echo wins are confounded by control reflection inactivity.
4. **Rubric consistency**: Matches the conservative standard enforced across `EXP-022b`, `EXP-047`, and `A02–A05`. Advancing `REALITY: 0/4 -> 1/4` requires a **single** coordinate-free law jointly co-evolving matter degrees of freedom and graph topology with genuine bidirectional matter-geometry coupling.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
