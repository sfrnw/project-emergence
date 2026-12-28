"""Generate publication-grade 4-panel warm print-magazine (#FAF7F0) PNG for EXP-060:
  Panel A: Mean shortest-path distance ratio (emergent / paired degree-matched shuffled web)
           comparing AF info-cost + Ricci vs Hebbian-positive controls & EXP-008v baseline.
  Panel B: Exact HiGHS MILP min-bisection width (emergent 2D spatial O(sqrt(N)) window vs
           paired degree-matched shuffled expanders) at N = 36 and N = 48.
  Panel C: Exact flat 2D manifold crystallization yield (%) and square-plaquette density
           from dense noisy all-to-all continuous weights W0 ~ Uniform(0.4, 0.6).
  Panel D: Intrinsic 2D spatial geometry at N = 48 (exact Reeb 1-width vs d_s_loc_15) across
           AF emergent manifolds, Hebbian controls, and ideal 2D torus / 1D tube references.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES_DIR = ROOT / "results" / "EXP-060"
OUT_PNG = ROOT / "assets" / "exp060-emergent-locality.png"


def _ref_ds15(G: nx.Graph) -> float:
    A = nx.to_numpy_array(G, dtype=np.float64)
    deg = A.sum(axis=1)
    inv_sqrt = np.where(deg > 0, 1.0 / np.sqrt(np.maximum(deg, 1.0)), 0.0)
    S = (A * inv_sqrt[:, None]) * inv_sqrt[None, :]
    lazy = 0.5 * (1.0 + np.linalg.eigvalsh(S))
    return float(-2.0 * (math.log(float(np.mean(lazy ** 16))) - math.log(float(np.mean(lazy ** 15)))) / (math.log(16) - math.log(15)))


def main() -> None:
    df = pd.read_csv(RES_DIR / "runs.csv", keep_default_na=False)
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    ag = summary["aggregates"]

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 9.6), dpi=150)
    fig.patch.set_facecolor("#FAF7F0")
    for ax in axes.flat:
        ax.set_facecolor("#FAF7F0")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    # Panel A: Distance ratio vs paired degree-matched shuffled webs (directly contrasting EXP-008v)
    ax = axes[0, 0]
    cats = ["AF + Ricci\nN=36", "Hebb + Ricci\nN=36", "Hebb Pure\nN=36",
            "AF + Ricci\nN=48", "Hebb + Ricci\nN=48", "Hebb Pure\nN=48"]
    keys = ["af_info_ricci_N36", "hebb_pos_ricci_N36", "hebb_pos_pure_N36",
            "af_info_ricci_N48", "hebb_pos_ricci_N48", "hebb_pos_pure_N48"]
    cols = ["#1B4D89", "#C98A1E", "#B4AFA5", "#0F766E", "#C83E2B", "#B4AFA5"]
    x = np.arange(len(keys))
    vals = [ag[k]["dist_ratio_mean"] for k in keys]
    ax.axhline(1.00, color="#4B5563", ls="--", lw=1.1, label="Shuffled random web (ratio = 1.00)")
    ax.axhspan(0.956, 0.979, color="#F3D9CE", alpha=0.65, label="EXP-008v all-to-all range [0.956, 0.979]")
    ax.bar(x, vals, width=0.58, color=cols, alpha=0.92, zorder=3)
    for i, k in enumerate(keys):
        arm_k, n_k = k.rsplit("_N", 1)
        sub = df[(df["arm"] == arm_k) & (df["n"] == int(n_k))]["dist_ratio"].astype(float).values
        jit = np.linspace(-0.14, 0.14, len(sub))
        ax.scatter(x[i] + jit, sub, color="#1A1D24", s=16, alpha=0.72, zorder=5)
        ax.text(x[i], max(vals[i], float(np.max(sub))) + 0.014, f"{vals[i]:.3f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=7.8)
    ax.set_ylim(0.90, max(1.30, float(df["dist_ratio"].astype(float).max()) + 0.06))
    ax.set_ylabel("Mean Distance / Shuffled Web Ratio")
    ax.set_title("A. Spatial Metric Separation vs Degree-Matched Shuffled Webs", fontweight="bold", loc="left")
    ax.grid(axis="y", alpha=0.22)
    ax.legend(frameon=False, fontsize=7.6, loc="upper left")

    # Panel B: Exact HiGHS MILP min-bisection (emergent AF vs paired shuffled expanders)
    ax = axes[0, 1]
    af36 = df[(df["arm"] == "af_info_ricci") & (df["n"] == 36)].sort_values("seed")
    af48 = df[(df["arm"] == "af_info_ricci") & (df["n"] == 48)].sort_values("seed")
    xpos = np.array([0.0, 0.85, 2.2, 3.05])
    means_b = [
        float(af36["bal_cut_primal_ub"].astype(float).mean()),
        float(af36["bal_cut_shuf_ub"].astype(float).mean()),
        float(af48["bal_cut_primal_ub"].astype(float).mean()),
        float(af48["bal_cut_shuf_ub"].astype(float).mean()),
    ]
    bcols = ["#1B4D89", "#B4AFA5", "#0F766E", "#B4AFA5"]
    ax.bar(xpos, means_b, width=0.58, color=bcols, alpha=0.88, zorder=2)
    # Paired lines connecting each emergent run to its degree-matched shuffled web
    for _, r in af36.iterrows():
        ax.plot([0.0, 0.85], [float(r["bal_cut_primal_ub"]), float(r["bal_cut_shuf_ub"])], color="#1A1D24", alpha=0.35, lw=1.0, zorder=4)
        ax.scatter([0.0, 0.85], [float(r["bal_cut_primal_ub"]), float(r["bal_cut_shuf_ub"])], color="#1A1D24", s=20, zorder=5)
    for _, r in af48.iterrows():
        ax.plot([2.2, 3.05], [float(r["bal_cut_primal_ub"]), float(r["bal_cut_shuf_ub"])], color="#1A1D24", alpha=0.35, lw=1.0, zorder=4)
        ax.scatter([2.2, 3.05], [float(r["bal_cut_primal_ub"]), float(r["bal_cut_shuf_ub"])], color="#1A1D24", s=20, zorder=5)
    col_maxes = [
        float(af36["bal_cut_primal_ub"].astype(float).max()),
        float(af36["bal_cut_shuf_ub"].astype(float).max()),
        float(af48["bal_cut_primal_ub"].astype(float).max()),
        float(af48["bal_cut_shuf_ub"].astype(float).max()),
    ]
    for xi, mv, mxv in zip(xpos, means_b, col_maxes):
        ax.text(xi, max(mv, mxv) + 0.8, f"mean {mv:.1f}", ha="center", va="bottom", fontsize=8.0, fontweight="bold")
    ax.axhline(8.0, color="#C83E2B", ls=":", lw=1.1, label="1D tube C_{N/2}[2K1] cut = 8")
    ax.set_xticks(xpos)
    ax.set_xticklabels(["AF Emergent\nN=36", "Shuffled Web\nN=36", "AF Emergent\nN=48", "Shuffled Web\nN=48"], fontsize=8.2)
    ymax_b = max(24.0, float(df["bal_cut_shuf_ub"].astype(float).max()) + 3.0)
    ax.set_ylim(0, ymax_b)
    ax.set_ylabel("Exact HiGHS MILP Min-Bisection Width")
    p_cut = summary["paired_tests"]["cut_af_lt_shuf_pooled_p"]
    ax.set_title(f"B. Exact MILP Min-Bisection: 2D O(sqrt(N)) vs Expander (p={p_cut:.3f})", fontweight="bold", loc="left")
    ax.grid(axis="y", alpha=0.22)
    ax.legend(frameon=False, fontsize=7.8, loc="upper left")

    # Panel C: Exact flat 2D manifold yield & square-plaquette density from dense all-to-all W0
    ax = axes[1, 0]
    cats_c = ["AF+Ricci\nN=36", "Hebb+Ricci\nN=36", "Hebb Pure\nN=36",
              "AF+Ricci\nN=48", "Hebb+Ricci\nN=48", "Hebb Pure\nN=48"]
    x_c = np.arange(len(keys))
    flat_pct = [100.0 * ag[k]["perfect_flat_surface_count"] / ag[k]["n_seeds"] for k in keys]
    sq_pct = [100.0 * ag[k]["squares_mean"] / (36.0 if "N36" in k else 48.0) for k in keys]
    w_c = 0.36
    ax.bar(x_c - w_c / 2, flat_pct, width=w_c, color="#1B4D89", alpha=0.92, label="Exact A01 Flat 2D Manifolds (%)")
    ax.bar(x_c + w_c / 2, sq_pct, width=w_c, color="#C98A1E", alpha=0.88, label="Square-Plaquette Density (squares / N, %)")
    for i, k in enumerate(keys):
        cnt, tot = ag[k]["perfect_flat_surface_count"], ag[k]["n_seeds"]
        ax.text(x_c[i] - w_c / 2, flat_pct[i] + 2.0, f"{cnt}/{tot}", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#1B4D89")
        ax.text(x_c[i] + w_c / 2, sq_pct[i] + 2.0, f"{sq_pct[i]:.0f}%", ha="center", va="bottom", fontsize=7.4, color="#9A6700")
    ax.set_xticks(x_c)
    ax.set_xticklabels(cats_c, fontsize=7.8)
    ax.set_ylim(0, 118)
    ax.set_ylabel("Percentage (%)")
    p_fl = summary["paired_tests"]["flat_af_vs_hebb_ricci_pooled_p"]
    ax.set_title(f"C. Flat 2D Crystallization & Plaquette Purity From K_N (p={p_fl:.2e})", fontweight="bold", loc="left")
    ax.grid(axis="y", alpha=0.22)
    ax.legend(frameon=False, fontsize=7.8, loc="upper right")

    # Panel D: Intrinsic 2D geometry at N = 48 (Reeb 1-width vs d_s_loc_15, zero clipping)
    ax = axes[1, 1]
    sub48 = df[df["n"] == 48]
    for arm_name, col, mk, lbl in [
        ("af_info_ricci", "#0F766E", "D", "AF + Ricci N=48 (n=8)"),
        ("hebb_pos_ricci", "#C83E2B", "^", "Hebb + Ricci N=48 (n=8)"),
        ("hebb_pos_pure", "#8B8579", "o", "Hebb Pure N=48 (n=8)"),
    ]:
        s = sub48[sub48["arm"] == arm_name]
        rw = s["reeb_1width"].astype(float).values
        ds = s["d_s_loc_15"].astype(float).values
        # Tiny deterministic horizontal jitter for overlapping integer Reeb widths
        jit = np.linspace(-0.14, 0.14, len(rw))
        ax.scatter(rw + jit, ds, c=col, marker=mk, s=55, alpha=0.88, edgecolors="#FAF7F0", lw=0.6, label=lbl, zorder=4)

    # Dynamically computed geometric reference stars at N = 48
    G_torus = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 8, periodic=True))
    G_tube = nx.Graph()
    for t in range(24):
        for a in (0, 1):
            for b in (0, 1):
                G_tube.add_edge((t, a), ((t + 1) % 24, b))
    ds_torus = _ref_ds15(G_torus)
    ds_tube = _ref_ds15(G_tube)
    ax.scatter([6.0], [ds_torus], c="#1B4D89", marker="*", s=180, zorder=6, label=f"C6xC8 Torus (rw=6, d_s={ds_torus:.2f})")
    ax.scatter([4.0], [ds_tube], c="#6B21A8", marker="*", s=165, zorder=6, label=f"C24[2K1] 1D Tube (rw=4, d_s={ds_tube:.2f})")

    all_rw = list(sub48["reeb_1width"].astype(float).values) + [4.0, 6.0]
    all_ds = list(sub48["d_s_loc_15"].astype(float).values) + [ds_torus, ds_tube]
    ax.set_xlim(min(all_rw) - 0.8, max(all_rw) + 0.8)
    ax.set_ylim(min(all_ds) - 0.15, max(all_ds) + 0.18)
    ax.set_xlabel("Exact Discrete Reeb 1-Width (anti-1D / anti-tube)")
    ax.set_ylabel("Local Spectral Dimension d_s_loc(t = 15)")
    ax.set_title("D. Intrinsic 2D Manifold Geometry at N = 48 (Zero Clipping)", fontweight="bold", loc="left")
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=7.4, loc="lower right")

    g_str = " | ".join(f"{k.split('_')[0]}: {'PASS' if v['passed'] else 'FAIL'}" for k, v in summary["gates"].items())
    fig.suptitle(
        f"EXP-060: Emergent Spatial 2D Locality Directly From Dense Noisy All-to-All Continuous Weights ({g_str})",
        fontsize=11.0, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=150)
    plt.close(fig)
    print(f"Wrote EXP-060 4-panel figure ({OUT_PNG.stat().st_size:,} bytes) -> {OUT_PNG}")


if __name__ == "__main__":
    main()
