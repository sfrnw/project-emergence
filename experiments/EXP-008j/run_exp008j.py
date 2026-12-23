"""Run EXP-008j (H036a/H036b): Multi-time 5-checkpoint edge persistence, probability-matched nulls, and persistent-vs-transient predictive discrimination."""

from __future__ import annotations

import importlib.util
import sys
import time
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.distances import compute_pairwise_information_stats

OUT = ROOT / "results" / "EXP-008j"
SIZES = (36, 64, 100)
MODES = ("const_fiedler_mi", "birkhoff_box_cap_mi_ep120")
CHECKPOINTS = (80, 90, 100, 110, 120)

_spec8 = importlib.util.spec_from_file_location("exp008_mod", ROOT / "experiments" / "EXP-008" / "run_exp008.py")
assert _spec8 is not None and _spec8.loader is not None
_mod8 = importlib.util.module_from_spec(_spec8)
_spec8.loader.exec_module(_mod8)
_weighted_glauber_numba = _mod8._weighted_glauber_numba
sinkhorn_symmetric_normalize = _mod8.sinkhorn_symmetric_normalize

_spec8e = importlib.util.spec_from_file_location("exp008e_mod", ROOT / "experiments" / "EXP-008e" / "run_exp008e.py")
assert _spec8e is not None and _spec8e.loader is not None
_mod8e = importlib.util.module_from_spec(_spec8e)
_spec8e.loader.exec_module(_mod8e)
birkhoff_box_project = _mod8e.birkhoff_box_project

_spec8g = importlib.util.spec_from_file_location("exp008g_mod", ROOT / "experiments" / "EXP-008g" / "run_exp008g.py")
assert _spec8g is not None and _spec8g.loader is not None
_mod8g = importlib.util.module_from_spec(_spec8g)
_spec8g.loader.exec_module(_mod8g)
fiedler_gradient_matrix = _mod8g.fiedler_gradient_matrix


def stream(n: int, seed: int, slot: int) -> int:
    return int(np.random.SeedSequence([812, n, seed, slot]).generate_state(1)[0])


def validate_seeds() -> int:
    """Guarantee zero internal collisions and strict disjointness from EXP-008i (tag 810)."""
    slots = [
        *range(122),      # init + 120 training epochs + reserve
        900, 901,         # fresh held-out Glauber eval + random-neighbor selection
        *range(1000, 1100),  # 20 ER snapshot-intersection null reps x 5 checkpoints
        *range(2000, 2025),  # 5 degree-preserving rewire reps x 5 checkpoints
    ]
    vals = [stream(n, s, sl) for n in SIZES for s in range(6) for sl in slots]
    if min(vals) <= 60000 or len(vals) != len(set(vals)):
        raise ValueError("Internal seed collision or low seed value detected in EXP-008j")
    # Also verify disjointness from EXP-008i (tag 810)
    slots_8i = [*range(122), 500, *range(2800, 2805), *range(3200, 3205)]
    vals_8i = {int(np.random.SeedSequence([810, n, s, sl]).generate_state(1)[0]) for n in SIZES for s in range(6) for sl in slots_8i}
    if set(vals) & vals_8i:
        raise ValueError("Seed overlap detected between EXP-008j and EXP-008i")
    return len(vals)


def extract_top_3n(w: np.ndarray) -> tuple[nx.Graph, float]:
    """Identical tie-excluding fixed 3N-edge budget extractor from EXP-008i."""
    n = len(w)
    if not (np.isfinite(w).all() and (w >= 0).all() and np.allclose(w, w.T, atol=1e-10, rtol=0) and not w.diagonal().any()):
        raise ValueError("Invalid weight matrix")
    u, v = np.triu_indices(n, 1)
    weights = w[u, v]
    total_w = float(weights.sum())
    if total_w <= 0.0:
        raise ValueError("Zero total weight")
    key = np.rint(weights * 1e12).astype(np.int64)
    keep = weights > 0
    if keep.sum() > 3 * n:
        first_excess = np.partition(key[keep], -3 * n - 1)[-3 * n - 1]
        keep &= key > first_excess
    g = nx.Graph()
    g.add_nodes_from(range(n))
    g.add_edges_from(zip(u[keep].tolist(), v[keep].tolist()))
    return g, float(weights[keep].sum() / total_w)


