"""Warm-paper 4-panel 3D real-data animation for EXP-062.

Renders real-data trajectories (N=36, seed 0) from results/EXP-062/movie_trajectories.json:
  - Top-Left:     Coupled Dynamic M=2 (g=6.5) — Space curves & binds both particles
  - Top-Right:    Uncoupled Dynamic Null M=2 (g=0.0) — Flat 2D space, free diffusion
  - Bottom-Left:  Frozen Flat Control M=2 (g=6.5 ON) — Zero force without back-reaction
  - Bottom-Right: Single-Mass Curvature Halo M=1 (g=6.5) — Localized positive cap & collar

Outputs: assets/exp062-matter-curvature-backreaction.gif
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BG = "#FAF7F0"
PANEL = "#F3EEE4"
INK = "#1E222A"
MUTED = "#7A8290"
TEAL = "#1C7C7D"
CORAL = "#C85A32"
OCHRE = "#D4921E"
CRIMSON = "#B81D4E"
INDIGO = "#4B5FA6"


def _project(pts: np.ndarray, yaw: float, pitch: float = 0.36) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    x = pts[:, 0] * cy - pts[:, 1] * sy
    y0 = pts[:, 0] * sy + pts[:, 1] * cy
    y = y0 * cp - pts[:, 2] * sp
    z = y0 * sp + pts[:, 2] * cp
    return x, y, z


def main() -> None:
    traj = json.loads((ROOT / "results" / "EXP-062" / "movie_trajectories.json").read_text(encoding="utf-8"))
    panels = [
        ("coupled_2p_N36_s0", "Coupled Dynamic M=2 (g=6.5): Gravity", TEAL),
        ("null_g0_2p_N36_s0", "Dynamic Null M=2 (g=0.0): Free Diffusion", CORAL),
        ("frozen_flat_g65_2p_N36_s0", "Frozen Flat M=2 (g=6.5 ON): Zero Force", OCHRE),
        ("coupled_1p_halo_N36_s0", "Single-Mass Halo M=1 (g=6.5): R Well", INDIGO),
    ]
    n_stages = min(len(traj[k]) for k, _, _ in panels)
    frames_pil: list[Image.Image] = []
    n_total = n_stages * 3 + 8

    for f_idx in range(n_total):
        st_idx = min(n_stages - 1, f_idx // 3)
        yaw = 0.40 + 2.0 * math.pi * (f_idx / max(1, n_total))
        fig, axes = plt.subplots(2, 2, figsize=(8.0, 7.2), dpi=86)
        fig.patch.set_facecolor(BG)

        for ax, (pkey, title, accent) in zip(axes.ravel(), panels):
            fr = traj[pkey][st_idx]
            pts = np.array(fr["pts"], dtype=np.float64)
            pts -= pts.mean(axis=0, keepdims=True)
            rm = float(np.max(np.linalg.norm(pts, axis=1)))
            if rm > 1e-9:
                pts /= rm
            x, y, z = _project(pts, yaw)
            ax.set_facecolor(PANEL)

            # Edges colored by exact Ollivier-Ricci curvature
            for u, v, kap in fr["edges"]:
                if kap > 0.08:
                    col, lw, alp = OCHRE, 2.25, 0.95
                elif kap < -0.08:
                    col, lw, alp = CORAL, 1.15, 0.52
                else:
                    col, lw, alp = TEAL, 1.45, 0.72
                ax.plot([x[u], x[v]], [y[u], y[v]], color=col, linewidth=lw, alpha=alp, zorder=1)

            phi = np.array(fr["phi"], dtype=np.int32)
            R_vec = np.array(fr["R"], dtype=np.float64)
            order = np.argsort(z)
            for i in order:
                depth = (z[i] + 1.0) * 0.5
                if phi[i] == 1:
                    # Glowing matter particle halo + core
                    ax.scatter([x[i]], [y[i]], s=240.0 + 70.0 * depth, c=OCHRE, alpha=0.35, edgecolor="none", zorder=3)
                    ax.scatter([x[i]], [y[i]], s=110.0 + 35.0 * depth, c=CRIMSON, edgecolor=INK, linewidth=1.1, zorder=4)
                else:
                    if R_vec[i] > 0.15:
                        vcol = "#E3B23C"
                    elif R_vec[i] < -0.15:
                        vcol = "#D47A5E"
                    else:
                        vcol = "#C8D5D0"
                    ax.scatter([x[i]], [y[i]], s=30.0 + 18.0 * depth, c=vcol, edgecolor=INK, linewidth=0.45, zorder=2)

            ax.set_xlim(-1.18, 1.18)
            ax.set_ylim(-1.18, 1.18)
            ax.set_xticks([])
            ax.set_yticks([])
            for sp_spine in ax.spines.values():
                sp_spine.set_edgecolor("#D6CFC2")
            ax.set_title(title, fontsize=9.6, fontweight="bold", color=accent, pad=4)
            d12_txt = f"d12={fr['d12']}" if fr["d12"] >= 0 else "M=1"
            stat = f"{fr['label']:>7s}  T={fr['T']:.2f}  d4={fr['frac_d4']*100:3.0f}%  R_m={fr['R_matter']:+.2f}  {d12_txt}"
            ax.text(0.5, -0.04, stat, transform=ax.transAxes, ha="center", va="top", fontsize=7.6, color=INK, family="monospace")

        fig.suptitle(
            "EXP-062 Real Data (N=36, Seed 0): Bidirectional Matter-Curvature Back-Reaction",
            fontsize=11.4, fontweight="bold", color=INK, y=0.985,
        )
        fig.text(
            0.5, 0.008,
            "Edges: teal = flat (kappa~0), gold = positive curvature well (>+0.08), coral = collar (<-0.08). Crimson spheres = conserved matter (phi=1).",
            ha="center", va="bottom", fontsize=7.6, color=MUTED,
        )
        fig.tight_layout(rect=[0.0, 0.025, 1.0, 0.955])
        fig.canvas.draw()
        rgba = np.asarray(fig.canvas.buffer_rgba())
        frames_pil.append(Image.fromarray(rgba).convert("P", palette=Image.ADAPTIVE, colors=64))
        plt.close(fig)

    out_gif = ROOT / "assets" / "exp062-matter-curvature-backreaction.gif"
    durations = [160] * (n_total - 1) + [1500]
    frames_pil[0].save(
        out_gif,
        save_all=True,
        append_images=frames_pil[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    print(f"Saved {out_gif} ({out_gif.stat().st_size // 1024} KB, {len(frames_pil)} frames)")


if __name__ == "__main__":
    main()
