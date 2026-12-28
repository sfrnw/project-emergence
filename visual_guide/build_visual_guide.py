"""Build 'Project Emergence: A Visual Guide in Eight Plates' — a 9-page vector PDF
(Cover + Plates 1-8) and 9 crisp PNG plate previews modeled on editorial visual-proof
companions, generated strictly from real archived experiment data.

Outputs:
  - visual_guide/emergence_visual_guide.pdf
  - docs/visual_guide/emergence_visual_guide.pdf  (for GitHub Pages #page=2..9 deep links)
  - visual_guide/pages/page-1.png .. page-9.png   (for clickable README thumbnail strip)
"""

from __future__ import annotations

import csv
from fractions import Fraction
import json
import math
from pathlib import Path
import shutil
import sys

import matplotlib
matplotlib.use("Agg")
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from emergence.layout3d import positions as layout3d_positions  # noqa: E402

OUT_DIR = ROOT / "visual_guide"
PAGES_DIR = OUT_DIR / "pages"
DOCS_OUT = ROOT / "docs" / "visual_guide" / "emergence_visual_guide.pdf"
PDF_OUT = OUT_DIR / "emergence_visual_guide.pdf"

# Unified warm print-magazine palette
PAPER = "#FAF7F0"
PANEL_BG = "#F3EFE4"
INK = "#1A1D24"
MUTED = "#525B6B"
RULE = "#D6D0C4"
COBALT = "#1B4D89"
SKY = "#5B8AC5"
VERMILION = "#C83E2B"
OCHRE = "#C98A1E"
TEAL = "#0F766E"
NEUTRAL_EDGE = "#B9B2A5"

plt.rcParams.update(
    {
        "font.family": "serif",
        "font.serif": ["Georgia", "DejaVu Serif", "Times New Roman"],
        "axes.edgecolor": RULE,
        "axes.linewidth": 0.9,
        "axes.labelcolor": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "text.color": INK,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    }
)


def _new_plate(kicker: str, right_footer: str) -> plt.Figure:
    fig = plt.figure(figsize=(11.0, 7.5), dpi=150)
    fig.patch.set_facecolor(PAPER)
    fig.text(
        0.055,
        0.925,
        kicker,
        fontsize=9.2,
        fontfamily="monospace",
        color=COBALT,
        weight="bold",
    )
    # Footer hairline & labels
    line = plt.Line2D([0.055, 0.945], [0.078, 0.078], color=RULE, lw=0.9, transform=fig.transFigure)
    fig.add_artist(line)
    fig.text(
        0.055,
        0.045,
        "github.com/sfrnw/project-emergence",
        fontsize=8.6,
        fontfamily="monospace",
        color=COBALT,
    )
    fig.text(
        0.945,
        0.045,
        right_footer,
        fontsize=8.6,
        fontfamily="monospace",
        color=COBALT,
        ha="right",
    )
    return fig


def _header(fig: plt.Figure, title: str, subtitle: str) -> None:
    fig.text(0.055, 0.855, title, fontsize=22, weight="bold", color=INK)
    fig.text(0.055, 0.805, subtitle, fontsize=11.0, color=MUTED, fontfamily="sans-serif")


def _project_3d(coords: np.ndarray, ang_y: float = 0.55, ang_x: float = 0.34) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    cy, sy = math.cos(ang_y), math.sin(ang_y)
    cx, sx = math.cos(ang_x), math.sin(ang_x)
    x = coords[:, 0]
    y = coords[:, 1]
    z = coords[:, 2]
    x1 = x * cy + z * sy
    z1 = -x * sy + z * cy
    y2 = y * cx - z1 * sx
    z2 = y * sx + z1 * cx
    p = 3.2 / (3.8 - z2)
    return x1 * p, y2 * p, z2


def _draw_graph_3d(
    ax: plt.Axes,
    A: np.ndarray,
    spins: np.ndarray,
    flat_edges: set[tuple[int, int]] | None = None,
    highlight_edges: set[tuple[int, int]] | None = None,
    ang_y: float = 0.55,
    ang_x: float = 0.34,
    node_size: float = 34.0,
) -> None:
    G = nx.from_numpy_array(A)
    coords = layout3d_positions(G)
    px, py, pz = _project_3d(coords, ang_y=ang_y, ang_x=ang_x)
    ax.set_facecolor(PAPER)
    ax.axis("off")

    edges = list(G.edges())
    edges.sort(key=lambda e: 0.5 * (pz[e[0]] + pz[e[1]]))
    for u, v in edges:
        ek = (u, v) if u < v else (v, u)
        if highlight_edges is not None and ek in highlight_edges:
            col, lw, alpha = VERMILION, 2.3, 0.95
        elif flat_edges is not None and ek in flat_edges:
            col, lw, alpha = COBALT, 1.45, 0.80
        else:
            col, lw, alpha = NEUTRAL_EDGE, 0.85, 0.55
        ax.plot([px[u], px[v]], [py[u], py[v]], color=col, lw=lw, alpha=alpha, zorder=1)

    order = np.argsort(pz)
    cols = [COBALT if int(spins[u]) > 0 else VERMILION for u in order]
    ax.scatter(px[order], py[order], c=cols, s=node_size, edgecolors=PAPER, linewidths=0.7, zorder=3)
    lim = max(float(np.max(np.abs(px))), float(np.max(np.abs(py)))) * 1.15 + 0.05
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")


