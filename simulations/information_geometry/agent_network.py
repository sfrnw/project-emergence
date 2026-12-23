"""Hidden interaction graph generators and binary-agent discrete dynamics for EXP-001."""

from __future__ import annotations

import math
from typing import Any

import networkx as nx
import numpy as np
from numba import njit


GRAPH_FAMILIES = [
    "lattice_2d",
    "tree",
    "regular",
    "small_world",
    "scale_free",
    "erdos_renyi",
    "dynamic_rewiring",
]


def _ensure_relabeled_int_nodes(G: nx.Graph) -> nx.Graph:
    return nx.convert_node_labels_to_integers(G, first_label=0)


def generate_graph(family: str, n: int = 36, seed: int = 0) -> nx.Graph:
    """Generate a connected undirected graph from one of the 7 EXP-001 families.

    No spatial coordinates are exposed to agents or observers.
    """
    rng = np.random.default_rng(seed)
    py_seed = int(rng.integers(0, 2**31 - 1))

    if family in ("lattice_2d", "dynamic_rewiring"):
        side = int(round(math.sqrt(n)))
        if side * side != n:
            raise ValueError(f"{family} requires perfect square n, got {n}")
        G = nx.grid_2d_graph(side, side, periodic=False)
        return _ensure_relabeled_int_nodes(G)

    if family == "tree":
        # Random labeled tree on n nodes (Prüfer sequence / uniform spanning tree)
        G = nx.random_labeled_tree(n, seed=py_seed)
        return _ensure_relabeled_int_nodes(G)

    if family == "regular":
        deg = 4 if n > 4 else 2
        if (n * deg) % 2 != 0:
            deg = 2
        for attempt in range(50):
            G = nx.random_regular_graph(deg, n, seed=py_seed + attempt)
            if nx.is_connected(G):
                return _ensure_relabeled_int_nodes(G)
        raise RuntimeError(f"Failed to generate connected {deg}-regular graph for n={n}")

    if family == "small_world":
        k = 4 if n > 4 else 2
        G = nx.connected_watts_strogatz_graph(n, k, p=0.15, tries=200, seed=py_seed)
        return _ensure_relabeled_int_nodes(G)

    if family == "scale_free":
        m = 2 if n > 4 else 1
        G = nx.barabasi_albert_graph(n, m, seed=py_seed)
        return _ensure_relabeled_int_nodes(G)

    if family == "erdos_renyi":
        p = min(0.95, 4.0 / max(n - 1, 1))
        for attempt in range(200):
            G = nx.erdos_renyi_graph(n, p, seed=py_seed + attempt)
            if nx.is_connected(G):
                return _ensure_relabeled_int_nodes(G)
        # Fallback: increase p slightly if rare disconnection occurs
        p_hi = min(0.95, 5.0 / max(n - 1, 1))
        for attempt in range(200):
            G = nx.erdos_renyi_graph(n, p_hi, seed=py_seed + 1000 + attempt)
            if nx.is_connected(G):
                return _ensure_relabeled_int_nodes(G)
        raise RuntimeError(f"Failed to generate connected ER graph for n={n}")

    raise ValueError(f"Unknown graph family: {family}")


def graph_to_csr(G: nx.Graph) -> tuple[np.ndarray, np.ndarray]:
    """Convert an integer-labeled NetworkX graph to CSR adjacency arrays for Numba."""
    n = G.number_of_nodes()
    indptr = np.zeros(n + 1, dtype=np.int32)
    neighbors_list: list[int] = []
    for u in range(n):
        nbrs = list(G.neighbors(u))
        neighbors_list.extend(nbrs)
        indptr[u + 1] = len(neighbors_list)
    indices = np.array(neighbors_list, dtype=np.int32)
    return indptr, indices


