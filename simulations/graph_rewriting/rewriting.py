"""Coordinate-free local graph rewriting rules for EXP-002."""

from __future__ import annotations

from typing import Callable

import networkx as nx
import numpy as np


RULE_NAMES = [
    "R01_edge_subdiv",
    "R02_edge_diamond",
    "R03_edge_tri_split",
    "R04_edge_fork",
    "R05_wedge_closure",
    "R06_wedge_mesh",
    "R07_tri_barycentric",
    "R08_tri_extrude",
    "R09_local_triad_attach",
    "R10_local_2hop_chord",
]


def make_initial_graph(name: str) -> nx.Graph:
    if name == "K3":
        return nx.complete_graph(3)
    if name == "C4":
        return nx.cycle_graph(4)
    if name == "K4":
        return nx.complete_graph(4)
    raise ValueError(f"Unknown initial graph: {name}")


def _next_node_id(G: nx.Graph) -> int:
    return (max(G.nodes()) + 1) if G.number_of_nodes() > 0 else 0


def _pick_random_edge(G: nx.Graph, rng: np.random.Generator) -> tuple[int, int] | None:
    edges = list(G.edges())
    if not edges:
        return None
    idx = int(rng.integers(0, len(edges)))
    u, v = edges[idx]
    return (u, v) if rng.random() < 0.5 else (v, u)


def _pick_random_wedge(G: nx.Graph, rng: np.random.Generator) -> tuple[int, int, int] | None:
    """Pick a random 2-path (x, y, z) with x != z."""
    candidates = [v for v, d in G.degree() if d >= 2]
    if not candidates:
        return None
    y = int(candidates[int(rng.integers(0, len(candidates)))])
    nbrs = list(G.neighbors(y))
    i, j = rng.choice(len(nbrs), size=2, replace=False)
    return int(nbrs[i]), y, int(nbrs[j])


def _pick_random_triangle(G: nx.Graph, rng: np.random.Generator) -> tuple[int, int, int] | None:
    """Pick a random triangle (u, v, w) locally by sampling an edge and common neighbor."""
    edges = list(G.edges())
    if not edges:
        return None
    order = rng.permutation(len(edges))
    for idx in order[: min(len(edges), 64)]:
        u, v = edges[int(idx)]
        common = list(nx.common_neighbors(G, u, v))
        if common:
            w = int(common[int(rng.integers(0, len(common)))])
            return int(u), int(v), w
    # Exhaustive fallback if graph is small/sparse
    for u, v in edges:
        common = list(nx.common_neighbors(G, u, v))
        if common:
            return int(u), int(v), int(common[0])
    return None


def _step_R01_edge_subdiv(G: nx.Graph, rng: np.random.Generator) -> bool:
    """Replace edge (u, v) with 2-path (u, w, v)."""
    e = _pick_random_edge(G, rng)
    if e is None:
        return False
    u, v = e
    w = _next_node_id(G)
    G.remove_edge(u, v)
    G.add_edge(u, w)
    G.add_edge(w, v)
    return True


def _step_R02_edge_diamond(G: nx.Graph, rng: np.random.Generator) -> bool:
    """Replace edge (u, v) with parallel 2-paths u-w1-v and u-w2-v (hierarchical diamond)."""
    e = _pick_random_edge(G, rng)
    if e is None:
        return False
    u, v = e
    w1 = _next_node_id(G)
    w2 = w1 + 1
    G.remove_edge(u, v)
    G.add_edges_from([(u, w1), (w1, v), (u, w2), (w2, v)])
    return True


def _step_R03_edge_tri_split(G: nx.Graph, rng: np.random.Generator) -> bool:
    """Keep edge (u, v) and attach a new node w forming triangle (u, v, w)."""
    e = _pick_random_edge(G, rng)
    if e is None:
        return False
    u, v = e
    w = _next_node_id(G)
    G.add_edges_from([(u, w), (v, w)])
    return True


def _step_R04_edge_fork(G: nx.Graph, rng: np.random.Generator) -> bool:
    """Subdivide (u, v) with w and sprout a dangling leaf z from w."""
    e = _pick_random_edge(G, rng)
    if e is None:
        return False
    u, v = e
    w = _next_node_id(G)
    z = w + 1
    G.remove_edge(u, v)
    G.add_edges_from([(u, w), (w, v), (w, z)])
    return True


def _step_R05_wedge_closure(G: nx.Graph, rng: np.random.Generator) -> bool:
    """Wolfram-style 2-edge rewrite: {x-y, y-z} -> {x-w, w-y, w-z, x-z}."""
    wedge = _pick_random_wedge(G, rng)
    if wedge is None:
        return False
    x, y, z = wedge
    w = _next_node_id(G)
    G.remove_edge(x, y)
    G.remove_edge(y, z)
    G.add_edges_from([(x, w), (w, y), (w, z), (x, z)])
    return True


def _step_R06_wedge_mesh(G: nx.Graph, rng: np.random.Generator) -> bool:
    """Local 2-edge mesh expansion: {x-y, y-z} -> {x-w, y-w, z-w, w-q, x-q, z-q}."""
    wedge = _pick_random_wedge(G, rng)
    if wedge is None:
        return False
    x, y, z = wedge
    w = _next_node_id(G)
    q = w + 1
    G.remove_edge(x, y)
    G.remove_edge(y, z)
    G.add_edges_from([(x, w), (y, w), (z, w), (w, q), (x, q), (z, q)])
    return True


def _step_R07_tri_barycentric(G: nx.Graph, rng: np.random.Generator) -> bool:
    """Barycentric triangle subdivision: insert centroid c inside (u,v,w) and subdivide edges or connect to vertices."""
    tri = _pick_random_triangle(G, rng)
    if tri is None:
        return False
    u, v, w = tri
    c = _next_node_id(G)
    G.add_edges_from([(c, u), (c, v), (c, w)])
    return True


