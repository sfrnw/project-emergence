# Session 20 Summary — Cross-Substrate 2D Ising Universality Collapse & Mean-Field Separation (`EXP-006d`, Stage 6 `SCALE` -> `2/4`)

**Date**: 2026-12-24  
**Credited Evidence Ledger**: **`11/28`** (`Metric 3/4, Space 2/4, Locality 2/4, Time 1/4, Objects 1/4, Scale 2/4, Reality 0/4`) — **Stage 6 `SCALE` promoted `1/4 -> 2/4` (`found` + `held`, hard-capped at `2/4` on supplied lattices/complete graphs)** per independent Role 6 audit!  
**Automated Verification**: `112/112` pytest tests passed; `20` independent Role 6 reviews completed.

## Key Outcomes

1. **Both Pre-Registered Hypotheses Cleared on First Run (`H044a [OBSERVED]`, `H044b [OBSERVED]`)**:
   - **100% Hard Equilibration Certificate**: **`160/160` chains** cleared first-zero-crossing Sokal `T_eff(|m|) >= 80` (global minimum **`137.3`**; independently verified by Role 6 to be strictly *more conservative* than standard Sokal `c = 5` automatic windowing `165.1–224.8`, Geyer IMS, and Batch Means, with zero $L = 40$ burn-in transient).
   - **Cross-Substrate 2D Ising Universality Collapse (`L in {16, 24, 32, 40}`, `8` chains/cell)**:
     - **`ising_2d_wolff`** (non-local cluster equilibrium, exact $\beta_c$): $\gamma/\nu_{\mathrm{full}} = \mathbf{1.754}$ (`[1.747, 1.763]`), $\beta/\nu = \mathbf{0.122}$, $U_4(40) = \mathbf{0.6119}$.
     - **`ising_2d_glauber`** (strictly local heat-bath equilibrium, exact $\beta_c$): $\gamma/\nu_{\mathrm{full}} = \mathbf{1.725}$ (`[1.700, 1.748]`), $\beta/\nu = \mathbf{0.144}$, $U_4(40) = \mathbf{0.6113}$.
     - **`majority_2d_noisy`** (non-equilibrium, non-Hamiltonian CA violating detailed balance at de Oliveira's numerical $q_c = 0.0750$): $\gamma/\nu_{\mathrm{full}} = \mathbf{1.789}$ (`[1.765, 1.813]`), $\beta/\nu = \mathbf{0.097}$, $U_4(40) = \mathbf{0.6167}$.
     - Pairwise $L = 40$ Binder spread across all three rules: **`0.0054`** (`<= 0.025` gate; exact 2D Onsager torus `0.6107`, $\gamma/\nu = 1.750$, $\beta/\nu = 0.125$).
   - **Clean Separation Against Both Negative-Control Classes**:
     - **`ising_2d_disordered`** ($\beta = 0.30$): $\gamma/\nu_{\mathrm{full}} = \mathbf{-0.016}$, $U_4(40) = \mathbf{-0.0101}$.
     - **Critical Mean-Field Curie–Weiss (`ising_meanfield_cw`, exact $\beta_c = 1.0$)**: $\gamma/\nu_{\mathrm{full}} = \mathbf{1.020}$ (`[1.000, 1.041]`), $\beta/\nu = \mathbf{0.493}$, $U_4(40) = \mathbf{0.2800}$ — all four finite-$N$ analytical partition-function benchmarks ($Z_N$ at $N = 256..1600$: `1.0093`, `1.0256`, `0.4987`, `0.2791`) lie squarely inside `EXP-006d`'s 95% CIs!

2. **Conservative Scope & Historical Transparency (Role 6 Audit Conditions)**:
   - `EXP-006c`'s historical susceptibility miss (`1.9514 > 1.95`, `5/30` low-`T_eff` chains) remains preserved alongside `EXP-006d`.
   - De Oliveira's $q_c = 0.0750$ is a *numerical* critical estimate slightly on the ordered side of refined $q_c \approx 0.0751\text{–}0.0752$, explaining the mild upward $U_4(L)$ slope (`+0.000369/L`) in `majority_2d_noisy`.
   - Stage 6 `SCALE` advances **`1/4 -> 2/4`** (`found` + `held`) and is **hard-capped at `2/4`** on supplied periodic lattices and complete graphs (`Check 3 non-circular` requires coordinate-free emergent geometry).

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