@njit(cache=True)
def _glauber_ising_numba(
    indptr: np.ndarray,
    indices: np.ndarray,
    beta: float,
    n_burn: int,
    n_samples: int,
    thin: int,
    seed: int,
) -> np.ndarray:
    np.random.seed(seed)
    n = len(indptr) - 1
    spins = np.empty(n, dtype=np.int8)
    for i in range(n):
        spins[i] = 1 if np.random.random() < 0.5 else -1

    # Burn-in sweeps
    for _ in range(n_burn):
        for _ in range(n):
            u = np.random.randint(0, n)
            h = 0.0
            for idx in range(indptr[u], indptr[u + 1]):
                h += spins[indices[idx]]
            p_plus = 1.0 / (1.0 + math.exp(-2.0 * beta * h))
            spins[u] = 1 if np.random.random() < p_plus else -1

    history = np.empty((n_samples, n), dtype=np.uint8)
    for s in range(n_samples):
        for _ in range(thin):
            for _ in range(n):
                u = np.random.randint(0, n)
                h = 0.0
                for idx in range(indptr[u], indptr[u + 1]):
                    h += spins[indices[idx]]
                p_plus = 1.0 / (1.0 + math.exp(-2.0 * beta * h))
                spins[u] = 1 if np.random.random() < p_plus else -1
        for i in range(n):
            history[s, i] = 1 if spins[i] > 0 else 0

    return history


@njit(cache=True)
def _noisy_majority_numba(
    indptr: np.ndarray,
    indices: np.ndarray,
    noise_p: float,
    n_burn: int,
    n_samples: int,
    thin: int,
    seed: int,
) -> np.ndarray:
    np.random.seed(seed)
    n = len(indptr) - 1
    spins = np.empty(n, dtype=np.int8)
    for i in range(n):
        spins[i] = 1 if np.random.random() < 0.5 else -1

    total_steps = n_burn + n_samples * thin
    history = np.empty((n_samples, n), dtype=np.uint8)
    sample_idx = 0

    for step in range(total_steps):
        for _ in range(n):
            u = np.random.randint(0, n)
            h = 0
            for idx in range(indptr[u], indptr[u + 1]):
                h += spins[indices[idx]]
            if h > 0:
                target = 1
            elif h < 0:
                target = -1
            else:
                target = 1 if np.random.random() < 0.5 else -1
            if np.random.random() < noise_p:
                target = -target
            spins[u] = target

        if step >= n_burn and ((step - n_burn) % thin == 0):
            if sample_idx < n_samples:
                for i in range(n):
                    history[sample_idx, i] = 1 if spins[i] > 0 else 0
                sample_idx += 1

    return history


def simulate_glauber_ising(
    G: nx.Graph,
    beta: float = 0.30,
    n_burn: int = 200,
    n_samples: int = 1500,
    thin: int = 2,
    seed: int = 0,
) -> np.ndarray:
    """Run asynchronous Glauber Ising dynamics on G and return binary history (T, N)."""
    indptr, indices = graph_to_csr(G)
    return _glauber_ising_numba(indptr, indices, float(beta), int(n_burn), int(n_samples), int(thin), int(seed))


def simulate_noisy_majority(
    G: nx.Graph,
    noise_p: float = 0.25,
    n_burn: int = 200,
    n_samples: int = 1500,
    thin: int = 2,
    seed: int = 0,
) -> np.ndarray:
    """Run asynchronous noisy-majority dynamics on G and return binary history (T, N)."""
    indptr, indices = graph_to_csr(G)
    return _noisy_majority_numba(indptr, indices, float(noise_p), int(n_burn), int(n_samples), int(thin), int(seed))


def simulate_dynamic_glauber(
    G_init: nx.Graph,
    beta: float = 0.30,
    n_burn: int = 200,
    n_samples: int = 1500,
    thin: int = 2,
    rewire_interval: int = 50,
    swaps_per_interval: int = 2,
    seed: int = 0,
) -> tuple[np.ndarray, nx.Graph, np.ndarray]:
    """Run Glauber dynamics while periodically rewiring edges via connected double-edge swaps.

    Returns (history, final_graph, mean_shortest_path_distance_over_epochs).
    """
    rng = np.random.default_rng(seed)
    G_curr = G_init.copy()
    n = G_curr.number_of_nodes()

    # Initial burn-in on G_init
    indptr, indices = graph_to_csr(G_curr)
    burn_hist = _glauber_ising_numba(indptr, indices, float(beta), int(n_burn), 1, 1, int(rng.integers(0, 2**31 - 1)))
    spins = np.where(burn_hist[-1] == 1, 1, -1).astype(np.int8)

    history = np.empty((n_samples, n), dtype=np.uint8)
    d_accum = np.zeros((n, n), dtype=np.float64)
    n_epochs = 0

    pos = 0
    while pos < n_samples:
        chunk = min(rewire_interval, n_samples - pos)
        indptr, indices = graph_to_csr(G_curr)
        # Continue from current spins using small Python-wrapped numba step
        chunk_hist, spins = _glauber_continue_numba(
            indptr, indices, spins, float(beta), int(chunk), int(thin), int(rng.integers(0, 2**31 - 1))
        )
        history[pos : pos + chunk] = chunk_hist
        d_accum += shortest_path_matrix(G_curr) * chunk
        n_epochs += chunk
        pos += chunk

        if pos < n_samples:
            try:
                nx.connected_double_edge_swap(G_curr, nswap=swaps_per_interval, seed=int(rng.integers(0, 2**31 - 1)))
            except (nx.NetworkXError, nx.NetworkXAlgorithmError):
                pass

    d_mean = d_accum / max(n_epochs, 1)
    return history, G_curr, d_mean