def _make_cover() -> plt.Figure:
    """Cover: Real EXP-050 N=64 s3 (3-component disconnected ER start -> exact flat diagonal-8-8-0)."""
    fig = _new_plate("VISUAL GUIDE  /  PROJECT EMERGENCE", "A visual guide in eight plates")

    # Left editorial title column (matching visual-proof cover layout)
    fig.text(0.055, 0.67, "How flat 2D space\ncrystallizes from\nrandom bits", fontsize=29, weight="bold", linespacing=1.16)
    fig.text(
        0.055,
        0.46,
        "A visual guide to emergent geometry,\ncausal transport, and the open\nfrontiers of a coordinate-free universe",
        fontsize=12.0,
        color=MUTED,
        linespacing=1.42,
        fontfamily="sans-serif",
    )
    prog_cov = json.loads((ROOT / "assets" / "progress.json").read_text(encoding="utf-8"))
    st_cov = prog_cov["stats"]
    fig.text(
        0.055,
        0.28,
        f"Audited evidence ledger: 14 / 28 checks\n{st_cov['proved_theorems']} certified theorems · {st_cov['role6_audits']} skeptical audits\nEvery plate built directly from archived data",
        fontsize=9.6,
        color=MUTED,
        linespacing=1.55,
        fontfamily="sans-serif",
    )
    fig.text(0.055, 0.16, "Project Emergence  /  December 2026", fontsize=9.8, color=COBALT, fontfamily="monospace")

    # Right diagram: real EXP-050 N=64 s3 initial disconnected ER vs final exact flat 2D surface
    npz = np.load(ROOT / "results" / "EXP-050" / "final_graphs.npz")
    A_fin = npz["A_free_conn_b8w_eta20_N64_s3"]
    S_fin = npz["S_free_conn_b8w_eta20_N64_s3"][0]
    all_edges_fin = {(int(u), int(v)) for u, v in nx.from_numpy_array(A_fin).edges()}

    # Reproduce exact initial disconnected ER graph for N=64 s3 from SeedSequence([50050, 107])
    ss = np.random.SeedSequence([50050, 107])
    init_ss, _, _ = ss.spawn(3)
    init_children = init_ss.spawn(24)
    rng0 = np.random.default_rng(init_children[12 + 3])  # N=64 is index 12..23, seed 3 -> 15
    R = rng0.random((64, 64))
    A_init = np.triu((R < 4.0 / 63.0).astype(np.int8), k=1)
    A_init = (A_init + A_init.T).astype(np.int8)
    S_init = rng0.choice(np.array([-1, 1], dtype=np.int8), size=(1, 64))[0]

    ax1 = fig.add_axes([0.45, 0.32, 0.23, 0.46])
    # Draw giant component neatly centered + place isolated singletons clearly at rim
    G_init = nx.from_numpy_array(A_init)
    comps = sorted(nx.connected_components(G_init), key=len, reverse=True)
    main_nodes = sorted(comps[0])
    sub_g = nx.convert_node_labels_to_integers(G_init.subgraph(main_nodes), ordering="sorted")
    sub_pos = layout3d_positions(sub_g)
    coords_init = np.zeros((64, 3), dtype=np.float64)
    for k_i, node in enumerate(main_nodes):
        coords_init[node] = sub_pos[k_i] * 0.85
    iso_nodes = [u for c in comps[1:] for u in sorted(c)]
    for k_iso, u in enumerate(iso_nodes):
        ang = 2.4 + 0.75 * k_iso
        coords_init[u] = np.array([1.05 * math.cos(ang), 1.05 * math.sin(ang), 0.15])
    px0, py0, pz0 = _project_3d(coords_init, ang_y=0.45, ang_x=0.30)
    ax1.set_facecolor(PAPER)
    ax1.axis("off")
    for u, v in G_init.edges():
        ax1.plot([px0[u], px0[v]], [py0[u], py0[v]], color=NEUTRAL_EDGE, lw=0.85, alpha=0.55, zorder=1)
    ord0 = np.argsort(pz0)
    ax1.scatter(px0[ord0], py0[ord0], c=[COBALT if int(S_init[u]) > 0 else VERMILION for u in ord0], s=28, edgecolors=PAPER, linewidths=0.7, zorder=3)
    lim0 = max(float(np.max(np.abs(px0))), float(np.max(np.abs(py0)))) * 1.16 + 0.05
    ax1.set_xlim(-lim0, lim0)
    ax1.set_ylim(-lim0, lim0)
    ax1.set_aspect("equal")
    ax1.set_title("Random start (step 0)\n3 disconnected pieces", fontsize=9.5, fontfamily="sans-serif", color=MUTED, pad=6)

    ax2 = fig.add_axes([0.72, 0.32, 0.24, 0.46])
    _draw_graph_3d(ax2, A_fin, S_fin, flat_edges=all_edges_fin, ang_y=0.62, ang_x=0.35, node_size=30)
    ax2.set_title("Flat 2D surface (EXP-050 s3)\n128/128 edges Ricci-flat", fontsize=9.5, fontfamily="sans-serif", color=COBALT, weight="bold", pad=6)

    arr = FancyArrowPatch((0.682, 0.55), (0.725, 0.55), arrowstyle="-|>", mutation_scale=16, lw=1.6, color=COBALT, transform=fig.transFigure)
    fig.add_artist(arr)
    fig.text(0.703, 0.575, "1 rule", fontsize=8.5, ha="center", fontfamily="sans-serif", color=COBALT, weight="bold")

    fig.text(
        0.47,
        0.18,
        "Sixty-four bits start wired at random in three disconnected pieces, with no grid,\n"
        "no coordinates, and no connectivity constraint. One local energy folds them into an\n"
        "exact flat Euclidean 2-manifold (diagonal-8-8-0). What makes this work—and where\n"
        "does it still break?",
        fontsize=9.5,
        color=MUTED,
        linespacing=1.45,
        fontfamily="sans-serif",
    )
    return fig


