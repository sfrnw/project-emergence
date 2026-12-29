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
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon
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

PROGRESS = json.loads((ROOT / "assets" / "progress.json").read_text(encoding="utf-8"))
LEVELS = {s["name"]: s["level"] for s in PROGRESS["stages"]}
CHECKS = len(PROGRESS["checks"])
SCORE = f"{sum(LEVELS.values())}/{CHECKS * len(LEVELS)}"
AUTHOR = "Aleksandr Safronov"
REPO = "https://" + PROGRESS["repo"]

# Each footer points to the records behind that page.
SOURCES = [
    [("EXP-050 runs", "results/EXP-050/runs.csv"), ("Initial graph code", "experiments/EXP-050/run_exp050.py")],
    [("Metric proof", "mathematics/papers/manuscripts/paper_01_symmetric_binary_metric.md"),
     ("EXP-001f trials", "results/EXP-001f/summary_table.csv")],
    [("EXP-066b design", "experiments/EXP-066b/SPECIFICATION.md"), ("EXP-066b runs", "results/EXP-066b/runs.csv")],
    [("Flat surface proof", "mathematics/proofs/cn2_ricci_flat_surface_theorem.md")],
    [("EXP-046 runs", "results/EXP-046/runs.csv"), ("EXP-048 runs", "results/EXP-048/runs.csv")],
    [("EXP-050 runs", "results/EXP-050/runs.csv"),
     ("Graph analysis", "reports/daily/2026-12-28_exp050_technical.md")],
    [("Surface census", "research/astra/A01/totals.csv"), ("EXP-050 runs", "results/EXP-050/runs.csv")],
    [("Signal study", "research/astra/A04/REPORT.md"), ("Timing study", "research/astra/A05/REPORT.md")],
    [("Progress", "assets/progress.json"), ("EXP-070", "reports/daily/2026-12-29_exp070_summary.md"),
     ("EXP-062c", "reports/negative_results/adversarial_review_exp062c.md")],
]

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
        PROGRESS["repo"],
        url=REPO,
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
    ang_y: float = 0.55,
    ang_x: float = 0.34,
    node_size: float = 34.0,
) -> None:
    G = nx.from_numpy_array(A)
    coords = layout3d_positions(G)
    # Keep every vertex in front of the camera for any graph diameter.
    coords *= 1.6 / np.linalg.norm(coords, axis=1).max()
    px, py, pz = _project_3d(coords, ang_y=ang_y, ang_x=ang_x)
    ax.set_facecolor(PAPER)
    ax.axis("off")

    edges = list(G.edges())
    edges.sort(key=lambda e: 0.5 * (pz[e[0]] + pz[e[1]]))
    for u, v in edges:
        ek = (u, v) if u < v else (v, u)
        if flat_edges is not None and ek in flat_edges:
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

    fig.text(0.055, 0.67, "When random\nlinks form a\nflat surface", fontsize=30, weight="bold", linespacing=1.16)
    fig.text(
        0.055, 0.46,
        "Can a network of bits build its own\ngeometry? Follow the links from a\nrandom start to a flat surface.",
        fontsize=12, color=MUTED, linespacing=1.42, fontfamily="sans-serif",
    )
    fig.text(0.055, 0.32, AUTHOR, fontsize=13, weight="bold")
    fig.text(0.055, 0.28, "in collaboration with AI", fontsize=10.6, color=MUTED, fontfamily="sans-serif")
    fig.text(0.055, 0.16, f"December 2026  /  {SCORE} checks met", fontsize=9.8, color=COBALT, fontfamily="monospace")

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
    if list(map(len, comps)) != [62, 1, 1]:
        raise ValueError("Unexpected initial components in EXP-050")
    pos = nx.spring_layout(G_init.subgraph(main_nodes), seed=3, iterations=200)
    for vertex, xy in zip(sorted(set(G_init) - comps[0]), [(-1, 0.8), (-0.8, 1)]):
        pos[vertex] = xy
    ax1.set_facecolor(PAPER)
    ax1.axis("off")
    nx.draw_networkx_edges(G_init, pos, ax=ax1, edge_color=NEUTRAL_EDGE, width=0.8)
    nx.draw_networkx_nodes(G_init, pos, ax=ax1, node_color=[COBALT if spin > 0 else VERMILION for spin in S_init],
                           node_size=29, edgecolors=PAPER, linewidths=0.65)
    ax1.set_aspect("equal")
    ax1.set_title("Random start (step 0)\n3 disconnected pieces", fontsize=9.5, fontfamily="sans-serif", color=MUTED, pad=6)

    ax2 = fig.add_axes([0.72, 0.32, 0.24, 0.46])
    _draw_graph_3d(ax2, A_fin, S_fin, flat_edges=all_edges_fin, ang_y=0.62, ang_x=0.35, node_size=30)
    ax2.set_title("Final graph · 64 vertices\n128 flat links", fontsize=9.5, fontfamily="sans-serif", color=COBALT, weight="bold", pad=6)

    arr = FancyArrowPatch((0.682, 0.55), (0.725, 0.55), arrowstyle="-|>", mutation_scale=16, lw=1.6, color=COBALT, transform=fig.transFigure)
    fig.add_artist(arr)
    fig.text(0.703, 0.575, "cooling", fontsize=8.5, ha="center", fontfamily="sans-serif", color=COBALT, weight="bold")

    fig.text(
        0.47,
        0.18,
        "Blue and red mark opposite bit values. The simulation changes\n"
        "both bits and links as it cools. This run (EXP-050, seed 3) was\n"
        "one of two flat surfaces in 12 runs at this size. The drawing\n"
        "uses coordinates only to display the network.",
        fontsize=9.5,
        color=MUTED,
        linespacing=1.45,
        fontfamily="sans-serif",
    )
    return fig


