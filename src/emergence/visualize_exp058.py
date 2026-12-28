"""Generate warm print-magazine (#FAF7F0) 4-panel publication PNG for EXP-058:
  Panel A (Pillar 2 - Time / Loschmidt Echo): ISPG disk 1-bit Loschmidt echo amplification
          & CF-Q2R echo on self-grown flat 2D surfaces (N=36, 48, 64) vs free gas (1.0x)
          and literal ISPG on paired shuffled controls.
  Panel B (Pillar 3 - Lieb-Robinson Causal Locality): Fair 100%-active CF-Q2R damage curves
          f_dmg(t) on self-grown 2D surfaces (N=36, 48, 64) vs paired shuffled bip_rrg4 controls
          (2D polynomial cone vs small-world flood).
  Panel C (Pillar 4 - Coherent Localized Excitations): Dispersionless 2-particle parallel
          soliton coherence C_pair(t=12) and CF-Q2R 4-cycle breather survival on self-grown
          surfaces (100%) vs 100%-active R-PG & CF-Q2R on paired random webs.
  Panel D (Topology - Orientable vs Non-Orientable Trichotomy): Exact coordinate-free
          separation of all 47 self-grown surfaces into 16 orientable tori, 8 axial Klein
          bottles (Mobius anomaly = 1/q), and 23 diagonal Klein bottles (self-crossing geodesics).
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES_DIR = ROOT / "results" / "EXP-058"
OUT_PNG = ROOT / "assets" / "exp058-unified-reality.png"


def main() -> None:
    df = pd.read_csv(RES_DIR / "runs.csv", keep_default_na=False)
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    curves = np.load(RES_DIR / "curves.npz")

    em_df = df[df["cohort"] == "emergent_surface"].reset_index(drop=True)
    ct_df = df[df["cohort"] == "bip_rrg4_ctrl"].reset_index(drop=True)
    bs = summary["by_size"]

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 9.6), dpi=150)
    fig.patch.set_facecolor("#FAF7F0")
    for ax in axes.flat:
        ax.set_facecolor("#FAF7F0")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    # Panel A: Pillar 2 - Emergent Time-Asymmetry & 1-Bit Loschmidt Echo Amplification
    ax = axes[0, 0]
    sizes = [36, 48, 64]
    x = np.arange(len(sizes))
    w = 0.26
    em_amp = [bs[f"emergent_surface_N{n}"]["ispg_echo_bits_mean"] for n in sizes]
    ca_amp = [bs[f"canonical_grid_N{n}"]["ispg_echo_bits_mean"] for n in sizes]
    ct_amp = [bs[f"bip_rrg4_ctrl_N{n}"]["ispg_echo_bits_mean"] for n in sizes]

    ax.bar(x - w, em_amp, width=w, color="#1B4D89", label="Self-grown 2D surfaces (ISPG)")
    ax.bar(x, ca_amp, width=w, color="#0F766E", alpha=0.85, label="Canonical flat grids (ISPG)")
    ax.bar(x + w, ct_amp, width=w, color="#B4AFA5", label="Shuffled Bip-RRG4 (identical ISPG)")
    ax.axhline(1.0, color="#C83E2B", ls="--", lw=1.3, label="Non-interacting free gas (exact 1.0 bit)")
    for i in range(len(sizes)):
        ax.text(x[i] - w, em_amp[i] + 0.6, f"{em_amp[i]:.1f}x", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#1B4D89")
        ax.text(x[i] + w, ct_amp[i] + 0.6, f"{ct_amp[i]:.1f}x", ha="center", va="bottom", fontsize=7.6, color="#4B5563")
    ax.set_xticks(x)
    ax.set_xticklabels([f"N = {n}\n({bs[f'emergent_surface_N{n}']['count']} surf)" for n in sizes], fontsize=8.6)
    ax.set_ylabel("1-Bit Loschmidt Echo Amplification (bits)")
    ax.set_ylim(0, max(max(em_amp), max(ca_amp)) * 1.24)
    p_ec = summary["paired_tests"]["ispg_echo_bits_gt_ctrl"]["p"]
    ax.set_title(f"A. Time & Echo: 1-Bit Loschmidt Amplification (p={p_ec:.1e})", fontweight="bold", loc="left")
    ax.grid(axis="y", alpha=0.22)
    ax.legend(frameon=False, fontsize=7.6, loc="upper right")

    # Panel B: Pillar 3 - Fair 100%-Active CF-Q2R Lieb-Robinson Cone vs Small-World Flood
    ax = axes[0, 1]
    t_axis = np.arange(13)
    palette = {36: "#C98A1E", 48: "#1B4D89", 64: "#0F766E"}
    for nv in sizes:
        em_ids = em_df[em_df["n"].astype(int) == nv]["graph_id"].tolist()
        ct_ids = ct_df[ct_df["n"].astype(int) == nv]["graph_id"].tolist()
        em_c = np.mean([curves[f"q2r_dmg__{gid}"] for gid in em_ids], axis=0)
        ct_c = np.mean([curves[f"q2r_dmg__{gid}"] for gid in ct_ids], axis=0)
        ax.plot(t_axis, em_c * 100.0, "-o", color=palette[nv], lw=2.2, ms=4.2, label=f"Emergent 2D (N={nv})")
        ax.plot(t_axis, ct_c * 100.0, "--x", color=palette[nv], lw=1.4, ms=4.2, alpha=0.65, label=f"Shuffled ctrl (N={nv})")
    ax.axvline(4, color="#C83E2B", ls=":", lw=1.2, alpha=0.8)
    ax.text(3.82, 46.0, "t = 4 gate\n(0 LC viol.)", ha="right", va="top", fontsize=7.8, color="#C83E2B", fontweight="bold")
    ax.set_xlabel("CF-Q2R Causal Evolution Half-Steps (t)")
    ax.set_ylabel("Damaged Vertices (%)")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 56)
    p_d4 = summary["paired_tests"]["q2r_dmg_t4_lt_ctrl"]["p"]
    ax.set_title(f"B. Locality: 2D Lieb-Robinson Cone vs Random Flood (p={p_d4:.1e})", fontweight="bold", loc="left")
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=7.3, ncol=2, loc="lower right")

    # Panel C: Pillar 4 - Localized Coherent Excitations (Solitons & Breathers)
    ax = axes[1, 0]
    metrics = [
        ("ISPG Active\nVertices", float(em_df["active_frac"].mean()) * 100.0, float(ct_df["active_frac"].mean()) * 100.0, "Identical ISPG"),
        ("1-Particle\nBallistic E3", float(em_df["ispg_E3"].mean()) * 100.0, float(ct_df["rpg_E3"].mean()) * 100.0, "100%-Active R-PG"),
        ("2-Particle\nSoliton (t=12)", float(em_df["pair_coh_t12"].mean()) * 100.0, float(ct_df["rpg_pair_coh_t12"].mean()) * 100.0, "100%-Active R-PG"),
        ("CF-Q2R 4-Cycle\nBreathers", float(em_df["breather_4cycle_survival"].mean()) * 100.0, float(ct_df["breather_4cycle_survival"].mean()) * 100.0, "Identical CF-Q2R"),
    ]
    xm = np.arange(len(metrics))
    wm = 0.34
    em_v = [m[1] for m in metrics]
    ct_v = [m[2] for m in metrics]
    ax.bar(xm - wm / 2, em_v, width=wm, color="#0F766E", label="All 47 self-grown emergent flat 2D surfaces")
    ax.bar(xm + wm / 2, ct_v, width=wm, color="#C83E2B", alpha=0.82, label="47 paired shuffled Bip-RRG4 controls (active)")
    for i in range(len(metrics)):
        ax.text(xm[i] - wm / 2, em_v[i] + 2.0, f"{em_v[i]:.1f}%", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#0F766E")
        ax.text(xm[i] + wm / 2, ct_v[i] + 2.0, f"{ct_v[i]:.1f}%", ha="center", va="bottom", fontsize=8.0, color="#C83E2B")
    ax.set_xticks(xm)
    ax.set_xticklabels([m[0] for m in metrics], fontsize=8.3)
    ax.set_ylim(0, 128)
    ax.set_ylabel("Coherence / Survival (%)")
    ax.set_title("C. Particles: Dispersionless Solitons & Breathers (47/47 vs 0/47)", fontweight="bold", loc="left")
    ax.grid(axis="y", alpha=0.22)
    ax.legend(frameon=False, fontsize=7.8, loc="upper right")

    # Panel D: Exact Orientable Torus vs Non-Orientable Klein Bottle Holonomy Trichotomy
    ax = axes[1, 1]
    topo_specs = [
        ("torus", "Orientable Torus (16)", "#1B4D89", "o"),
        ("axial", "Axial Klein Bottle (8)", "#C98A1E", "D"),
        ("diagonal", "Diagonal Klein Bottle (23)", "#C83E2B", "^"),
    ]
    for tk, lbl, col, mk in topo_specs:
        sub = em_df[em_df["deck_kind"] == tk]
        sx_frac = sub["self_cross"].astype(float) / sub["n"].astype(float)
        mob = sub["mobius_frac"].astype(float)
        # Tiny deterministic jitter on exact (0,0) cluster only for visual multiplicity visibility? No -- show exact values with count annotations!
        ax.scatter(sx_frac * 100.0, mob * 100.0, c=col, marker=mk, s=95, alpha=0.85, edgecolors="#FAF7F0", lw=0.7, label=lbl, zorder=4)
    # Annotate exact theoretical coordinates
    ax.annotate("Tori (16/16):\norientable, self_x=0, Mobius=0%", xy=(0.0, 0.0), xytext=(12.0, 3.0),
                fontsize=7.8, color="#1B4D89", fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#1B4D89", lw=1.1))
    ax.annotate("Axial Klein (8/8):\nMobius = 1/q exactly (12.5%-16.7%)", xy=(0.0, 15.6), xytext=(18.0, 15.8),
                fontsize=7.8, color="#A16207", fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#C98A1E", lw=1.1))
    ax.annotate("Diagonal Klein (23/23):\nnon-bipartite F(G), self_x > 0", xy=(35.0, 0.0), xytext=(38.0, 7.5),
                fontsize=7.8, color="#C83E2B", fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#C83E2B", lw=1.1))
    ax.set_xlabel("Self-Crossing Geodesic Vertices (% of N)")
    ax.set_ylabel("Mobius Parallel-Pair Anomaly Fraction (%)")
    ax.set_xlim(-6, 108)
    ax.set_ylim(-2.5, 22.0)
    ax.set_title("D. Topology: Coordinate-Free Torus vs Klein Holonomy Trichotomy", fontweight="bold", loc="left")
    ax.grid(alpha=0.22)
    ax.legend(frameon=False, fontsize=7.8, loc="upper right")

    g_str = " | ".join(f"{k.split('_')[0]}: {'PASS' if v['passed'] else 'FAIL'}" for k, v in summary["gates"].items())
    fig.suptitle(
        f"EXP-058: Unified Coordinate-Free Reality Probe on 47 Self-Grown 2D Surfaces ({g_str})",
        fontsize=10.8, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG, dpi=150)
    plt.close(fig)
    print(f"Wrote EXP-058 4-panel figure ({OUT_PNG.stat().st_size:,} bytes) -> {OUT_PNG}")


if __name__ == "__main__":
    main()