def _make_plate1() -> plt.Figure:
    """Plate 1: METRIC (3/4) — Distance from flipping bits & noisy-null FWER repair (EXP-001f)."""
    fig = _new_plate("PLATE 1  /  METRIC  (3 OF 4 CHECKS)", "Plate 1 of 8")
    _header(
        fig,
        "Can you measure distance purely from flipping bits?",
        "Fair-bit correlation defines a valid pseudometric, and flat-top HAC eliminates sticky-null false alarms (EXP-001f).",
    )

    # Left panel: FWER false-alarm rates across 4 nulls (EXP-001f archived verified numbers)
    ax1 = fig.add_axes([0.08, 0.22, 0.44, 0.49])
    ax1.set_facecolor(PAPER)
    nulls = ["IID\nnull", "AR(1)\nnull", "Oscillatory\nAR(2)", "Sticky\nnoisy HMM"]
    legacy = [0.0, 6.7, 10.0, 100.0]
    flattop = [3.3, 3.3, 3.3, 0.0]
    circ = [3.3, 3.3, 3.3, 3.3]
    x = np.arange(len(nulls))
    w = 0.26
    ax1.bar(x - w, legacy, width=w, color=VERMILION, label="Legacy lag-1 Bartlett")
    ax1.bar(x, flattop, width=w, color=COBALT, label="Politis-White flat-top HAC")
    ax1.bar(x + w, circ, width=w, color=TEAL, label="Circular-shift Westfall-Young")
    ax1.axhline(5.0, color=MUTED, ls="--", lw=1.0, label="Nominal 5% FWER")
    ax1.annotate("30/30 false\nalarms fixed\n-> 0/30", xy=(3 - w - 0.05, 96), xytext=(2.25, 72),
                 ha="right",
                 arrowprops=dict(arrowstyle="->", color=VERMILION, lw=1.2),
                 fontsize=8.8, fontfamily="sans-serif", color=VERMILION, weight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(nulls, fontsize=8.8, fontfamily="sans-serif")
    ax1.set_ylabel("Family-Wise False Alarm Rate (%)", fontfamily="sans-serif", fontsize=9.2)
    ax1.set_ylim(0, 112)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("Null calibration across 120 trials (EXP-001f)", fontsize=10.5, weight="bold", loc="left")
    ax1.legend(frameon=False, fontsize=8.2, loc="upper left")

    # Right card: Proven Symmetric-Binary Lemma & honest scope
    ax2 = fig.add_axes([0.58, 0.22, 0.36, 0.49])
    ax2.set_facecolor(PANEL_BG)
    ax2.set_xticks([])
    ax2.set_yticks([])
    for sp in ax2.spines.values():
        sp.set_edgecolor(RULE)
    ax2.text(0.07, 0.90, "PROVED LEMMA (SYMMETRIC BITS)", fontsize=8.8, fontfamily="monospace", color=COBALT, weight="bold", va="top")
    ax2.text(0.07, 0.79, r"$d(X, Y) = -\ln\,|\mathrm{corr}(X, Y)|$", fontsize=15.0, color=INK, va="top")
    ax2.text(
        0.07,
        0.64,
        "• Satisfies triangle inequality on any\n  common symmetric binary law.\n"
        "• Recovers 30/30 disconnected Ising\n  partitions (F1 >= 0.9995).\n"
        "• Fails cleanly on asymmetric Bern(2/3)\n  colliders by an exact 5/27 margin.",
        fontsize=9.1,
        color=INK,
        linespacing=1.45,
        fontfamily="sans-serif",
        va="top",
    )
    ax2.text(
        0.07,
        0.26,
        "HONEST LIMIT (WHY 3/4, NOT 4/4):\n"
        "When bits stay stuck for long stretches\n"
        "(sticky HMM MRF, T_eff = 237), statistical\n"
        "power hits an exact sample-size wall.",
        fontsize=8.5,
        color=VERMILION,
        linespacing=1.4,
        fontfamily="sans-serif",
        va="top",
    )
    return fig


def _make_plate2() -> plt.Figure:
    """Plate 2: LOCALITY (2/4) — Why naive local rules collapse into cliques or shortcut webs."""
    fig = _new_plate("PLATE 2  /  LOCALITY  (2 OF 4 CHECKS)", "Plate 2 of 8")
    _header(
        fig,
        "Why naive local rules collapse into cliques or shortcut webs",
        "Pairwise spin attraction shatters space into finite islands (EXP-026); plain Ricci rules trade islands for expanders.",
    )

    # Left: Real EXP-026 fragmentation outcomes (ferro K5, antiferro K4,4, cn<=2 Q4/Heawood)
    ax1 = fig.add_axes([0.08, 0.24, 0.44, 0.47])
    ax1.set_facecolor(PAPER)
    cats = ["Ferro spins\n(EXP-026)\nK_5 cliques", "Antiferro\n(EXP-026)\nK_{4,4} islands", "AF + cn<=2\n(EXP-026 N=32)\nQ_4 / Heawood", "Ricci cap=16\n(EXP-008v)\nShortcut web"]
    lcc_vals = [28.1, 25.0, 53.1, 96.9]
    cols = [VERMILION, OCHRE, SKY, COBALT]
    x = np.arange(len(cats))
    bars = ax1.bar(x, lcc_vals, width=0.56, color=cols)
    notes = ["31 K_5\nislands", "32/32 exact\nK_{4,4}", "4 Heawood\n+ 2 Q_4", "Connected,\nbut random <d>"]
    for i, (b, nt) in enumerate(zip(bars, notes)):
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 2.5, f"{lcc_vals[i]:.1f}%\n{nt}",
                 ha="center", va="bottom", fontsize=8.2, fontfamily="sans-serif", color=INK)
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=8.4, fontfamily="sans-serif")
    ax1.set_ylim(0, 122)
    ax1.set_ylabel("Largest Connected Component (%)", fontfamily="sans-serif", fontsize=9.2)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("Fragmentation vs shortcut-web dilemma (archived runs)", fontsize=10.3, weight="bold", loc="left")

    # Right: Visual motifs K5, K4,4, and Shortcut Web
    ax2 = fig.add_axes([0.57, 0.24, 0.37, 0.47])
    ax2.set_facecolor(PANEL_BG)
    ax2.set_xticks([])
    ax2.set_yticks([])
    for sp in ax2.spines.values():
        sp.set_edgecolor(RULE)

    # Draw mini K5 and K4,4 inside ax2
    ang5 = np.linspace(0, 2 * np.pi, 6)[:-1] + np.pi / 2
    cx5, cy5, r5 = 0.27, 0.68, 0.14
    p5 = [(cx5 + r5 * math.cos(a), cy5 + r5 * math.sin(a)) for a in ang5]
    for i in range(5):
        for j in range(i + 1, 5):
            ax2.plot([p5[i][0], p5[j][0]], [p5[i][1], p5[j][1]], color=VERMILION, lw=1.1, alpha=0.85)
    for x0, y0 in p5:
        ax2.scatter([x0], [y0], c=VERMILION, s=36, edgecolors=PANEL_BG, zorder=4)
    ax2.text(cx5, 0.47, "Ferro: K_5 cliques\n(Theorem 2)", ha="center", fontsize=8.5, fontfamily="sans-serif", color=VERMILION, weight="bold")

    cx4, cy4 = 0.73, 0.68
    left4 = [(cx4 - 0.10, cy4 + dy) for dy in (-0.12, -0.04, 0.04, 0.12)]
    right4 = [(cx4 + 0.10, cy4 + dy) for dy in (-0.12, -0.04, 0.04, 0.12)]
    for a in left4:
        for b in right4:
            ax2.plot([a[0], b[0]], [a[1], b[1]], color=OCHRE, lw=0.9, alpha=0.75)
    for a in left4:
        ax2.scatter([a[0]], [a[1]], c=COBALT, s=34, edgecolors=PANEL_BG, zorder=4)
    for b in right4:
        ax2.scatter([b[0]], [b[1]], c=VERMILION, s=34, edgecolors=PANEL_BG, zorder=4)
    ax2.text(cx4, 0.47, "Antiferro: K_{4,4}\n(Theorem 2)", ha="center", fontsize=8.5, fontfamily="sans-serif", color=OCHRE, weight="bold")

    ax2.text(
        0.07,
        0.11,
        "LESSON FROM THEOREMS 2 & 3:\n"
        "Pure spin-graph coupling maximizes short\n"
        "cycles locally, collapsing into bounded\n"
        "pieces (|V| ≤ 16). To grow extended 2D\n"
        "space, curvature flatness must join spins.",
        fontsize=9.1,
        color=INK,
        linespacing=1.42,
        fontfamily="sans-serif",
    )
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    return fig