def _make_plate1() -> plt.Figure:
    """Plate 1: METRIC (3/4) — Distance from flipping bits & noisy-null FWER repair (EXP-001f)."""
    fig = _new_plate(f"PLATE 1  /  METRIC  ({LEVELS['METRIC']} OF {CHECKS} CHECKS)", "Plate 1 of 8")
    _header(
        fig,
        "How far apart are two bits?",
        "Correlation gives a distance for fair bits. Estimating it from a short series can create false links.",
    )

    # Left panel: FWER false-alarm rates across 4 nulls (EXP-001f archived verified numbers)
    ax1 = fig.add_axes([0.08, 0.22, 0.44, 0.49])
    ax1.set_facecolor(PAPER)
    nulls = ["IID\nnull", "AR(1)\nnull", "Oscillatory\nAR(2)", "Sticky\nnoisy HMM"]
    trials = pd.read_csv(ROOT / "results/EXP-001f/summary_table.csv")
    rates = trials[trials.group == "global_null"].pivot(
        index="regime", columns="estimator", values="fwer"
    ).loc[["null_iid", "null_ar1_phi70", "null_ar2_osc", "null_noisy_hmm"]] * 100
    legacy = rates["bartlett_lag1_legacy"]
    flattop = rates["flattop_pw_precision_bonf"]
    circ = rates["circular_shift_precision_fwer"]
    x = np.arange(len(nulls))
    w = 0.26
    ax1.bar(x - w, legacy, width=w, color=VERMILION, label="Legacy lag-1 Bartlett")
    ax1.bar(x, flattop, width=w, color=COBALT, label="Politis-White flat-top HAC")
    ax1.bar(x + w, circ, width=w, color=TEAL, label="Circular-shift Westfall-Young")
    ax1.axhline(5.0, color=MUTED, ls="--", lw=1.0, label="Nominal 5% FWER")
    ax1.annotate("Lag 1 flagged 30/30\nFlat-top flagged 0/30", xy=(3 - w - 0.05, 96), xytext=(2.25, 53),
                 ha="right",
                 arrowprops=dict(arrowstyle="->", color=VERMILION, lw=1.2),
                 fontsize=8.8, fontfamily="sans-serif", color=VERMILION, weight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(nulls, fontsize=8.8, fontfamily="sans-serif")
    ax1.set_ylabel("Trials with at least one false alarm (%)", fontfamily="sans-serif", fontsize=9.2)
    ax1.set_ylim(0, 112)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("Four unconnected systems · 30 trials each", fontsize=10.5, weight="bold", loc="left")
    ax1.legend(frameon=False, fontsize=8.2, loc="upper left")

    # Right card: Proven Symmetric-Binary Lemma & honest scope
    ax2 = fig.add_axes([0.63, 0.22, 0.31, 0.49])
    ax2.set_facecolor(PANEL_BG)
    ax2.set_xticks([])
    ax2.set_yticks([])
    for sp in ax2.spines.values():
        sp.set_edgecolor(RULE)
    ax2.text(0.07, 0.90, "THE DISTANCE RULE", fontsize=8.8, fontfamily="monospace", color=COBALT, weight="bold", va="top")
    ax2.text(0.07, 0.79, r"$d(X, Y) = 1-|\mathrm{corr}(X, Y)|$", fontsize=15.0, color=INK, va="top")
    ax2.text(
        0.07,
        0.64,
        "Give each bit equal chances of either value.\n"
        "On a common probability space, this rule\n"
        "obeys the triangle inequality. Flipping all\n"
        "values of one bit leaves distances unchanged.\n"
        "A bit and its opposite have distance zero.",
        fontsize=9.1,
        color=INK,
        linespacing=1.45,
        fontfamily="sans-serif",
        va="top",
    )
    ax2.text(
        0.07,
        0.32,
        "The flat-top test raised no false alarms in\n"
        "30 trials of the persistent hidden-state model.\n"
        "In a separate connected model it detected\n"
        "only 0.12% of the true links on average.",
        fontsize=8.5,
        color=VERMILION,
        linespacing=1.4,
        fontfamily="sans-serif",
        va="top",
    )
    return fig


def _make_plate2() -> plt.Figure:
    """Plate 2: Compare paired self-wiring and ablation runs in EXP-066b."""
    fig = _new_plate(f"PLATE 2  /  LOCALITY  ({LEVELS['LOCALITY']} OF {CHECKS} CHECKS)", "Plate 2 of 8")
    _header(
        fig, "Which links survive local rewiring?",
        "First, a dense network forms links. Then each update uses only neighbors within three steps.",
    )
    runs = pd.read_csv(ROOT / "results/EXP-066b/runs.csv")
    arms = ["af_ablate_b0", "af_plaq_local"]
    ax = fig.add_axes([0.11, 0.25, 0.42, 0.45])
    ax.set_facecolor(PAPER)
    for i, n in enumerate((48, 64)):
        paired = runs[runs.n == n].pivot(index="seed", columns="arm", values="edge_retention")[arms] * 100
        x = np.array([3*i, 3*i + 1])
        ax.plot(x, paired.to_numpy().T, color=NEUTRAL_EDGE, lw=1.25, marker="o", markersize=4)
        means = paired.mean().to_numpy()
        ax.plot(x, means, lw=2.4, color=COBALT, marker="o", markersize=7)
        for k, avg in enumerate(means):
            ax.text(x[k] + (0.18 if k else -0.18), avg, f"{avg:.1f}%", ha="left" if k else "right",
                    va="center", color=COBALT, weight="bold", fontfamily="sans-serif", fontsize=9)
    ax.set_xticks([0, 1, 3, 4], ["Control", "Squares"] * 2, fontsize=9, fontfamily="sans-serif")
    for x, n in [(0.5, 48), (3.5, 64)]:
        ax.text(x, -0.18, f"{n} vertices", transform=ax.get_xaxis_transform(), ha="center", fontsize=10)
    ax.set_xlim(-0.9, 4.9)
    ax.set_ylim(0, 85)
    ax.set_ylabel("First-stage links still present after cooling (%)", fontsize=9, fontfamily="sans-serif")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Eight paired starts at each size · means in blue", loc="left", fontsize=10.3, weight="bold")

    card = fig.add_axes([0.58, 0.19, 0.36, 0.53])
    card.set_facecolor(PANEL_BG)
    card.set_xticks([])
    card.set_yticks([])
    for y, title, body, color in [
        (0.88, "How to read a line",
         "Each gray line joins two runs that start from\n"
         "the same random network. Both use the same\n"
         "local cooling rule in the second stage.", COBALT),
        (0.57, "What changes",
         "The first stage rewards closing squares in one\n"
         "run. The control removes that reward and uses\n"
         "a weaker coupling between spins.", TEAL),
        (0.26, "What survives",
         "More links survive on average with the square\n"
         "reward. None of those 16 runs ended with a\n"
         "perfectly flat surface.", VERMILION),
    ]:
        card.text(0.07, y, title, fontsize=11, weight="bold", color=color)
        card.text(0.07, y - 0.05, body, fontsize=9.2, va="top", fontfamily="sans-serif", linespacing=1.4)
    return fig


def _make_plate3() -> plt.Figure:
    """Plate 3: Consequences of reaching the energy bound."""
    fig = _new_plate("PLATE 3  /  THE FLAT SURFACE THEOREM", "Plate 3 of 8")
    _header(
        fig,
        "When does the graph tile a flat surface?",
        "Take a finite connected simple graph with binary spins. Assume J < 0, γ > 0, η > 0 and 2λ > |J|.",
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
        (0.055, "1. Alternating spins", "Four links per vertex", COBALT,
         "At the energy bound each vertex\nhas four neighbors, all with the\nopposite spin. An odd cycle can\nnever alternate all the way around."),
        (0.365, "2. Flat links", "Zero Ricci curvature", TEAL,
         "With these spins and degrees, zero\nOllivier-Ricci curvature for a half-\nlazy walk forces every link to lie\nin at least two squares."),
        (0.675, "3. No branching", "At most two common neighbors", VERMILION,
         "The cap on shared neighbors and\nflatness together force exactly two\nsquares per link. Four squares meet\nat each vertex."),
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
            ax.scatter([p[0] for p in pts], [p[1] for p in pts], c=[COBALT if ((0.26, 0.50, 0.74).index(p[0]) + int(p[1] > 0.5)) % 2 == 0 else VERMILION for p in pts], s=60, zorder=5)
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
        "H ≥ −2|J|N. At equality, filling every four-cycle with a square gives a flat torus or Klein bottle.",
        ha="center",
        fontsize=9.6,
        weight="bold",
        color=COBALT,
        fontfamily="sans-serif",
    )
    return fig


def _make_plate4() -> plt.Figure:
    """Plate 4: Compare all eight treatment and control groups."""
    fig = _new_plate(f"PLATE 4  /  SPACE  ({LEVELS['SPACE']} OF {CHECKS} CHECKS)", "Plate 4 of 8")
    _header(
        fig, "How often does a flat surface form?",
        "We test the final graph for flatness without looking at the spins. Each group contains 12 runs.",
    )
    from scipy.stats import binomtest

    ax = fig.add_axes([0.11, 0.26, 0.50, 0.45])
    ax.set_facecolor(PAPER)
    groups = [
        ("EXP-046", [36, 48], ["local_zsw_8w_eta20", "no_spin_8w_null"]),
        ("EXP-048", [48, 64], ["local_zsw_b8w_eta20", "edge_reward_j0_ctrl"]),
    ]
    labels = []
    for exp, sizes, arms in groups:
        runs = pd.read_csv(ROOT / "results" / exp / "runs.csv")
        for n in sizes:
            x = len(labels)
            labels.append(f"{exp}\n{n} vertices")
            for j, arm in enumerate(arms):
                outcomes = runs[(runs.arm == arm) & (runs.n == n)].spin_blind_flat_surface
                k, total = int(outcomes.sum()), len(outcomes)
                ci = binomtest(k, total).proportion_ci(method="exact")
                pos = x + (j - 0.5) * 0.36
                rate = 100 * k / total
                color = OCHRE if j else COBALT
                ax.bar(pos, rate, width=0.32, color=color)
                ax.vlines(pos, ci.low * 100, ci.high * 100, color=INK, lw=1.15)
                ax.hlines([ci.low * 100, ci.high * 100], pos - 0.055, pos + 0.055, color=INK)
                ax.text(pos, ci.high * 100 + 3, f"{k}/{total}", ha="center", color=color, fontsize=9,
                        weight="bold", fontfamily="sans-serif")
    ax.set_xticks(range(len(labels)), labels, fontsize=8.8, fontfamily="sans-serif")
    ax.set_ylim(0, 115)
    ax.set_ylabel("Runs ending in a flat surface (%)", fontfamily="sans-serif", fontsize=9.2)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Flat surfaces · exact 95% binomial intervals", fontsize=10.4, weight="bold", loc="left")
    fig.text(0.11, 0.135, "Spins favor opposite neighbors", fontsize=9.2, weight="bold", color=COBALT)
    fig.text(0.37, 0.135, "Control removes spin coupling", fontsize=9.2, weight="bold", color=OCHRE)

    # Right panel: real N=64 crystal from EXP-048 (s3: diagonal-8-8-0 or s11: torus-64-23-1)
    npz48 = np.load(ROOT / "results" / "EXP-048" / "final_graphs.npz")
    A64 = npz48["A_local_zsw_b8w_eta20_N64_s11"]
    S64 = npz48["S_local_zsw_b8w_eta20_N64_s11"][0]
    e64 = {(int(u), int(v)) for u, v in nx.from_numpy_array(A64).edges()}
    ax_g = fig.add_axes([0.67, 0.30, 0.27, 0.42])
    _draw_graph_3d(ax_g, A64, S64, flat_edges=e64, ang_y=0.52, ang_x=0.36, node_size=28)
    ax_g.set_title("EXP-048 · 64 vertices · seed 11\nA torus · shortest noncontractible loop of 8", fontsize=9.2, fontfamily="sans-serif", color=COBALT, weight="bold")
    fig.text(
        0.675,
        0.18,
        "EXP-046 simply removed the spin term.\nEXP-048 replaced it with a reward of 3\nper link. That control produced no flat\nsurfaces in 24 runs. With spins, 14 of\nthe 24 runs produced flat surfaces.",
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
        "Can disconnected pieces join on their own?",
        "Of 24 starting graphs, 15 had separate pieces. All 24 ended connected under both rules, including the control.",
    )

    df50 = pd.read_csv(ROOT / "results" / "EXP-050" / "runs.csv", keep_default_na=False)
    p48 = df50[(df50["arm"] == "free_conn_b8w_eta20") & (df50["n"].astype(int) == 48)]
    p64 = df50[(df50["arm"] == "free_conn_b8w_eta20") & (df50["n"].astype(int) == 64)]

    # Left: Mean distance vs MILP min-bisection cut highlighting s4 and s6
    ax1 = fig.add_axes([0.08, 0.22, 0.48, 0.49])
    ax1.set_facecolor(PAPER)
    ax1.scatter(p48["mean_dist"].astype(float), p48["bal_cut_dual_lb"].astype(float), c=COBALT, s=62, label="48 vertices · 9/12 flat")
    ax1.scatter(p64["mean_dist"].astype(float), p64["bal_cut_dual_lb"].astype(float), c=TEAL, marker="D", s=62, label="64 vertices · 2/12 flat")
    s6 = p64[p64["seed"].astype(int) == 6].iloc[0]
    s4 = p64[p64["seed"].astype(int) == 4].iloc[0]
    ax1.scatter([float(s6["mean_dist"]), float(s4["mean_dist"])], [float(s6["bal_cut_dual_lb"]), float(s4["bal_cut_dual_lb"])],
                c=VERMILION, marker="D", s=82, zorder=5, label="Narrow necks · seeds 4 and 6")
    ax1.annotate("Seed 6\nSix links for an equal split", xy=(float(s6["mean_dist"]) - 0.02, float(s6["bal_cut_dual_lb"])),
                 xytext=(3.56, 5.4),
                 arrowprops=dict(arrowstyle="->", color=VERMILION, lw=1.2), fontsize=8.4, fontfamily="sans-serif", color=VERMILION, weight="bold")
    ax1.set_xlabel("Average shortest path length", fontfamily="sans-serif", fontsize=9.2)
    ax1.set_ylabel("Lower bound on links cut for an equal split", fontfamily="sans-serif", fontsize=9.2)
    ax1.set_ylim(4.4, 21.8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(alpha=0.22)
    ax1.set_title("Connected graphs under the spin rule", fontsize=10.1, weight="bold", loc="left")
    ax1.legend(frameon=False, fontsize=7.9, loc="upper left")

    # Hold the ends of the four cut edges apart so each can be followed.
    npz50 = np.load(ROOT / "results" / "EXP-050" / "final_graphs.npz")
    A_s6 = npz50["A_free_conn_b8w_eta20_N64_s6"]
    S_s6 = npz50["S_free_conn_b8w_eta20_N64_s6"][0]
    collar = [(52, 14), (33, 58), (32, 35), (22, 56)]
    graph = nx.from_numpy_array(A_s6)
    graph.remove_edges_from(collar)
    if sorted(map(len, nx.connected_components(graph))) != [30, 34]:
        raise ValueError("Unexpected split in the seed 6 graph")
    ax2 = fig.add_axes([0.62, 0.30, 0.31, 0.42])
    ax2.axis("off")
    pos = {}
    for side, sign in enumerate([1, -1]):
        pins = [pair[side] for pair in collar]
        lobe = graph.subgraph(nx.node_connected_component(graph, pins[0]))
        anchors = {u: np.array([x, 0.0]) for u, x in zip(pins, np.linspace(-0.65, 0.65, 4))}
        layout = nx.spring_layout(lobe, pos=anchors, fixed=pins, seed=3, k=0.22, iterations=300)
        for u, (x, y) in layout.items():
            pos[u] = (x, sign * (0.18 + abs(y)))
    nx.draw_networkx_edges(graph, pos, ax=ax2, edge_color=NEUTRAL_EDGE, width=1.0)
    nx.draw_networkx_edges(graph, pos, ax=ax2, edgelist=collar, edge_color=VERMILION, width=2.2)
    nx.draw_networkx_nodes(graph, pos, ax=ax2, node_color=[COBALT if spin > 0 else VERMILION for spin in S_s6],
                           node_size=35, edgecolors=PAPER, linewidths=0.65)
    ax2.set_title("Seed 6 · 64 vertices\nFour red links bridge the neck", fontsize=9.2, fontfamily="sans-serif", color=VERMILION, weight="bold")
    fig.text(
        0.62,
        0.16,
        "Cutting the four red links splits this graph\ninto groups of 30 and 34 vertices. For two\nequal groups of 32, the smallest cut needs\nsix links. A connected graph can still have\na narrow neck.",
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
        "A flat surface can still be thin",
        "At 480 vertices, thin shapes account for 63.8% of the labeled bipartite graphs in the flat surface census.",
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
    ax1.bar(x, comp_s, width=0.62, color=COBALT, label="Compact (L² ≥ N)")
    ax1.bar(x, int_s, bottom=comp_s, width=0.62, color=SKY, label="Intermediate")
    ax1.bar(x, thin_s, bottom=np.array(comp_s) + np.array(int_s), width=0.62, color=OCHRE, label="Thin (16L² ≤ 9N)")
    ax1.set_xticks(x)
    ax1.set_xticklabels([str(n) for n in ns], fontsize=8.5, fontfamily="sans-serif")
    ax1.set_xlabel("Number of vertices N", fontfamily="sans-serif", fontsize=9.0)
    ax1.set_ylabel("Share of labeled graphs (%)", fontfamily="sans-serif", fontsize=9.0)
    ax1.set_ylim(0, 122)
    ax1.set_yticks(range(0, 101, 20))
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("Flat bipartite surfaces · 526 classes", fontsize=10.1, weight="bold", loc="left")
    ax1.legend(frameon=False, fontsize=7.6, loc="upper center", ncol=2)

    # Right: Real EXP-050 N=64 Reeb 1-width vs d_s_loc_15 separating 2D bulk from 1D tube
    df50 = pd.read_csv(ROOT / "results" / "EXP-050" / "runs.csv", keep_default_na=False)
    p64 = df50[(df50["arm"] == "free_conn_b8w_eta20") & (df50["n"].astype(int) == 64)]
    c64 = df50[(df50["arm"] == "free_conn_edge_ctrl") & (df50["n"].astype(int) == 64)]

    ax2 = fig.add_axes([0.59, 0.22, 0.35, 0.49])
    ax2.set_facecolor(PAPER)
    ax2.scatter(p64["reeb_1width"].astype(float), p64["d_s_loc_15"].astype(float), c=TEAL, marker="D", s=58, label="Spin rule")
    ax2.scatter(c64["reeb_1width"].astype(float), c64["d_s_loc_15"].astype(float), c=OCHRE, marker="^", s=44, alpha=0.75, label="Edge reward")
    for seed, label, coords in [(3, "Cover graph", (7.85, 2.035)), (6, "Narrow neck", (4.38, 1.94))]:
        point = p64[p64.seed == seed].iloc[0]
        ax2.annotate(label, (point.reeb_1width, point.d_s_loc_15), xytext=coords,
                     ha="right" if seed == 3 else "center", fontsize=8.4, color=COBALT, weight="bold",
                     arrowprops=dict(arrowstyle="->", color=COBALT), fontfamily="sans-serif")
    ax2.set_xlabel("Exact Reeb 1-Width (rw)", fontfamily="sans-serif", fontsize=9.0)
    ax2.set_ylabel("Spectral dimension at step 15", fontfamily="sans-serif", fontsize=9.0)
    ax2.set_xlim(3.5, 8.5)
    ax2.set_ylim(1.34, 2.12)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(alpha=0.22)
    ax2.set_title("Width and diffusion · 64 vertices", fontsize=10.1, weight="bold", loc="left")
    ax2.legend(frameon=False, fontsize=7.8, loc="lower right", ncol=2)
    fig.text(0.08, 0.105, "L is the shortest loop that cannot shrink to a point.", fontsize=8.6,
             color=MUTED, fontfamily="sans-serif")
    fig.text(0.59, 0.105, "The right panel includes nonflat runs.", fontsize=8.6,
             color=MUTED, fontfamily="sans-serif")
    return fig


def _make_plate7() -> plt.Figure:
    """Plate 7: TIME & TRANSPORT (2/4) — Preparation-dependent spread (A04) & single-shot timing (A05)."""
    fig = _new_plate("PLATE 7  /  TRANSPORT AND TIME", "Plate 7 of 8")
    _header(
        fig,
        "How much history can one snapshot reveal?",
        "The same three-bit change spreads differently across starting states. A separate test asks how long a process ran.",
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
    ax1.set_ylabel("Mean number of changed bits after 44 reverse ticks", fontfamily="sans-serif", fontsize=9.0)
    ax1.set_ylim(0, 130)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("How far a change spreads · 480 vertices", fontsize=10.0, weight="bold", loc="left")
    ax1.legend(frameon=False, fontsize=8.2, loc="upper left")

    # Right: Real A05 single-observation decoding accuracy on EXP-046 crystallized surfaces
    ax2 = fig.add_axes([0.63, 0.22, 0.31, 0.49])
    ax2.set_facecolor(PAPER)
    cats = ["Duration\n(N=36 disk)", "Duration\n(N=48 disk)", "Route Map\n(N=36 disk)", "Route Map\n(N=48 disk)", "Duration\n(chance)"]
    vals = [89.90, 95.59, 98.66, 98.05, 100 / 3]
    cols = [COBALT, TEAL, SKY, SKY, VERMILION]
    y = np.arange(len(cats))
    ax2.barh(y, vals, height=0.56, color=cols)
    for i, v in enumerate(vals):
        ax2.text(v + 1.5, i, f"{v:.1f}%", va="center", fontsize=8.6, weight="bold", fontfamily="sans-serif", color=INK)
    ax2.set_yticks(y)
    ax2.set_yticklabels(cats, fontsize=8.4, fontfamily="sans-serif")
    ax2.invert_yaxis()
    ax2.set_xlim(0, 121)
    ax2.set_xticks(range(0, 101, 20))
    ax2.set_xlabel("Correct answers from one snapshot (%)", fontfamily="sans-serif", fontsize=9.0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.set_title("Identifying time and route", fontsize=10.0, weight="bold", loc="left")
    fig.text(
        0.58,
        0.105,
        "Given the graph, two route maps and three possible durations\n"
        "(6, 12 or 18 ticks), the decoder uses a supplied clock.",
        fontsize=8.2,
        color=MUTED,
        linespacing=1.35,
        fontfamily="sans-serif",
    )
    return fig


def _make_plate8() -> plt.Figure:
    """Plate 8: Current progress and limits of the evidence."""
    fig = _new_plate(f"PLATE 8  /  OPEN QUESTIONS  ({SCORE} CHECKS MET)", "Plate 8 of 8")
    _header(
        fig, "What remains open?",
        "Each stage has four checks, from a first result through replication or proof to tests of assumptions and rival explanations.",
    )
    stages = PROGRESS["stages"]
    ax1 = fig.add_axes([0.195, 0.22, 0.335, 0.50])
    ax1.set_facecolor(PAPER)
    names = [f"{s['name']}\n({s['plain_title']})" for s in stages]
    levels = [int(s["level"]) for s in stages]
    cols = [COBALT if lv >= 3 else (TEAL if lv == 2 else VERMILION) for lv in levels]
    y = np.arange(len(stages))
    ax1.barh(y, [CHECKS] * len(stages), height=0.58, color="#E7E1D5", edgecolor="none")
    ax1.barh(y, levels, height=0.58, color=cols)
    for i, level in enumerate(levels):
        ax1.text(CHECKS + 0.15, i, f"{level}/{CHECKS}", va="center", fontsize=9.8, weight="bold",
                 color=cols[i], fontfamily="monospace")
    ax1.set_yticks(y)
    ax1.set_yticklabels(names, fontsize=8.2, fontfamily="sans-serif")
    ax1.invert_yaxis()
    ax1.set_xlim(0, CHECKS + 0.7)
    ax1.set_xticks(range(CHECKS + 1))
    ax1.set_xlabel("Checks met in each stage", fontfamily="sans-serif", fontsize=9.0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title(f"{SCORE} checks met across seven stages", fontsize=10.4, weight="bold", loc="left")
    ax2 = fig.add_axes([0.575, 0.18, 0.37, 0.56])
    ax2.set_facecolor(PANEL_BG)
    ax2.set_xticks([])
    ax2.set_yticks([])
    for sp in ax2.spines.values():
        sp.set_edgecolor(RULE)
    ax2.text(0.07, 0.90, "LIMITS OF THE CURRENT TESTS", fontsize=9.4, fontfamily="monospace", color=VERMILION, weight="bold")
    items = [
        ("Local wiring", "The square reward helped preserve links. None of\nits 16 runs reached exact flatness (plate 2)."),
        ("Flat surfaces", "Exchanging graphs during cooling and ordinary\ncooling each gave 3 flat surfaces in 16 runs (EXP-070)."),
        ("Time", "The snapshot test assumes a clock and a choice of\nthree durations. The origin of the clock is open."),
        ("Attraction", "Pairs spent more time together, yet mean separation\nmissed the target at both sizes (EXP-062c)."),
    ]
    yy = 0.79
    for h, b in items:
        ax2.text(0.07, yy, h, fontsize=9.6, weight="bold", color=INK, fontfamily="sans-serif")
        ax2.text(0.07, yy - 0.115, b, fontsize=8.3, color=MUTED, linespacing=1.35, fontfamily="sans-serif")
        yy -= 0.21
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    fig.text(0.055, 0.108, f"The project has {PROGRESS['stats']['proved_theorems']} certified theorems. "
             "The checks track research goals, so a new proof need not raise the score.",
             fontsize=9.2, fontfamily="sans-serif", color=MUTED)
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
    metadata = {"Author": AUTHOR, "Title": "Project Emergence · A visual guide in eight plates", "CreationDate": None}
    with PdfPages(PDF_OUT, metadata=metadata) as pdf:
        for idx, fn in enumerate(builders, start=1):
            fig = fn()
            for i, (label, path) in enumerate(SOURCES[idx - 1]):
                if not (ROOT / path).is_file():
                    raise FileNotFoundError(path)
                fig.text(0.39 + 0.145 * i, 0.045, label, fontsize=8.6, fontfamily="sans-serif",
                         color=COBALT, url=f"{REPO}/blob/main/{path}")
            pdf.savefig(fig, facecolor=PAPER)
            png_path = PAGES_DIR / f"page-{idx}.png"
            fig.savefig(png_path, dpi=150, facecolor=PAPER)
            plt.close(fig)
            print(f"Rendered page {idx}/9 -> {png_path.name} ({png_path.stat().st_size:,} bytes)")

    shutil.copy2(PDF_OUT, DOCS_OUT)
    print(f"Built Visual Guide PDF ({PDF_OUT.stat().st_size:,} bytes) -> {PDF_OUT} & {DOCS_OUT}")


if __name__ == "__main__":
    main()