def canonical_edges(g: nx.Graph) -> set[tuple[int, int]]:
    return {(u, v) if u < v else (v, u) for u, v in g.edges()}


def lcc_fraction(n: int, edges: set[tuple[int, int]]) -> float:
    if not edges:
        return 1.0 / n
    g = nx.Graph()
    g.add_nodes_from(range(n))
    g.add_edges_from(edges)
    return float(max(len(c) for c in nx.connected_components(g)) / n)


def train_and_archive(mode: str, n: int, seed: int, archive_dir: Path) -> dict[int, np.ndarray]:
    """Run exact frozen Session 8 update loop to ep=120 and archive W at ep=80,90,100,110,120."""
    capacity = 0.85
    alpha = 0.35
    lam_shrink = 0.28 * capacity / (n - 1)
    rng = np.random.default_rng(stream(n, seed, 0))
    noise = rng.normal(0.0, 2e-3 * (36.0 / n), size=(n, n))
    W = sinkhorn_symmetric_normalize(np.full((n, n), capacity / (n - 1)) + 0.5 * (noise + noise.T), capacity=capacity)

    snaps: dict[int, np.ndarray] = {}
    for ep in range(1, 121):
        hist = _weighted_glauber_numba(W, n_burn=50, n_samples=350, thin=2, seed=stream(n, seed, ep))
        MI = compute_pairwise_information_stats(hist)["MI"].copy()
        np.fill_diagonal(MI, 0.0)
        drive = (MI + 1e-6) ** 1.5
        drive_norm = drive / max(float(drive.mean()), 1e-12)

        if mode == "birkhoff_box_cap_mi_ep120":
            total_drive = drive_norm
        elif mode == "const_fiedler_mi":
            F, _ = fiedler_gradient_matrix(W)
            F_norm = F / max(float(F.mean()), 1e-12)
            total_drive = drive_norm + 0.25 * F_norm
        else:
            raise ValueError(f"Unknown mode: {mode}")

        W_raw = (1.0 - alpha) * W + alpha * (total_drive / max(float(total_drive.mean()), 1e-12)) * (capacity / (n - 1))
        W = birkhoff_box_project(np.maximum(0.0, W_raw - lam_shrink) + 1e-6, capacity=capacity, max_edge_frac=0.25, n_iter=50)
        if ep in CHECKPOINTS:
            snaps[ep] = W.copy()

    archive_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(archive_dir / f"{mode}_{n}_{seed}.npz", **{f"ep{ep}": w for ep, w in snaps.items()})
    return snaps