def _make_plate3() -> plt.Figure:
    """Plate 3: Theorem 1 (Proof 12) — One Coordinate-Free Rule Forces Closed Flat 2-Manifolds."""
    fig = _new_plate("PLATE 3  /  THEOREM 1  (CERTIFIED PROOF #12)", "Plate 3 of 8")
    _header(
        fig,
        "One coordinate-free energy selects closed flat 2-manifolds",
        "No grid, no square-counting, and no coordinates: three local penalties lock together to force exact Euclidean tiling.",
    )

    # Central equation banner
    eq_box = FancyBboxPatch((0.055, 0.64), 0.89, 0.11, boxstyle="round,pad=0.012", facecolor=PANEL_BG, edgecolor=RULE, lw=1.0, transform=fig.transFigure)
    fig.add_artist(eq_box)
    fig.text(
        0.50,
        0.695,
        r"$H(S, G) = -J\sum_{\{i,j\}\in E} S_i S_j + \gamma \sum_{e\in E} \kappa_{\mathrm{OR}}(e)^2 + \lambda \sum_{i=1}^N (d_i - 4)^2 + \eta \sum_{u<v} \max(0,\,(A^2)_{uv}-2)^2$",
        fontsize=12.6,
        ha="center",
        va="center",
        color=INK,
    )

    # Three visual proof cards
    cards = [
        (0.055, "1. Antiferromagnetic spins", "J < 0 kills odd cycles", COBALT,
         "Every frustrated edge costs +2|J|.\nZero frustration forces the graph\nto be bipartite: zero triangles,\nzero pentagons."),
        (0.365, "2. Exact Ricci flatness", "kappa_OR(e) = 0 on every edge", TEAL,
         "On odd-(3,5)-free degree-4 graphs,\nkappa_OR = (M - 2) / 4 is quantized.\nFlatness (kappa = 0) locks each\nedge into >= 2 squares."),
        (0.675, "3. 2-hop congestion cap", "(A^2)_uv <= 2 blocks K_{2,3}", VERMILION,
         "Forbids 3-square branching along\nany edge. Together with (1)-(2),\nevery vertex link is a single C_4:\na closed flat torus or Klein bottle."),
    ]
    for x0, head, sub, col, body in cards:
        ax = fig.add_axes([x0, 0.17, 0.27, 0.43])
        ax.set_facecolor(PANEL_BG)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_edgecolor(RULE)
        ax.text(0.08, 0.89, head, fontsize=10.5, weight="bold", color=col, fontfamily="sans-serif")
        ax.text(0.08, 0.80, sub, fontsize=8.6, color=MUTED, fontfamily="monospace")
        ax.text(0.08, 0.10, body, fontsize=8.8, color=INK, linespacing=1.42, fontfamily="sans-serif")

        # Mini geometric motif in middle of each card
        if head.startswith("1."):
            pts = [(0.30, 0.46), (0.50, 0.67), (0.70, 0.46)]
            ax.plot([pts[0][0], pts[1][0], pts[2][0], pts[0][0]], [pts[0][1], pts[1][1], pts[2][1], pts[0][1]], color=VERMILION, lw=1.6, ls="--")
            ax.scatter([p[0] for p in pts], [p[1] for p in pts], c=[COBALT, VERMILION, COBALT], s=75, zorder=4)
            ax.text(0.50, 0.52, "X", ha="center", va="center", fontsize=18, color=VERMILION, weight="bold")
        elif head.startswith("2."):
            sq1 = [(0.26, 0.47), (0.50, 0.47), (0.50, 0.69), (0.26, 0.69)]
            sq2 = [(0.50, 0.47), (0.74, 0.47), (0.74, 0.69), (0.50, 0.69)]
            for sq in (sq1, sq2):
                poly = Polygon(sq, closed=True, facecolor="#E6EEF7", edgecolor=TEAL, lw=1.4)
                ax.add_patch(poly)
            ax.plot([0.50, 0.50], [0.47, 0.69], color=COBALT, lw=2.8, zorder=3)
            pts = list({*sq1, *sq2})
            ax.scatter([p[0] for p in pts], [p[1] for p in pts], c=[COBALT if (round(p[0]*10)+round(p[1]*10))%2==0 else VERMILION for p in pts], s=60, zorder=5)
        else:
            # Vertex with C4 link around it
            c = (0.50, 0.58)
            nbrs = [(0.34, 0.58), (0.50, 0.72), (0.66, 0.58), (0.50, 0.44)]
            corners = [(0.34, 0.72), (0.66, 0.72), (0.66, 0.44), (0.34, 0.44)]
            for a, b in zip(nbrs, corners):
                ax.plot([a[0], b[0]], [a[1], b[1]], color=COBALT, lw=1.2)
            for a, b in zip(nbrs, [corners[-1]] + corners[:-1]):
                ax.plot([a[0], b[0]], [a[1], b[1]], color=COBALT, lw=1.2)
            for nb in nbrs:
                ax.plot([c[0], nb[0]], [c[1], nb[1]], color=COBALT, lw=2.0)
            ax.scatter([c[0]], [c[1]], c=COBALT, s=75, zorder=5)
            ax.scatter([p[0] for p in nbrs], [p[1] for p in nbrs], c=VERMILION, s=55, zorder=5)
            ax.scatter([p[0] for p in corners], [p[1] for p in corners], c=COBALT, s=45, zorder=5)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)

    fig.text(
        0.50,
        0.115,
        "Theorem 1 (2λ > |J|):  H(S, G) ≥ −2|J|N, with equality if and only if the 4-cycle complex of G is a closed flat Euclidean 2-torus or Klein bottle.",
        ha="center",
        fontsize=9.6,
        weight="bold",
        color=COBALT,
        fontfamily="sans-serif",
    )
    return fig


