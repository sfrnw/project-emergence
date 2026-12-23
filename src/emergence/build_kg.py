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
    s1_nodes = [
        {"id": "obs:exp001_proven_metrics_pass", "type": "Observation", "label": "All 5 proven metrics (d_VI, d_NVI, d_JSD_prof, d_corr_euclid, d_corr_sine) had 0 triangle violations across 5,670 trials + F1", "epistemic_status": "REPRODUCED"},
        {"id": "obs:exp001_log_proxies_fail", "type": "Observation", "label": "d_neglog_MI (65.7% runs) and d_neglog_corr (99.7% runs) violate triangle inequality in finite samples", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp001_jsd_prof_gain", "type": "Observation", "label": "d_JSD_prof (Hilbertian MI-profile metric) achieves rho_S=0.916 on lattice_2d vs 0.821 for d_NVI", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp001_tree_no_high_beta_collapse", "type": "Observation", "label": "Acyclic trees (beta_c=inf) show no high-beta collapse (rho_S -> 0.919 at beta=1.0), unlike cyclic graphs", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp001_N_horizon_decay", "type": "Observation", "label": "Global Spearman rho_S decays monotonically with N (16->64) at fixed beta due to finite correlation length xi", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp002_no_3d_preference", "type": "Observation", "label": "Across 420 valid runs of 10 rewriting rules, median d_S=1.85, d_V=1.91; 0/10 rules converge to d>=1.5 manifold after drift audit", "epistemic_status": "OBSERVED"},
        {"id": "cex:gks_enforces_1_minus_rho", "type": "Counterexample", "label": "Griffiths' Second Inequality forces 1-|rho| to pass triangle inequality on ferromagnetic Ising (confounds H1)", "epistemic_status": "ESTABLISHED"},
        {"id": "cex:d_vi_hub_entropy_leak", "type": "Counterexample", "label": "Unnormalized d_VI yields AUROC=0.627 on temporally shuffled scale_free histories via hub marginal entropy", "epistemic_status": "OBSERVED"},
        {"id": "cex:er_mimics_3d_spectral", "type": "Counterexample", "label": "Non-geometric ER random graph (N=180) yields d_S=3.535, mimicking finite 3D torus (3.576)", "epistemic_status": "OBSERVED"},
        {"id": "cex:r07_apollonian_drift", "type": "Counterexample", "label": "R07_tri_barycentric (Random Apollonian) passes static N=180 manifold check yet drifts +0.908 in d_V from N=80->320", "epistemic_status": "OBSERVED"},
        {"id": "hyp:H006", "type": "Hypothesis", "label": "H006: Wolff cluster sampling separates true thermodynamic locking from Glauber non-ergodicity", "epistemic_status": "HYPOTHESIS"},
        {"id": "hyp:H007", "type": "Hypothesis", "label": "H007: Matched rho_nn collapses cross-topology recovery onto diam(G)/xi", "epistemic_status": "HYPOTHESIS"},
        {"id": "hyp:H008", "type": "Hypothesis", "label": "H008: Local-edge geodesic stitching overcomes correlation-length horizon as N grows", "epistemic_status": "HYPOTHESIS"},
        {"id": "hyp:H010", "type": "Hypothesis", "label": "H010: Large-N (1024-4096) spectral and vertex-link tests separate manifolds from fractals", "epistemic_status": "HYPOTHESIS"},
        {"id": "hyp:H011", "type": "Hypothesis", "label": "H011: Bijective Margolus CA exhibits coarse-grained entropy growth without microscopic information loss", "epistemic_status": "HYPOTHESIS"},
    ]
    s1_edges = [
        {"source": "obs:exp001_proven_metrics_pass", "target": "hyp:H001", "type": "Supports", "evidence": "0 violations across 5,670 trials + F1 for all 5 proven metrics.", "confidence": 0.99, "source_ref": "results/EXP-001/summary.json", "date": TODAY, "epistemic_status": "REPRODUCED"},
        {"source": "cex:gks_enforces_1_minus_rho", "target": "hyp:H001", "type": "Contradicts", "evidence": "1-|rho| and d_TV_ind had 0 violations on ferromagnetic Ising due to Griffiths' 2nd inequality.", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session1.md", "date": TODAY, "epistemic_status": "ESTABLISHED"},
        {"source": "obs:exp001_log_proxies_fail", "target": "paper:cao2017space", "type": "Contradicts", "evidence": "Finite-sample -log(I) and -log|rho| frequently violate triangle inequality (65.7%-99.7% of runs).", "confidence": 0.95, "source_ref": "results/EXP-001/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp001_jsd_prof_gain", "target": "concept:diffusion_distance", "type": "Is analogous to", "evidence": "d_JSD_prof acts as an observer-computable empirical diffusion metric on MI rows.", "confidence": 0.90, "source_ref": "results/EXP-001/main_summary.csv", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:d_vi_hub_entropy_leak", "target": "hyp:H002", "type": "Contradicts", "evidence": "Unnormalized d_VI leaks hub degree on shuffled scale-free histories (AUROC=0.627).", "confidence": 0.98, "source_ref": "reports/negative_results/adversarial_review_session1.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp001_tree_no_high_beta_collapse", "target": "hyp:H004", "type": "Contradicts", "evidence": "Trees have beta_c=inf and climb monotonically to rho_S=0.919 at beta=1.00, refuting universal collapse.", "confidence": 0.99, "source_ref": "results/EXP-001/beta_sweep.csv", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp001_N_horizon_decay", "target": "rq:RQ15", "type": "Supports", "evidence": "Documents finite correlation-length epistemic horizon as N grows at fixed beta.", "confidence": 0.95, "source_ref": "results/EXP-001/N_sweep.csv", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:er_mimics_3d_spectral", "target": "hyp:H005", "type": "Contradicts", "evidence": "Finite-N ER random graph mimics 3D torus d_S; 6^3 3D torus failed +-0.35 pre-registered calibration.", "confidence": 0.98, "source_ref": "results/EXP-002/controls.csv", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:r07_apollonian_drift", "target": "obs:exp002_no_3d_preference", "type": "Supports", "evidence": "Size scaling N=80->320 exposes R07/R09 as small-world hubs rather than finite manifolds.", "confidence": 0.95, "source_ref": "results/EXP-002/size_scaling.csv", "date": TODAY, "epistemic_status": "OBSERVED"},
    ]
    build_initial_knowledge_graph(Path(__file__).resolve().parents[2], extra_nodes=s1_nodes, extra_edges=s1_edges)
