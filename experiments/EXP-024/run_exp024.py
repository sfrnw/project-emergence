"""EXP-024: Single-Rule Co-Evolving Spin-Graph Hamiltonians.

Tests the Clique/Biclique Fragmentation Theorem (Propositions 1 & 2 in
mathematics/proofs/coevolving_spin_graph_fragmentation.md) and the open discovery
question of whether adding a purely local 2-hop common-neighbor congestion penalty
max(0, cn(i, j) - 2) to antiferromagnetic spin-graph co-evolution yields a globally
connected, spontaneously bipartite, spatially extended network with ZERO imposed
hard degree-4, bipartition, or square-count constraints.

Pre-registered in experiments/EXP-024/SPECIFICATION.md (commit 3f62ab0).
Fresh disjoint seed stream: np.random.SeedSequence([24024, 47]).
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import networkx as nx
import numpy as np
import pandas as pd
from numba import njit

from emergence.compute import full_speed
from emergence.layout3d import packed, positions

OUT_DIR = ROOT / "results" / "EXP-024"

Q_SPINS = 4
N_LIST = (40, 64)
N_SEEDS = 12
N_STAGES = 20
SWEEPS_PER_STAGE = 600
BETA_MIN = 0.25
BETA_MAX = 2.20
BOOT_REPS = 2000

ARMS: list[tuple[str, float, float, float]] = [
    ("ferro_soft_deg", +0.60, 2.50, 0.00),
    ("antiferro_soft_deg", -0.60, 2.50, 0.00),
    ("antiferro_cn2_soft_deg", -0.60, 2.50, 1.50),
    ("null_topo_only", 0.00, 2.50, 0.00),
]


def brute_force_energy(
    S: np.ndarray, A: np.ndarray, J: float, lam: float, kappa: float
) -> float:
    """Exact reference Hamiltonian H(S, A) for verification and unit testing."""
    A_int = A.astype(np.int64)
    S_f = S.astype(np.float64)
    # Spin-graph coupling: -J sum_alpha sum_{i<j} A_{ij} S_i^(alpha) S_j^(alpha)
    e_spin = -0.5 * J * float(np.sum((S_f @ A_int) * S_f))
    # Soft degree regulation around d0 = 4
    deg = A_int.sum(axis=1)
    e_deg = lam * float(np.sum((deg - 4) ** 2))
    # Local common-neighbor congestion: kappa sum_{i<j} max(0, cn(i, j) - 2)
    cn = A_int @ A_int
    np.fill_diagonal(cn, 0)
    excess = np.maximum(0, cn - 2)
    e_cn = 0.5 * kappa * float(np.sum(excess))
    return e_spin + e_deg + e_cn


@njit(cache=False)
def _delta_spin(S: np.ndarray, A: np.ndarray, J: float, alpha: int, i: int) -> float:
    n = A.shape[0]
    nb_sum = 0
    for k in range(n):
        if A[i, k] != 0:
            nb_sum += S[alpha, k]
    return 2.0 * J * float(S[alpha, i] * nb_sum)


@njit(cache=False)
def _delta_edge(
    S: np.ndarray,
    A: np.ndarray,
    deg: np.ndarray,
    cn: np.ndarray,
    J: float,
    lam: float,
    kappa: float,
    i: int,
    j: int,
) -> float:
    q = S.shape[0]
    n = A.shape[0]
    delta = 1 if A[i, j] == 0 else -1

    # 1. Spin coupling term
    dot = 0
    for alpha in range(q):
        dot += S[alpha, i] * S[alpha, j]
    d_spin = -float(delta) * J * float(dot)

    # 2. Soft degree term around d0 = 4
    di = deg[i]
    dj = deg[j]
    d_deg = lam * float(
        (di + delta - 4) * (di + delta - 4)
        - (di - 4) * (di - 4)
        + (dj + delta - 4) * (dj + delta - 4)
        - (dj - 4) * (dj - 4)
    )

    # 3. Common-neighbor excess penalty max(0, cn - 2)
    d_cn = 0.0
    if kappa != 0.0:
        cn_change = 0
        for w in range(n):
            if w == i or w == j:
                continue
            if A[j, w] != 0:
                old_c = cn[i, w]
                new_c = old_c + delta
                old_ex = old_c - 2 if old_c > 2 else 0
                new_ex = new_c - 2 if new_c > 2 else 0
                cn_change += new_ex - old_ex
            if A[i, w] != 0:
                old_c = cn[j, w]
                new_c = old_c + delta
                old_ex = old_c - 2 if old_c > 2 else 0
                new_ex = new_c - 2 if new_c > 2 else 0
                cn_change += new_ex - old_ex
        d_cn = kappa * float(cn_change)

    return d_spin + d_deg + d_cn


@njit(cache=False)
def _apply_edge_toggle(
    A: np.ndarray, deg: np.ndarray, cn: np.ndarray, i: int, j: int
) -> None:
    n = A.shape[0]
    delta = 1 if A[i, j] == 0 else -1
    new_val = 1 if delta == 1 else 0
    A[i, j] = new_val
    A[j, i] = new_val
    deg[i] += delta
    deg[j] += delta
    for w in range(n):
        if w == i or w == j:
            continue
        if A[j, w] != 0:
            cn[i, w] += delta
            cn[w, i] += delta
        if A[i, w] != 0:
            cn[j, w] += delta
            cn[w, j] += delta


@njit(cache=False)
def _run_stage_numba(
    S: np.ndarray,
    A: np.ndarray,
    deg: np.ndarray,
    cn: np.ndarray,
    J: float,
    lam: float,
    kappa: float,
    beta: float,
    n_sweeps: int,
    seed_u64: np.uint64,
) -> tuple[int, int, int, int, np.uint64]:
    """Run n_sweeps of coupled Metropolis spin + single-edge toggle updates.

    Uses an inline splitmix64/xorshift64* PRNG seeded from numpy SeedSequence
    for complete determinism and zero Python overhead.
    """
    q = S.shape[0]
    n = A.shape[0]
    state = seed_u64
    if state == np.uint64(0):
        state = np.uint64(0x9E3779B97F4A7C15)

    spin_props = 0
    spin_acc = 0
    edge_props = 0
    edge_acc = 0

    for _ in range(n_sweeps):
        # 1. Spin-flip Metropolis proposals: N proposals across each of q=4 copies
        for alpha in range(q):
            for _s in range(n):
                state ^= state >> np.uint64(12)
                state ^= state << np.uint64(25)
                state ^= state >> np.uint64(27)
                r1 = state * np.uint64(2685821657736338717)
                i = np.int64(r1 % np.uint64(n))

                dH = _delta_spin(S, A, J, alpha, i)
                spin_props += 1
                if dH <= 0.0:
                    S[alpha, i] = -S[alpha, i]
                    spin_acc += 1
                else:
                    state ^= state >> np.uint64(12)
                    state ^= state << np.uint64(25)
                    state ^= state >> np.uint64(27)
                    r2 = state * np.uint64(2685821657736338717)
                    u = float(r2 >> np.uint64(11)) * (1.0 / 9007199254740992.0)
                    if u < np.exp(-beta * dH):
                        S[alpha, i] = -S[alpha, i]
                        spin_acc += 1

        # 2. Single-edge toggle Metropolis proposals: N uniform unordered pairs
        for _e in range(n):
            state ^= state >> np.uint64(12)
            state ^= state << np.uint64(25)
            state ^= state >> np.uint64(27)
            r1 = state * np.uint64(2685821657736338717)
            i = np.int64(r1 % np.uint64(n))

            state ^= state >> np.uint64(12)
            state ^= state << np.uint64(25)
            state ^= state >> np.uint64(27)
            r2 = state * np.uint64(2685821657736338717)
            j = np.int64(r2 % np.uint64(n - 1))
            if j >= i:
                j += 1
            if i > j:
                tmp = i
                i = j
                j = tmp

            dH = _delta_edge(S, A, deg, cn, J, lam, kappa, i, j)
            edge_props += 1
            accept = False
            if dH <= 0.0:
                accept = True
            else:
                state ^= state >> np.uint64(12)
                state ^= state << np.uint64(25)
                state ^= state >> np.uint64(27)
                r3 = state * np.uint64(2685821657736338717)
                u = float(r3 >> np.uint64(11)) * (1.0 / 9007199254740992.0)
                if u < np.exp(-beta * dH):
                    accept = True
            if accept:
                _apply_edge_toggle(A, deg, cn, i, j)
                edge_acc += 1

    return spin_props, spin_acc, edge_props, edge_acc, state


def count_triangles_and_squares(A: np.ndarray) -> tuple[int, int]:
    """Exact triangle count and simple 4-cycle count from adjacency matrix A."""
    A_int = A.astype(np.int64)
    A2 = A_int @ A_int
    # Triangles: tr(A^3) / 6 = sum_{i,j} A_{ij} * (A^2)_{ij} / 6
    n_tri = int(np.sum(A_int * A2)) // 6
    # Simple 4-cycles: (1/4) sum_{i != j} C(cn(i, j), 2)
    cn = A2.copy()
    np.fill_diagonal(cn, 0)
    n_sq = int(np.sum(cn * (cn - 1) // 2)) // 4
    return n_tri, n_sq


def rewire_connected_degree_preserving(
    G_lcc: nx.Graph, rng: np.random.Generator, n_rewires: int = 5
) -> float:
    """Mean shortest-path length across n_rewires connected degree-preserving rewires."""
    n = G_lcc.number_of_nodes()
    m = G_lcc.number_of_edges()
    if n <= 3 or m <= n - 1:
        return float(nx.average_shortest_path_length(G_lcc)) if n > 1 else 0.0

    # Reindex 0..n-1 for fast manipulation
    base = nx.convert_node_labels_to_integers(G_lcc)
    vals: list[float] = []
    for _ in range(n_rewires):
        H = base.copy()
        edges = list(H.edges())
        n_tries = 12 * m
        for _t in range(n_tries):
            idx1 = int(rng.integers(0, m))
            idx2 = int(rng.integers(0, m - 1))
            if idx2 >= idx1:
                idx2 += 1
            u, v = edges[idx1]
            x, y = edges[idx2]
            if rng.random() < 0.5:
                x, y = y, x
            if u == x or v == y or u == y or v == x:
                continue
            if H.has_edge(u, x) or H.has_edge(v, y):
                continue
            H.remove_edge(u, v)
            H.remove_edge(x, y)
            H.add_edge(u, x)
            H.add_edge(v, y)
            if nx.is_connected(H):
                edges[idx1] = (u, x)
                edges[idx2] = (v, y)
            else:
                H.remove_edge(u, x)
                H.remove_edge(v, y)
                H.add_edge(u, v)
                H.add_edge(x, y)
        vals.append(float(nx.average_shortest_path_length(H)))
    return float(np.mean(vals))


def measure_graph_state(
    S: np.ndarray, A: np.ndarray, J: float, rng_rewire: np.random.Generator
) -> dict[str, float | int | bool]:
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    m = G.number_of_edges()
    deg = A.sum(axis=1)
    n_tri, n_sq = count_triangles_and_squares(A)
    is_bip = bool(nx.is_bipartite(G))

    # Frustrated edge fraction
    if m == 0:
        frust = 0.0
    else:
        iu, iv = np.triu_indices(n, k=1)
        mask = A[iu, iv] != 0
        eu, ev = iu[mask], iv[mask]
        prods = S[:, eu] * S[:, ev]  # shape (q, m)
        if J < 0.0:
            frust = float(np.mean(prods > 0))
        else:
            frust = float(np.mean(prods < 0))

    comps = list(nx.connected_components(G))
    n_comp = len(comps)
    lcc_nodes = max(comps, key=len)
    n_lcc = len(lcc_nodes)
    lcc_frac = n_lcc / float(n)
    frac_deg4 = float(np.mean(deg == 4))

    G_lcc = G.subgraph(lcc_nodes).copy()
    if n_lcc > 1:
        mean_dist_lcc = float(nx.average_shortest_path_length(G_lcc))
        diam_lcc = int(nx.diameter(G_lcc))
        rew_dist = rewire_connected_degree_preserving(G_lcc, rng_rewire, n_rewires=5)
        dist_ratio = mean_dist_lcc / rew_dist if rew_dist > 0.0 else 1.0
    else:
        mean_dist_lcc = 0.0
        diam_lcc = 0
        rew_dist = 0.0
        dist_ratio = 1.0

    # Excess common-neighbor count (diagnostic)
    A_int = A.astype(np.int64)
    cn = A_int @ A_int
    np.fill_diagonal(cn, 0)
    cn_excess_pairs = int(np.sum(cn > 2)) // 2

    return {
        "n_edges": int(m),
        "mean_deg": float(np.mean(deg)),
        "frac_deg4": frac_deg4,
        "triangles": int(n_tri),
        "triangles_per_n": n_tri / float(n),
        "squares": int(n_sq),
        "squares_per_n": n_sq / float(n),
        "odd_cycle_free": is_bip,
        "frustrated_edge_frac": frust,
        "n_components": int(n_comp),
        "lcc_size": int(n_lcc),
        "lcc_frac": lcc_frac,
        "mean_dist_lcc": mean_dist_lcc,
        "diam_lcc": diam_lcc,
        "rewired_mean_dist_lcc": rew_dist,
        "dist_ratio_vs_rewired": dist_ratio,
        "cn_excess_pairs": cn_excess_pairs,
    }


def make_initial_connected_er(n: int, rng: np.random.Generator) -> np.ndarray:
    """Sample an initial connected random simple graph with mean degree ~4."""
    p = 4.0 / float(n - 1)
    for _ in range(1000):
        upper = rng.random((n, n)) < p
        upper = np.triu(upper, k=1)
        A = (upper | upper.T).astype(np.int8)
        G = nx.from_numpy_array(A)
        if nx.is_connected(G):
            return A
    # Deterministic fallback: connect components by random single edges
    G = nx.from_numpy_array(A)
    comps = [list(c) for c in nx.connected_components(G)]
    for k in range(len(comps) - 1):
        u = int(comps[k][int(rng.integers(0, len(comps[k])))])
        v = int(comps[k + 1][int(rng.integers(0, len(comps[k + 1])))])
        A[u, v] = 1
        A[v, u] = 1
    return A


def bootstrap_ci(vals: np.ndarray, rng: np.random.Generator, reps: int = BOOT_REPS) -> tuple[float, float, float]:
    arr = np.asarray(vals, dtype=np.float64)
    mean = float(np.mean(arr))
    idx = rng.integers(0, len(arr), size=(reps, len(arr)))
    means = np.mean(arr[idx], axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return mean, float(lo), float(hi)


def main() -> None:
    full_speed()
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Pre-registered fresh disjoint SeedSequence
    master_ss = np.random.SeedSequence([24024, 47])
    total_runs = len(N_LIST) * len(ARMS) * N_SEEDS
    child_streams = master_ss.spawn(total_runs + 2)
    boot_rng = np.random.default_rng(child_streams[-1])

    betas = np.geomspace(BETA_MIN, BETA_MAX, N_STAGES)
    snapshot_stages = [0, 2, 5, 8, 11, 14, 17, 19]  # 8 annealing milestones + init = 9 frames

    # Warm up Numba JIT
    S_w = np.ones((Q_SPINS, 6), dtype=np.int8)
    A_w = np.zeros((6, 6), dtype=np.int8)
    deg_w = np.zeros(6, dtype=np.int32)
    cn_w = np.zeros((6, 6), dtype=np.int32)
    _run_stage_numba(S_w, A_w, deg_w, cn_w, -0.6, 2.5, 1.5, 0.5, 2, np.uint64(12345))

    rows: list[dict] = []
    saved_arrays: dict[str, np.ndarray] = {}
    movie_data: dict[str, dict] = {
        "meta": {
            "experiment": "EXP-024",
            "n": 40,
            "seed": 0,
            "q_spins": Q_SPINS,
            "n_stages": N_STAGES,
            "sweeps_per_stage": SWEEPS_PER_STAGE,
            "betas": [round(float(b), 4) for b in betas],
            "note": "3D vertex coordinates computed solely from graph shortest-path distances via stress majorization (for drawing only; zero coordinates enter the Hamiltonian).",
        },
        "arms": {},
    }

    stream_idx = 0
    for n in N_LIST:
        for arm_name, J, lam, kappa in ARMS:
            for seed_idx in range(N_SEEDS):
                rng = np.random.default_rng(child_streams[stream_idx])
                stream_idx += 1

                A = make_initial_connected_er(n, rng)
                S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(Q_SPINS, n))
                deg = A.sum(axis=1).astype(np.int32)
                cn = (A.astype(np.int32) @ A.astype(np.int32)).astype(np.int32)
                np.fill_diagonal(cn, 0)

                record_movie = (
                    n == 40
                    and seed_idx == 0
                    and arm_name in ("ferro_soft_deg", "antiferro_soft_deg", "antiferro_cn2_soft_deg")
                )
                frames: list[dict] = []
                prev_pos: np.ndarray | None = None

                def _snap(stage_label: str, beta_val: float, sweep_num: int) -> None:
                    nonlocal prev_pos
                    G_s = nx.from_numpy_array(A)
                    pos = positions(G_s, before=prev_pos, rounds=180)
                    prev_pos = pos
                    iu, iv = np.triu_indices(n, k=1)
                    mask = A[iu, iv] != 0
                    edges_list = [[int(u), int(v)] for u, v in zip(iu[mask], iv[mask])]
                    n_tri_s, n_sq_s = count_triangles_and_squares(A)
                    comps_s = list(nx.connected_components(G_s))
                    lcc_s = max(comps_s, key=len)
                    frames.append(
                        {
                            "stage": stage_label,
                            "beta": round(float(beta_val), 3),
                            "sweep": int(sweep_num),
                            "positions": packed(pos),
                            "edges": edges_list,
                            "spin0": [int(x) for x in S[0]],
                            "triangles_per_n": round(n_tri_s / float(n), 3),
                            "squares_per_n": round(n_sq_s / float(n), 3),
                            "lcc_frac": round(len(lcc_s) / float(n), 3),
                            "n_components": int(len(comps_s)),
                            "is_bipartite": bool(nx.is_bipartite(G_s)),
                        }
                    )

                if record_movie:
                    _snap("init", 0.0, 0)

                state_u64 = np.uint64(int(rng.integers(1, 2**63 - 1)))
                total_e_props = 0
                total_e_acc = 0
                total_s_props = 0
                total_s_acc = 0
                last_stage_e_acc = 0.0

                for st_idx, beta in enumerate(betas):
                    sp, sa, ep, ea, state_u64 = _run_stage_numba(
                        S, A, deg, cn, J, lam, kappa, float(beta), SWEEPS_PER_STAGE, np.uint64(state_u64)
                    )
                    total_s_props += sp
                    total_s_acc += sa
                    total_e_props += ep
                    total_e_acc += ea
                    if st_idx == N_STAGES - 1:
                        last_stage_e_acc = ea / float(ep) if ep > 0 else 0.0
                    if record_movie and st_idx in snapshot_stages:
                        _snap(f"s{st_idx+1}", float(beta), (st_idx + 1) * SWEEPS_PER_STAGE)

                # Verify incremental cn integrity at end of run
                cn_exact = A.astype(np.int32) @ A.astype(np.int32)
                np.fill_diagonal(cn_exact, 0)
                assert np.array_equal(cn, cn_exact), "Incremental cn drift detected!"
                assert np.array_equal(deg, A.sum(axis=1)), "Incremental deg drift detected!"

                metrics = measure_graph_state(S, A, J, rng)
                energy = brute_force_energy(S, A, J, lam, kappa)

                row = {
                    "arm": arm_name,
                    "n": int(n),
                    "seed": int(seed_idx),
                    "J": float(J),
                    "lam": float(lam),
                    "kappa": float(kappa),
                    "final_energy": float(energy),
                    "edge_acc_rate_total": total_e_acc / float(total_e_props),
                    "edge_acc_rate_final": last_stage_e_acc,
                    "spin_acc_rate_total": total_s_acc / float(total_s_props),
                    **metrics,
                }
                rows.append(row)

                key = f"{arm_name}_N{n}_s{seed_idx}"
                saved_arrays[f"A_{key}"] = A.astype(np.uint8)
                saved_arrays[f"S_{key}"] = S.astype(np.int8)

                if record_movie:
                    movie_data["arms"][arm_name] = {
                        "J": J,
                        "lam": lam,
                        "kappa": kappa,
                        "frames": frames,
                    }

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **saved_arrays)
    with open(OUT_DIR / "coevolving_movie_data.json", "w", encoding="utf-8") as f:
        json.dump(movie_data, f, separators=(",", ":"))

    # Aggregate statistics with 2,000-replicate deterministic bootstrap CIs
    agg: dict[str, dict[str, dict]] = {}
    ci_cols = [
        "triangles_per_n",
        "squares_per_n",
        "frustrated_edge_frac",
        "lcc_frac",
        "n_components",
        "frac_deg4",
        "mean_dist_lcc",
        "diam_lcc",
        "dist_ratio_vs_rewired",
        "cn_excess_pairs",
        "final_energy",
    ]
    for arm_name, _, _, _ in ARMS:
        agg[arm_name] = {}
        for n in N_LIST:
            sub = df[(df["arm"] == arm_name) & (df["n"] == n)]
            cell: dict[str, object] = {
                "n_runs": int(len(sub)),
                "bipartite_count": int(sub["odd_cycle_free"].sum()),
                "bipartite_frac": float(sub["odd_cycle_free"].mean()),
            }
            for col in ci_cols:
                m, lo, hi = bootstrap_ci(sub[col].to_numpy(), boot_rng)
                cell[col] = {"mean": m, "ci_lo": lo, "ci_hi": hi}
            agg[arm_name][str(n)] = cell

    # Evaluate pre-registered pass/fail gates verbatim from SPECIFICATION.md
    gates: dict[str, dict] = {}

    # H072a_g1_ferro_clique_collapse
    g1_ok = True
    g1_details = {}
    for n_str in ("40", "64"):
        f_cell = agg["ferro_soft_deg"][n_str]
        null_cell = agg["null_topo_only"][n_str]
        c_tri = (
            f_cell["triangles_per_n"]["mean"] >= 0.80
            and f_cell["triangles_per_n"]["ci_lo"] > null_cell["triangles_per_n"]["ci_hi"]
        )
        c_nonbip = f_cell["bipartite_count"] == 0
        c_frag = (
            f_cell["lcc_frac"]["mean"] <= 0.45
            and null_cell["lcc_frac"]["mean"] >= 0.90
            and f_cell["lcc_frac"]["ci_hi"] < null_cell["lcc_frac"]["ci_lo"]
        )
        ok_n = bool(c_tri and c_nonbip and c_frag)
        g1_ok = g1_ok and ok_n
        g1_details[f"N{n_str}"] = {
            "pass": ok_n,
            "tri_ok": bool(c_tri),
            "nonbip_ok": bool(c_nonbip),
            "frag_ok": bool(c_frag),
            "ferro_tri": f_cell["triangles_per_n"]["mean"],
            "ferro_lcc": f_cell["lcc_frac"]["mean"],
            "null_lcc": null_cell["lcc_frac"]["mean"],
        }
    gates["H072a_g1_ferro_clique_collapse"] = {"pass": g1_ok, "details": g1_details}

    # H072b_g2_spontaneous_bipartition
    g2_ok = True
    g2_details = {}
    for n_str in ("40", "64"):
        af_cell = agg["antiferro_soft_deg"][n_str]
        f_cell = agg["ferro_soft_deg"][n_str]
        null_cell = agg["null_topo_only"][n_str]
        c_tri = af_cell["triangles_per_n"]["mean"] <= 0.02
        c_bip = (
            af_cell["bipartite_count"] >= 10
            and f_cell["bipartite_count"] == 0
            and null_cell["bipartite_count"] <= 1
        )
        c_frust = af_cell["frustrated_edge_frac"]["mean"] <= 0.01
        ok_n = bool(c_tri and c_bip and c_frust)
        g2_ok = g2_ok and ok_n
        g2_details[f"N{n_str}"] = {
            "pass": ok_n,
            "tri_ok": bool(c_tri),
            "bip_ok": bool(c_bip),
            "frust_ok": bool(c_frust),
            "af_tri": af_cell["triangles_per_n"]["mean"],
            "af_bip": af_cell["bipartite_count"],
            "null_bip": null_cell["bipartite_count"],
            "af_frust": af_cell["frustrated_edge_frac"]["mean"],
        }
    gates["H072b_g2_spontaneous_bipartition"] = {"pass": g2_ok, "details": g2_details}

    # H072b_g3_biclique_condensation
    g3_ok = True
    g3_details = {}
    for n_str in ("40", "64"):
        af_cell = agg["antiferro_soft_deg"][n_str]
        null_cell = agg["null_topo_only"][n_str]
        sq_ratio = (
            af_cell["squares_per_n"]["mean"] / null_cell["squares_per_n"]["mean"]
            if null_cell["squares_per_n"]["mean"] > 0.0
            else float("inf")
        )
        c_sq = (
            af_cell["squares_per_n"]["mean"] >= 2.00
            and sq_ratio >= 5.0
            and af_cell["squares_per_n"]["ci_lo"] > null_cell["squares_per_n"]["ci_hi"]
        )
        c_frag = (
            af_cell["lcc_frac"]["mean"] <= 0.55
            and af_cell["lcc_frac"]["ci_hi"] < null_cell["lcc_frac"]["ci_lo"]
        )
        ok_n = bool(c_sq and c_frag)
        g3_ok = g3_ok and ok_n
        g3_details[f"N{n_str}"] = {
            "pass": ok_n,
            "sq_ok": bool(c_sq),
            "frag_ok": bool(c_frag),
            "af_sq": af_cell["squares_per_n"]["mean"],
            "null_sq": null_cell["squares_per_n"]["mean"],
            "sq_ratio": sq_ratio,
            "af_lcc": af_cell["lcc_frac"]["mean"],
            "null_lcc": null_cell["lcc_frac"]["mean"],
        }
    gates["H072b_g3_biclique_condensation"] = {"pass": g3_ok, "details": g3_details}

    # H072c_g4_connected_spontaneously_bipartite
    g4_ok = True
    g4_details = {}
    for n_str in ("40", "64"):
        cn_cell = agg["antiferro_cn2_soft_deg"][n_str]
        af_cell = agg["antiferro_soft_deg"][n_str]
        c_conn = (
            cn_cell["lcc_frac"]["mean"] >= 0.90
            and cn_cell["lcc_frac"]["ci_lo"] > af_cell["lcc_frac"]["ci_hi"]
        )
        c_bip = (
            cn_cell["triangles_per_n"]["mean"] <= 0.02
            and cn_cell["bipartite_count"] >= 10
        )
        c_sq = (
            cn_cell["squares_per_n"]["mean"] <= 1.30
            and cn_cell["squares_per_n"]["ci_hi"] < af_cell["squares_per_n"]["ci_lo"]
        )
        ok_n = bool(c_conn and c_bip and c_sq)
        g4_ok = g4_ok and ok_n
        g4_details[f"N{n_str}"] = {
            "pass": ok_n,
            "conn_ok": bool(c_conn),
            "bip_ok": bool(c_bip),
            "sq_ok": bool(c_sq),
            "cn2_lcc": cn_cell["lcc_frac"]["mean"],
            "cn2_bip": cn_cell["bipartite_count"],
            "cn2_tri": cn_cell["triangles_per_n"]["mean"],
            "cn2_sq": cn_cell["squares_per_n"]["mean"],
        }
    gates["H072c_g4_connected_spontaneously_bipartite"] = {"pass": g4_ok, "details": g4_details}

    # H072c_g5_emergent_spatial_extension
    g5_ok = True
    g5_details = {}
    for n_str in ("40", "64"):
        cn_cell = agg["antiferro_cn2_soft_deg"][n_str]
        null_cell = agg["null_topo_only"][n_str]
        c_ratio = (
            cn_cell["dist_ratio_vs_rewired"]["mean"] >= 1.15
            and cn_cell["dist_ratio_vs_rewired"]["ci_lo"] > 1.10
        )
        c_abs = cn_cell["mean_dist_lcc"]["ci_lo"] > null_cell["mean_dist_lcc"]["ci_hi"]
        ok_n = bool(c_ratio and c_abs)
        g5_ok = g5_ok and ok_n
        g5_details[f"N{n_str}"] = {
            "pass": ok_n,
            "ratio_ok": bool(c_ratio),
            "abs_ok": bool(c_abs),
            "cn2_dist_ratio": cn_cell["dist_ratio_vs_rewired"]["mean"],
            "cn2_dist_ratio_ci_lo": cn_cell["dist_ratio_vs_rewired"]["ci_lo"],
            "cn2_mean_dist": cn_cell["mean_dist_lcc"]["mean"],
            "null_mean_dist": null_cell["mean_dist_lcc"]["mean"],
        }
    gates["H072c_g5_emergent_spatial_extension"] = {"pass": g5_ok, "details": g5_details}

    hypotheses = {
        "H072a": "OBSERVED" if g1_ok else "REFUTED",
        "H072b": "OBSERVED" if (g2_ok and g3_ok) else "REFUTED",
        "H072c": "OBSERVED" if (g4_ok and g5_ok) else "REFUTED",
    }

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-024",
        "seed_stream": [24024, 47],
        "runtime_seconds": round(elapsed, 2),
        "config": {
            "q_spins": Q_SPINS,
            "n_list": list(N_LIST),
            "n_seeds": N_SEEDS,
            "n_stages": N_STAGES,
            "sweeps_per_stage": SWEEPS_PER_STAGE,
            "beta_min": BETA_MIN,
            "beta_max": BETA_MAX,
            "boot_reps": BOOT_REPS,
        },
        "arms": agg,
        "gates": gates,
        "gates_passed": int(sum(1 for g in gates.values() if g["pass"])),
        "gates_total": int(len(gates)),
        "hypotheses": hypotheses,
    }
    with open(OUT_DIR / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"EXP-024 complete in {elapsed:.2f}s | Gates: {summary['gates_passed']}/{summary['gates_total']}")
    print("Hypotheses:", json.dumps(hypotheses))
    for arm_name, _, _, _ in ARMS:
        for n_str in ("40", "64"):
            c = agg[arm_name][n_str]
            print(
                f"  {arm_name:24s} N={n_str} | tri/N={c['triangles_per_n']['mean']:.3f} "
                f"sq/N={c['squares_per_n']['mean']:.3f} bip={c['bipartite_count']:2d}/12 "
                f"frust={c['frustrated_edge_frac']['mean']:.4f} lcc={c['lcc_frac']['mean']:.3f} "
                f"deg4={c['frac_deg4']['mean']:.3f} dist={c['mean_dist_lcc']['mean']:.3f} "
                f"ratio={c['dist_ratio_vs_rewired']['mean']:.3f}"
            )


if __name__ == "__main__":
    main()