def eval_subset_prediction(
    W120: np.ndarray,
    e_pers: set[tuple[int, int]],
    e_trans: set[tuple[int, int]],
    e_120: set[tuple[int, int]],
    n: int,
    seed: int,
) -> dict[str, float]:
    """Held-out Glauber predictive discrimination on persistent vs transient vs full top-4 links."""
    hist = _weighted_glauber_numba(W120, n_burn=250, n_samples=3000, thin=2, seed=stream(n, seed, 900))
    MI = compute_pairwise_information_stats(hist)["MI"].copy()
    np.fill_diagonal(MI, 0.0)

    iu, iv = np.triu_indices(n, 1)
    mi_pers = float(np.mean([MI[u, v] for u, v in e_pers])) if e_pers else float("nan")
    mi_trans = float(np.mean([MI[u, v] for u, v in e_trans])) if e_trans else float("nan")
    out_vals = [MI[int(u), int(v)] for u, v in zip(iu, iv) if (int(u), int(v)) not in e_120]
    mi_out = float(np.mean(out_vals)) if out_vals else float("nan")

    h_tr, h_te = hist[:1000], hist[1000:]
    rng = np.random.default_rng(stream(n, seed, 901))

    def _subset_ce_gain(edge_subset: set[tuple[int, int]] | None) -> tuple[float, int]:
        adj: list[list[int]] = [[] for _ in range(n)]
        if edge_subset is not None:
            for u, v in edge_subset:
                adj[u].append(v)
                adj[v].append(u)
        gains = []
        n_active_nodes = 0
        for i in range(n):
            others = [j for j in range(n) if j != i]
            if edge_subset is None:
                row_w = W120[i].copy()
                row_w[i] = -1.0
                nbrs = np.argsort(-row_w)[:4]
            else:
                cands = adj[i]
                if not cands:
                    gains.append(0.0)
                    continue
                cands_sorted = sorted(cands, key=lambda j: (-float(W120[i, j]), j))[:4]
                nbrs = np.array(cands_sorted, dtype=np.int64)
            n_active_nodes += 1
            k = len(nbrs)
            rand_nbrs = rng.choice(others, size=k, replace=False)
            n_states = 2 * (k + 1)
            ce_vals = []
            for idx_arr in (nbrs, rand_nbrs):
                x_tr = (h_tr[:-1, i] * (k + 1) + h_tr[:-1][:, idx_arr].sum(axis=1)).astype(np.int32)
                y_tr = h_tr[1:, i]
                x_te = (h_te[:-1, i] * (k + 1) + h_te[:-1][:, idx_arr].sum(axis=1)).astype(np.int32)
                y_te = h_te[1:, i]
                ct = np.bincount(x_tr, minlength=n_states).astype(np.float64)
                cp = np.bincount(x_tr, weights=y_tr, minlength=n_states).astype(np.float64)
                probs = np.clip((cp + 1.0) / (ct + 2.0), 1e-6, 1.0 - 1e-6)
                p_te = probs[x_te]
                ce_vals.append(-float(np.mean(y_te * np.log2(p_te) + (1.0 - y_te) * np.log2(1.0 - p_te))))
            gains.append(ce_vals[1] - ce_vals[0])
        return float(np.mean(gains)), n_active_nodes

    ce_pers, n_pers_nodes = _subset_ce_gain(e_pers)
    ce_trans, n_trans_nodes = _subset_ce_gain(e_trans)
    ce_full, _ = _subset_ce_gain(None)

    return {
        "mi_pers": mi_pers,
        "mi_trans": mi_trans,
        "mi_out": mi_out,
        "mi_pers_over_trans": float(mi_pers / max(mi_trans, 1e-9)) if np.isfinite(mi_pers) and np.isfinite(mi_trans) else float("nan"),
        "ce_gain_pers": ce_pers,
        "ce_gain_trans": ce_trans,
        "ce_gain_full": ce_full,
        "n_nodes_with_pers_edge": float(n_pers_nodes),
        "n_nodes_with_trans_edge": float(n_trans_nodes),
    }


def eval_null_intersections(graphs: list[nx.Graph], n: int, seed: int) -> dict[str, float]:
    """Compute 20 probability-matched independent ER intersections + 5 degree-preserving rewire intersections."""
    edge_counts = [g.number_of_edges() for g in graphs]
    iu, iv = np.triu_indices(n, 1)
    n_pairs = len(iu)

    # Control 1: 20 replicates of 5 independent G(N, M_t) graphs intersected
    er_edges, er_lccs = [], []
    for rep in range(20):
        inter: set[int] | None = None
        for t_idx, m_t in enumerate(edge_counts):
            rng = np.random.default_rng(stream(n, seed, 1000 + rep * 5 + t_idx))
            chosen = set(rng.choice(n_pairs, size=m_t, replace=False).tolist())
            inter = chosen if inter is None else (inter & chosen)
        assert inter is not None
        inter_pairs = {(int(iu[idx]), int(iv[idx])) for idx in inter}
        er_edges.append(len(inter_pairs))
        er_lccs.append(lcc_fraction(n, inter_pairs))

    # Control 2: 5 replicates of independently degree-preserving double-edge-swapped snapshots intersected
    rw_edges, rw_lccs = [], []
    for rep in range(5):
        inter_rw: set[tuple[int, int]] | None = None
        for t_idx, g in enumerate(graphs):
            m_t = g.number_of_edges()
            h = g.copy()
            if m_t > 0:
                h = nx.double_edge_swap(h, nswap=10 * m_t, max_tries=200 * m_t, seed=stream(n, seed, 2000 + rep * 5 + t_idx))
                assert dict(g.degree) == dict(h.degree)
            e_set = canonical_edges(h)
            inter_rw = e_set if inter_rw is None else (inter_rw & e_set)
        assert inter_rw is not None
        rw_edges.append(len(inter_rw))
        rw_lccs.append(lcc_fraction(n, inter_rw))

    return {
        "null_er_cap_edges_mean": float(np.mean(er_edges)),
        "null_er_cap_edges_max": float(np.max(er_edges)),
        "null_er_cap_lcc_mean": float(np.mean(er_lccs)),
        "null_rewire_cap_edges_mean": float(np.mean(rw_edges)),
        "null_rewire_cap_edges_max": float(np.max(rw_edges)),
        "null_rewire_cap_lcc_mean": float(np.mean(rw_lccs)),
    }


