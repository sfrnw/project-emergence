# EXP-003 Specification — Emergent Arrow of Time & Causal Speed Limit in Reversible Cellular Automata

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running EXP-003)
**Linked Hypothesis & RQs**: H011 | RQ04, RQ05, RQ12, RQ15

---

## 1. Research Question

Can strictly reversible (bijective) discrete microscopic dynamics—preserving 100% of fine-grained microstate information—produce an apparent macroscopic arrow of time (monotonic coarse-grained entropy growth), finite-velocity causal light cones, and exact conservation laws, and how cleanly can we distinguish **observer coarse-graining information loss** from **microscopic dynamics**?

---

## 2. Hypotheses & Null Hypotheses

- **H11a (Exact Microscopic Reversibility & Conservation)**: Both Margolus Critters and Margolus Conservative Swap-Gas satisfy exact bit-for-bit forward-then-backward inversion ($F^{-T}(F^T(s_0)) = s_0$, Hamming error $= 0$) across all seeds and $T = 200$ steps, while conserving particle count exactly (every step for Swap-Gas, every 2 steps for Critters).
- **H11b (Macroscopic Arrow of Time from Low-Entropy Initial Conditions Only)**: Starting from a localized low-entropy droplet (all active particles confined to one quadrant of a $32 \times 32$ torus), Boltzmann coarse-grained entropy $S_B^{(b)}(t) = \sum_c \log_2 \binom{b^2}{n_c(t)}$ rises monotonically toward the equilibrium plateau across scales $b \in \{2, 4, 8\}$ ($p < 10^{-10}$ vs. initial value across 30 seeds), whereas starting from a uniform-density equilibrium initial state (control) produces zero net entropy growth ($\Delta S_B \approx 0$).
- **H11c (Emergent Causal Light Cone & Speed Limit, RQ04)**: A 1-bit microscopic perturbation spreads ballistically with a sharp causal front radius $R_{\max}(t) \le c_{\mathrm{rule}} t$ (never exceeding the Margolus neighborhood light-cone bound $c_{\max} = 1$ Chebyshev step per tick), exhibiting finite front velocity $v_{\mathrm{front}}$ and Lyapunov-like damage saturation $d_H(t) \to 0.5$ on mixing dynamics.
- **H11d (Finite-Size Recurrence vs. Apparent Irreversibility)**: On tiny lattices ($L = 4$), exact microstate Poincaré recurrence occurs within finite computable steps (demonstrating zero true microscopic irreversibility), whereas on $L = 32$ the recurrence time exceeds feasible observation windows while reverse-time evolution still deterministically unwinds macroscopic entropy back to its initial low value!
- **H0 (Null)**: Coarse-grained entropy does not systematically increase from low-entropy initial states relative to equilibrium controls, or forward-backward evolution exhibits numerical/microscopic irreversibility.

---

## 3. Experimental Design & Controls

- **Rules (2 explicitly bijective 2D Margolus rules)**:
  1. `margolus_gas`: Strict particle-conserving elastic block-gas involution ($T^2 = I$ on every $2\times 2$ block).
  2. `margolus_critters`: Classic Toffoli–Margolus Critters rule (supports gliders, period-2 particle conservation, richer chaotic mixing).
- **Initial Conditions ($L = 32$, $T = 200$ steps, $R = 30$ seeds per condition)**:
  1. `low_entropy_quadrant`: Particles placed inside central $16 \times 16$ patch (density $0.80$ inside, $0.00$ outside $\implies$ global density $0.20$).
  2. `equilibrium_control`: Identical global particle count (density $0.20$) distributed uniformly at random across the full $32 \times 32$ torus (matched exact conserved quantity!).
- **Reversal Stress Test**: Evolve `low_entropy_quadrant` forward for $100$ steps (entropy rises to plateau), then apply $F^{-1}$ for $100$ steps (exact Loschmidt echo: entropy decreases back to initial value with 0 bit error!). Also test **1-bit perturbed Loschmidt echo** (flip 1 bit at $t=100$ before reversing!) to show why practical irreversibility arises from chaotic sensitivity to tiny observer perturbations!
- **Compute Budget**: Numba-compiled 2D Margolus kernels on CPU; < 15 seconds total runtime.
