# Local Stability Band, Over-Pinning Instability, and Flat-Orbit Degeneracy Breaking under Coordinate-Free Initial-Coupling Synaptic Inertia

**Author:** Aleksandr Safronov, in collaboration with AI  
**Status:** `[DERIVED]` graph-incidence and 8-edge local twist reduction (inheriting `flat_sheet_local_barrier_theorem.md`) + `[FORMALLY VERIFIED]` algebraic stability band, sharp over-pinning witness, and flat-orbit degeneracy-breaking core in pure Lean 4.37.1 (`mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean`, 7 kernel-audited statements, zero `sorry`, zero `native_decide`, standard axioms only). Companion engineering corollary extending `FlatSheetLocalBarrier.lean` (no standalone credited theorem claimed).

---

## Setting and Motivation

Under the memoryless zero-target-4 strictly-local Phase-2 Hamiltonian of `EXP-066c`,

$$H_0(A, s) = -J_2 \sum_{\{u,v\} \in E(A)} s_u s_v + \alpha \sum_{v \in V} \binom{d_v}{2} + \gamma \sum_{e \in E(A)} \kappa(e)^2 + \eta \sum_{u < v} \big(\mathrm{cn}(u,v) - 2\big)_+^2,$$

every exact closed flat two-dimensional square surface (4-regular, bipartite, $\kappa \equiv 0$, $\mathrm{cn} \le 2$) shares the identical ground-state energy $H_0 = (-2|J_2| + 6\alpha) N$. Consequently, holding a network at steady temperature until defects heal allows the Markov chain to diffuse across the $N! / |\mathrm{Aut}|$ vertex relabelings of flat surfaces, erasing both early links and initial coupling memory.

To lift this $N!$-fold permutation degeneracy **without** introducing coordinates, global moves, or explicit knowledge of Phase 1's binary graph $A_1$, we augment $H_0$ with a purely local **initial-coupling synaptic inertia** term drawn directly from the $t = 0$ symmetric all-to-all coupling matrix $W^{(0)} \in [0.5 - \delta, 0.5 + \delta]^{N \times N}$ ($\tilde{w}_{uv} = W^{(0)}_{uv} - 0.5 \in [-\delta, +\delta]$, with $\delta = 1/10$ for $W^{(0)}_{uv} \sim U(0.4, 0.6)$):

$$H_{\mathrm{mem}}(A, s) = H_0(A, s) - \mu \sum_{\{u,v\} \in E(A)} \tilde{w}_{uv}, \qquad \mu \ge 0.$$

Because $H_{\mathrm{mem}}$ is a single coordinate-free local Hamiltonian, every strictly local move (`L2`, `L3`, `LS`, and radius-1 single-spin heat-bath) satisfies exact detailed balance with respect to $\pi(A, s) \propto \exp(-\beta H_{\mathrm{mem}}(A, s))$.

---

## Main Results

Fix the symmetric midpoint parameters $(|J_2|, \alpha, \gamma, \eta) = (28, 4, 10, 2)$ ($r = |J_2|/\alpha = 7$) and bounded symmetric disorder $|\tilde{w}_{uv}| \le \delta$ ($\delta > 0$).

### Proposition 1 (Uniform Flat-Sheet Local Stability Band)
Starting from any exact closed flat two-dimensional square surface (where the unperturbed move gaps from `flat_sheet_local_barrier_theorem.md` are $\Delta H_0^{\mathrm{L2}} \ge |J_2| + 8\alpha$, $\Delta H_0^{\mathrm{L3\text{-}add}} \ge 8\alpha - |J_2|$, $\Delta H_0^{\mathrm{L3\text{-}del}} = (|J_2| - 6\alpha) + \gamma/4$, and $\Delta H_0^{\mathrm{LS}} \ge \gamma/2$), the perturbed move barriers satisfy for **every** disorder realization $|\tilde{w}_{uv}| \le \delta$:

1. **L2 addition**: $\Delta H_{\mathrm{mem}}^{\mathrm{L2}} \ge |J_2| + 8\alpha - \mu\delta > 0$ whenever $\mu\delta < |J_2| + 8\alpha$ (for $(28,4,10,0.1)$: $\mu < 600$).
2. **L3 addition**: $\Delta H_{\mathrm{mem}}^{\mathrm{L3\text{-}add}} \ge (8\alpha - |J_2|) - \mu\delta > 0$ whenever $\mu\delta < 8\alpha - |J_2|$ ($\mu < 40$).
3. **L3 deletion**: $\Delta H_{\mathrm{mem}}^{\mathrm{L3\text{-}del}} \ge (|J_2| - 6\alpha) + \frac{\gamma}{4} - \mu\delta > 0$ whenever $4\mu\delta < 4(|J_2| - 6\alpha) + \gamma$ ($\mu < 65$).
4. **LS 8-edge twist (binding ceiling)**: $\Delta H_{\mathrm{mem}}^{\mathrm{LS}} \ge \frac{\gamma}{2} - 4\mu\delta > 0$ for every bounded disorder assignment **if and only if**