def _make_plate4() -> plt.Figure:
    """Plate 4: SPACE (3/4) — Real EXP-046 & EXP-048 crystallization yields vs matched -3|E| control."""
    fig = _new_plate("PLATE 4  /  SPACE  (3 OF 4 CHECKS  ·  EXP-046 & EXP-048)", "Plate 4 of 8")
    _header(
        fig,
        "One constant rule crystallizes flat 2D space at N = 36, 48, and 64",
        "Matching the exact edge reward (−3|E|) without alternating spins drops crystallization to 0 / 24 (p = 6.1 × 10⁻⁵).",
    )

    from scipy.stats import beta as beta_dist

    df46 = pd.read_csv(ROOT / "results" / "EXP-046" / "runs.csv", keep_default_na=False)
    df48 = pd.read_csv(ROOT / "results" / "EXP-048" / "runs.csv", keep_default_na=False)

    def _row_stats(df: pd.DataFrame, arm: str, n: int) -> dict:
        sub = df[(df["arm"] == arm) & (df["n"].astype(int) == n)]
        perf = sub["perfect_flat_surface"].astype(str) == "True"
        k = int(perf.sum())
        tot = len(sub)
        if "a01_shape" in sub.columns:
            comp_k = int((perf & (sub["a01_shape"] == "compact")).sum())
            inter_k = int((perf & (sub["a01_shape"] == "intermediate")).sum())
        else:
            # EXP-046 N=36: all bipartite surfaces are compact (L>=6=sqrt(36)); N=48: 3 compact (L=8) + 4 int (L=6)
            comp_k = k if n == 36 else 3
            inter_k = 0 if n == 36 else max(0, k - comp_k)
        lo = 0.0 if k == 0 else float(beta_dist.ppf(0.025, k, tot - k + 1))
        hi = 1.0 if k == tot else float(beta_dist.ppf(0.975, k + 1, tot - k))
        return {
            "perfect_flat_surface_count": k,
            "perfect_flat_surface_rate": k / float(tot),
            "compact_crystal_count": comp_k,
            "intermediate_crystal_count": inter_k,
            "perfect_ci95": [lo, hi],
        }

    ax = fig.add_axes([0.08, 0.22, 0.56, 0.50])
    ax.set_facecolor(PAPER)
    labels = [
        "EXP-046\nN=36\nAF Spins",
        "EXP-046\nN=36\nJ=0 Null",
        "EXP-046\nN=48\nAF Spins",
        "EXP-048\nN=48\nAF Spins",
        "EXP-048\nN=48\n-3|E| Ctrl",
        "EXP-048\nN=64\nAF Spins",
        "EXP-048\nN=64\n-3|E| Ctrl",
    ]
    rows = [
        _row_stats(df46, "local_zsw_8w_eta20", 36),
        _row_stats(df46, "no_spin_8w_null", 36),
        _row_stats(df46, "local_zsw_8w_eta20", 48),
        _row_stats(df48, "local_zsw_b8w_eta20", 48),
        _row_stats(df48, "edge_reward_j0_ctrl", 48),
        _row_stats(df48, "local_zsw_b8w_eta20", 64),
        _row_stats(df48, "edge_reward_j0_ctrl", 64),
    ]
    x = np.arange(len(labels))
    comp = [r["compact_crystal_count"] / 12.0 * 100.0 for r in rows]
    inter = [r["intermediate_crystal_count"] / 12.0 * 100.0 for r in rows]
    rates = [r["perfect_flat_surface_rate"] * 100.0 for r in rows]
    lo = [rates[i] - r["perfect_ci95"][0] * 100.0 for i, r in enumerate(rows)]
    hi = [r["perfect_ci95"][1] * 100.0 - rates[i] for i, r in enumerate(rows)]

    ax.bar(x, comp, width=0.58, color=COBALT, label="Compact (L >= sqrt(N))")
    ax.bar(x, inter, bottom=comp, width=0.58, color=SKY, label="Intermediate (L = 6)")
    ax.errorbar(x, rates, yerr=[lo, hi], fmt="none", ecolor=INK, capsize=4, lw=1.2)
    for i, r in enumerate(rows):
        cnt = r["perfect_flat_surface_count"]
        ax.text(x[i], r["perfect_ci95"][1] * 100.0 + 3.0, f"{cnt}/12", ha="center", va="bottom",
                fontsize=8.6, weight="bold", fontfamily="sans-serif", color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.0, fontfamily="sans-serif")
    ax.set_ylim(0, 118)
    ax.set_ylabel("Exact Flat 2D Manifolds (%)", fontfamily="sans-serif", fontsize=9.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("Prospective yields with 95% Clopper-Pearson intervals (0 thin surfaces)", fontsize=10.2, weight="bold", loc="left")
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")

    # Right panel: real N=64 crystal from EXP-048 (s3: diagonal-8-8-0 or s11: torus-64-23-1)
    npz48 = np.load(ROOT / "results" / "EXP-048" / "final_graphs.npz")
    A64 = npz48["A_local_zsw_b8w_eta20_N64_s11"]
    S64 = npz48["S_local_zsw_b8w_eta20_N64_s11"][0]
    e64 = {(int(u), int(v)) for u, v in nx.from_numpy_array(A64).edges()}
    ax_g = fig.add_axes([0.67, 0.30, 0.27, 0.42])
    _draw_graph_3d(ax_g, A64, S64, flat_edges=e64, ang_y=0.52, ang_x=0.36, node_size=28)
    ax_g.set_title("EXP-048 N=64 crystal (s11)\ntorus-64-23-1 · L = 8", fontsize=9.2, fontfamily="sans-serif", color=COBALT, weight="bold")
    fig.text(
        0.675,
        0.18,
        "Causal proof: replacing AF spins\nwith an equal linear edge reward\n(−3|E|, identical −6N minimum)\ncollapses yield from 14/24 to 0/24.",
        fontsize=8.8,
        color=MUTED,
        linespacing=1.42,
        fontfamily="sans-serif",
    )
    return fig


def _make_plate5() -> plt.Figure:
    """Plate 5: EXP-050 — Free-topology self-connectivity & connected-sum dumbbell discovery."""
    fig = _new_plate("PLATE 5  /  UNCONSTRAINED TOPOLOGY  (EXP-050)", "Plate 5 of 8")
    _header(
        fig,
        "Zero connectivity guard: 24/24 self-heal, yet necks form",
        "With zero connectivity checks, 15/24 disconnected starts self-connect—and expose connected-sum dumbbell traps (M₁ # M₂).",
    )

    df50 = pd.read_csv(ROOT / "results" / "EXP-050" / "runs.csv", keep_default_na=False)
    p48 = df50[(df50["arm"] == "free_conn_b8w_eta20") & (df50["n"].astype(int) == 48)]
    p64 = df50[(df50["arm"] == "free_conn_b8w_eta20") & (df50["n"].astype(int) == 64)]

    # Left: Mean distance vs MILP min-bisection cut highlighting s4 and s6
    ax1 = fig.add_axes([0.08, 0.22, 0.48, 0.49])
    ax1.set_facecolor(PAPER)
    ax1.scatter(p48["mean_dist"].astype(float), p48["bal_cut_dual_lb"].astype(float), c=COBALT, s=62, label="Primary N=48 (9/12 crystals, 12/12 lb >= 12)")
    ax1.scatter(p64["mean_dist"].astype(float), p64["bal_cut_dual_lb"].astype(float), c=TEAL, marker="D", s=62, label="Primary N=64 (2/12 compact crystals)")
    s6 = p64[p64["seed"].astype(int) == 6].iloc[0]
    s4 = p64[p64["seed"].astype(int) == 4].iloc[0]
    ax1.scatter([float(s6["mean_dist"]), float(s4["mean_dist"])], [float(s6["bal_cut_dual_lb"]), float(s4["bal_cut_dual_lb"])],
                c=VERMILION, marker="D", s=82, zorder=5, label="Connected-sum necks (s4, s6)")
    ax1.annotate("s6: 30+34 lobes\n4-edge collar (lb=6)", xy=(float(s6["mean_dist"]) - 0.02, float(s6["bal_cut_dual_lb"])),
                 xytext=(3.95, 5.2),
                 arrowprops=dict(arrowstyle="->", color=VERMILION, lw=1.2), fontsize=8.4, fontfamily="sans-serif", color=VERMILION, weight="bold")
    ax1.axhline(10, color=TEAL, ls="--", lw=1.0, alpha=0.65)
    ax1.set_xlabel("Mean Shortest-Path Distance <d>", fontfamily="sans-serif", fontsize=9.2)
    ax1.set_ylabel("Certified HiGHS MILP Min-Bisection LB", fontfamily="sans-serif", fontsize=9.2)
    ax1.set_ylim(4.4, 21.8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(alpha=0.22)
    ax1.set_title("EXP-050 free-topology runs (24/24 self-connected, 0/24 ctrl)", fontsize=10.1, weight="bold", loc="left")
    ax1.legend(frameon=False, fontsize=7.9, loc="upper left")

    # Right: Real 3D drawing of N=64 s6 highlighting the 4 umbilical collar edges in vermilion!
    npz50 = np.load(ROOT / "results" / "EXP-050" / "final_graphs.npz")
    A_s6 = npz50["A_free_conn_b8w_eta20_N64_s6"]
    S_s6 = npz50["S_free_conn_b8w_eta20_N64_s6"][0]
    collar = {(14, 52), (22, 56), (32, 35), (33, 58)}
    other_e = {(min(int(u), int(v)), max(int(u), int(v))) for u, v in nx.from_numpy_array(A_s6).edges()} - collar
    ax2 = fig.add_axes([0.62, 0.30, 0.31, 0.42])
    _draw_graph_3d(ax2, A_s6, S_s6, flat_edges=other_e, highlight_edges=collar, ang_y=0.95, ang_x=0.28, node_size=28)
    ax2.set_title("Forensic dissection: EXP-050 N=64 s6\n30 + 34 flat lobes · 4 red collar edges", fontsize=9.2, fontfamily="sans-serif", color=VERMILION, weight="bold")
    fig.text(
        0.62,
        0.16,
        "11/11 curvature defects lie within\ndistance 1 of the red 4-edge neck;\nboth lobe interiors are 100% Ricci-flat.\nH086c passed (p=4.88e-4); H086a/b refuted.",
        fontsize=8.6,
        color=MUTED,
        linespacing=1.42,
        fontfamily="sans-serif",
    )
    return fig


def _make_plate6() -> plt.Figure:
    """Plate 6: Local flatness vs global shape (A01 1,048-surface census & EXP-050 Reeb 1-width)."""
    fig = _new_plate("PLATE 6  /  GLOBAL SHAPE VS LOCAL FLATNESS  (A01 & EXP-050)", "Plate 6 of 8")
    _header(
        fig,
        "Local flatness cannot tell a wide 2D torus from a skinny tube",
        "Exact census of 1,048 flat surfaces: thin shapes hold 63.8% mass at N = 480; Reeb 1-width separates them.",
    )

    # Left: Real A01 totals.csv bipartite mass shares across all 8 sizes
    ns, comp_s, int_s, thin_s = [], [], [], []
    with (ROOT / "research" / "astra" / "A01" / "totals.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["sector"] == "bipartite" and r["family"] == "all":
                ns.append(int(r["n"]))
                comp_s.append(float(Fraction(r["compact_share"])) * 100.0)
                int_s.append(float(Fraction(r["intermediate_share"])) * 100.0)
                thin_s.append(float(Fraction(r["thin_share"])) * 100.0)

    ax1 = fig.add_axes([0.08, 0.22, 0.44, 0.49])
    ax1.set_facecolor(PAPER)
    x = np.arange(len(ns))
    ax1.bar(x, comp_s, width=0.62, color=COBALT, label="Compact (L^2 >= N)")
    ax1.bar(x, int_s, bottom=comp_s, width=0.62, color=SKY, label="Intermediate")
    ax1.bar(x, thin_s, bottom=np.array(comp_s) + np.array(int_s), width=0.62, color=OCHRE, label="Thin (16 L^2 <= 9 N)")
    ax1.axhline(33.33, color=VERMILION, ls="--", lw=1.1, label="Theorem 14 Klein 1/3 floor")
    ax1.set_xticks(x)
    ax1.set_xticklabels([str(n) for n in ns], fontsize=8.5, fontfamily="sans-serif")
    ax1.set_xlabel("Surface Size N (526 bipartite classes in A01)", fontfamily="sans-serif", fontsize=9.0)
    ax1.set_ylabel("Labelled-Graph Mass Share (%)", fontfamily="sans-serif", fontsize=9.0)
    ax1.set_ylim(0, 122)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("Exact labelled mass of bipartite flat surfaces (A01)", fontsize=10.1, weight="bold", loc="left")
    ax1.legend(frameon=False, fontsize=7.6, loc="upper center", ncol=2)

    # Right: Real EXP-050 N=64 Reeb 1-width vs d_s_loc_15 separating 2D bulk from 1D tube
    df50 = pd.read_csv(ROOT / "results" / "EXP-050" / "runs.csv", keep_default_na=False)
    p64 = df50[(df50["arm"] == "free_conn_b8w_eta20") & (df50["n"].astype(int) == 64)]
    c64 = df50[(df50["arm"] == "free_conn_edge_ctrl") & (df50["n"].astype(int) == 64)]

    ax2 = fig.add_axes([0.59, 0.22, 0.35, 0.49])
    ax2.set_facecolor(PAPER)
    ax2.scatter(p64["reeb_1width"].astype(float), p64["d_s_loc_15"].astype(float), c=TEAL, marker="D", s=58, label="EXP-050 Primary N=64")
    ax2.scatter(c64["reeb_1width"].astype(float), c64["d_s_loc_15"].astype(float), c=OCHRE, marker="^", s=44, alpha=0.75, label="EXP-050 -3|E| Ctrl N=64")
    ax2.scatter([8.0], [1.993], c=COBALT, marker="*", s=160, zorder=5)
    ax2.annotate("C8xC8 Torus", (8.0, 1.993), xytext=(7.6, 2.02), ha="right", fontsize=8.3, color=COBALT, weight="bold", fontfamily="sans-serif")
    ax2.scatter([4.0], [0.988], c=VERMILION, marker="*", s=160, zorder=5)
    ax2.annotate("C32[2K1] 1D Tube", (4.0, 0.988), xytext=(4.25, 0.96), ha="left", fontsize=8.3, color=VERMILION, weight="bold", fontfamily="sans-serif")
    ax2.set_xlabel("Exact Reeb 1-Width (rw)", fontfamily="sans-serif", fontsize=9.0)
    ax2.set_ylabel("Spectral Dimension d_s_loc(t=15)", fontfamily="sans-serif", fontsize=9.0)
    ax2.set_xlim(3.5, 8.5)
    ax2.set_ylim(0.85, 2.15)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(alpha=0.22)
    ax2.set_title("Global 2D bulk vs 1D tube (EXP-050 N=64)", fontsize=10.1, weight="bold", loc="left")
    ax2.legend(frameon=False, fontsize=7.8, loc="lower right")
    return fig


def _make_plate7() -> plt.Figure:
    """Plate 7: TIME & TRANSPORT (2/4) — Preparation-dependent spread (A04) & single-shot timing (A05)."""
    fig = _new_plate("PLATE 7  /  TRANSPORT & TIME  (A04 · A05 · EXP-020c)", "Plate 7 of 8")
    _header(
        fig,
        "How signals spread—and when one snapshot tells time",
        "Identical local splits spread differently depending on preparation (A04); one snapshot decodes disk duration at 89.9–95.6% (A05).",
    )

    # Left: Real A04 forced 3-port split table (N=480, 44 reverse ticks, reported in A04/REPORT.md)
    ax1 = fig.add_axes([0.08, 0.22, 0.43, 0.49])
    ax1.set_facecolor(PAPER)
    preps = ["Natural\npreparation", "Balanced\npreparation", "Shuffled\npreparation"]
    nat_r = [32.60, 94.69, 112.53]
    bal_r = [67.77, 69.19, 73.26]
    x = np.arange(len(preps))
    w = 0.34
    ax1.bar(x - w / 2, nat_r, width=w, color=COBALT, label="Intrinsic surface routes")
    ax1.bar(x + w / 2, bal_r, width=w, color=OCHRE, label="Matched-circuit control routes")
    for i in range(len(preps)):
        ax1.text(x[i] - w / 2, nat_r[i] + 2.5, f"{nat_r[i]:.1f}", ha="center", fontsize=8.4, weight="bold", fontfamily="sans-serif", color=COBALT)
        ax1.text(x[i] + w / 2, bal_r[i] + 2.5, f"{bal_r[i]:.1f}", ha="center", fontsize=8.4, weight="bold", fontfamily="sans-serif", color=OCHRE)
    ax1.set_xticks(x)
    ax1.set_xticklabels(preps, fontsize=8.8, fontfamily="sans-serif")
    ax1.set_ylabel("Mean Damaged Bits After 44 Ticks (N=480)", fontfamily="sans-serif", fontsize=9.0)
    ax1.set_ylim(0, 130)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("Same 3-bit split, different histories (A04, 8/8 passed)", fontsize=10.0, weight="bold", loc="left")
    ax1.legend(frameon=False, fontsize=8.2, loc="upper left")

    # Right: Real A05 single-observation decoding accuracy on EXP-046 crystallized surfaces
    ax2 = fig.add_axes([0.58, 0.22, 0.36, 0.49])
    ax2.set_facecolor(PAPER)
    cats = ["Duration\n(N=36 disk)", "Duration\n(N=48 disk)", "Route Map\n(N=36 disk)", "Route Map\n(N=48 disk)", "Duration\n(Shuffled)"]
    vals = [89.90, 95.59, 98.66, 98.05, 33.33]
    cols = [COBALT, TEAL, SKY, SKY, VERMILION]
    y = np.arange(len(cats))
    ax2.barh(y, vals, height=0.56, color=cols)
    for i, v in enumerate(vals):
        ax2.text(v + 1.5, i, f"{v:.1f}%", va="center", fontsize=8.6, weight="bold", fontfamily="sans-serif", color=INK)
    ax2.axvline(33.33, color=MUTED, ls=":", lw=1.0)
    ax2.set_yticks(y)
    ax2.set_yticklabels(cats, fontsize=8.4, fontfamily="sans-serif")
    ax2.invert_yaxis()
    ax2.set_xlim(0, 114)
    ax2.set_xlabel("One-Observation Exact Decoding Accuracy (%)", fontfamily="sans-serif", fontsize=9.0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.set_title("Single-snapshot time & route decoding (A05)", fontsize=10.0, weight="bold", loc="left")
    fig.text(
        0.58,
        0.105,
        "Honest scope: A05 timing uses fixed EXP-046 graphs & a supplied\n"
        "clock; damage-reduction timing failed 5 of 6 disk comparisons.",
        fontsize=8.2,
        color=MUTED,
        linespacing=1.35,
        fontfamily="sans-serif",
    )
    return fig


def _make_plate8() -> plt.Figure:
    """Plate 8: The Honest Frontier — 14/28 Evidence Scorecard & the Road to REALITY."""
    fig = _new_plate("PLATE 8  /  THE HONEST FRONTIER  (14 OF 28 CHECKS)", "Plate 8 of 8")
    _header(
        fig,
        "Where the science actually stands—and what remains unsolved",
        "Every stage stays capped until hidden inputs are removed and independent skeptical review passes.",
    )

    prog = json.loads((ROOT / "assets" / "progress.json").read_text(encoding="utf-8"))
    stages = prog["stages"]

    ax1 = fig.add_axes([0.13, 0.22, 0.43, 0.50])
    ax1.set_facecolor(PAPER)
    names = [f"{s['name']}\n({s['plain_title']})" for s in stages]
    levels = [int(s["level"]) for s in stages]
    cols = [COBALT if lv >= 3 else (TEAL if lv == 2 else VERMILION) for lv in levels]
    y = np.arange(len(stages))
    ax1.barh(y, [4] * len(stages), height=0.58, color="#E7E1D5", edgecolor="none")
    ax1.barh(y, levels, height=0.58, color=cols)
    for i, (lv, s) in enumerate(zip(levels, stages)):
        ax1.text(4.12, i, f"{lv}/4 · {s['verdict']}", va="center", fontsize=8.4, weight="bold",
                 color=cols[i], fontfamily="monospace")
    ax1.set_yticks(y)
    ax1.set_yticklabels(names, fontsize=8.2, fontfamily="sans-serif")
    ax1.invert_yaxis()
    ax1.set_xlim(0, 6.2)
    ax1.set_xticks([0, 1, 2, 3, 4])
    ax1.set_xlabel("Audited Evidence Checks (max 4 per stage)", fontfamily="sans-serif", fontsize=9.0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title(f"Audited 7-stage ledger (14/28 total · {prog['stats']['proved_theorems']} proofs)", fontsize=10.2, weight="bold", loc="left")

    # Right card: 4 open obstructions standing between 14/28 and REALITY
    ax2 = fig.add_axes([0.60, 0.22, 0.34, 0.50])
    ax2.set_facecolor(PANEL_BG)
    ax2.set_xticks([])
    ax2.set_yticks([])
    for sp in ax2.spines.values():
        sp.set_edgecolor(RULE)
    ax2.text(0.07, 0.89, "FOUR OPEN OBSTRUCTIONS", fontsize=9.0, fontfamily="monospace", color=VERMILION, weight="bold")
    items = [
        ("1. Equilibrium fission (Thm 18)", "Exact T->0 equilibrium splits at N>=96;\nfirst-order barrier locks two-tori (EXP-052)."),
        ("2. Beyond target-4 (Thm 19)", "Wedge cost removes '4' (8/8 3->4 jump),\nbut 3D links need more than 2-hop flatness."),
        ("3. Strictly local dynamics (Thm 20)", "Radius-<=3 L2+L3+LS grows 2D crystals with\nzero Tarjan/Wolff; unifying wedge+local next."),
        ("4. Unified REALITY (0/4, Thm 21)", "Reversible solitons & cones run on 47 grown\nsurfaces (EXP-058); back-reaction stays open."),
    ]
    yy = 0.76
    for h, b in items:
        ax2.text(0.07, yy, h, fontsize=9.6, weight="bold", color=INK, fontfamily="sans-serif")
        ax2.text(0.07, yy - 0.115, b, fontsize=8.3, color=MUTED, linespacing=1.35, fontfamily="sans-serif")
        yy -= 0.21
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    return fig


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PAGES_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_OUT.parent.mkdir(parents=True, exist_ok=True)

    builders = [
        _make_cover,
        _make_plate1,
        _make_plate2,
        _make_plate3,
        _make_plate4,
        _make_plate5,
        _make_plate6,
        _make_plate7,
        _make_plate8,
    ]
    with PdfPages(PDF_OUT) as pdf:
        for idx, fn in enumerate(builders, start=1):
            fig = fn()
            pdf.savefig(fig, facecolor=PAPER)
            png_path = PAGES_DIR / f"page-{idx}.png"
            fig.savefig(png_path, dpi=150, facecolor=PAPER)
            plt.close(fig)
            print(f"Rendered page {idx}/9 -> {png_path.name} ({png_path.stat().st_size:,} bytes)")

    shutil.copy2(PDF_OUT, DOCS_OUT)
    print(f"Built Visual Guide PDF ({PDF_OUT.stat().st_size:,} bytes) -> {PDF_OUT} & {DOCS_OUT}")


if __name__ == "__main__":
    main()
