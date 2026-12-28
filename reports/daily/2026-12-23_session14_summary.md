# Session 14 | Inverse half-perimeter tautology, Wishart cut-MI bias, and area-law compression

23 December 2026

Inspired by late-2026 Arithmetic Tensor Geometry (Cauchy–Crofton half-perimeter information cost) and higher-order O-information, `EXP-010` tested whether 3-body total correlation, O-information, and coordinate-free multivariate cut-MI scaling separate matched-coupling 1D rings, 2D tori, binary trees, 4-regular expanders, 3-body XOR parity, and white noise (`N = 64`, `60` runs).

Independent Role 6 review exposed two subtle statistical traps: (1) high correlation between $-\ln\mathrm{TC}_3$ and triangle half-perimeter (`0.954–0.984`) is an algebraic tautology of pairwise sums (even white noise scores `0.786`), while blind pairwise-guided sampling misses `209/210` XOR triples (`H038a` scoped `partial [OBSERVED]`); and (2) `H038b` failed its pre-registered expander thresholds (`gamma = 0.460 < 0.70`, `eta = 0.459 < 0.55` on `10/10` runs) while uncorrected Wishart cut-MI bias $\Delta I \approx \frac{k(N-k)}{2T\ln 2}$ pushed both edgeless nulls above the expander gates. After subtracting Wishart bias, half-system area-law compression $\eta_{\mathrm{area}}(N/2)$ cleanly ordered the four matched-coupling geometries at both `N = 64` and `N = 144`. The credited evidence ledger remains at `10/28`.

[Technical report](2026-12-23_session14_technical.md) · [Review](../negative_results/adversarial_review_session14.md)

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
