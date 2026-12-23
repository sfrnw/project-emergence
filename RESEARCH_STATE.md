# RESEARCH_STATE — Project Emergence (Post-Session 5)

**Last Updated**: 2026-12-23 (End of Session 5 — Independent Role 6 Audit Completed & Accepted)  
**GitHub Repository**: `https://github.com/sfrnw/project-emergence` (`PUBLIC`, branch `main`)  
**Public Interactive Dashboard**: `https://sfrnw.github.io/project-emergence/` (GitHub Pages, EN / RU toggle, zero-install)  
**X Research Thread**: `https://x.com/aloexandro/status/2135771658723926447`

---

## 1. Session 5 Breakthroughs & Role 6 Audited Verdicts (23 Suites Total, 51/51 Tests)

1. **`EXP-003b` (`H021a` — `[REPRODUCED]` — Stage 4 `TIME` SETTLED `4/4`!)**:
   - Fixed Toffoli–Margolus (1987) `margolus_critters` (`k == 2` identity + even-dimension `ValueError` guard).
   - Across 20 seeds ($L=64$): `0` exact 200-step reversal errors, `0` light-cone violations, chaotic 1-bit Loschmidt echo breakdown $H = 0.2651 \pm 0.0063$ ($4.13\times$ `margolus_gas`), and thermodynamic echo irreversibility $\Delta S_{\mathrm{echo}} = +0.3449 \pm 0.0084$ bits/site (**$107\times$ stronger** than `margolus_gas` `+0.0032`).
2. **`EXP-006c` (`H022` — `[REPRODUCED]` / `[OBSERVED]` — Stage 6 `SCALE` upgraded to `3/4`)**:
   - $L^2$-equilibrated 2D Noisy Majority CA at $p_c = 0.075$ (`T_eff = 49.2..119.3`) locked directly onto the exact 2D Ising torus universal Binder cumulant plateau $U_4 = 0.6084, 0.6081, 0.6084$ for $L = 16, 24, 32$ (theory `0.6107`, disordered control `0.0656`). Role 6 verified standard susceptibility $\chi_2 = N\langle M^2\rangle$ gives $\widehat{\gamma/\nu} = 1.726$ (within `1.4%` of exact `1.750`!).
   - Exact discrete Hurwitz-zeta FK cluster MLE cut `KS` $16\times$ from `0.144` to `0.0088–0.0132` (`LLR = +0.189..+0.508` critical vs `-0.0079` disordered).
3. **`EXP-007c` (`H021b` — Split `[OBSERVED]` + Liouville Past-Hypothesis Law)**:
   - Strict $\ge 50\%$ overlap survival beats random empty-point null cleanly on `conway_life` (`0.308–0.633` vs `0.000–0.050`) and `highlife` (`0.467–0.700` vs `0.000–0.058`).
   - Role 6 caught `stride=2` phase-splitting blindness on period-4 Critters gliders AND verified at `stride=4`: uniform random Critters equilibrium soups STILL emit `0/80` gliders, whereas low-entropy Critters droplets expanding into vacuum radiate **`4.30–6.70` gliders/droplet (`10/10` seeds, straightness `0.991–0.995`)** — uncovering the **Liouville Past-Hypothesis requirement for reversible particle emergence** (formalized in Session 6 `EXP-007d`).
4. **`EXP-008d` (`H024` — `[REFUTED]` — 4th Consecutive Plasticity Refutation + Bimodal Entropy Loophole)**:
   - All 3 concave Shannon-entropy-homeostatic rules (`k_eff = 4.14–5.04`, `J = 0.96–1.00`) pass `0/45` trials and shatter into `15.6–16.0` disconnected active islands (`lcc = 0.083–0.183`, `CE = 0.0057–0.0083` vs `random_4reg_ctrl = 0.0136`, `fixed_2d_torus_ref = 0.0153`).
   - Role 6 solved the `spectral_gap = 0.17–0.25` paradox: scalar Shannon entropy $H(p_i) = \ln 4$ permits a **bimodal loophole** (`66–70%` on ONE dimer + `21–26%` uniform background across 33 nodes), faking both `k_eff = 4` and a $K_{36}$ spectral gap! Session 6 `EXP-008e` closes this via **box-constrained Birkhoff projection ($0 \le W_{ij} \le \mathrm{cap}/4$)** and **Rényi-2 collision homeostasis ($1/\sum p_{ij}^2 = 4$)**!
5. **`EXP-009` (`H023` — RQ07 $p$-Adic Bruhat–Tits Boundary Geometry)**:
   - Purely from boundary leaf spins, UPGMA recovers **`87.3%`** of binary `p=2, h=5` hidden bulk clades and **`100.0%` (`12/12`) exact recall** of ternary `p=3, h=3` hidden bulk clades (`99.5%` on `p=3, h=4`).
   - Uncovered two deep obstructions at $\beta = 0.55$: (i) bounded `d_NVI` / `d_JSD_prof` saturate near `1.0`, making Euclidean 1D rings and 2D grids falsely `97–100%` ultrametric; (ii) $\beta = 0.55$ sits below the **Kesten–Stigum reconstruction threshold** ($\beta_c^{\mathrm{KS}}(p=2) = 0.8814$), burying `-log|rho|` under $1/\sqrt{T}$ noise! Role 6 confirmed that crossing $\beta = 1.10 > \beta_c^{\mathrm{KS}}$ rescues `-log|rho|` (`delta = 0.036–0.055`, `ultra10% = 82–96%`, `coph_rho = 0.991`, `clade_F1 = 1.000` vs Euclidean `1D ring 19.7%`!). Formal $\beta$-sweep across $\beta_c^{\mathrm{KS}}$ is Session 6 `EXP-009b`!

---

## 2. Session 6 Immediate Priorities
1. **`EXP-009b` (`H025`)**: Full Kesten–Stigum $\beta$-sweep (`beta in [0.40, 0.55, 0.75, 0.88, 1.00, 1.15, 1.30]`) on $p$-adic Bruhat–Tits trees ($p = 2, 3$) vs Euclidean 1D/2D/random-regular boundaries using `-log|rho|` + Neighbor-Joining/UPGMA + exact recall & Robinson–Foulds metrics!
2. **`EXP-008e` (`H026`)**: Close the bimodal entropy loophole via **box-constrained doubly-stochastic Birkhoff projection ($0 \le W_{ij} \le \mathrm{cap}/4$)** and **Rényi-2 collision homeostasis ($1/\sum p_{ij}^2 = 4$)** — testing whether forbidding dimers yields a connected degree-4 graph, and whether it becomes a **random 4-regular expander (`diam <= 4.7`) or an extended geometric manifold (`diam >= 6.0`)**!
3. **`EXP-007d` (`H027`)**: `stride = 4` dual-phase Critters tracker testing non-equilibrium vacuum droplets vs uniform random equilibrium soups + strict dense-soup IoU survival (closing Stage 5 `OBJECTS` toward `4/4`!).
