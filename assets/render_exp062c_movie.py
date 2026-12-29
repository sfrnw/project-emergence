"""Warm-paper 4-panel 3D real-data animation for EXP-062c (kept <= 1.5 MB).

Renders real-data trajectories (N=36, seed 0) from results/EXP-062c/movie_trajectories.json:
  - Top-Left:     Coupled Dynamic g-H-REMD M=2 (g0=4.75) — Space curves around matter
  - Top-Right:    Uncoupled Dynamic Null g-H-REMD M=2 (g=0.0) — Flat 2D space, free diffusion
  - Bottom-Left:  Frozen Flat Control g-H-REMD M=2 (g0=4.75 ON) — Zero force without back-reaction
  - Bottom-Right: Single-Mass Curvature Halo g-H-REMD M=1 (g0=4.75) — Persistent ground-state well

Outputs: assets/exp062c-ghremd-gravity-binding.gif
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
    traj = json.loads((ROOT / "results" / "EXP-062c" / "movie_trajectories.json").read_text(encoding="utf-8"))
    panels = [
        ("coupled_2p_N36_s0", "Coupled Dynamic g-H-REMD M=2 (g0=4.75)", TEAL),
        ("null_g0_2p_N36_s0", "Dynamic Null g-H-REMD M=2 (g=0.0)", CORAL),
        ("frozen_flat_g475_2p_N36_s0", "Frozen Flat g-H-REMD M=2 (g0=4.75 ON)", OCHRE),
        ("coupled_1p_halo_N36_s0", "Single-Mass Halo g-H-REMD M=1 (g0=4.75)", INDIGO),
    ]
    n_stages = min(len(traj[k]) for k, _, _ in panels)
    frames_pil: list[Image.Image] = []
    n_total = n_stages * 2 + 4

    for f_idx in range(n_total):
        st_idx = min(n_stages - 1, f_idx // 2)
        yaw = 0.40 + 2.0 * math.pi * (f_idx / max(1, n_total))
        fig, axes = plt.subplots(2, 2, figsize=(7.6, 6.8), dpi=78)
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

            for u, v, kap in fr["edges"]:
                if kap > 0.08:
                    col, lw, alp = OCHRE, 2.2, 0.95
                elif kap < -0.08:
                    col, lw, alp = CORAL, 1.1, 0.52
                else:
                    col, lw, alp = TEAL, 1.4, 0.72
                ax.plot([x[u], x[v]], [y[u], y[v]], color=col, linewidth=lw, alpha=alp, zorder=1)

            phi = np.array(fr["phi"], dtype=np.int32)
            R_vec = np.array(fr["R"], dtype=np.float64)
            order = np.argsort(z)
            for i in order:
                depth = (z[i] + 1.0) * 0.5
                if phi[i] == 1:
                    ax.scatter([x[i]], [y[i]], s=220.0 + 65.0 * depth, c=OCHRE, alpha=0.35, edgecolor="none", zorder=3)
                    ax.scatter([x[i]], [y[i]], s=100.0 + 32.0 * depth, c=CRIMSON, edgecolor=INK, linewidth=1.0, zorder=4)
                else:
                    if R_vec[i] > 0.15:
                        vcol = "#E3B23C"
                    elif R_vec[i] < -0.15:
                        vcol = "#D47A5E"
                    else:
                        vcol = "#C8D5D0"
                    ax.scatter([x[i]], [y[i]], s=28.0 + 16.0 * depth, c=vcol, edgecolor=INK, linewidth=0.4, zorder=2)

            ax.set_xlim(-1.18, 1.18)
            ax.set_ylim(-1.18, 1.18)
            ax.set_xticks([])
            ax.set_yticks([])
            for sp_spine in ax.spines.values():
                sp_spine.set_edgecolor("#D6CFC2")
            ax.set_title(title, fontsize=9.0, fontweight="bold", color=accent, pad=4)
            d12_txt = f"d12={fr['d12']}" if fr["d12"] >= 0 else "M=1"
            stat = f"{fr['label']:>7s}  T={fr['T']:.2f}  d4={fr['frac_d4']*100:3.0f}%  R_m={fr['R_matter']:+.2f}  {d12_txt}"
            ax.text(0.5, -0.04, stat, transform=ax.transAxes, ha="center", va="top", fontsize=7.4, color=INK, family="monospace")

        fig.suptitle(
            "EXP-062c Real Data (N=36, Seed 0): Strictly Local g-H-REMD Emergent Gravity",
            fontsize=11.0, fontweight="bold", color=INK, y=0.985,
        )
        fig.text(
            0.5, 0.008,
            "Edges: teal = flat (kappa~0), gold = positive curvature well (>+0.08), coral = collar (<-0.08). Crimson = conserved matter (phi=1).",
            ha="center", va="bottom", fontsize=7.4, color=MUTED,
        )
        fig.tight_layout(rect=[0.0, 0.025, 1.0, 0.955])
        fig.canvas.draw()
        rgba = np.asarray(fig.canvas.buffer_rgba())
        frames_pil.append(Image.fromarray(rgba).convert("P", palette=Image.ADAPTIVE, colors=48))
        plt.close(fig)

    out_gif = ROOT / "assets" / "exp062c-ghremd-gravity-binding.gif"
    durations = [210] * (n_total - 1) + [1500]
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
