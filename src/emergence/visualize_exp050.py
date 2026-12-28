"""Generate publication-grade 4-panel PNG figure for EXP-050 in unified warm print-magazine
palette (#FAF7F0 paper, cobalt #1B4D89, vermilion #C83E2B, ochre #C98A1E):
  Panel A: Unconstrained-topology crystallization rates at N=48 & N=64 (primary vs -3|E| control)
           with Clopper-Pearson 95% CIs, A01 shape breakdown, and spontaneous 12/12 self-connectivity.
  Panel B: Exact Ollivier-Ricci flatness (frac_flat_edges) & rms_kappa distribution across all 48 runs.
  Panel C: Size-growing 2D geometry (mean_dist vs certified HiGHS MILP min-bisection lb).
  Panel D: N=64 intrinsic 2D geometry (exact EXP-046 Reeb 1-width vs d_s_loc_15) with dynamically
           computed reference stars and explicit zero-clipping assertion.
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
RES_DIR = ROOT / "results" / "EXP-050"
OUT_PNG = ROOT / "visualizations" / "figures" / "exp050_free_topology_n64.png"


def _exact_ds15(G: nx.Graph) -> float:
    A = nx.to_numpy_array(G, dtype=np.float64)
    deg = A.sum(axis=1)
    inv_sq = np.where(deg > 0, 1.0 / np.sqrt(np.maximum(deg, 1.0)), 0.0)
    S = (A * inv_sq[:, None]) * inv_sq[None, :]
    lazy = 0.5 * (1.0 + np.linalg.eigvalsh(S))
    return float(-2.0 * (math.log(float(np.mean(lazy ** 16))) - math.log(float(np.mean(lazy ** 15)))) / (math.log(16) - math.log(15)))


def _exact_reeb(G: nx.Graph) -> int:
    if not nx.is_connected(G):
        return 0
    nodes = list(G.nodes())
    dist = dict(nx.all_pairs_shortest_path_length(G))
    best = 10**9
    for s in nodes:
        layers: dict[int, list[int]] = {}
        for v, d in dist[s].items():
            layers.setdefault(d, []).append(v)
        w_s = 0
        for lv in layers.values():
            if len(lv) <= 1:
                continue
            sub_g = nx.Graph()
            sub_g.add_nodes_from(lv)
            for i in range(len(lv)):
                vi = lv[i]
                di = dist[vi]
                for j in range(i + 1, len(lv)):
                    vj = lv[j]
                    if di[vj] <= 2:
                        sub_g.add_edge(vi, vj)
            for comp in nx.connected_components(sub_g):
                c_list = list(comp)
                if len(c_list) <= 1:
                    continue
                c_diam = max(dist[a][b] for a in c_list for b in c_list)
                if c_diam > w_s:
                    w_s = c_diam
        if w_s < best:
            best = w_s
    return int(best)


def main() -> None:
    df = pd.read_csv(RES_DIR / "runs.csv", keep_default_na=False)
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    ag = summary["aggregates"]

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5), dpi=150)
    fig.patch.set_facecolor("#FAF7F0")
    for ax in axes.flat:
        ax.set_facecolor("#FAF7F0")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    # Panel A: Crystallization rates + shape breakdown
    ax = axes[0, 0]
    labels = ["N=48\nAF-Spin\n(Free Conn)", "N=48\n-3|E| Ctrl\n(Free Conn)", "N=64\nAF-Spin\n(Free Conn)", "N=64\n-3|E| Ctrl\n(Free Conn)"]
    keys = ["free_conn_b8w_eta20_N48", "free_conn_edge_ctrl_N48", "free_conn_b8w_eta20_N64", "free_conn_edge_ctrl_N64"]
    x = np.arange(4)
    comp = [ag[k]["compact_crystal_count"] / 12.0 * 100.0 for k in keys]
    inter = [ag[k]["intermediate_crystal_count"] / 12.0 * 100.0 for k in keys]
    thin = [ag[k]["thin_crystal_count"] / 12.0 * 100.0 for k in keys]
    rates = [ag[k]["perfect_flat_surface_rate"] * 100.0 for k in keys]
    ci_lo = [rates[i] - ag[k]["perfect_ci95"][0] * 100.0 for i, k in enumerate(keys)]
    ci_hi = [ag[k]["perfect_ci95"][1] * 100.0 - rates[i] for i, k in enumerate(keys)]

    ax.bar(x, comp, width=0.55, color="#1B4D89", label="Compact (L >= sqrt(N))")
    ax.bar(x, inter, bottom=comp, width=0.55, color="#5B8AC5", label="Intermediate")
    ax.bar(x, thin, bottom=np.array(comp) + np.array(inter), width=0.55, color="#C98A1E", label="Thin")
    ax.errorbar(x, rates, yerr=[ci_lo, ci_hi], fmt="none", ecolor="#1E293B", capsize=5, lw=1.4)
    for i, k in enumerate(keys):
        cnt = ag[k]["perfect_flat_surface_count"]
        scnt = ag[k]["single_component_count"]
        ax.text(
            x[i],
            min(96, ag[k]["perfect_ci95"][1] * 100.0 + 2.5),
            f"{cnt}/12 ({rates[i]:.0f}%)\nconn {scnt}/12",
            ha="center",
            va="bottom",
            fontsize=8.2,
            fontweight="bold",
            color="#1E293B",
        )
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylim(0, 114)
    ax.set_ylabel("Exact Flat 2D Manifolds (%)")
    ax.set_title("A. Unconstrained-Topology Crystallization vs -3|E| Control", fontweight="bold", loc="left")
    ax.legend(frameon=False, fontsize=8, loc="upper right")

    # Panel B: Flatness vs RMS kappa scatter
    ax = axes[0, 1]
    styles = [
        ("free_conn_b8w_eta20", 48, "#1B4D89", "o", "Primary N=48 (Free Conn)"),
        ("free_conn_b8w_eta20", 64, "#0F766E", "D", "Primary N=64 (Free Conn)"),
        ("free_conn_edge_ctrl", 48, "#C83E2B", "x", "-3|E| Ctrl N=48"),
        ("free_conn_edge_ctrl", 64, "#C98A1E", "^", "-3|E| Ctrl N=64"),
    ]
    for arm, n, col, mk, lbl in styles:
        sub = df[(df["arm"] == arm) & (df["n"].astype(int) == n)]
        ax.scatter(
            sub["rms_kappa"].astype(float),
            sub["frac_flat_edges"].astype(float) * 100.0,
            c=col,
            marker=mk,
            s=48,
            alpha=0.88,
            label=lbl,
            zorder=3,
        )
    ax.set_xlabel("RMS Ollivier-Ricci Curvature (rms_kappa)")
    ax.set_ylabel("Exact Ricci-Flat Edges (%)")
    ax.set_title("B. Exact Curvature Flatness Without Hard Connectivity", fontweight="bold", loc="left")
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=8, loc="lower left")

    # Panel C: 2D Spatial Extension & MILP Min-Bisection Growth (N=48 -> N=64)
    ax = axes[1, 0]
    p48_df = df[(df["arm"] == "free_conn_b8w_eta20") & (df["n"].astype(int) == 48)]
    p64_df = df[(df["arm"] == "free_conn_b8w_eta20") & (df["n"].astype(int) == 64)]
    c64_df = df[(df["arm"] == "free_conn_edge_ctrl") & (df["n"].astype(int) == 64)]
    p48_md = pd.to_numeric(p48_df["mean_dist"], errors="coerce")
    p64_md = pd.to_numeric(p64_df["mean_dist"], errors="coerce")
    c64_md = pd.to_numeric(c64_df["mean_dist"], errors="coerce")
    ax.scatter(p48_md, p48_df["bal_cut_dual_lb"].astype(float), c="#1B4D89", marker="o", s=55, alpha=0.88, label="Primary N=48 (12/12 lb >= 12)")
    ax.scatter(p64_md, p64_df["bal_cut_dual_lb"].astype(float), c="#0F766E", marker="D", s=55, alpha=0.88, label="Primary N=64 (10/12 lb >= 10, 2 pinched)")
    valid_c64 = c64_md.notna()
    if valid_c64.any():
        ax.scatter(c64_md[valid_c64], c64_df.loc[valid_c64, "bal_cut_dual_lb"].astype(float), c="#C98A1E", marker="^", s=45, alpha=0.7, label="-3|E| Ctrl N=64 (connected)")
    ax.axhline(10, color="#0F766E", ls="--", lw=1.0, alpha=0.7, label="N=64 MILP cut gate (>= 10)")
    ax.set_xlabel("Mean Shortest-Path Distance <d>")
    ax.set_ylabel("Certified HiGHS MILP Min-Bisection LB")
    ax.set_title("C. Size-Growing Spatial Extension & Non-Pinched Cuts", fontweight="bold", loc="left")
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=8, loc="upper right")

    # Panel D: N=64 Intrinsic 2D Geometry (Exact Reeb 1-Width vs d_s_loc_15) with zero-clipping lock
    ax = axes[1, 1]
    x_p64 = p64_df["reeb_1width"].astype(float).to_numpy()
    y_p64 = p64_df["d_s_loc_15"].astype(float).to_numpy()
    x_c64 = c64_df["reeb_1width"].astype(float).to_numpy()
    y_c64 = c64_df["d_s_loc_15"].astype(float).to_numpy()
    ax.scatter(x_p64, y_p64, c="#0F766E", marker="D", s=60, alpha=0.88, label="Primary N=64 runs (n=12)")
    ax.scatter(x_c64, y_c64, c="#C98A1E", marker="^", s=45, alpha=0.7, label="-3|E| Ctrl N=64 (n=12)")

    # Dynamically compute exact reference stars
    G_torus = nx.grid_2d_graph(8, 8, periodic=True)
    G_tube = nx.Graph()
    for i in range(32):
        for a in (0, 1):
            for b in (0, 1):
                G_tube.add_edge(2 * i + a, 2 * ((i + 1) % 32) + b)
    refs = [
        (float(_exact_reeb(G_torus)), _exact_ds15(G_torus), "C8xC8 Torus (L=8)", "#1B4D89"),
        (float(_exact_reeb(G_tube)), _exact_ds15(G_tube), "C32[2K1] 1D Tube", "#C83E2B"),
    ]
    all_x = np.concatenate([x_p64, x_c64, np.array([r[0] for r in refs])])
    all_y = np.concatenate([y_p64, y_c64, np.array([r[1] for r in refs])])
    x_lo = min(0.0, float(np.min(all_x))) - 0.5 if float(np.min(all_x)) < 3.5 else float(np.min(all_x)) - 0.6
    x_hi = max(8.6, float(np.max(all_x)) + 0.6)
    y_lo = min(0.85, float(np.min(all_y)) - 0.10)
    y_hi = max(2.15, float(np.max(all_y)) + 0.12)
    # Explicit zero-clipping assertion for every plotted point
    assert float(np.min(all_x)) > x_lo and float(np.max(all_x)) < x_hi, "Panel D x-clipping!"
    assert float(np.min(all_y)) > y_lo and float(np.max(all_y)) < y_hi, "Panel D y-clipping!"

    for rx, ry, rlbl, rcol in refs:
        ax.scatter([rx], [ry], c=rcol, marker="*", s=165, zorder=5)
        ax.annotate(
            rlbl,
            (rx, ry),
            xytext=(rx - 0.2 if rx > 6 else rx + 0.2, ry - 0.07),
            ha="right" if rx > 6 else "left",
            fontsize=8.0,
            color=rcol,
            fontweight="bold",
        )
    ax.axhline(1.78, color="#0F766E", ls="--", lw=0.9, alpha=0.6)
    ax.axvline(6.00, color="#0F766E", ls="--", lw=0.9, alpha=0.6)
    ax.set_xlabel("Exact Reeb 1-Width (distance-<=2 layer diameter)")
    ax.set_ylabel("Late-Time Spectral Dimension d_s_loc(t=15)")
    ax.set_title("D. N=64 Intrinsic 2D Geometry vs 1D Tube (Zero Clipping)", fontweight="bold", loc="left")
    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(y_lo, y_hi)
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=8, loc="lower right")

    g_str = " | ".join(
        f"{k.split('_')[0]}: {'PASS' if v['passed'] else 'FAIL'}" for k, v in summary["gates"].items()
    )
    fig.suptitle(
        f"EXP-050: Unconstrained-Topology (Zero Hard Connectivity) Crystallization at N=48, 64 ({g_str})",
        fontsize=11.8,
        fontweight="bold",
        y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=150)
    plt.close(fig)
    print(f"Wrote EXP-050 4-panel figure ({OUT_PNG.stat().st_size:,} bytes) -> {OUT_PNG}")


if __name__ == "__main__":
    main()