@njit(cache=True)
def _glauber_continue_numba(
    indptr: np.ndarray,
    indices: np.ndarray,
    spins_init: np.ndarray,
    beta: float,
    n_samples: int,
    thin: int,
    seed: int,
) -> tuple[np.ndarray, np.ndarray]:
    np.random.seed(seed)
    n = len(indptr) - 1
    spins = spins_init.copy()
    history = np.empty((n_samples, n), dtype=np.uint8)
    for s in range(n_samples):
        for _ in range(thin):
            for _ in range(n):
                u = np.random.randint(0, n)
                h = 0.0
                for idx in range(indptr[u], indptr[u + 1]):
                    h += spins[indices[idx]]
                p_plus = 1.0 / (1.0 + math.exp(-2.0 * beta * h))
                spins[u] = 1 if np.random.random() < p_plus else -1
        for i in range(n):
            history[s, i] = 1 if spins[i] > 0 else 0
    return history, spins


def shuffle_histories(history: np.ndarray, seed: int = 0) -> np.ndarray:
    """Negative control: independently permute each agent's timeline, preserving exact marginals."""
    rng = np.random.default_rng(seed)
    shuffled = history.copy()
    for j in range(shuffled.shape[1]):
        rng.shuffle(shuffled[:, j])
    return shuffled


def shortest_path_matrix(G: nx.Graph) -> np.ndarray:
    """Exact all-pairs shortest path distance matrix d_G."""
    n = G.number_of_nodes()
    D = np.full((n, n), np.inf, dtype=np.float64)
    for u, lengths in nx.all_pairs_shortest_path_length(G):
        for v, dist in lengths.items():
            D[u, v] = float(dist)
    return D


def diffusion_distance_matrix(G: nx.Graph, tau: int = 4) -> np.ndarray:
    """Lazy random-walk diffusion distance D_tau(i,j) on connected undirected graph G."""
    n = G.number_of_nodes()
    A = nx.to_numpy_array(G, nodelist=range(n), dtype=np.float64)
    deg = A.sum(axis=1)
    if np.any(deg == 0):
        raise ValueError("Graph has isolated vertices; diffusion distance undefined.")
    P = 0.5 * (np.eye(n) + A / deg[:, None])
    P_tau = np.linalg.matrix_power(P, tau)
    pi = deg / deg.sum()
    # Weighted Euclidean distance between rows of P^tau with weights 1/pi
    scaled = P_tau / np.sqrt(pi)[None, :]
    sq_norms = np.sum(scaled * scaled, axis=1)
    dist_sq = np.maximum(0.0, sq_norms[:, None] + sq_norms[None, :] - 2.0 * (scaled @ scaled.T))
    D = np.sqrt(dist_sq)
    np.fill_diagonal(D, 0.0)
    return D


def graph_summary_stats(G: nx.Graph) -> dict[str, Any]:
    """Basic structural descriptors of a graph."""
    degs = [d for _, d in G.degree()]
    return {
        "n_nodes": G.number_of_nodes(),
        "n_edges": G.number_of_edges(),
        "mean_degree": float(np.mean(degs)),
        "max_degree": int(np.max(degs)),
        "diameter": int(nx.diameter(G)) if nx.is_connected(G) else -1,
        "avg_shortest_path": float(nx.average_shortest_path_length(G)) if nx.is_connected(G) else -1.0,
        "avg_clustering": float(nx.average_clustering(G)),
    }