def main() -> None:
    t0 = time.perf_counter()
    n_seeds_total = validate_seeds()
    OUT.mkdir(parents=True, exist_ok=True)
    w_dir = OUT / "weights"

    decisions: list[dict[str, Any]] = []
    snapshots_rows: list[dict[str, Any]] = []

    print("=== EXP-008j (H036a/H036b): 5-Checkpoint Edge Persistence & Predictive Discrimination ===", flush=True)
    for n in SIZES:
        tn = time.perf_counter()
        for seed in range(6):
            for mode in MODES:
                snaps = train_and_archive(mode, n, seed, w_dir)
                graphs, edge_sets, masses = [], [], []
                for ep in CHECKPOINTS:
                    w = snaps[ep]
                    g, mass = extract_top_3n(w)
                    e_set = canonical_edges(g)
                    graphs.append(g)
                    edge_sets.append(e_set)
                    masses.append(mass)
                    snapshots_rows.append(
                        {
                            "mode": mode,
                            "N": n,
                            "seed": seed,
                            "epoch": ep,
                            "n_edges": len(e_set),
                            "lcc": lcc_fraction(n, e_set),
                            "mass": mass,
                            "row_error": float(np.max(np.abs(w.sum(axis=1) - 0.85))),
                        }
                    )

                # Retention spectrum across the 5 checkpoints
                counts: dict[tuple[int, int], int] = {}
                for e_set in edge_sets:
                    for e in e_set:
                        counts[e] = counts.get(e, 0) + 1
                e_cap = {e for e, c in counts.items() if c == len(CHECKPOINTS)}
                e_120 = edge_sets[-1]
                e_trans = e_120 - e_cap
                ge_counts = {f"edges_ge_{k}": sum(1 for c in counts.values() if c >= k) for k in range(1, 6)}

                W120 = snaps[120]
                u_idx, v_idx = np.triu_indices(n, 1)
                tot_w120 = float(W120[u_idx, v_idx].sum())
                mass_cap_120 = float(sum(W120[u, v] for u, v in e_cap) / max(tot_w120, 1e-12))

                lcc_cap = lcc_fraction(n, e_cap)
                retained_edge_frac = float(len(e_cap) / max(len(e_120), 1))
                # Pairwise ep80 vs ep120 Jaccard for direct comparison with EXP-008i
                jacc_80_120 = float(len(edge_sets[0] & e_120) / max(len(edge_sets[0] | e_120), 1))

                nulls = eval_null_intersections(graphs, n, seed)
                pred = eval_subset_prediction(W120, e_cap, e_trans, e_120, n, seed)

                pass_h036a = bool(
                    len(e_cap) > nulls["null_er_cap_edges_max"]
                    and len(e_cap) >= 5.0 * nulls["null_er_cap_edges_mean"]
                    and len(e_cap) > nulls["null_rewire_cap_edges_max"]
                    and np.isfinite(pred["mi_pers"])
                    and np.isfinite(pred["mi_trans"])
                    and pred["mi_pers"] >= 1.5 * pred["mi_trans"]
                    and pred["ce_gain_pers"] >= 0.010
                    and pred["ce_gain_pers"] > pred["ce_gain_trans"]
                )
                pass_h036b = bool(lcc_cap >= 0.90 and retained_edge_frac >= 0.50)

                decisions.append(
                    {
                        "mode": mode,
                        "N": n,
                        "seed": seed,
                        "n_edges_120": len(e_120),
                        "n_edges_cap": len(e_cap),
                        "n_edges_trans": len(e_trans),
                        "retained_edge_frac": retained_edge_frac,
                        "jaccard_80_120": jacc_80_120,
                        "lcc_120": lcc_fraction(n, e_120),
                        "lcc_cap": lcc_cap,
                        "mass_120": masses[-1],
                        "mass_cap_120": mass_cap_120,
                        **ge_counts,
                        **nulls,
                        **pred,
                        "pass_h036a": pass_h036a,
                        "pass_h036b": pass_h036b,
                    }
                )
        sub_c = [r for r in decisions if r["N"] == n and r["mode"] == "const_fiedler_mi"]
        sub_b = [r for r in decisions if r["N"] == n and r["mode"] == "birkhoff_box_cap_mi_ep120"]
        for lbl, sub in [("const_fiedler", sub_c), ("baseline_box ", sub_b)]:
            print(
                f"  N={n:3d} {lbl}: cap={np.mean([r['n_edges_cap'] for r in sub]):5.1f}/{np.mean([r['n_edges_120'] for r in sub]):5.1f} "
                f"(ER_null={np.mean([r['null_er_cap_edges_mean'] for r in sub]):.2f}, RW_null={np.mean([r['null_rewire_cap_edges_mean'] for r in sub]):.2f}) "
                f"lcc_cap={np.mean([r['lcc_cap'] for r in sub]):.3f} "
                f"MI_p/t={np.nanmean([r['mi_pers_over_trans'] for r in sub]):.2f}x "
                f"CE_p={np.mean([r['ce_gain_pers'] for r in sub]):+.4f} vs CE_t={np.mean([r['ce_gain_trans'] for r in sub]):+.4f} "
                f"H036a={sum(r['pass_h036a'] for r in sub)}/6 H036b={sum(r['pass_h036b'] for r in sub)}/6",
                flush=True,
            )
        print(f"  [N={n} elapsed {time.perf_counter()-tn:.1f}s]", flush=True)

    df = pd.DataFrame(decisions)
    df.to_csv(OUT / "decisions.csv", index=False)
    pd.DataFrame(snapshots_rows).to_csv(OUT / "snapshots.csv", index=False)

    summary_rows = []
    for (mode, n), part in df.groupby(["mode", "N"]):
        summary_rows.append(
            {
                "mode": mode,
                "N": int(n),
                "h036a_passes": int(part["pass_h036a"].sum()),
                "h036b_passes": int(part["pass_h036b"].sum()),
                "n_edges_cap_mean": float(part["n_edges_cap"].mean()),
                "retained_edge_frac_mean": float(part["retained_edge_frac"].mean()),
                "null_er_cap_edges_mean": float(part["null_er_cap_edges_mean"].mean()),
                "null_rewire_cap_edges_mean": float(part["null_rewire_cap_edges_mean"].mean()),
                "lcc_120_mean": float(part["lcc_120"].mean()),
                "lcc_cap_mean": float(part["lcc_cap"].mean()),
                "mass_cap_120_mean": float(part["mass_cap_120"].mean()),
                "mi_pers_mean": float(part["mi_pers"].mean()),
                "mi_trans_mean": float(part["mi_trans"].mean()),
                "mi_pers_over_trans_mean": float(part["mi_pers_over_trans"].mean()),
                "ce_gain_pers_mean": float(part["ce_gain_pers"].mean()),
                "ce_gain_trans_mean": float(part["ce_gain_trans"].mean()),
                "ce_gain_full_mean": float(part["ce_gain_full"].mean()),
            }
        )

    verdict = {
        "H036a": all(r["h036a_passes"] >= 5 for r in summary_rows if r["mode"] == "const_fiedler_mi"),
        "H036b": all(r["h036b_passes"] >= 5 for r in summary_rows if r["mode"] == "const_fiedler_mi"),
    }
    elapsed = time.perf_counter() - t0
    save_json(
        OUT / "summary.json",
        {
            "experiment": "EXP-008j",
            "elapsed_seconds": elapsed,
            "distinct_seed_count": n_seeds_total,
            "passes": verdict,
            "summary": summary_rows,
        },
    )
    save_json(OUT / "provenance.json", collect_provenance({"experiment": "EXP-008j", "distinct_seed_count": n_seeds_total, "elapsed": elapsed}))
    print(f"\nEXP-008j COMPLETE in {elapsed:.1f}s! Verdicts: {verdict}", flush=True)


if __name__ == "__main__":
    main()
