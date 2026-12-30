# Can the magnetization gap bound an entire sector without a prefactor?

29 December 2026. One equilibrium question from Theorem 25 part 3 item 3 at 7d4a951 and 6951b8a, with the connected state space and unscaled cold marginal there. Read its final suppression phrase as a hypothesis to test, not a quoted formal inequality. The energy bound, Lean identities and exchange acceptance are outside the target.

For a connected simple labelled graph on even N with all spin assignments, use $J=-7,\ \alpha=1,\ \gamma=\eta=0$ and inverse temperature $\beta>0$. These parameters are allowed. Let $Z_m$ sum Gibbs weights over **signed** magnetization $M=m$. In this case $\Delta=1$. Test
$$
 Z_{+2}/Z_0\le e^{-4\beta}
$$
universally for even $N\ge8$, especially $N\ge18$ where flat ground states exist. Separately test $\Pr(M=+2)\le e^{-4\beta}$. Rejection requires a finite-temperature proof over the whole connected ensemble, retaining all excited states. An asymptotic approximation alone fails this gate. Check whether a strict counterexample persists for some strictly positive geometric couplings. Do not extrapolate to the simulation couplings or dynamics.

**Predictions and controls.** Test whether the ratio of degeneracies at the two respective minimum energies exceeds one from N=10 onward and grows at least polynomially. Seek a size-uniform combinatorial argument and explicit finite-temperature certificates for N=10 and 18. Check N=8 as a potential negative control. Count minimum states exactly at N=8,10,12,18. Include spin labellings, equal degrees, simplicity, connectivity and both directions of the energy equality condition. Compare to an independent algorithm or closed count at the two certificate sizes. Report failures, especially small-size or normalization reversals. State a valid replacement bound. Fixed-size limits only unless a uniform argument is given.

Use exact integer combinatorics, with no sampling, no schedule changes, no tempering runs, no recheck of EXP-068's N=5 energy scan. Budget five minutes per verifier and 5 MB archived. Require pytest and independent skeptical review. No stage credit.
