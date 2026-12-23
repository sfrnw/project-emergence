"""Build the machine-readable Knowledge Graph for Project Emergence (Section 15)."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Any


TODAY = dt.date.today().isoformat()

VALID_NODE_TYPES = {
    "Concept",
    "Theory",
    "Hypothesis",
    "Paper",
    "Researcher",
    "Equation",
    "Experiment",
    "Observation",
    "Counterexample",
    "Open question",
}

VALID_EDGE_TYPES = {
    "Supports",
    "Contradicts",
    "Generalizes",
    "Depends on",
    "Is derived from",
    "Is analogous to",
    "Is mathematically equivalent to",
    "Is experimentally tested by",
    "Is reproduced by",
}


def build_initial_knowledge_graph(root: Path, extra_nodes: list[dict[str, Any]] | None = None, extra_edges: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    papers_path = root / "literature" / "verified_papers.json"
    papers = json.loads(papers_path.read_text(encoding="utf-8")) if papers_path.exists() else []

    nodes: list[dict[str, Any]] = [
        # Core Concepts
        {"id": "concept:metric_space", "type": "Concept", "label": "Metric Space & Triangle Inequality", "epistemic_status": "ESTABLISHED"},
        {"id": "concept:variation_of_information", "type": "Concept", "label": "Variation of Information (VI / NVI)", "epistemic_status": "ESTABLISHED"},
        {"id": "concept:mutual_information", "type": "Concept", "label": "Mutual Information I(X;Y)", "epistemic_status": "ESTABLISHED"},
        {"id": "concept:diffusion_distance", "type": "Concept", "label": "Graph Diffusion Distance", "epistemic_status": "ESTABLISHED"},
        {"id": "concept:spectral_dimension", "type": "Concept", "label": "Spectral Dimension d_S(t)", "epistemic_status": "ESTABLISHED"},
        {"id": "concept:volume_growth_dimension", "type": "Concept", "label": "Volume-Growth (Hausdorff) Dimension d_V(r)", "epistemic_status": "ESTABLISHED"},
        {"id": "concept:ollivier_ricci", "type": "Concept", "label": "Ollivier-Ricci Graph Curvature", "epistemic_status": "ESTABLISHED"},
        {"id": "concept:causal_invariance", "type": "Concept", "label": "Causal Invariance", "epistemic_status": "ESTABLISHED"},
        {"id": "concept:emergent_geometry", "type": "Concept", "label": "Emergent Geometry from Information", "epistemic_status": "HYPOTHESIS"},
        {"id": "concept:ising_structure_learning", "type": "Concept", "label": "Ising / Graphical Model Structure Learning", "epistemic_status": "ESTABLISHED"},
        {"id": "concept:phase_collapse", "type": "Concept", "label": "High-Noise & Frozen-Phase Geometric Collapse", "epistemic_status": "HYPOTHESIS"},
        # Theories
        {"id": "theory:wolfram_physics", "type": "Theory", "label": "Wolfram Hypergraph Rewriting Model", "epistemic_status": "SPECULATION"},
        {"id": "theory:ads_cft_entanglement", "type": "Theory", "label": "Holographic Entanglement-Geometry (AdS/CFT)", "epistemic_status": "ESTABLISHED"},
        {"id": "theory:causal_sets", "type": "Theory", "label": "Causal Set Theory", "epistemic_status": "HYPOTHESIS"},
        {"id": "theory:cdt", "type": "Theory", "label": "Causal Dynamical Triangulations (CDT)", "epistemic_status": "HYPOTHESIS"},
        {"id": "theory:thermodynamic_gravity", "type": "Theory", "label": "Jacobson Thermodynamic Gravity", "epistemic_status": "DERIVED"},
        {"id": "theory:padic_holography", "type": "Theory", "label": "p-Adic AdS/CFT (Bruhat-Tits Trees)", "epistemic_status": "DERIVED"},
        {"id": "theory:iit", "type": "Theory", "label": "Integrated Information Theory (IIT)", "epistemic_status": "HYPOTHESIS"},
        # Researchers
        {"id": "researcher:shannon", "type": "Researcher", "label": "Claude E. Shannon", "epistemic_status": "ESTABLISHED"},
        {"id": "researcher:wolfram", "type": "Researcher", "label": "Stephen Wolfram", "epistemic_status": "ESTABLISHED"},
        {"id": "researcher:van_raamsdonk", "type": "Researcher", "label": "Mark Van Raamsdonk", "epistemic_status": "ESTABLISHED"},
        {"id": "researcher:jacobson", "type": "Researcher", "label": "Ted Jacobson", "epistemic_status": "ESTABLISHED"},
        {"id": "researcher:ollivier", "type": "Researcher", "label": "Yann Ollivier", "epistemic_status": "ESTABLISHED"},
        {"id": "researcher:aaronson", "type": "Researcher", "label": "Scott Aaronson", "epistemic_status": "ESTABLISHED"},
        {"id": "researcher:connes", "type": "Researcher", "label": "Alain Connes", "epistemic_status": "ESTABLISHED"},
        # Key Equations
        {"id": "eq:vi_metric", "type": "Equation", "label": "d_VI(X,Y) = H(X,Y) - I(X;Y)", "epistemic_status": "ESTABLISHED"},
        {"id": "eq:tree_ising_corr", "type": "Equation", "label": "rho(i,j) = tanh(beta)^d_T(i,j) on trees", "epistemic_status": "ESTABLISHED"},
        {"id": "eq:spectral_dim", "type": "Equation", "label": "d_S(t) = -2 d ln P(t) / d ln t", "epistemic_status": "ESTABLISHED"},
        {"id": "eq:ryu_takayanagi", "type": "Equation", "label": "S_A = Area(gamma_A) / (4 G_N)", "epistemic_status": "ESTABLISHED"},
        {"id": "eq:ollivier_ricci", "type": "Equation", "label": "kappa(x,y) = 1 - W_1(m_x, m_y) / d(x,y)", "epistemic_status": "ESTABLISHED"},
        # Active Hypotheses
        {"id": "hyp:H001", "type": "Hypothesis", "label": "H001: Proven information/correlation metrics satisfy triangle inequality empirically while naive proxies fail", "epistemic_status": "HYPOTHESIS"},
        {"id": "hyp:H002", "type": "Hypothesis", "label": "H002: Pairwise information distances recover hidden graph geometry above null controls in intermediate coupling", "epistemic_status": "HYPOTHESIS"},
        {"id": "hyp:H003", "type": "Hypothesis", "label": "H003: Non-Euclidean topologies & dynamic rewiring degrade global geodesic recovery; log-decay proxies trade metricity for linearity", "epistemic_status": "HYPOTHESIS"},
        {"id": "hyp:H004", "type": "Hypothesis", "label": "H004: Emergent geometry collapses in both weak-coupling noise and strong-coupling frozen regimes", "epistemic_status": "HYPOTHESIS"},
        {"id": "hyp:H005", "type": "Hypothesis", "label": "H005: Generic local graph rewriting rarely yields stable low-dimensional plateaus across both d_V and d_S", "epistemic_status": "HYPOTHESIS"},
        # Experiments
        {"id": "exp:EXP-001", "type": "Experiment", "label": "EXP-001: Emergent Geometry from Information", "epistemic_status": "HYPOTHESIS"},
        {"id": "exp:EXP-002", "type": "Experiment", "label": "EXP-002: Emergent Dimensionality in Graph Rewriting", "epistemic_status": "HYPOTHESIS"},
        # Counterexamples
        {"id": "cex:naive_corr_triangle", "type": "Counterexample", "label": "d(i,j) = 1 - |rho_ij| violates triangle inequality", "epistemic_status": "ESTABLISHED"},
        {"id": "cex:iit_expander", "type": "Counterexample", "label": "Aaronson expander-graph grid yields unbounded IIT Phi", "epistemic_status": "ESTABLISHED"},
        # Open Questions
        {"id": "rq:RQ01", "type": "Open question", "label": "RQ01: Distance function from statistical dependencies", "epistemic_status": "UNKNOWN"},
        {"id": "rq:RQ02", "type": "Open question", "label": "RQ02: Spatial dimensionality from graph rewriting", "epistemic_status": "UNKNOWN"},
        {"id": "rq:RQ14", "type": "Open question", "label": "RQ14: Internal observer geometry reconstruction", "epistemic_status": "UNKNOWN"},
        {"id": "rq:RQ15", "type": "Open question", "label": "RQ15: Conditions where the central hypothesis fails", "epistemic_status": "UNKNOWN"},
    ]

    # Add all verified papers as Paper nodes
    for p in papers:
        nodes.append(
            {
                "id": f"paper:{p['key']}",
                "type": "Paper",
                "label": f"{p['title']} ({p['year']})",
                "doi": p.get("doi"),
                "arxiv": p.get("arxiv"),
                "domain": p.get("domain"),
                "review_depth": p.get("review_depth"),
                "epistemic_status": "ESTABLISHED",
            }
        )

    edges: list[dict[str, Any]] = [
        {
            "source": "paper:meila2007comparing",
            "target": "eq:vi_metric",
            "type": "Supports",
            "evidence": "Proves VI satisfies non-negativity, symmetry, identity up to bijection, and triangle inequality.",
            "confidence": 0.99,
            "source_ref": "DOI:10.1016/j.jmva.2006.11.013",
            "date": TODAY,
            "epistemic_status": "ESTABLISHED",
        },
        {
            "source": "eq:vi_metric",
            "target": "concept:metric_space",
            "type": "Is derived from",
            "evidence": "Chain rule of Shannon entropy implies H(X|Z) <= H(X|Y) + H(Y|Z).",
            "confidence": 0.99,
            "source_ref": "paper:shannon1948mathematical; paper:meila2007comparing",
            "date": TODAY,
            "epistemic_status": "ESTABLISHED",
        },
        {
            "source": "paper:cao2017space",
            "target": "concept:emergent_geometry",
            "type": "Supports",
            "evidence": "Demonstrates MDS reconstruction of lattice geometry from -log(I/I_0) in entanglement-area-law states.",
            "confidence": 0.75,
            "source_ref": "arXiv:1606.08444",
            "date": TODAY,
            "epistemic_status": "DERIVED",
        },
        {
            "source": "concept:emergent_geometry",
            "target": "concept:ising_structure_learning",
            "type": "Is analogous to",
            "evidence": "Classical graph distance recovery from binary state trajectories parallels graphical model structure learning (Chow-Liu, Santhanam-Wainwright, Bresler).",
            "confidence": 0.95,
            "source_ref": "paper:chow1968approximating; paper:santhanam2012information; paper:bresler2015efficiently",
            "date": TODAY,
            "epistemic_status": "ESTABLISHED",
        },
        {
            "source": "theory:ads_cft_entanglement",
            "target": "concept:emergent_geometry",
            "type": "Is analogous to",
            "evidence": "Classical mutual-information geometry on graphs is only a conceptual analogy to holographic Ryu-Takayanagi duality, not an equivalence.",
            "confidence": 0.90,
            "source_ref": "paper:ryu2006holographic; paper:vanraamsdonk2010building",
            "date": TODAY,
            "epistemic_status": "ANALOGY",
        },
        {
            "source": "paper:aaronson2002nks",
            "target": "theory:wolfram_physics",
            "type": "Contradicts",
            "evidence": "Demonstrates conflict between local deterministic cellular-automaton threads and Bell inequality + special relativity constraints.",
            "confidence": 0.85,
            "source_ref": "arXiv:quant-ph/0206089",
            "date": TODAY,
            "epistemic_status": "DERIVED",
        },
        {
            "source": "cex:iit_expander",
            "target": "theory:iit",
            "type": "Contradicts",
            "evidence": "Inactive expander-graph logic gate grids achieve unbounded Phi, challenging ontological claims of IIT.",
            "confidence": 0.85,
            "source_ref": "paper:mediano2022integrated",
            "date": TODAY,
            "epistemic_status": "ESTABLISHED",
        },
        {
            "source": "paper:vanderhoorn2021ollivier",
            "target": "concept:ollivier_ricci",
            "type": "Depends on",
            "evidence": "Proves continuum Ricci curvature convergence only under strict mesoscopic random geometric graph scaling on smooth manifolds.",
            "confidence": 0.95,
            "source_ref": "arXiv:2008.01209",
            "date": TODAY,
            "epistemic_status": "ESTABLISHED",
        },
        {
            "source": "paper:ambjorn2005spectral",
            "target": "eq:spectral_dim",
            "type": "Supports",
            "evidence": "Uses scale-dependent spectral dimension d_S(t) = -2 d ln P(t)/d ln t to diagnose emergent dimensionality in CDT.",
            "confidence": 0.95,
            "source_ref": "arXiv:hep-th/0505113",
            "date": TODAY,
            "epistemic_status": "ESTABLISHED",
        },
        {
            "source": "cex:naive_corr_triangle",
            "target": "concept:metric_space",
            "type": "Contradicts",
            "evidence": "1 - |rho| fails triangle inequality whenever rho_12=rho_23=0.6 and rho_13=0.",
            "confidence": 0.99,
            "source_ref": "mathematics/definitions/metric_and_information_distances.md",
            "date": TODAY,
            "epistemic_status": "ESTABLISHED",
        },
        {
            "source": "hyp:H001",
            "target": "exp:EXP-001",
            "type": "Is experimentally tested by",
            "evidence": "Pre-registered metric axiom audit across 9 distance candidates and 7 graph families.",
            "confidence": 1.0,
            "source_ref": "experiments/EXP-001/SPECIFICATION.md",
            "date": TODAY,
            "epistemic_status": "HYPOTHESIS",
        },
        {
            "source": "hyp:H002",
            "target": "exp:EXP-001",
            "type": "Is experimentally tested by",
            "evidence": "Pre-registered comparison against shuffled histories and randomized graphs across 30 seeds.",
            "confidence": 1.0,
            "source_ref": "experiments/EXP-001/SPECIFICATION.md",
            "date": TODAY,
            "epistemic_status": "HYPOTHESIS",
        },
        {
            "source": "hyp:H003",
            "target": "exp:EXP-001",
            "type": "Is experimentally tested by",
            "evidence": "Cross-topology evaluation comparing lattice/tree controls against ER, regular, small-world, scale-free, and dynamic graphs.",
            "confidence": 1.0,
            "source_ref": "experiments/EXP-001/SPECIFICATION.md",
            "date": TODAY,
            "epistemic_status": "HYPOTHESIS",
        },
        {
            "source": "hyp:H004",
            "target": "exp:EXP-001",
            "type": "Is experimentally tested by",
            "evidence": "Coupling-strength sweep beta in [0.05, 1.0] testing noise floor and ferromagnetic freezing collapse.",
            "confidence": 1.0,
            "source_ref": "experiments/EXP-001/SPECIFICATION.md",
            "date": TODAY,
            "epistemic_status": "HYPOTHESIS",
        },
        {
            "source": "hyp:H005",
            "target": "exp:EXP-002",
            "type": "Is experimentally tested by",
            "evidence": "Multi-rule graph rewriting dimensionality survey measuring d_V(r) and d_S(t) without cherry-picking.",
            "confidence": 1.0,
            "source_ref": "experiments/EXP-002/SPECIFICATION.md",
            "date": TODAY,
            "epistemic_status": "HYPOTHESIS",
        },
        {
            "source": "rq:RQ01",
            "target": "exp:EXP-001",
            "type": "Is experimentally tested by",
            "evidence": "Primary experiment for RQ01.",
            "confidence": 1.0,
            "source_ref": "OPEN_QUESTIONS.md",
            "date": TODAY,
            "epistemic_status": "HYPOTHESIS",
        },
        {
            "source": "rq:RQ02",
            "target": "exp:EXP-002",
            "type": "Is experimentally tested by",
            "evidence": "Primary experiment for RQ02.",
            "confidence": 1.0,
            "source_ref": "OPEN_QUESTIONS.md",
            "date": TODAY,
            "epistemic_status": "HYPOTHESIS",
        },
    ]

    if extra_nodes:
        nodes.extend(extra_nodes)
    if extra_edges:
        edges.extend(extra_edges)

    # Validate schema strictly
    node_ids = set()
    for n in nodes:
        assert n["type"] in VALID_NODE_TYPES, f"Invalid node type: {n['type']}"
        assert n["id"] not in node_ids, f"Duplicate node id: {n['id']}"
        node_ids.add(n["id"])
    for e in edges:
        assert e["type"] in VALID_EDGE_TYPES, f"Invalid edge type: {e['type']}"
        assert e["source"] in node_ids, f"Missing source node: {e['source']}"
        assert e["target"] in node_ids, f"Missing target node: {e['target']}"
        for req in ("evidence", "confidence", "source_ref", "date", "epistemic_status"):
            assert req in e, f"Edge missing {req}: {e}"

    kg = {
        "schema_version": "1.0",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "node_count": len(nodes),
        "edge_count": len(edges),
        "nodes": nodes,
        "edges": edges,
    }
    out_path = root / "knowledge" / "knowledge_graph.json"
    out_path.write_text(json.dumps(kg, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote validated knowledge graph: {len(nodes)} nodes, {len(edges)} edges -> {out_path}")
    return kg


if __name__ == "__main__":
    build_initial_knowledge_graph(Path(__file__).resolve().parents[2])