$$8\mu\delta < \gamma \qquad \Longleftrightarrow \qquad \mu < \frac{\gamma}{8\delta}.$$

At $(\gamma, \delta) = (10, 1/10)$, the sharp stability ceiling is **$\mu^* = 12.5$** (`LS` binds `3.2×` tighter than `L3-add` at `40`). In `SynapticInertiaFlatBarrier.lean` (Theorem 7, `concrete_inertia_stability_window`), the concrete interior witness is instantiated at $\mu = 8.0$ (where every strictly local move out of any flat 2D square surface raises energy by at least $+1.8 > 0$); `EXP-066d` operates at the safer interior point $\mu = 6.5 < 8.0 < 12.5$ (where the same Theorem 4 universal bound yields minimum `LS` barrier $5.0 - 4(6.5)(0.1) = +2.4 > 0$).

*(Algebraic bounds formalized in Lean 4 as `l2_add_inertia_barrier`, `l3_add_inertia_barrier`, `l3_del_inertia_barrier`, `ls_twist_inertia_sharp_bound`, and `concrete_inertia_stability_window`.)*

---

### Proposition 2 (Constructive Over-Pinning Instability Above $\mu^* = \gamma / (8\delta)$)
For **every** coupling $\mu > \gamma / (8\delta)$ (e.g., $\mu > 12.5$ at $\gamma = 10, \delta = 1/10$), there exists a bounded disorder configuration $(\tilde{w}_{ux}, \tilde{w}_{vy}, \tilde{w}_{uv}, \tilde{w}_{xy}) = (+\delta, +\delta, -\delta, -\delta)$ on a minimal `LS` twist for which

$$\Delta H_{\mathrm{mem}}^{\mathrm{LS}} = \frac{\gamma}{2} - 4\mu\delta < 0.$$

Thus exceeding $\mu^* = 12.5$ destroys uniform local stability of flat 2D sheets against curved defect creation (e.g., at $\mu = 22$, $\Delta H_{\mathrm{mem}}^{\mathrm{LS}} = -3.8 < 0$).

*(Formalized in Lean 4 as `ls_twist_overpinning_instability_witness`.)*

---

### Proposition 3 (Exact Flat-Sheet Orbit Degeneracy Breaking)
Let $G_1, G_2$ be any two exact flat 2D square-surface embeddings on the same vertex set $V$ with disorder edge-weight sums $W(G_i) = \sum_{e \in E(G_i)} \tilde{w}_e$. Because $H_0(G_1) = H_0(G_2)$, any $\mu > 0$ breaks the $N! / |\mathrm{Aut}|$ permutation degeneracy with exact energy splitting

$$H_{\mathrm{mem}}(G_2) - H_{\mathrm{mem}}(G_1) = \mu\,\big(W(G_1) - W(G_2)\big),$$

giving Gibbs weight ratio $\exp\big(\beta\mu(W(G_1) - W(G_2))\big)$ in favor of $W^{(0)}$-aligned flat sheets while preserving strict local flatness stability throughout $0 < \mu < \gamma / (8\delta)$.

*(Formalized in Lean 4 as `flat_orbit_degeneracy_breaking`.)*

---

## Scope & Boundaries

- **Formalization boundary**: Lean 4 (`SynapticInertiaFlatBarrier.lean`, 7 audited statements) verifies the exact integer-scaled barrier inequalities, sharp `LS` ceiling, constructive over-pinning witness, degeneracy-breaking split, and concrete `(28, 4, 10, 1/10)` parameter certification. Graph incidence counting and the 8-edge minimal `LS` curvature jump on flat square patches remain `[DERIVED]` in prose (as in `flat_sheet_local_barrier_theorem.md`).
- **Equilibrium vs. kinetic mechanism**: Proposition 3 is a thermodynamic statement on the flat-surface ground-state manifold; whether finite-time strictly local trajectories retain Phase-1 structure through equilibrium $W^{(0)}$-anchoring or path-dependent hysteresis must be separated empirically via paired shuffled-start controls (`from_shuf` at identical $W^{(0)}, \mu$).
