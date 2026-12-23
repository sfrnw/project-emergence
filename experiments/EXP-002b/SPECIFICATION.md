# EXP-002b Specification — Large-N Recalibration, Manifold vs. Fractal Discrimination & Update-Order Invariance

**Pre-registration Timestamp**: 2026-12-23 (written BEFORE running EXP-002b)
**Linked Hypothesis & RQs**: H010 | RQ02, RQ09, RQ15
**Trigger**: Direct response to Role 6 Adversarial Review (F4 & F5 remediation for EXP-002)

---

## 1. Research Questions

1. **Large-$N$ Calibration**: At $N \in \{1000, 1024, 1728\}$, do our spectral ($\hat{d}_S$, $\hat{d}_{S,\mathrm{rw}}$), volume-growth ($\hat{d}_V$), and fixed box-covering ($\hat{d}_B$) estimators calibrate cleanly on 1D/2D/3D periodic tori (eliminating the $6^3$ UV overshoot that refuted H5a at $N=216$), AND cleanly separate infinite-dimensional `binary_tree` ($N=1023$) and `erdos_renyi` ($N=1024$) from finite-dimensional lattices?
2. **Asymptotic Size-Scaling ($N = 128 \to 256 \to 512 \to 1024$)**: Which of the 10 coordinate-free rewriting rules satisfy finite-dimensional diameter scaling $\mathrm{diam}(N) \sim N^{1/d_{\mathrm{diam}}}$ vs. small-world logarithmic scaling $\mathrm{diam}(N) \sim \ln N$? Do `R05_wedge_closure` and `R06_wedge_mesh` converge to stable finite $(d_V, d_S)$ or drift/diverge?
3. **Manifold vs. Fractal Discrimination**: Using spatial homogeneity ($\mathrm{CV}(\deg)$, $\mathrm{CV}(V_u(r=3))$) and vertex-link topology, do ANY of the 10 rules (at $d \ge 1.5$) resemble a homogeneous discrete manifold, or are all finite-dimensional survivors inhomogeneous fractals (like Berker-Ostlund `R02`)?
4. **Update-Order Invariance (Causal Invariance Proxy)**: Do emergent dimensions $(\hat{d}_V, \hat{d}_S)$ remain invariant across three distinct coordinate-free update orders: `random_async`, `oldest_first` (FIFO), and `newest_first` (LIFO)?

---

## 2. Falsification Criteria (H010)

- **Calibration Gate**: On $32^2$ 2D torus ($N=1024$) and $12^3$ 3D torus ($N=1728$), $\hat{d}_S$ and $\hat{d}_{S,\mathrm{rw}}$ must lie within $\pm 0.20$ of true $d$ (using $t \ge 6$ for $N \ge 512$ to clear the UV Bessel peak), and `erdos_renyi` ($N=1024$) must show $\hat{d}_S > 4.5$ or diverging $\mathrm{diam}(N) \sim \ln N$ separating it sharply from the 3D torus.
- **Falsify H010** if (a) $12^3$ 3D torus still fails $\pm 0.25$ calibration in $\hat{d}_{S,\mathrm{rw}}$, OR (b) any rule in `R02`–`R10` simultaneously passes finite diameter scaling ($d_{\mathrm{diam}} \in [1.5, 4.0]$), $|d_V - d_S| < 0.25$ at $N=1024$, homogeneous degree/volume ($\mathrm{CV}(\deg) < 0.35$, $\mathrm{CV}(V_u(3)) < 0.25$), and update-order invariance ($|\Delta d_S| < 0.25$ across schedules).

---

## 3. Compute Budget

- Exact normalized-Laplacian `eigh` at $N \le 1728$ (~0.08–0.45s per graph), sampled BFS (120 roots) for volume growth at $N \ge 512$, fixed diameter-bounded box covering at $N=512$. Target total runtime: < 120 seconds on CPU.
