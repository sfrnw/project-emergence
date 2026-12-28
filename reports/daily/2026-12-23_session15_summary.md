# Session 15 | Strictly local Ollivier–Ricci flow solves 5-epoch persistence — as a hyperbolic expander

23 December 2026

Drawing on 2025–2026 discrete Ricci-flow research (*Coherence–Curvature Model* Dec 2026; Hehl–von Renesse–Weber ICML 2026 Spotlight; Srinivasan et al. Oct 2025), `EXP-008k` replaced global Fiedler feedback with a strictly local, coordinate-free entropic-OT Ollivier–Ricci curvature modulation $\exp(-\gamma_{\mathrm{RC}}\,\kappa_{\mathrm{OR}})$ across 72 fresh trajectories (`N = 36, 64, 100 × 6 seeds × 4 arms`, `ep = 80..120`).

Both pre-registered joint hypotheses (`H039a` and `H039b`) failed, yet the experiment uncovered a sharp structural mechanism:
- **`ricci_flow_mi_strong` ($\gamma = 1.6$)** became the first strictly local rule to achieve `100%` continuous 5-epoch intersection connectivity across all `18/18` runs (`lcc_cap = 1.000`, `68%` edge retention, `90.9%` persistent weight mass at `N = 100`, `0` isolated $K_5$ cliques, `max_row_error <= 0.0085` on `18/18` — completely eliminating Fiedler's mass dilution and edge churning!). All `11` gate misses were strictly on `CE >= 0.015` (`0.0138` at `N = 100`), matching the exact `capacity = 0.85` 4-regular expander ceiling (`0.0137`) because monotonic $\exp(-\gamma\kappa)$ rewards negative curvature ($\bar{\kappa} = -0.49$, `eta = 0.447`).
- **`ricci_flow_mi_mild` ($\gamma = 0.8$)** gave near-zero mean curvature (`-0.007` at `N = 100`), `eta = 0.213`, and `CE = +0.0249`, but independent Role 6 audit proved this is a bimodal cancellation (`kap_std = 0.607`, `27.7` embedded $K_5$ cliques bridged by `-0.90` bottlenecks, `Q = 0.671`), not a flat 2D manifold.

The credited evidence ledger stays at `10/28` (Locality `2/4`), pointing directly to a **quadratic flat-curvature potential** $\exp(-\gamma\kappa^2)$ in Session 16 (`EXP-008l`) that penalizes *both* positively curved cliques and negatively curved hyperbolic shortcuts.

[Technical report](2026-12-23_session15_technical.md) · [Review](../negative_results/adversarial_review_session15.md)

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
