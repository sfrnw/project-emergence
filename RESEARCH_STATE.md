# RESEARCH_STATE — Project Emergence (Post-Session 6)

**Last Updated**: 2026-12-23 (End of Session 6 — Independent Role 6 Audit Completed & Accepted)  
**GitHub Repository**: `https://github.com/sfrnw/project-emergence` (`PUBLIC`, branch `main`)  
**Public Interactive Dashboard**: `https://sfrnw.github.io/project-emergence/` (GitHub Pages, EN / RU, `68% · 19/28` checks settled incl. no-gos)

---

## 1. Session 6 Breakthroughs & Role 6 Audited Verdicts (26 Suites Total, 55/55 Tests)

1. **`EXP-008e` (`H026`) — Stage 3 `LOCALITY` Promoted `1/4 → 2/4`!**:
   - **`H026a` `[OBSERVED]` (Genuine Breakthrough)**: Coordinate-free box-constrained Birkhoff projection ($0 \le W_{ij} \le \mathrm{cap}/4$) driven by MI (`birkhoff_box_cap_mi`) **finally broke the 4-session dimer wall**, passing `12/15` (`80%`) at $N=36$ (`k_eff=4.53, top1=0.25, lcc=0.969, J=0.988, CE=+0.0222` bits/step) and **`8/8` (`100%`) at $N=64$** (`lcc=1.000, CE=+0.0177`), verified 100% coordinate-free (`idx_d_ratio = 0.88–1.04`).
   - **`H026b` `[REFUTED]` (Small-World Cliques, NOT 2D Manifold)**: Role 6 $N$-scaling ($N = 36 \to 64 \to 100$) proved `birkhoff_box_cap_mi` forms a **clustered small-world network of interlinked $K_4$/$K_5$ cliques** (`diam = 6.00 -> 6.12 -> 6.50`, $\propto \ln N$), NOT a 2D manifold (`fixed_2d_torus_ref`: `6.00 -> 8.00 -> 10.00`, $\propto \sqrt{N}$); `birkhoff_box_cap_pcorr` forms a random 4-regular expander (`diam = 4.67, clust = 0.082`).
   - **Finite-Order Rényi Loophole `[DERIVED]`**: `renyi2_homeo_pcorr` failed `0/15` via the exact same bimodal dimer+background loophole (`p1 = 0.489, q_bg = 0.511 => k_2 = 4.05`). *Every* finite-order Rényi $H_\alpha$ admits this loophole; only $H_\infty$ ($\ell_\infty$ edge cap) closes it.
2. **`EXP-007d` (`H027`) — Stage 5 `OBJECTS` Promoted `2/4 → 3/4`!**:
   - Dual-phase `stride = 4` tracker passed `0.000` false gliders across `90/90` null trials and `0.000` empty-point IoU null across `180/180` trials, confirming the **Liouville Past-Hypothesis Law**: reversible `margolus_critters` radiates **`3.73` gliders/droplet (`15/15` seeds, `str = 0.990`)** from low-entropy vacuum droplets vs **`0.00` (`0/15`)** from uniform equilibrium soups.
   - Minimal 4-bit Critters gliders have `IoU = 0.000` under internal 1-bit excision (destroying `25%` of the soliton), while static/composite objects cleanly beat `0.000` null (`0.214–0.429`). Role 6 caught an RNG misalignment in `random_bs_null` droplet replay — scheduled for Session 7 `EXP-007e` to settle `OBJECTS` to **`4/4`**!
3. **`EXP-009b` (`H025`) — High-SNR $p$-Adic Separation `[OBSERVED]` / Finite-Depth SNR Distinction**:
   - At $\beta = 1.20$, unbounded `-log|rho|` decisively separates $p$-adic trees (`p2_h5`: `ultra=0.901, delta=0.043, coph=0.9911, recall=1.000`; `p3_h3`: `ultra=0.981, delta=0.029, recall=1.000`) from Euclidean 1D rings (`0.228, 0.155`) and 2D boundaries (`0.371, 0.088`).
   - Role 6 proved via matched-depth $h=4$ and $T=40000$ diagnostics that the pairwise `-log|rho|` threshold is a **finite-depth pairwise $1/\sqrt{T}$ SNR cutoff** ($\tanh(\beta)^{2h} > 1/\sqrt{T}$, independent of $p$), NOT the asymptotic Kesten–Stigum transition ($\beta_c^{\mathrm{KS}}$ governs *global* root-spin reconstruction $I(\sigma_{\mathrm{root}}; \sigma_{\partial T_h})$ as $h \to \infty$, scheduled for Session 7 `EXP-009c`!).

---

## 2. Session 7 Immediate Priorities
1. **`EXP-008f` (`H028`)**: Trugenberger-style 4-cycle plaquette reinforcement minus 3-cycle inhibition (`pcorr + c4*P^3 - c3*P^2`) + scale-invariant box-Birkhoff across $N \in \{36, 64, 100\}$ — testing whether $\mathrm{diam}(N)$ breaks away from $\ln N$ toward $\sqrt{N}$!
2. **`EXP-009c` (`H029`)**: True asymptotic **Kesten–Stigum phase transition** via exact Belief Propagation (BP) root-spin reconstruction accuracy & mutual information $I(\sigma_{\mathrm{root}}; \sigma_{\partial T_h})$ across depth $h = 2..6$ on $p=2$ vs $p=3$ trees!
3. **`EXP-007e` (`H030`)**: Fix `random_bs_null` explicit `(b_mask, s_mask)` replay + `fg <= 0.25` filter + near-field ($r = 3$) soliton stability test to settle Stage 5 `OBJECTS` to **`4/4`**!
