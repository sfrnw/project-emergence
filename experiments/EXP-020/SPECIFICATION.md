# EXP-020 Specification — Multi-Class Reversible Light Cones, Classical OTOC Butterfly Velocity, T-Symmetric Entropy Growth & Loschmidt-Echo Irreversibility (Stage 4 `TIME` `1/4 -> 2/4` Prospective Test)

**Status**: PRE-REGISTERED (Frozen strictly before code or results; Golden Library Rule #1)  
**Date**: 2026-12-27  
**Track**: Parallel Neon track (`branch: neon/exp020-time`, isolated worktree `project-emergence-neon`)  
**Primary RQs**: `RQ04` (Emergent arrow of time from reversible micro-dynamics), `RQ06` (Causal structure & light-cone speed limits), `RQ11` (Discrete spacetime substrate physics)  
**Hypotheses**: `H067a` (Exact reversibility, strict light cone & $T$-symmetric past-hypothesis entropy growth), `H067b` (Classical OTOC / decorrelator butterfly velocity $v_B \le c$ & open-1-cell-channel `r2d` contrast), `H067c` (Quantitative Loschmidt-echo irreversibility law separating chaotic mixing from free-streaming dispersion and weakly-mixing gas)  
**Fresh Disjoint Seed Stream**: `np.random.SeedSequence([2020, 42])`  
**Prior Literature Anchor**: Live-verified arXiv literature on classical OTOCs / decorrelators and butterfly velocities in discrete chaotic automata and spin models: Liu, Willsher, Bilitewski, Knolle & Moessner (2021), *Butterfly Effect and Spatial Structure of Information Spreading in a Chaotic Cellular Automaton*, `arXiv:2101.01313v2`; Bilitewski, Bhattacharjee & Moessner (2020), *Classical many-body chaos with and without quasiparticles*, `arXiv:2011.04700v1`; plus Margolus (1984) and Toffoli & Margolus (1987).

---

## 1. Scientific Motivation & Direct Response to Week 1 Referee Audit

The Week 1 independent referee report (`reports/negative_results/cross_model_audit_astra_week1.md`) held Stage 4 **`TIME`** at **`1/4`** because `EXP-003b` tested only two rules (`Critters` vs `Margolus Gas`) at a single lattice size (`L = 64`), did not explicitly separate **free-streaming phase-space dispersion** from **chaotic Loschmidt irreversibility**, did not test **exact $T$-symmetry of coarse-grained entropy growth** (forward $+T$ vs backward $-T$ from a low-entropy initial state), and did not quantify the **spatiotemporally resolved classical OTOC (decorrelator)** or **butterfly velocity $v_B \le c$** across multiple bijective classes.

`EXP-020` resolves every one of these gaps prospectively across **5 explicitly bijective 2×2 Margolus LUT rules** spanning distinct microscopic scattering mechanisms:

| Rule ID | LUT Definition (16-entry bijection on $\{0,\dots,15\}$) | Conservation & 1-Cell Channel | Expected Dynamical Class |
|---|---|---|---|
| `critters` | `c4comp(0, 0, 0, 2)`: $k \in \{0,1,4\} \mapsto \bar{x}$, $k=2 \mapsto x$, $k=3 \mapsto \text{rot}_{180}(\bar{x})$ | 2-step mass ($k \mapsto 4-k$), closed 1-cell (`0/4`) | Strongly chaotic mixing |
| `c4comp_1_1_0_3` | `c4comp(1, 1, 0, 3)`: self-inverse chiral Margolus rule (`LUT[6]=9`) | 2-step mass, open 1-cell (`4/4`), `r2d=1` head-on scattering | Open-photon scattering (unknown $v_B$) |
| `c4comp_1_0_0_3` | `c4comp(1, 0, 0, 3)`: self-inverse chiral Margolus rule (`LUT[6]=6`) | 2-step mass, open 1-cell (`4/4`), `r2d=0` head-on transparent | Open-photon transparent (unknown $v_B$) |
| `margolus_gas` | $k \in \{0,4\} \mapsto x$; $k \in \{1,3\} \mapsto \text{rot}_{180}(x)$; $k=2$ diag $\mapsto \text{rot}_{90}(x)$, adj $\mapsto \text{rot}_{180}(x)$ | Exact 1-step mass, self-inverse elastic block gas | Weakly mixing / near-integrable control |
| `free_shift_null` | $\forall x \in \{0,\dots,15\}: x \mapsto \text{rot}_{180}(x)$ | Exact 1-step mass, non-interacting ballistic free-streaming | Exact zero-chaos dispersion null ($M(t) \equiv 1$) |

Every LUT MUST pass `len(set(lut)) == 16` and exact inverse composition `inv_lut[lut[x]] == x` for all `x in 0..15` prior to simulation.

---

## 2. Exact Observables & Experimental Design

### Part A — Exact Reversibility, $T$-Symmetric Droplet Entropy & 1-Bit Loschmidt Echo (`L = 64, T = 80` and `L = 96, T = 120`)
For each of the 5 rules, both sizes `(L=64, T=80)` and `(L=96, T=120)`, and `16` independent fresh seeds per `(rule, L)`:
1. Initialize a localized low-entropy quadrant droplet `g0` (`L/2 × L/2` centered square at density `0.80`, global density `0.20`) and a particle-count-matched uniform equilibrium control `g_eq`.
2. **Exact Forward & Backward Reversibility**: Compute `g_fwd = F^{+T}(g0)` and `g_rev_exact = F^{-T}(g_fwd)`; also compute `g_bwd = F^{-T}(g0)` (inverting step `-1, -2, ..., -T`) and `g_fwd_from_bwd = F^{+T}(g_bwd)`. Record exact bit errors `err_fwd_bwd = sum(g_rev_exact != g0)` and `err_bwd_fwd = sum(g_fwd_from_bwd != g0)`.
3. **Coarse-Grained Boltzmann Entropy $S_{B4}(g)$** (exact $\frac{1}{L^2} \sum_{\text{4×4 blocks } c} \log_2 \binom{16}{n_c}$ bits/site, strictly invariant under global `0 <-> 1` alternating-vacuum flips):
   - Forward growth: $\Delta S_+(T) = S_{B4}(g_{\mathrm{fwd}}) - S_{B4}(g_0)$.
   - Backward growth: $\Delta S_-(T) = S_{B4}(g_{\mathrm{bwd}}) - S_{B4}(g_0)$.
   - Equilibrium drift: $\Delta S_{\mathrm{eq}}(T) = S_{B4}(F^{+T}(g_{\mathrm{eq}})) - S_{B4}(g_{\mathrm{eq}})$.
4. **1-Bit Perturbed Loschmidt Echo**: Flip the single center bit `(L//2, L//2)` of `g_fwd` to form `g_fwd_pert`, then rewind $T$ steps to `g_echo = F^{-T}(g_fwd_pert)`. Measure:
   - Echo Hamming fraction: $H_{\mathrm{echo}} = \frac{1}{L^2} \sum_{x} \mathbf{1}[g_{\mathrm{echo}}(x) \ne g_0(x)]$.
   - Echo entropy irreversibility gap: $\Delta S_{\mathrm{echo}} = S_{B4}(g_{\mathrm{echo}}) - S_{B4}(g_0)$ (compared to exact rewind $\Delta S_{\mathrm{exact}} = S_{B4}(g_{\mathrm{rev\_exact}}) - S_{B4}(g_0) \equiv 0$).

### Part B — Spatiotemporally Resolved Classical OTOC (Decorrelator) & Butterfly Velocity $v_B \le c$ (`L = 128, T = 48`)
Because $T = 48 < L/2 = 64$, the strict Chebyshev light cone $R_{\mathrm{LC}}(t) = t$ NEVER wraps around the `128 × 128` torus.
For each of the 5 rules, both densities `p in {0.50, 0.20}`, and `16` fresh independent uniform random initial states `g0`:
1. Form `g0_pert` by flipping the single center bit `(64, 64)`.
2. Evolve both `g0` and `g0_pert` forward for `T = 48` ticks; define the damage field $\Delta(x, t) = \mathbf{1}[g(x, t) \ne g_{\mathrm{pert}}(x, t)]$.
3. At every tick $t \in [0, 48]$, compute:
   - **Max Chebyshev damage radius** $R_{\max}(t) = \max \{ d_\infty(x, x_0) : \Delta(x, t) = 1 \}$, checking strict causal bound $R_{\max}(t) \le t$ (`0` superluminal violations).
   - **Total damage mass** $M(t) = \sum_x \Delta(x, t)$.
   - **Radial classical decorrelator** $D(r, t) = \text{mean}_{d_\infty(x, x_0) = r} \Delta(x, t)$ averaged over seeds at each Chebyshev shell $r \in [0, 63]$.
   - **Butterfly front radius** $R_{\theta}(t) = \max \{ r : \overline{D}(r, t) \ge \theta \}$ with pre-registered threshold $\theta = 0.10$ (at `p = 0.50`) and $\theta = 0.05$ (at `p = 0.20`).
   - **Butterfly velocity $v_B$**: OLS linear slope of $R_\theta(t)$ vs $t$ over the interior scaling window $t \in [12, 48]$ (with coefficient of determination $R^2$ and `2,000`-resample seed bootstrap 95% CI).
   - **Cone-growth mass exponent $\alpha$**: OLS log-log slope of mean $\overline{M}(t)$ vs $t$ over $t \in [12, 48]$ ($\alpha \approx 2$ for ballistic 2D chaotic cones; $\alpha = 0$ for non-interacting `free_shift_null`).

### Part C — Real-Data Animation Recording (`Show It Moving` Rule)
Record one archived seed (`seed = 0`, `L = 64`, `T = 60` forward + 1-bit flip + `60` backward, exact bit-verified against the primary engine) for `critters`, `c4comp_1_1_0_3`, `margolus_gas`, and `free_shift_null` into `results/EXP-020/echo_animation_data.json` so the live dashboard can replay the exact expanding butterfly cone and Loschmidt echo in real time.

---

## 3. Pre-Registered Hypotheses & Pass/Fail Gates

All 95% confidence intervals use `2,000` deterministic seed-level bootstrap resamples.

### `H067a` — Exact Reversibility, Strict Light Cone & $T$-Symmetric Past-Hypothesis Entropy Growth
Passes if and only if ALL three gates hold:
- **`H067a_g1_exact_reversibility`**: `0` total bit errors across all `160` forward->backward AND all `160` backward->forward runs (`5 rules × 2 sizes × 16 seeds`).
- **`H067a_g2_strict_light_cone`**: `0` superluminal leakage violations (`R_max(t) <= t` at every tick $t \in [0, 48]$) across all `160` decorrelator runs (`5 rules × 2 densities × 16 seeds`).
- **`H067a_g3_t_symmetric_entropy_growth`**: At `(L = 96, T = 120)`, for ALL 4 interacting rules (`critters`, `c4comp_1_1_0_3`, `c4comp_1_0_0_3`, `margolus_gas`), BOTH forward AND backward droplet entropy growth satisfy $\overline{\Delta S_+} \ge 0.20$ bits/site AND $\overline{\Delta S_-} \ge 0.20$ bits/site, equilibrium drift stays $|\overline{\Delta S_{\mathrm{eq}}}| \le 0.015$ bits/site, and the $T$-symmetry imbalance satisfies $|\overline{\Delta S_+} - \overline{\Delta S_-}| / \max(\overline{\Delta S_+}, \overline{\Delta S_-}) \le 0.05$.

### `H067b` — Classical OTOC Butterfly Velocity ($v_B \le c$) & Open-1-Cell-Channel `r2d` Contrast
Passes if and only if ALL three gates hold:
- **`H067b_g4_free_shift_zero_chaos`**: On `L = 128` (`p = 0.50` and `p = 0.20`), `free_shift_null` has $M(t) \equiv 1$ at every tick $t \in [0, 48]$ across `32/32` runs ($\alpha = 0.000$).
- **`H067b_g5_critters_ballistic_cone`**: At `(L = 128, p = 0.50)`, `critters` satisfies $0.25 \le v_B \le 1.00$ with linear fit $R^2 \ge 0.97$, damage-mass exponent $\alpha \in [1.75, 2.25]$, and mean $M(48)$ strictly exceeding `margolus_gas` by at least `5×` with non-overlapping 95% bootstrap CIs.
- **`H067b_g6_r2d_scattering_boosts_dilute_chaos`**: At `(L = 128, p = 0.20)` (dilute open-photon regime), `c4comp_1_1_0_3` (`r2d = 1` head-on scattering) has strictly higher mean $M(48)$ AND strictly higher $v_B$ than `c4comp_1_0_0_3` (`r2d = 0` head-on transparent) with non-overlapping 95% bootstrap CIs, while BOTH satisfy $v_B \le 1.00$. *(Genuine falsifiable prediction — unknown prior to execution!)*

### `H067c` — Loschmidt-Echo Irreversibility Law Separating Chaos from Dispersion & Weakly-Mixing Gas
Passes if and only if ALL three gates hold:
- **`H067c_g7_dispersion_vs_chaos`**: At BOTH `(L=64, T=80)` and `(L=96, T=120)`, `free_shift_null` achieves forward coarse-entropy growth $\overline{\Delta S_+} \ge 0.20$ bits/site (ballistic dispersion) YET exact $H_{\mathrm{echo}} \equiv 1 / L^2$ on `32/32` runs and $|\overline{\Delta S_{\mathrm{echo}}}| \le 0.002$ bits/site (zero echo irreversibility).
- **`H067c_g8_chaotic_echo_gap_across_scales`**: At BOTH `(L=64, T=80)` and `(L=96, T=120)`, `critters` satisfies $\overline{H_{\mathrm{echo}}} \ge 0.15$ and $\overline{\Delta S_{\mathrm{echo}}} \ge 0.15$ bits/site, exceeding `margolus_gas` by at least `3×` on both metrics with non-overlapping 95% bootstrap CIs, while exact unperturbed rewind satisfies $\Delta S_{\mathrm{exact}} \equiv 0$ on `100%` of runs.
- **`H067c_g9_butterfly_echo_monotone_rank`**: Across the 5 rules, Spearman rank correlation between mean dilute damage mass $\overline{M}_{p=0.20}(48)$ and mean echo Hamming fraction $\overline{H_{\mathrm{echo}}}(L=96, T=120)$ satisfies $\rho_S \ge 0.80$.

---

## 4. Scope, Compute Budget & Stage-4 `TIME` Promotion Criterion

- **Compute Budget**: `<= 180 s` total CPU runtime (`emergence.compute.full_speed()`, single-threaded BLAS, Numba JIT), `<= 15 MB` generated outputs.
- **Independent Verification & Role 6 Audit**: Standalone pure-NumPy verifier (`reports/verification/check_020.py`, zero imports from `run_exp020.py`) replays exact LUT bijectivity, reversal bit errors, light cones, butterfly slopes, and CSV-to-JSON aggregations; independent Role 6 subagent audits all code, proofs, and outputs.
- **Stage 4 `TIME` Promotion Criterion**: Passing **`H067a` and `H067c`** (plus `H067b_g4` & `H067b_g5`; `H067b_g6` is a genuinely open discovery test whose refutation would be equally informative and preserved honestly!) and surviving independent Role 6 audit qualifies Stage 4 **`TIME`** for conservative review toward **`1/4 -> 2/4`** (**hard-capped at `2/4`** because all substrates are supplied periodic 2D lattices rather than emergent coordinate-free graphs!).
