"""Warm-paper 3-panel 3D real-data animation for EXP-068 (N=36, seed 0)."""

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
MUTED = "#5A6270"
TEAL = "#1C7C7D"
CORAL = "#C85A32"
OCHRE = "#C68B2C"


def _project(pts: np.ndarray, yaw: float, pitch: float = 0.38) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    x = pts[:, 0] * cy - pts[:, 1] * sy
    y0 = pts[:, 0] * sy + pts[:, 1] * cy
    y = y0 * cp - pts[:, 2] * sp
    z = y0 * sp + pts[:, 2] * cp
    return x, y, z


def main() -> None:
    traj = json.loads((ROOT / "results" / "EXP-068" / "movie_trajectories.json").read_text(encoding="utf-8"))
    panels = [
        ("hremd_wedge_local_2d_N36_s0", "Frustration-H-REMD Local (AF)", TEAL),
        ("single_replica_wedge_local_ref_N36_s0", "Single-Replica Local Ref (AF)", OCHRE),
        ("hremd_wedge_spinless_ctrl_N36_s0", "Spinless H-REMD Control", CORAL),
    ]
    n_stages = min(len(traj[k]) for k, _, _ in panels)
    frames_pil: list[Image.Image] = []
    n_total = n_stages * 4 + 8

    for f_idx in range(n_total):
        st_idx = min(n_stages - 1, f_idx // 4)
        yaw = 0.45 + 2.0 * math.pi * (f_idx / max(1, n_total))
        fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.9), dpi=86)
        fig.patch.set_facecolor(BG)

        for ax, (pkey, title, accent) in zip(axes, panels):
            fr = traj[pkey][st_idx]
            pts = np.array(fr["pts"], dtype=np.float64)
            pts -= pts.mean(axis=0, keepdims=True)
            rm = float(np.max(np.linalg.norm(pts, axis=1)))
            if rm > 1e-9:
                pts /= rm
            x, y, z = _project(pts, yaw)
            ax.set_facecolor(PANEL)
            for u, v, kap in fr["edges"]:
                flat = abs(kap) < 1e-6
                col = TEAL if flat else (CORAL if kap < 0 else OCHRE)
                ax.plot([x[u], x[v]], [y[u], y[v]], color=col, linewidth=1.6 if flat else 1.05, alpha=0.88 if flat else 0.50, zorder=1)
            order = np.argsort(z)
            spins = np.array(fr["spins"])
            is_ctrl = "ctrl" in pkey
            cols = [MUTED if is_ctrl else (TEAL if spins[i] > 0 else CORAL) for i in order]
            sizes = 40.0 + 26.0 * (z[order] + 1.0) * 0.5
            ax.scatter(x[order], y[order], s=sizes, c=cols, edgecolor=INK, linewidth=0.55, zorder=2)
            ax.set_xlim(-1.18, 1.18)
            ax.set_ylim(-1.18, 1.18)
            ax.set_xticks([])
            ax.set_yticks([])
            for sp_spine in ax.spines.values():
                sp_spine.set_edgecolor("#D6CFC2")
            ax.set_title(title, fontsize=9.2, fontweight="bold", color=accent, pad=4)
            m_str = "spinless" if is_ctrl else f"|M|={fr['abs_mag']}"
            stat = f"{fr['label']}  {m_str}  d4={fr['frac_d4']*100:.0f}%  rms={fr['rms_kappa']:.3f}"
            ax.text(0.5, -0.05, stat, transform=ax.transAxes, ha="center", va="top", fontsize=7.4, color=INK, family="monospace")

        fig.suptitle(
            "EXP-068 Real Data (N=36, Seed 0): Frustration-H-REMD Strictly Local Crystallization",
            fontsize=11.0, fontweight="bold", color=INK, y=0.985,
        )
        fig.tight_layout(rect=[0.0, 0.03, 1.0, 0.94])
        fig.canvas.draw()
        rgba = np.asarray(fig.canvas.buffer_rgba())
        frames_pil.append(Image.fromarray(rgba).convert("P", palette=Image.ADAPTIVE, colors=64))
        plt.close(fig)

    out_gif = ROOT / "assets" / "exp068-hremd-crystallization.gif"
    durations = [170] * (n_total - 1) + [1400]
    frames_pil[0].save(out_gif, save_all=True, append_images=frames_pil[1:], duration=durations, loop=0, optimize=True)
    print(f"Saved {out_gif} ({out_gif.stat().st_size // 1024} KB, {len(frames_pil)} frames)")


if __name__ == "__main__":
    main()