def _step_R08_tri_extrude(G: nx.Graph, rng: np.random.Generator) -> bool:
    """Local prism extrusion: replace interior of triangle (u,v,w) by new triangle (a,b,c) linked to u,v,w."""
    tri = _pick_random_triangle(G, rng)
    if tri is None:
        return False
    u, v, w = tri
    a = _next_node_id(G)
    b, c = a + 1, a + 2
    G.add_edges_from([(a, b), (b, c), (c, a), (u, a), (v, b), (w, c)])
    return True


def _step_R09_local_triad_attach(G: nx.Graph, rng: np.random.Generator) -> bool:
    """Pick edge (u,v), add w linked to u, v, and one local neighbor of u (purely 2-hop local)."""
    e = _pick_random_edge(G, rng)
    if e is None:
        return False
    u, v = e
    nbrs_u = [k for k in G.neighbors(u) if k != v]
    w = _next_node_id(G)
    G.add_edges_from([(w, u), (w, v)])
    if nbrs_u:
        z = int(nbrs_u[int(rng.integers(0, len(nbrs_u)))])
        G.add_edge(w, z)
    return True


def _step_R10_local_2hop_chord(G: nx.Graph, rng: np.random.Generator) -> bool:
    """Subdivide edge (u,v) with w and connect w to a random 2-hop neighbor of u (local chord formation)."""
    e = _pick_random_edge(G, rng)
    if e is None:
        return False
    u, v = e
    w = _next_node_id(G)
    G.remove_edge(u, v)
    G.add_edges_from([(u, w), (w, v)])
    # Find 2-hop neighbors of u (neighbors of neighbors, excluding u, v, w)
    two_hop = set()
    for n1 in G.neighbors(u):
        for n2 in G.neighbors(n1):
            if n2 not in (u, v, w):
                two_hop.add(n2)
    if two_hop:
        cand = sorted(two_hop)
        z = int(cand[int(rng.integers(0, len(cand)))])
        G.add_edge(w, z)
    return True


RULE_MAP: dict[str, Callable[[nx.Graph, np.random.Generator], bool]] = {
    "R01_edge_subdiv": _step_R01_edge_subdiv,
    "R02_edge_diamond": _step_R02_edge_diamond,
    "R03_edge_tri_split": _step_R03_edge_tri_split,
    "R04_edge_fork": _step_R04_edge_fork,
    "R05_wedge_closure": _step_R05_wedge_closure,
    "R06_wedge_mesh": _step_R06_wedge_mesh,
    "R07_tri_barycentric": _step_R07_tri_barycentric,
    "R08_tri_extrude": _step_R08_tri_extrude,
    "R09_local_triad_attach": _step_R09_local_triad_attach,
    "R10_local_2hop_chord": _step_R10_local_2hop_chord,
}


def evolve_rewriting_graph(
    rule_name: str,
    init_name: str = "K3",
    target_n: int = 180,
    max_steps: int = 1000,
    seed: int = 0,
) -> tuple[nx.Graph, dict[str, int | bool]]:
    """Run local rewriting rule until |V| >= target_n or rule halts."""
    if rule_name not in RULE_MAP:
        raise ValueError(f"Unknown rule: {rule_name}")
    rng = np.random.default_rng(seed)
    G = make_initial_graph(init_name)
    step_fn = RULE_MAP[rule_name]
    steps = 0
    halted = False

    while G.number_of_nodes() < target_n and steps < max_steps:
        applied = step_fn(G, rng)
        if not applied:
            halted = True
            break
        steps += 1

    # Always work on largest connected component and relabel cleanly
    if not nx.is_connected(G):
        lcc = max(nx.connected_components(G), key=len)
        G = G.subgraph(lcc).copy()
    G = nx.convert_node_labels_to_integers(G, first_label=0)
    return G, {
        "steps_applied": steps,
        "halted_early": halted,
        "final_n": G.number_of_nodes(),
        "final_edges": G.number_of_edges(),
    }


def generate_control_graph(name: str, seed: int = 0) -> tuple[nx.Graph, float | None]:
    """Generate analytical positive/negative control graphs with known continuum dimension (or None for infinity)."""
    if name == "ctrl_1d_ring":
        return nx.cycle_graph(180), 1.0
    if name == "ctrl_2d_torus":
        return nx.convert_node_labels_to_integers(nx.grid_2d_graph(14, 14, periodic=True)), 2.0
    if name == "ctrl_2d_grid_open":
        return nx.convert_node_labels_to_integers(nx.grid_2d_graph(14, 14, periodic=False)), 2.0
    if name == "ctrl_3d_torus":
        return nx.convert_node_labels_to_integers(nx.grid_graph(dim=(6, 6, 6), periodic=True)), 3.0
    if name == "ctrl_3d_grid_open":
        return nx.convert_node_labels_to_integers(nx.grid_graph(dim=(6, 6, 6), periodic=False)), 3.0
    if name == "ctrl_binary_tree":
        # Balanced binary tree depth 7 => 255 nodes (truncate or keep depth 6 => 127, depth 7 => 255)
        return nx.convert_node_labels_to_integers(nx.balanced_tree(r=2, h=7)), None
    if name == "ctrl_erdos_renyi":
        rng = np.random.default_rng(seed)
        py_seed = int(rng.integers(0, 2**31 - 1))
        for k in range(100):
            G = nx.erdos_renyi_graph(180, 4.0 / 179.0, seed=py_seed + k)
            if nx.is_connected(G):
                return nx.convert_node_labels_to_integers(G), None
        raise RuntimeError("Failed to generate connected ER control")
    raise ValueError(f"Unknown control graph: {name}")
