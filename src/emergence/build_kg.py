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
        {"id": "hyp:H011", "type": "Hypothesis", "label": "H011: Bijective Margolus CA exhibits coarse-grained entropy growth without microscopic information loss", "epistemic_status": "REPRODUCED"},
        # Session 2 Experiments, Observations, Counterexamples & New Session 3 Hypotheses
        {"id": "exp:EXP-001b", "type": "Experiment", "label": "EXP-001b: Wolff Clusters, Matched rho_nn, Geodesic Stitching & Collider Metricity", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-002b", "type": "Experiment", "label": "EXP-002b: Large-N (1024-1728) Recalibration & Update-Order Invariance", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-003", "type": "Experiment", "label": "EXP-003: Emergent Arrow of Time & Causal Light Cone in Reversible Margolus CA", "epistemic_status": "REPRODUCED"},
        {"id": "exp:EXP-004", "type": "Experiment", "label": "EXP-004: Observer-Dependent Reality (Bounded Observers on Ising & Reversible CA)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-005", "type": "Experiment", "label": "EXP-005: Ollivier/Forman Curvature vs MI, TE & Effective Resistance (Controlled)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-008", "type": "Experiment", "label": "EXP-008: Spontaneous Emergence of Locality from Symmetric All-to-All Couplings", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp001b_wolff_sat", "type": "Observation", "label": "Wolff cluster sampling confirms high-beta collapse on cyclic graphs is true equilibrium correlation saturation (rho -> 0.98)", "epistemic_status": "OBSERVED"},
        {"id": "cex:exp001b_stitch_oversample", "type": "Counterexample", "label": "Permutation-thresholded pairwise MI admits 6x-28x too many indirect edges at N=144, refuting H008", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp001b_collider_breaks_naive", "type": "Observation", "label": "AND-collider breaks 1-|rho| triangle inequality in 20/20 runs while all 5 proven metrics and Miller-Madow NVI pass 100%", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp002b_large_n_calib", "type": "Observation", "label": "Large-N d_S_rw calibrates cleanly (1D=0.995, 2D=2.002, 3D 12^3=3.052) and 0/10 rewriting rules pass strict manifold criteria at N=1024", "epistemic_status": "OBSERVED"},
        {"id": "cex:exp002b_schedule_swing", "type": "Counterexample", "label": "Non-confluent local rewriting rules swing 1.5-5.7 dimensions purely across update schedules (newest vs random vs oldest)", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp003_exact_arrow", "type": "Observation", "label": "Margolus Gas & Critters achieve 0 bit reversal errors over 200 steps with strong Boltzmann entropy growth (p=1.5e-11), but weak 1-bit Loschmidt chaos at 20% density", "epistemic_status": "REPRODUCED"},
        {"id": "obs:exp004_observer_relativity", "type": "Observation", "label": "Exact micro-observer gets 100% (0.0002 bits) on Margolus Gas while coarse/subsampled observers see 1.29-2.15 bits apparent randomness; 3x3 block RG raises normalized Ising predictability (65% vs 52.5%)", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp005_ollivier_cycles", "type": "Observation", "label": "Plain Forman-Ricci is 100% a degree artifact (r_part_deg=0); exact Ollivier-Ricci retains strong partial r with MI (+0.702 SBM) & R_eff (-0.908 SW) via short-cycle redundancy, failing vs null on scale_free", "epistemic_status": "OBSERVED"},
        {"id": "cex:exp008_hebbian_no_manifold", "type": "Counterexample", "label": "Pure Hebbian MI reinforcement + Sinkhorn capacity breaks symmetry (Jaccard=0.661) yet fails to form sparse extended space (k_eff=30.4, diam=5.07, fragmenting)", "epistemic_status": "OBSERVED"},
        # Session 3 & 4 Experiments, Theorems, Observations, Counterexamples
        {"id": "exp:EXP-001c", "type": "Experiment", "label": "EXP-001c: Precision Stitching (invalidated by O(1/N) Wolff bug) & Odd-Wolff Parity Check", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-001d", "type": "Experiment", "label": "EXP-001d: N-Scaled Wolff + MST Precision Stitching (N=16..256) & Bern(2/3) d_TV_ind Counterexample", "epistemic_status": "REPRODUCED"},
        {"id": "exp:EXP-002c", "type": "Experiment", "label": "EXP-002c: RTX A500 GPU N=4096 Controls, Fixed ER-1024 & Confluent Diamond (C02/C03 vetoed circular)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-002d", "type": "Experiment", "label": "EXP-002d substitution schedules and degree growth.", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-006", "type": "Experiment", "label": "EXP-006: Cross-Substrate Universality — Kauffman RBN K=2 & Conway Life SOC Falsification", "epistemic_status": "REPRODUCED"},
        {"id": "exp:EXP-006b", "type": "Experiment", "label": "EXP-006b: Multi-L (L=16..48) 2D Ising FSS, Periodic FK Clusters & Local-Sweep Critical Slowing Down", "epistemic_status": "REPRODUCED"},
        {"id": "exp:EXP-007b", "type": "Experiment", "label": "EXP-007b: White-Noise-Immune Periodic Glider Tracker (0.000 on Nulls; Conway/HighLife Ballistic Gliders)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-008b", "type": "Experiment", "label": "EXP-008b: Out-of-Sample L1 & 2-Hop Lateral Inhibition Plasticity Audit (H016 Refuted)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-008c", "type": "Experiment", "label": "EXP-008c: Subcritical OOS Conditional Cross-Entropy & Partial-Correlation Plasticity (Dimerization Collapse)", "epistemic_status": "OBSERVED"},
        {"id": "eq:sym_binary_metric_thm", "type": "Equation", "label": "Symmetric-Binary Metric Lemma (Z2 Hamming quotient, cf. Deza & Laurent 1997): For P(X_i=1)=1/2, d_TV_ind = 1-|rho| = 2 min_{s=+-1} P(S_i != s S_j) is an exact pseudometric", "epistemic_status": "DERIVED"},
        {"id": "eq:pure_edge_nogo_thm", "type": "Equation", "label": "A synchronous fixed two-terminal substitution bounds treewidth by max(tw(G0), tw(H+ab)) at all generations.", "epistemic_status": "DERIVED"},
        {"id": "obs:exp001d_fwer_stitch", "type": "Observation", "label": "High F1 at N=256 on connected graphs. Stitching forces edges on independent noise.", "epistemic_status": "OBSERVED"},
        {"id": "cex:bern23_dtv_ind", "type": "Counterexample", "label": "Bern(2/3) biased AND-collider breaks d_TV_ind triangle inequality by exact 5/27=18.52% (empirical 18.45%), while all 5 proven metrics pass 0%", "epistemic_status": "DERIVED"},
        {"id": "cex:exp002c_circular_faces", "type": "Counterexample", "label": "EXP-002c C02/C03 quad/tri subdivisions hardcoded explicit 2D CW-complex face lists on S^2 (vetoed 100% circular)", "epistemic_status": "ESTABLISHED"},
        {"id": "obs:exp002d_nogo_and_swing", "type": "Observation", "label": "Small-generation isomorphism checks only. Equal terminal degrees double old degrees in C04 and C05.", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp006b_ising_fss", "type": "Observation", "label": "2D Wolff Ising (L=16..48) yields gamma/nu=1.776+-0.050 (theory 1.75), U4=0.608-0.611 (theory 0.6107), periodic FK discrete KS=0.0088-0.0132, disordered LLR=-0.0269", "epistemic_status": "REPRODUCED"},
        {"id": "cex:exp006b_critical_slowing", "type": "Counterexample", "label": "Local single-spin 2D Noisy Majority at 1000 sweeps suffers Model-A critical slowing down (T_eff=4.9 at L=48 -> apparent gamma/nu=0.876), resolved by L^2-scaled sweeps", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp007b_zero_null_gliders", "type": "Observation", "label": "Periodic rigid ballistic tracker gives exact 0.000 gliders on IID white noise, margolus_gas, and random_bs_null, while detecting 0.55-0.60/soup in Conway Life & 0.40-0.55 in HighLife", "epistemic_status": "OBSERVED"},
        {"id": "cex:critters_k2_bug", "type": "Counterexample", "label": "Bug in reversible_ca.py flipped k==2 blocks in margolus_critters (omitting Toffoli-Margolus k==2 identity); true Critters increases 40-step 1-bit damage from 1 to 851 cells", "epistemic_status": "OBSERVED"},
        {"id": "cex:exp008c_sinkhorn_dimers", "type": "Counterexample", "label": "Subcritical (cap=0.85) Birkhoff-Sinkhorn + L1 plasticity collapses all 4 rules (including partial-correlation) into 17-18 isolated dimers (k_eff=1.05-2.09, lcc=0.08), beaten by random rewiring", "epistemic_status": "OBSERVED"},
        # Session 5 Experiments, Observations, Counterexamples & Session 6 Hypotheses
        {"id": "exp:EXP-003b", "type": "Experiment", "label": "EXP-003b: True Toffoli-Margolus Critters (k==2 fixed) Chaotic Loschmidt Echo & Arrow of Time", "epistemic_status": "REPRODUCED"},
        {"id": "exp:EXP-006c", "type": "Experiment", "label": "EXP-006c: L^2-Equilibrated 2D Noisy Majority Universality & Exact Discrete Hurwitz-Zeta FK Audit", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-007c", "type": "Experiment", "label": "EXP-007c: True Critters Uniform Soups vs Strict >=50% Overlap Perturbation Survival", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-008d", "type": "Experiment", "label": "EXP-008d: Concave Entropy-Homeostatic Plasticity Audit (H024 Refuted — Bimodal Loophole)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-009", "type": "Experiment", "label": "EXP-009 (RQ07): p-Adic Bruhat-Tits Trees — Bulk Clade Recovery vs Kesten-Stigum & Bounded-Metric Trap", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp003b_critters_chaos", "type": "Observation", "label": "True Critters (k==2 fixed) has 0 reversal errors, 0 light-cone violations, chaotic 1-bit Loschmidt H=0.2651 & echo irreversibility +0.3449 bits/site (107x gas)", "epistemic_status": "REPRODUCED"},
        {"id": "obs:exp006c_majority_binder", "type": "Observation", "label": "Majority Binder values near 0.608. The registered slope and effective sample checks miss.", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp007c_liouville_past", "type": "Observation", "label": "More Critters tracks in droplets than soup in the tested conditions.", "epistemic_status": "OBSERVED"},
        {"id": "cex:exp008d_bimodal_loophole", "type": "Counterexample", "label": "Scalar Shannon-entropy homeostasis (k_eff=4) is bypassed by bimodal 70%-dimer + 25%-uniform-background weights, creating a fake K_36 spectral gap (0.17-0.25) despite lcc=0.08-0.18", "epistemic_status": "OBSERVED"},
        {"id": "cex:exp009_spurious_ultrametric", "type": "Counterexample", "label": "Bounded d_NVI/d_JSD_prof saturate near 1.0 making Euclidean 1D/2D boundaries falsely 100% ultrametric; sub-Kesten-Stigum beta=0.55 buries -log|rho| under noise while beta=1.10 rescues p-adic geometry", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp009_bulk_clades", "type": "Observation", "label": "Purely from boundary spins, UPGMA recovers 87.3% binary p=2 h=5 bulk clades and 100.0% (12/12) exact recall of ternary p=3 h=3 hidden bulk clades", "epistemic_status": "OBSERVED"},
        # Session 6 Experiments, Observations, Counterexamples & Session 7 Hypotheses
        {"id": "exp:EXP-007d", "type": "Experiment", "label": "EXP-007d dual-phase Critters track counts by initial condition.", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-008e", "type": "Experiment", "label": "EXP-008e: Box-Constrained Birkhoff (W_ij<=cap/4) & Renyi-2 Homeostasis (Locality Breakthrough vs Small-World Scaling)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-009b", "type": "Experiment", "label": "EXP-009b: p-Adic Boundary Geometry beta-Sweep — High-SNR Separation vs Finite-Depth SNR Cutoff", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp008e_birkhoff_locality", "type": "Observation", "label": "H026a passes at the tested horizon only. H026b misses.", "epistemic_status": "OBSERVED"},
        {"id": "cex:renyi_finite_alpha_loophole", "type": "Counterexample", "label": "Every finite-order Renyi H_alpha homeostasis (H_1, H_2) admits a bimodal dimer+background loophole (p1=0.489, q_bg=0.511 => k_2=4.05); only H_inf box cap closes it", "epistemic_status": "DERIVED"},
        {"id": "obs:exp009b_high_snr_padic", "type": "Observation", "label": "At beta=1.20, unbounded -log|rho| cleanly separates p-adic trees (ultra=0.901-0.981, delta=0.029-0.043, recall=1.000) from Euclidean rings (0.228, 0.155) via finite-depth SNR cutoff", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp007d_liouville_confirmed", "type": "Observation", "label": "The dual-phase tracker finds Critters tracks in droplets. Reverse evolution also produces tracks.", "epistemic_status": "OBSERVED"},
        # Session 7 Experiments, Observations, Counterexamples & Session 8 Hypotheses
        {"id": "exp:EXP-008f", "type": "Experiment", "label": "EXP-008f: 4-Cycle Plaquette Plasticity (K_{a,b} collapse) & Scale-Invariant Box-Birkhoff Long-Epoch Audit (K_5-Clique Gas)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-009c", "type": "Experiment", "label": "EXP-009c finite-depth belief propagation on a supplied tree.", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-007e", "type": "Experiment", "label": "EXP-007e: Explicit (b_mask, s_mask) Replay & Near-Field r=3 Audit (Vetoed Non-Interacting)", "epistemic_status": "OBSERVED"},
        {"id": "cex:exp008f_k5_clique_gas", "type": "Counterexample", "label": "Plaquette rules fragment. Components in the long-run baseline cannot all be counted as isolated K5 cliques.", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp009c_asymptotic_ks", "type": "Observation", "label": "Branching factors separate at finite depth. The depth-six binary target misses.", "epistemic_status": "OBSERVED"},
        {"id": "cex:exp007e_non_interacting_r3", "type": "Counterexample", "label": "Many radius-three flips fail to reach the tracked object.", "epistemic_status": "OBSERVED"},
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
        # Session 2 Edges
        {"source": "obs:exp001b_wolff_sat", "target": "hyp:H006", "type": "Supports", "evidence": "Wolff cluster sampling (T_eff ~ 660-1468) confirms high-beta saturation collapse on cyclic graphs.", "confidence": 0.95, "source_ref": "results/EXP-001b/h006_wolff_vs_glauber.csv", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:exp001b_stitch_oversample", "target": "hyp:H008", "type": "Contradicts", "evidence": "Permutation MI threshold admits 1658 vs 264 edges on lattice_2d (N=144), collapsing stitched rho_S to 0.402.", "confidence": 0.99, "source_ref": "results/EXP-001b/h008_geodesic_stitching.csv", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp001b_collider_breaks_naive", "target": "cex:gks_enforces_1_minus_rho", "type": "Supports", "evidence": "Breaking GKS via AND-collider immediately triggers 20/20 failures in 1-|rho|.", "confidence": 0.99, "source_ref": "results/EXP-001b/h009_collider_metricity.csv", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp002b_large_n_calib", "target": "hyp:H010", "type": "Supports", "evidence": "d_S_rw calibrates to 0.995/2.002/3.052 on 1D/2D/3D large tori; 0/10 rewriting rules pass manifold criteria at N=1024.", "confidence": 0.95, "source_ref": "results/EXP-002b/manifold_discrimination.csv", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:exp002b_schedule_swing", "target": "concept:causal_invariance", "type": "Depends on", "evidence": "Non-confluent rules vary 1.5-5.7 dimensions across update schedules, proving dimensionality requires causal invariance.", "confidence": 0.98, "source_ref": "results/EXP-002b/update_order_invariance.csv", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp003_exact_arrow", "target": "hyp:H011", "type": "Supports", "evidence": "0 reversal bit errors across 200 steps and p=1.5e-11 Boltzmann entropy growth vs equilibrium control.", "confidence": 0.99, "source_ref": "results/EXP-003/summary.json", "date": TODAY, "epistemic_status": "REPRODUCED"},
        {"source": "obs:exp004_observer_relativity", "target": "rq:RQ14", "type": "Supports", "evidence": "Demonstrates observer-dependent predictability, apparent randomness on reversible CA, and RG simplification.", "confidence": 0.95, "source_ref": "results/EXP-004/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp005_ollivier_cycles", "target": "concept:ollivier_ricci", "type": "Supports", "evidence": "Strong degree-controlled partial correlation with edge MI (+0.702 SBM) and R_eff (-0.908 SW) driven by short-cycle redundancy.", "confidence": 0.94, "source_ref": "results/EXP-005/summary_table.csv", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:exp008_hebbian_no_manifold", "target": "rq:RQ15", "type": "Supports", "evidence": "Pure Hebbian plasticity + capacity conservation fails to produce sparse extended spatial geometry from all-to-all couplings.", "confidence": 0.96, "source_ref": "results/EXP-008/final_epoch_summary.csv", "date": TODAY, "epistemic_status": "OBSERVED"},
        # Session 3 & 4 Edges
        {"source": "eq:sym_binary_metric_thm", "target": "cex:gks_enforces_1_minus_rho", "type": "Generalizes", "evidence": "Proves symmetric binary marginals P(X_i=1)=1/2 alone force exact pseudometricity of 1-|rho| and d_TV_ind without requiring Griffiths' inequality.", "confidence": 0.99, "source_ref": "mathematics/proofs/symmetric_binary_correlation_metric_theorem.md", "date": TODAY, "epistemic_status": "DERIVED"},
        {"source": "cex:bern23_dtv_ind", "target": "eq:sym_binary_metric_thm", "type": "Supports", "evidence": "Asymmetric Bern(2/3) AND-collider shows that the conclusion can fail without symmetry: d_TV_ind fails triangle inequality by 5/27=18.52% (measured 18.45%).", "confidence": 0.99, "source_ref": "results/EXP-001d/summary.json", "date": TODAY, "epistemic_status": "DERIVED"},
        {"source": "obs:exp001d_fwer_stitch", "target": "hyp:H015", "type": "Supports", "evidence": "High F1 at N=256 on connected graphs. Stitching forces edges on independent noise.", "confidence": 0.97, "source_ref": "results/EXP-001d/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp001d_fwer_stitch", "target": "concept:ising_structure_learning", "type": "Is reproduced by", "evidence": "High F1 at N=256 on connected graphs. Stitching forces edges on independent noise.", "confidence": 0.98, "source_ref": "reports/negative_results/adversarial_review_session4.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "eq:pure_edge_nogo_thm", "target": "hyp:H019", "type": "Supports", "evidence": "A synchronous fixed two-terminal substitution bounds treewidth by max(tw(G0), tw(H+ab)) at all generations.", "confidence": 0.99, "source_ref": "mathematics/proofs/pure_edge_confluent_nogo_theorem.md", "date": TODAY, "epistemic_status": "DERIVED"},
        {"source": "obs:exp002d_nogo_and_swing", "target": "eq:pure_edge_nogo_thm", "type": "Supports", "evidence": "Small-generation isomorphism checks only. Equal terminal degrees double old degrees in C04 and C05.", "confidence": 0.98, "source_ref": "results/EXP-002d/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:exp002c_circular_faces", "target": "rq:RQ15", "type": "Supports", "evidence": "Demonstrates circularity trap of encoding 2D CW-complex faces inside graph rewriting rules.", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session3.md", "date": TODAY, "epistemic_status": "ESTABLISHED"},
        {"source": "obs:exp006b_ising_fss", "target": "hyp:H017", "type": "Supports", "evidence": "2D Wolff Ising cleanly reproduces gamma/nu=1.776+-0.050, U4=0.608-0.611, and disordered LLR=-0.0269.", "confidence": 0.98, "source_ref": "results/EXP-006b/summary.json", "date": TODAY, "epistemic_status": "REPRODUCED"},
        {"source": "cex:exp006b_critical_slowing", "target": "hyp:H017", "type": "Depends on", "evidence": "Local-sweep 2D Noisy Majority requires L^2-scaled equilibration to overcome Model-A critical slowing down (tau ~ L^2.17).", "confidence": 0.98, "source_ref": "reports/negative_results/adversarial_review_session4.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp007b_zero_null_gliders", "target": "hyp:H018", "type": "Supports", "evidence": "Strict periodic rigid ballistic tracker found no false positives in the tested controls and isolates Conway/HighLife gliders.", "confidence": 0.97, "source_ref": "results/EXP-007b/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:critters_k2_bug", "target": "hyp:H018", "type": "Contradicts", "evidence": "Buggy k==2 inversion in reversible_ca.py invalidated Critters dynamics in EXP-003 and EXP-007b; must re-run in Session 5.", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session4.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:exp008c_sinkhorn_dimers", "target": "hyp:H020", "type": "Contradicts", "evidence": "All 4 coordinate-free plasticity rules (0/60 pass) collapse to isolated dimers under Sinkhorn + L1, beaten by random rewiring.", "confidence": 0.99, "source_ref": "results/EXP-008c/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "hyp:H023", "target": "theory:padic_holography", "type": "Is analogous to", "evidence": "EXP-009 tests classical ultrametric / Gromov delta-hyperbolic information geometry on hierarchical Bruhat-Tits trees (RQ07).", "confidence": 0.90, "source_ref": "results/EXP-009/summary.json", "date": TODAY, "epistemic_status": "ANALOGY"},
        # Session 5 Edges
        {"source": "obs:exp003b_critters_chaos", "target": "hyp:H021", "type": "Supports", "evidence": "True Critters (k==2 fixed) achieves 0 reversal errors, 0 light-cone violations, chaotic Loschmidt H=0.2651 & 107x stronger echo irreversibility than gas.", "confidence": 0.99, "source_ref": "results/EXP-003b/summary.json", "date": TODAY, "epistemic_status": "REPRODUCED"},
        {"source": "obs:exp006c_majority_binder", "target": "hyp:H022", "type": "Supports", "evidence": "Majority Binder values near 0.608. The registered slope and effective sample checks miss.", "confidence": 0.96, "source_ref": "results/EXP-006c/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp007c_liouville_past", "target": "rq:RQ15", "type": "Supports", "evidence": "More Critters tracks in droplets than soup in the tested conditions.", "confidence": 0.97, "source_ref": "reports/negative_results/adversarial_review_session5.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:exp008d_bimodal_loophole", "target": "hyp:H024", "type": "Contradicts", "evidence": "All 3 concave entropy-homeostatic plasticity rules pass 0/45 trials by exploiting a bimodal 70%-dimer + 25%-background loophole.", "confidence": 0.99, "source_ref": "results/EXP-008d/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:exp009_spurious_ultrametric", "target": "hyp:H023", "type": "Contradicts", "evidence": "Bounded d_NVI falsely marks Euclidean rings 100% ultrametric; sub-Kesten-Stigum beta=0.55 buries -log|rho| under noise (rescued above beta_c^KS=0.8814).", "confidence": 0.98, "source_ref": "reports/negative_results/adversarial_review_session5.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp009_bulk_clades", "target": "hyp:H023", "type": "Supports", "evidence": "UPGMA from boundary spins recovers 87.3% p=2 h=5 clades and 100% (12/12) exact recall of ternary p=3 h=3 hidden bulk clades.", "confidence": 0.97, "source_ref": "results/EXP-009/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        # Session 6 Edges
        {"source": "obs:exp008e_birkhoff_locality", "target": "hyp:H026", "type": "Supports", "evidence": "H026a passes at the tested horizon only. H026b misses.", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session6.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:renyi_finite_alpha_loophole", "target": "hyp:H026", "type": "Contradicts", "evidence": "Renyi-2 homeostasis fails 0/15 via bimodal dimer+background loophole (p1=0.489 => k_2=4.05); only l_inf box cap closes it.", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session6.md", "date": TODAY, "epistemic_status": "DERIVED"},
        {"source": "obs:exp009b_high_snr_padic", "target": "hyp:H025", "type": "Supports", "evidence": "High-SNR unbounded -log|rho| cleanly separates p-adic trees from Euclidean boundaries via finite-depth SNR cutoff (not asymptotic KS).", "confidence": 0.98, "source_ref": "results/EXP-009b/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp007d_liouville_confirmed", "target": "hyp:H027", "type": "Supports", "evidence": "The dual-phase tracker finds Critters tracks in droplets. Reverse evolution also produces tracks.", "confidence": 0.99, "source_ref": "results/EXP-007d/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        # Session 7 Edges
        {"source": "cex:exp008f_k5_clique_gas", "target": "hyp:H028", "type": "Contradicts", "evidence": "Plaquette rules fragment. Components in the long-run baseline cannot all be counted as isolated K5 cliques.", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session7.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp009c_asymptotic_ks", "target": "hyp:H029", "type": "Supports", "evidence": "Branching factors separate at finite depth. The depth-six binary target misses.", "confidence": 0.99, "source_ref": "results/EXP-009c/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:exp007e_non_interacting_r3", "target": "hyp:H030", "type": "Contradicts", "evidence": "Many radius-three flips fail to reach the tracked object.", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session7.md", "date": TODAY, "epistemic_status": "OBSERVED"},
    ]
    # Audited verdicts live in the registry so the public views agree.
    root = Path(__file__).resolve().parents[2]
    registry = json.loads((root / "hypotheses/hypothesis_registry.json").read_text(encoding="utf-8"))
    for h in registry["hypotheses"]:
        if (not h["id"].startswith("H")) or int(h["id"][1:4]) >= 15:
            s1_nodes.append({"id": "hyp:" + h["id"], "type": "Hypothesis",
                             "label": h["id"] + ": " + h["title"], "epistemic_status": h["epistemic_tag"]})
    for experiment, hypothesis, finding, source in [
        ("EXP-008h", "H033", "All learned modes miss joint sparse coverage at 90% retained weight.",
         "results/EXP-008h/summary_table.csv"),
        ("EXP-007f", "H032", "A 28-step glider candidate survives in independent noise.",
         "results/EXP-007f/census28/exp007f_trials.csv"),
        ("EXP-008g", "H031", "No tested spectral prior clears the joint criteria at epoch 120.",
         "results/EXP-008g/exp008g_trials.csv"),
    ]:
        s1_nodes.append({"id": "exp:" + experiment, "type": "Experiment",
                         "label": experiment + ": " + finding, "epistemic_status": "OBSERVED"})
        s1_edges.append({"source": "exp:" + experiment, "target": "hyp:" + hypothesis,
                         "type": "Contradicts", "evidence": finding, "confidence": 1.0,
                         "source_ref": source, "date": TODAY, "epistemic_status": "OBSERVED"})
    s1_nodes.append({"id": "exp:EXP-008i", "type": "Experiment",
                     "label": "EXP-008i fresh 3N-edge validation", "epistemic_status": "OBSERVED"})
    for target, relation, evidence in [
        ("H034a", "Supports", "Coverage and row criteria pass in 5, 6 and 6 runs. All rewires connect too."),
        ("H034b", "Contradicts", "All six N=100 runs miss retained mass and edge overlap criteria."),
    ]:
        s1_edges.append({"source": "exp:EXP-008i", "target": "hyp:" + target,
                         "type": relation, "evidence": evidence, "confidence": 1.0,
                         "source_ref": "results/EXP-008i/decisions.csv", "date": TODAY,
                         "epistemic_status": "OBSERVED"})
    s1_nodes.append({"id": "exp:EXP-007g", "type": "Experiment",
                     "label": "EXP-007g deterministic prospective contact calibration in Conway Life", "epistemic_status": "OBSERVED"})
    s1_edges.append({"source": "exp:EXP-007g", "target": "hyp:H035", "type": "Supports",
                     "evidence": "All 80 assignments match independent replay (16/16 block and internal contact, 0/16 sham/off-path/single); block tests 1 impact geometry across 4 time shifts x 4 rotations.",
                     "confidence": 1.0, "source_ref": "results/EXP-007g/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"})
    s1_nodes.append({"id": "exp:EXP-008j", "type": "Experiment",
                     "label": "EXP-008j 5-checkpoint edge persistence and persistent-vs-transient prediction", "epistemic_status": "OBSERVED"})
    for target, evidence in [
        ("H036a", "const_fiedler_mi passed only 2/6 at N=100 (CE_pers < 0.010 in 4/6 runs); apparent persistent MI/CE dominance is confounded by W120 weight magnitude."),
        ("H036b", "5-epoch persistent intersection fractured to mean LCC 0.760 (1/6) at N=64 and 0.547 (0/6) at N=100 with 34.3% edge retention."),
    ]:
        s1_edges.append({"source": "exp:EXP-008j", "target": "hyp:" + target, "type": "Contradicts",
                         "evidence": evidence, "confidence": 1.0, "source_ref": "results/EXP-008j/decisions.csv",
                         "date": TODAY, "epistemic_status": "OBSERVED"})
    s1_nodes.append({"id": "exp:EXP-001e", "type": "Experiment",
                     "label": "EXP-001e abstention-capable FWER-calibrated precision and Ising logistic recovery", "epistemic_status": "OBSERVED"})
    for target, evidence in [
        ("H037a", "iid FWER 0.050 (3/60), AR(1) phi=0.70 FWER 0.033 (2/60), and 20/20 exact disconnected Ising grids with 0 cross-component bridges; breaks on non-AR(1) HMM nulls."),
        ("H037b", "Without MST, connected beta=0.30 Ising min-cell F1 0.992-0.999, geodesic rho_S 0.973-0.996, and strong FWER 0.062 (logistic) / 0.094 (precision)."),
    ]:
        s1_edges.append({"source": "exp:EXP-001e", "target": "hyp:" + target, "type": "Supports",
                         "evidence": evidence, "confidence": 1.0, "source_ref": "results/EXP-001e/summary.json",
                         "date": TODAY, "epistemic_status": "OBSERVED"})
    s1_nodes.append({"id": "exp:EXP-010", "type": "Experiment",
                     "label": "EXP-010 inverse Cauchy-Crofton half-perimeter, O-information and cut-MI area law", "epistemic_status": "OBSERVED"})
    s1_edges.append({"source": "exp:EXP-010", "target": "hyp:H038a", "type": "Supports",
                     "evidence": "Numerically passed pre-registered thresholds but Role 6 showed -ln(TC3) vs half-perimeter is a pairwise algebraic tautology and XOR O3=-0.9996 used oracle triple indices (blind hit 1/210).",
                     "confidence": 1.0, "source_ref": "reports/negative_results/adversarial_review_session14.md", "date": TODAY, "epistemic_status": "OBSERVED"})
    s1_edges.append({"source": "exp:EXP-010", "target": "hyp:H038b", "type": "Contradicts",
                     "evidence": "expander_4reg missed both hard thresholds (gamma=0.460 < 0.70, eta=0.459 < 0.55) on 10/10 runs; Wishart bias k(N-k)/(2T ln2) drove raw nulls to pass expander gates.",
                     "confidence": 1.0, "source_ref": "results/EXP-010/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"})
    for experiment, label, findings in [
        ("EXP-008k", "Monotonic Ricci updates on a global top-3N graph", [
            ("H039a", "Strong flow passes 3/6, 2/6 and 1/6 after transport correction."),
            ("H039b", "Strong flow has diameter exponent 0.208 and eta 0.471. Neither arm passes H039a."),
        ]),
        ("EXP-008l", "Quadratic curvature penalties and intermediate monotonic flow", [
            ("H040a", "Each tested quadratic arm passes 0/18 after transport correction."),
            ("H040b", "H040a fails. Intermediate monotonic flow has diameter exponent 0.315."),
        ]),
    ]:
        s1_nodes.append({"id": "exp:" + experiment, "type": "Experiment",
                         "label": experiment + " " + label, "epistemic_status": "OBSERVED"})
        for target, evidence in findings:
            s1_edges.append({"source": "exp:" + experiment, "target": "hyp:" + target,
                             "type": "Contradicts", "evidence": evidence, "confidence": 1.0,
                             "source_ref": f"reports/verification/ricci/{experiment}/summary.json",
                             "date": TODAY, "epistemic_status": "OBSERVED"})
    s1_nodes.append({"id": "exp:EXP-007h", "type": "Experiment",
                     "label": "EXP-007h C4 screen and two-body scattering", "epistemic_status": "OBSERVED"})
    for source, target, relation, evidence in [
        ("exp:EXP-007h", "hyp:H041a", "Contradicts", "No C4 hits on four shared droplets per rule."),
        ("hyp:H041b", "exp:EXP-007h", "Is experimentally tested by",
         "Post-hoc repaired replay audited by Role 6: 9/9 Critters (5/9 exact pairs) vs 1/19 Life (0/19 pairs) unique D4+exchange classes; held provisional pending EXP-007i."),
    ]:
        s1_edges.append({"source": source, "target": target, "type": relation,
                         "evidence": evidence, "confidence": 1.0,
                         "source_ref": "reports/verification/objects/corrected/summary.json",
                         "date": TODAY, "epistemic_status": "OBSERVED"})
    s1_nodes.append({"id": "exp:EXP-007i", "type": "Experiment",
                     "label": "EXP-007i C4-comp screen & centered D4+exchange scattering", "epistemic_status": "OBSERVED"})
    for source, target, relation, evidence in [
        ("exp:EXP-007i", "hyp:H042a", "Contradicts",
         "0/120 independent-source null FPs and 6/128 C4-comp hits across 3 conjugacy classes (2 novel chiral classes), but HighLife uniform emission (0.10, p_holm=0.157) missed Gate 2."),
        ("exp:EXP-007i", "hyp:H042b", "Contradicts",
         "58/58 multi-rule bystander immunity and zero-truncation census: Critters 9/9 (5/9 pairs) vs reversible counterexample c4comp_1_1_0_3 2/6 (0/6 pairs, open 1-cell photon radiation) and Life/HighLife 1/45 (0/45 pairs)."),
    ]:
        s1_edges.append({"source": source, "target": target, "type": relation,
                         "evidence": evidence, "confidence": 1.0,
                         "source_ref": "results/EXP-007i/summary.json",
                         "date": TODAY, "epistemic_status": "OBSERVED"})
    s1_nodes.append({"id": "exp:EXP-001f", "type": "Experiment",
                     "label": "EXP-001f multi-lag HAC and circular-shift FWER recovery", "epistemic_status": "OBSERVED"})
    for source, target, relation, evidence in [
        ("exp:EXP-001f", "hyp:H043a", "Supports",
         "Politis-White flat-top HAC (3/120=0.025; 0/30 noisy HMM) and circular-shift Westfall-Young (4/120=0.033; 1/30 noisy HMM) beat legacy lag-1 Bartlett (30/30=1.000, 54.5 FPs/run)."),
        ("exp:EXP-001f", "hyp:H043b", "Contradicts",
         "flattop_pw clears 30/30 exact disconnected partitions and Ising F1>=0.9995, but fails connected_gauss_hmm_2d via exact T_eff=237 power barrier (r_min=0.311>2*r_X); circular_shift collapses on disjoint_4x via shift collisions."),
    ]:
        s1_edges.append({"source": source, "target": target, "type": relation,
                         "evidence": evidence, "confidence": 1.0,
                         "source_ref": "results/EXP-001f/summary.json",
                         "date": TODAY, "epistemic_status": "OBSERVED"})
    s1_nodes.append({"id": "exp:EXP-006d", "type": "Experiment",
                     "label": "EXP-006d cross-substrate 2D Ising universality & Curie-Weiss separation", "epistemic_status": "OBSERVED"})
    for source, target, relation, evidence in [
        ("exp:EXP-006d", "hyp:H044a", "Supports",
         "160/160 chains cleared first-zero Sokal T_eff>=80 (min 137.3); Wolff (1.754), Glauber (1.725), and Noisy Majority (1.789) collapsed to U4(40)=0.6113-0.6167 (spread 0.0054)."),
        ("exp:EXP-006d", "hyp:H044b", "Supports",
         "Clean non-overlapping 95% CI separation from disordered 2D Ising (-0.016, U4=-0.0101) and exact-Z_N-verified critical Mean-Field Curie-Weiss (1.020, U4=0.2800). Stage 6 SCALE -> 2/4 (capped)."),
    ]:
        s1_edges.append({"source": source, "target": target, "type": relation,
                         "evidence": evidence, "confidence": 1.0,
                         "source_ref": "results/EXP-006d/summary.json",
                         "date": TODAY, "epistemic_status": "OBSERVED"})
    s1_nodes.append({"id": "exp:EXP-007j", "type": "Experiment",
                     "label": "EXP-007j kinematic 1-cell radiation-channel test & minimal-period scattering", "epistemic_status": "OBSERVED"})
    for source, target, relation, evidence in [
        ("exp:EXP-007j", "hyp:H045a", "Supports",
         "Minimal-period single-count detector passed all 5 templates (4,2,2,4,4), 0/120 independent-source nulls, and 58/58 Gate B0+ bystanders."),
        ("exp:EXP-007j", "hyp:H045b", "Contradicts",
         "Physical 1-cell radiation separation confirmed 100% (Critters 0/9 photons, 5/9 pairs vs c4comp 4/4 & 6/6 photons, 0/4 & 0/6 pairs), but failed gates g4/g6/g7 via 2c antipodal wrap on 128x128, diagonal half-lattice parity, and genuine r2d=0 head-on transparency."),
    ]:
        s1_edges.append({"source": source, "target": target, "type": relation,
                         "evidence": evidence, "confidence": 1.0,
                         "source_ref": "results/EXP-007j/summary.json",
                         "date": TODAY, "epistemic_status": "OBSERVED"})
    s1_nodes.append({"id": "exp:EXP-007k", "type": "Experiment",
                     "label": "EXP-007k H=192 2c-wrap-free & full-parity kinematic radiation-channel test", "epistemic_status": "OBSERVED"})
    for source, target, relation, evidence in [
        ("exp:EXP-007k", "hyp:H046a", "Supports",
         "Minimal-period single-count detector passed all 5 templates (4,2,2,4,4), 0/120 independent-source nulls, and 58/58 exact-size Gate B0+ bystanders including 12/12 Critters on 192x192."),
        ("exp:EXP-007k", "hyp:H046b", "Contradicts",
         "All 3 physical gates passed 100% on 192x192 (Critters 9/9 any, 5/9 pairs, 0/9 photons; c4comp_1_0_0_3 4/4 photons, 0 head-on; c4comp_1_1_0_3 6/6 photons, 2 head-on; Life/HighLife 71 exact classes, 0/71 pairs; 0/161 unique-class disagreements), but failed g4 on 1/844 ordered placement (conway_life (90,3,1) t_birth=58 methuselah glider accepted by Classifier 1 without a t=56 precursor check)."),
    ]:
        s1_edges.append({"source": source, "target": target, "type": relation,
                         "evidence": evidence, "confidence": 1.0,
                         "source_ref": "results/EXP-007k/summary.json",
                         "date": TODAY, "epistemic_status": "OBSERVED"})
    for experiment, label in [
        ("EXP-007l", "Collision-relative orbit persistence on five periodic lattices"),
        ("EXP-008m", "Mutual selection versus two global controls"),
        ("EXP-008n", "Paired short and long histories from identical local states"),
        ("EXP-008o", "Curvature refresh with frozen information"),
        ("EXP-008p", "Exact conditional stability and single-edge interventions"),
        ("EXP-008s", "Fresh histories after pulse withdrawal"),
        ("EXP-008t", "Partial renewal of measured information"),
        ("EXP-008u", "Saturated versus vanished couplings on new supports"),
        ("EXP-008v", "Connected backbone from all-to-all couplings and a dimension obstruction"),
        ("EXP-011", "Curvature action on cubic graphs and its exact minimizers"),
        ("EXP-012", "Distances of degree-four graphs under a curvature action"),
        ("EXP-013", "Square-counting action induced by equilibrium bits"),
        ("EXP-014", "Annealing time against large-scale shape"),
        ("EXP-015", "Exact list and weights of zero-action graphs"),
        ("EXP-016", "Width of random flat surfaces and annealing under a two-square rule"),
        ("EXP-017", "Crystallization of random graphs into perfect closed surfaces"),
        ("EXP-018", "Edge bits, closed surfaces and a topological energy"),
        ("EXP-020", "Multi-class reversible light cones, butterfly velocity, T-symmetric entropy and Loschmidt echo"),
        ("EXP-020b", "Non-Cartesian disk thermalization, line-momentum invariants and L=192 asymptotic cones"),
        ("EXP-020c", "Post-relaxation [L, 2L] certification of non-Cartesian time arrow and exact L line momenta"),
        ("EXP-022", "Staged multi-probe coordinate-free benchmark on EXP-017 surfaces (diagnostic archive)"),
        ("EXP-022b", "Repaired un-permutation metric recovery, double critical crossover, and bijective geodesic cones on EXP-017 surfaces"),
        ("EXP-024", "Single-rule co-evolving spin-graph Hamiltonians: spontaneous bipartition, fixed-q entropy arrest, and local cn<=2 test"),
        ("EXP-026", "High-q paramagnetic Block-Gibbs co-evolution: dynamic K_5, K_{4,4} and Theorem 3 (0,2)-graph condensation boundary"),
        ("EXP-028", "Stress-testing December 2026 Coherence-Curvature Model (arXiv:2511.13423v3) vs exact LP Ollivier-Ricci flatness"),
        ("EXP-030", "Single-rule co-evolving AF spins + exact LP Ollivier-Ricci flatness at N=48, 64 (incremental local ORC engine)"),
        ("EXP-032", "Single-copy (q=1) AF spin + 6x deep exact LP Ollivier-Ricci flatness & anti-tube discrete Urysohn 1-width diagnostics"),
        ("EXP-034", "Parallel Tempering + exact AF Wolff cluster flips on single-rule spin-Ricci flatness (N=36, 48): 11/12 bipartite, 94.4% flat & K_{2,3} branching traps"),
        ("EXP-036", "Single-rule 2-hop congestion + AF spin + exact LP Ricci crystallization: 12th theorem certified & first 2 exact flat 2D manifolds (T^2 + K^2) crystallized at eta=0"),
        ("EXP-038", "Gentle 2-hop congestion (eta=0.5) + 260k-step SA-Wolff: 13th theorem certified, prospective 2/8 N=36 flat 2D manifold replication, & cyclic warm-annealing cure crystallizing 3/8 N=48 defect graphs"),
        ("EXP-040", "Constant single-rule 80/20 switch-weighted damped 3-wave cyclic warm annealing (Amendment 1, exact HiGHS MILP bisection): 10/16 (62.5%) N=36 single-rule flat 2D manifolds across 5 A01 classes, N=48 Phase 0 cure"),
        ("A01", "Astra intrinsic all-square flat-surface classifier & exact-sector census (1,048 classes, 526 bipartite, N=36..480) + Theorem #14 (1/3 Klein thin share along N=6r)"),
        ("A02", "Astra coordinate-free reversible radius-one transport across 526 flat surfaces (12,624 trials, 57/57 tests): localized (-71%) vs shuffled (+67%) echo reversal"),
        ("A03", "Astra balanced-circuit reversible transport control (15/15 gates, 71/71 tests) + Theorem #15 (exact unique-shortest-path survival P=[1-p(1-p)]^k)"),
        ("EXP-008r", "Factorial intervention on exchanged drives"),
        ("EXP-008q", "Withdrawal of a one-step pulse in a selected network"),
    ]:
        s1_nodes.append({"id": "exp:" + experiment, "type": "Experiment",
                         "label": experiment + " " + label, "epistemic_status": "OBSERVED"})
        for h in registry["hypotheses"]:
            if h.get("experiment") == experiment:
                s1_edges.append({"source": "exp:" + experiment, "target": "hyp:" + h["id"],
                                 "type": "Supports" if h["status"] == "accepted" else "Contradicts",
                                 "evidence": h["title"], "confidence": 1.0,
                                 "source_ref": f"results/{experiment}/summary.json",
                                 "date": TODAY, "epistemic_status": "DERIVED" if h["id"] == "H051a" else "OBSERVED"})
    for child, parent, reason in [
        ("n", "m", "Local weights and priorities at epoch 80"),
        ("o", "n", "Frozen long-history MI and first-step controls"),
        ("p", "o", "Terminal dynamic graphs and weights"),
        ("q", "p", "Selection of the four witnesses on seed 4"),
        ("s", "q", "Exact first-step states and post-pulse curvature"),
        ("s", "n", "Frozen control information array"),
        ("r", "q", "Two coefficient arrays and exact control paths"),
        ("t", "s", "Archived fresh information, states and endpoint masks"),
        ("t", "n", "Original information array"),
        ("u", "m", "Update rule, selector and support model"),
        ("v", "u", "Conditional estimator and saturated edge definition"),
        ("v", "m", "Selector and transport curvature"),
    ]:
        s1_edges.append({"source": "exp:EXP-008"+child, "target": "exp:EXP-008"+parent,
                         "type": "Depends on", "evidence": reason,
                         "source_ref": f"experiments/EXP-008{child}/SPECIFICATION.md",
                         "verifier": f"reports/verification/check_008{child}.py",
                         "confidence": 1.0, "date": TODAY, "epistemic_status": "OBSERVED"})
    s1_nodes.append({
        "id": "eq:margolus_gas_line_invariants",
        "type": "Equation",
        "label": "Exact L Non-Trivial Diagonal Line Momenta & Cartesian-Envelope Invariant Theorem for Margolus Elastic Block Gas",
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "eq:margolus_gas_line_invariants",
        "target": "exp:EXP-020c",
        "type": "Supports",
        "evidence": "Explains why margolus_gas revives periodically and suppresses macroscopic echo irreversibility 12x-21x despite fast microscopic butterfly spreading.",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/margolus_gas_line_invariants.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:EXP-020b",
        "target": "exp:EXP-020",
        "type": "Depends on",
        "evidence": "Replaces rectangular droplet with non-Cartesian circular disk and extends OTOC to L=192 T=80.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-020b/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-020c",
        "target": "exp:EXP-020b",
        "type": "Depends on",
        "evidence": "Evaluates post-relaxation [L, 2L] window and exact L non-trivial line momenta on fresh seeds [20203, 44].",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-020c/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-022",
        "target": "exp:EXP-017",
        "type": "Depends on",
        "evidence": "Runs blind metric recovery, Ising criticality, and bijective bipartite CA directly on archived EXP-017 crystallized surfaces.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-022/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-022b",
        "target": "exp:EXP-022",
        "type": "Depends on",
        "evidence": "Fixes un-permutation indexing bug and confirms H071b double critical crossover on fresh seeds [22023, 46].",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-022b/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "eq:coevolving_spin_graph_fragmentation",
        "type": "Equation",
        "label": "Universal Clique (K_{d0+1}) & Biclique (K_{d0,d0}) Fragmentation Theorem for Pure Co-Evolving Spin-Graph Weights W^(q)(G; beta J)",
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "eq:coevolving_spin_graph_fragmentation",
        "target": "exp:EXP-024",
        "type": "Supports",
        "evidence": "Establishes exact MAP/large-q clique and biclique maximization while EXP-024 empirically maps the fixed-q=4 combinatorial entropy barrier and 100% spontaneous antiferromagnetic bipartition.",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/coevolving_spin_graph_fragmentation.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:EXP-024",
        "target": "exp:EXP-022b",
        "type": "Depends on",
        "evidence": "Replaces frozen EXP-017 substrates with one single co-evolving spin-graph Hamiltonian without hard degree-4, bipartition, or square rules.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-024/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "eq:cn2_hypercube_fragmentation",
        "type": "Equation",
        "label": "Theorem 3: Sharp N_sq <= 1.5 N Bound and |V(C)| <= 16 (0,2)-Graph Component Collapse Under Local cn <= 2",
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "eq:cn2_hypercube_fragmentation",
        "target": "exp:EXP-026",
        "type": "Supports",
        "evidence": "Proves that local cn<=2 paramagnetic antiferromagnetic co-evolution uniquely maximizes O(tau^4) on <=16-vertex (0,2)-graphs (Heawood complement 14 and Q_4 16), dynamically confirmed at N=32 in EXP-026.",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/cn2_hypercube_fragmentation.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:EXP-026",
        "target": "exp:EXP-024",
        "type": "Depends on",
        "evidence": "Crosses EXP-024's q=Omega(ln N) entropy barrier inside the paramagnetic phase (q=384, |J|=0.25) via exact Rao-Blackwellized Block-Gibbs dynamics.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-026/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-028",
        "target": "exp:EXP-026",
        "type": "Depends on",
        "evidence": "Moves beyond pairwise spin-graph island collapse to stress-test Lamas (2026) Coherence-Curvature Model and exact LP Ollivier-Ricci flatness.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-028/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "eq:ccm_hastings_and_flat_ricci",
        "type": "Equation",
        "label": "Pairwise CCM K_N vs 4-Regular Energy Comparison, Omitted-Hastings Local Transition Odds & 4-Regular Ricci Examples",
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "eq:ccm_hastings_and_flat_ricci",
        "target": "exp:EXP-028",
        "type": "Supports",
        "evidence": "Proves pairwise K_N < G_4 energy dominance across N in [10,187], exact 4-regular curvature examples, and repaired Proposition 1(3) local transition-odds suppression r/h (path non-independent); re-certified [DERIVED] by Astra High in research/astra/A01/proof_reaudit_ff09fd3.md.",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/ccm_hastings_and_flat_ricci.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:EXP-030",
        "target": "exp:EXP-028",
        "type": "Depends on",
        "evidence": "Couples spontaneous AF spins with exact incremental local LP Ollivier-Ricci flatness at N=48, 64 with strict 3-connectivity and non-saturated local spectral-dimension diagnostics.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-030/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-032",
        "target": "exp:EXP-030",
        "type": "Depends on",
        "evidence": "Replaces q=4 spin copies with q=1 (J=-2.40) and 6x deeper paramagnetic annealing (72,000 steps, T=8.00->0.08), revealing odd-(3,5)-free quarter-integer curvature quantization and the |E++|-|E--|=2M magnetization conservation lock.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-032/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-034",
        "target": "exp:EXP-032",
        "type": "Depends on",
        "evidence": "Tests R=10 Parallel Tempering + exact AF Wolff cluster flips vs matched-compute SA at N=36, 48; achieves 11/12 bipartite & 94.4% flat runs while exposing geometric PT swap bottlenecks and 19%-40% K_{2,3}-branched 3-square flat local minima.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-034/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "eq:cn2_ricci_flat_surface_theorem",
        "type": "Equation",
        "label": "Theorem 1: Exact Equivalence of Zero-Defect Ground States (AF Spins + Exact LP Ricci Flatness + 2-Hop Congestion, 2*lam>|J|) to Closed Flat Euclidean 2-Manifolds (T^2 / K^2)",
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "eq:cn2_ricci_flat_surface_theorem",
        "target": "exp:EXP-036",
        "type": "Supports",
        "evidence": "Proves H(S,G) >= -2|J|N with equality iff the 4-cycle complex K(G) is a closed flat Euclidean 2-torus or Klein bottle (zero square counting); Role 6 certified [DERIVED] in EXP-036.",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/cn2_ricci_flat_surface_theorem.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:EXP-036",
        "target": "exp:EXP-034",
        "type": "Depends on",
        "evidence": "Tests 2-hop congestion eta=4 vs eta=0 ablation; eta=0 pure 3-term AF+Ricci+soft-deg4 rule crystallized first 2 exact defect-free closed flat 2D manifolds at N=36 (twisted torus + diagonal-glide Klein bottle) while diagnosing eta=4 cn=3 transition-state blocking.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-036/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "eq:ricci_flat_quantization_and_k23_nonmanifolds",
        "type": "Equation",
        "label": "Exact Odd-(3,5)-Free Curvature Quantization kappa=(M-2)/4, Magnetization Lock |E++|-|E--|=2M, and Exact Ricci-Flat 1D Non-Manifolds C_{2L}[2K_1] (2*lam>|J|)",
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "eq:ricci_flat_quantization_and_k23_nonmanifolds",
        "target": "exp:EXP-038",
        "type": "Supports",
        "evidence": "Repaired Proposition 3(3) global minimum domain to 2*lam>|J| (or 4-regular graphs) after Astra Audit #2 K_{18,18} counterexample; formally re-certified [DERIVED] by Astra High in research/astra/A01/proof_reaudit_ff09fd3.md.",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/ricci_flat_quantization_and_k23_nonmanifolds.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:EXP-038",
        "target": "exp:EXP-036",
        "type": "Depends on",
        "evidence": "Tests gentle eta=0.5 2-hop congestion + 260k-step SA-Wolff on fresh seeds; prospectively replicates 2/8 exact N=36 flat 2D manifolds in pure eta=0.0 (s0 K^2 + s3 new twisted torus Cay(Z_2 x Z_18)) while diagnosing premature T=0.34 freezing and demonstrating 3/8 N=48 single-rule crystallization under cyclic warm annealing.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-038/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-040",
        "target": "exp:EXP-038",
        "type": "Depends on",
        "evidence": "Tests constant single-rule 80/20 switch-weighted damped 3-wave cyclic warm annealing (Amendment 1, exact HiGHS MILP bisection, spin-blind null gate): hits 10/16 (62.5%) exact N=36 flat 2D manifolds across 5 A01 classes (p=0.03125 vs 0/8 null) while diagnosing Phase 0 add/del starvation at N=48 and proving 6/32 fresh N=48 crystallization cure for EXP-042.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-040/AMENDMENT_1.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "eq:a01_klein_thin_limit",
        "type": "Equation",
        "label": "Theorem 14 (Astra A01): Asymptotic 1/3 Bounded-Systole (L=6) Klein-Bottle Labelled-Mass Limit Along N=6r (Prime r>=5)",
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "eq:a01_klein_thin_limit",
        "target": "exp:A01",
        "type": "Supports",
        "evidence": "Proves exact bipartite torus mass (r-1)/(12r) vs three L=6 Klein classes (r+6)/(3r+4) -> 1/3 along N=6r for prime r>=5, ruling out universal suppression of thin surfaces by labelling alone; independently verified [DERIVED] by Role 6 in adversarial_review_exp040.md.",
        "confidence": 1.0,
        "source_ref": "research/astra/A01/REPORT.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:A01",
        "target": "exp:EXP-038",
        "type": "Depends on",
        "evidence": "Builds independent intrinsic all-square quotient classifier validated on EXP-036/038 crystals and enumerates all 1,048 flat square surfaces (526 bipartite) across N=36..480.",
        "confidence": 1.0,
        "source_ref": "research/astra/A01/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:A02",
        "target": "exp:A01",
        "type": "Depends on",
        "evidence": "Tests coordinate-free radius-one reversible transport across all 526 A01 bipartite flat surfaces (12,624 matched trials, 57/57 tests), exposing localized (-71%) vs shuffled (+67%) echo reversal.",
        "confidence": 1.0,
        "source_ref": "research/astra/A02/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "eq:a03_unique_path_survival",
        "type": "Equation",
        "label": "Theorem 15 (Astra A03): Exact Unique-Shortest-Path Non-Branching Survival Probability P_survival(k) = [1 - p(1-p)]^k and Fixed-Mass Generating Function",
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "eq:a03_unique_path_survival",
        "target": "exp:A03",
        "type": "Supports",
        "evidence": "Proves exact non-branching survival probability [1-p(1-p)]^k along a unique shortest path plus fixed-mass generating function and sharp distinguished-port counterexample; independently verified [DERIVED] by Role 6 in adversarial_review_exp040.md.",
        "confidence": 1.0,
        "source_ref": "research/astra/A03/SURVIVAL.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:A03",
        "target": "exp:A02",
        "type": "Depends on",
        "evidence": "Isolates intrinsic flat-surface geometry under balanced-circuit controls matching both conserved-current count and circuit lengths (15/15 gates, 71/71 tests; -70% localized vs +62% shuffled damage at N=480).",
        "confidence": 1.0,
        "source_ref": "research/astra/A03/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-042",
        "type": "Experiment",
        "label": "EXP-042: Two-Regime Phase-0 (80k@50%) + Damped 3-Wave (260k@90/10) Single-Rule Crystallization (N=36, 48; n=12)",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-042",
        "target": "exp:EXP-040",
        "type": "Depends on",
        "evidence": "Tests 34-stage two-regime Phase-0 + 3-wave schedule (n=12 paired seeds, 48/48 integer-LP + MILP verified): hits 5/12 N=36 exact flat 2D manifolds incl. first-ever C_6 x C_6 (torus-6-0-6, p=0.03125 vs null) while diagnosing Phase-0 T>=1.30 crossover, eta=0.50 K_{2,3} trap, and ~96% global 2-switch waste at N=48; Role 6 exact local z-switch benchmark hits 5/12 (41.7%) fresh N=48 crystals across 5 distinct A01 classes.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-042/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:A04",
        "type": "Experiment",
        "label": "Astra A04: Forced 3-Port Split Preparation-Dependent Damage Reversal & Frozen EXP-040 48/48 Transfer",
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "eq:a04_signed_current_bound",
        "type": "Equation",
        "label": "Theorem 16 (Astra A04): Exact Signed-Current & Mass Hamming-Distance Lower Bound d_H(x_t,y_t) >= max(|Delta M|, ||Delta J||_1) on Reversible 4-Valent Port Gases",
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "eq:a04_signed_current_bound",
        "target": "exp:A04",
        "type": "Supports",
        "evidence": "Proves conservation of signed circuit currents J(x) and mass M(x) under free ticks and head-on collisions, yielding exact Hamming-distance lower bound with 0 violations across 167,424 trajectories and ruling out 12,167 mass-1 returns independently.",
        "confidence": 1.0,
        "source_ref": "research/astra/A04/CURRENTS.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:A04",
        "target": "exp:A03",
        "type": "Depends on",
        "evidence": "Intervenes directly with an identical forced 3-port split across 109 A03 classes (8/8 preregistered comparisons passed, 86/86 tests A01-A04) and independently verifies all 48/48 EXP-040 terminal graphs (10 exact surfaces across 5 A01 classes).",
        "confidence": 1.0,
        "source_ref": "research/astra/A04/REPORT.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:A04",
        "target": "exp:EXP-040",
        "type": "Is reproduced by",
        "evidence": "Frozen A02 transfer on all 48 EXP-040 terminal graphs (research/astra/A04/TRANSFER_040.md) independently confirms all 10 exact surfaces across 5 A01 classes and identifies 3 E=1 false positives.",
        "confidence": 1.0,
        "source_ref": "research/astra/A04/TRANSFER_040.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-044",
        "type": "Experiment",
        "label": "EXP-044: Exact-Symmetric Local z-Switch 3-Move Kernel Multi-Size Crystallization (N=36, 48; 2/3 Gates: H082b/c OBSERVED, First Prospective N=48 Crystals)",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-044",
        "target": "exp:EXP-042",
        "type": "Depends on",
        "evidence": "Eliminates 100% of |E|=97, K_{2,3}, and pinched-cut defects across 24/24 primary runs (48/48 standalone verified max_raw_diff=0.0): hits 7/12 (58.3%) N=36 compact crystals and first-ever prospective 2/12 N=48 crystals (torus-6-2-8 & diagonal-6-8-0, 0 thin), passing H082b & H082c cleanly while missing H082a by 1 crystal (2/12 < 3/12); Role 6 8-wave high-local benchmark jumps N=48 to 11/16 (68.8%) for EXP-046.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-044/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-046",
        "type": "Experiment",
        "label": "EXP-046: 8-Wave High-Local z-Switch Multi-Size Crystallization (3/3 Gates PASSED: 8/12 N=36 & 7/12 N=48, SPACE 2/4 -> 3/4)",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-046",
        "target": "exp:EXP-044",
        "type": "Depends on",
        "evidence": "Applies 63-stage 8-wave high-local (0.01,0.94,0.05) schedule (518k steps, eta=2.0, unweakened thresholds) and passes 3/3 pre-registered gates (H083a/b/c OBSERVED, 48/48 standalone verified max_raw_diff=0.0, bit-exact replay & Role 6 audited): 8/12 (66.7%, 6 compact classes, p=0.0039) at N=36 and 7/12 (58.3%, 3 compact L=8 + 4 intermediate L=6, 0 thin, p=0.0078) at N=48 vs 0/24 null (pooled p=3.05e-5; 24/24 MILP bal>=12), advancing Stage 2 SPACE 2/4 -> 3/4 (14/28).",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-046/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-019",
        "type": "Experiment",
        "label": "EXP-019: Exact Counts of Flat Sheets, Projective Planes & Spheres vs Parallel Tempering (H066a/b/c OBSERVED, Theorem #17 DERIVED)",
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "eq:flat_sheets_growing_beta",
        "type": "Equation",
        "label": "Theorem 17 (EXP-019 Prop 1): Flat Sheets Lose to Cube Foams at Every Fixed Beta (Requires beta(N) > (3/4) ln N - C along N=8K)",
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "eq:flat_sheets_growing_beta",
        "target": "exp:EXP-019",
        "type": "Supports",
        "evidence": "Proves N=8K cube-foam weight exceeds all flat surfaces combined for fixed beta and beta(N) <= (3/4) ln N - C via Poisson limit E[B1]=4, E[B2]->4.5, P->exp(-8.5); Role 6 audited and certified as Theorem #17 (proved_theorems=17).",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/flat_sheets_need_growing_beta.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:EXP-019",
        "target": "concept:emergent_geometry",
        "type": "Is experimentally tested by",
        "evidence": "Exact enumeration matches OEIS A111361 across n=8..34 squares (1,074 surfaces independently verified by check_019.py); 6-ladder tempering passes H066a/b/c (1.034-1.169x within 1.35x; 6/6 warm sphere vs 6/6 cold flat at N=36), while Role 6 exposes T(34,1,9) narrow-doorway flat deficit (0 visits in 5k replay), N=36 start split (1.220 vs 0.876), and two_projective non-ergodicity (0/6 at N=36).",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-019/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-047",
        "type": "Experiment",
        "label": "EXP-047: Unified METRIC + SCALE + Reversible Causality Probes on Single-Rule EXP-046 Flat 2D Crystals (H084c OBSERVED, H084a/b REFUTED via Null Dumbbells)",
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "cex:null_dumbbell_chi_spoof",
        "type": "Counterexample",
        "label": "2-Edge Pinched 4-Regular Null Dumbbells Spoof Mean Distance (4.14) & Susceptibility (2.61) While Collapsing Binder U4 (0.46)",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-047",
        "target": "exp:EXP-046",
        "type": "Depends on",
        "evidence": "Tests blind local AF heat-bath recovery (F1=0.9987, recall=1.0000, rho_S=0.9941), 144-chain Wolff double crossover (min T_eff=6236, chi48=1.80x RRG-4), and 768-run bijective bipartite CA (0 rev/lc errors, H084c PASS) on all 48 EXP-046 graphs + 24 RRG-4 controls: 13/13 crystal-vs-RRG-4 checks pass while H084a/b fail strictly vs J=0 null dumbbells (72/72 verified, Role 6 audited).",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-047/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "cex:null_dumbbell_chi_spoof",
        "target": "exp:EXP-047",
        "type": "Supports",
        "evidence": "Role 6 proved 5/12 N=48 no_spin_8w_null 4-regular graphs pinch into 2-edge-cut dumbbells (node_conn=1-2, Fiedler~0.06), driving bimodal lobe decoupling (p=0.63 -> U4=0.462, chi_conn=2.611, r(U4,node_conn)=+0.9805 p=4.9e-17).",
        "confidence": 1.0,
        "source_ref": "reports/negative_results/adversarial_review_exp047.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-048",
        "type": "Experiment",
        "label": "EXP-048: Burgers-Resetting Scaling to N=64 & Matched J=0 -3|E| Edge-Reward Causal Control (H084a/c OBSERVED, H084b REFUTED on Reeb Bug; 11/12 N=48 & 3/12 Compact N=64 vs 0/24 -3|E|)",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-048",
        "target": "exp:EXP-046",
        "type": "Depends on",
        "evidence": "Scales constant Theorem 1 Hamiltonian (J=-3, g=10, lam=7.5, eta=2.0) to N=48,64 via 66-stage Burgers-resetting glide schedule (2.016M steps, exact equal-deg Birkhoff ORC verified 0.0 vs MCF across 97 graphs/2240 edges) against matched J=0 -3|E| edge-reward control: hits 11/12 (91.7%) N=48 and first-ever prospective 3/12 (25.0%, 3/3 compact L=8, 0 thin) N=64 crystals vs 0/24 -3|E| control (pooled p=6.104e-5; H084a/c OBSERVED, H084b REFUTED strictly due to bipartite-layer bug in compute_reeb_1width; post-hoc exact EXP-046 rw=6.500).",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-048/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-050",
        "type": "Experiment",
        "label": "EXP-050: Unconstrained-Topology (Zero Hard Connectivity) N=48,64 Crystallization vs Matched -3|E| Control (H086c OBSERVED, H086a/b REFUTED on N=64 Yield 2/12 & Connected-Sum Necks)",
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "cex:free_topology_connected_sum_dumbbell",
        "type": "Counterexample",
        "label": "Unconstrained-Topology N=64 Connected-Sum Dumbbell Traps (30+34 4-Edge Collar & 28+36 6-Edge Collar With 90-100% Defects On Collar)",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "exp:EXP-050",
        "target": "exp:EXP-048",
        "type": "Depends on",
        "evidence": "Removes hard global connectivity completely (0 Tarjan/BFS checks, unconstrained ER starts, all-1024-graph N=5 & all-64-graph N=4 Boltzmann verified) and cures |E|=129 & Reeb bug: 24/24 self-connect from 15/24 disconnected starts, 24/24 exact deg=4, 9/12 N=48 & 2/12 compact L=8 N=64 vs 0/24 -3|E| control (pooled p=4.883e-4, H086c PASS; H086a/b REFUTED strictly on N=64 yield 2/12<3/12 and pinched s4/s6 MILP lb=8,6<10; 48/48 max_raw_diff=0.0, 4/4 bit-exact replays).",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-050/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "cex:free_topology_connected_sum_dumbbell",
        "target": "exp:EXP-050",
        "type": "Supports",
        "evidence": "Independent review dissected N=64 s6 (30+34 lobes, 4-edge umbilical collar, lam3/lam2=7.17x, 11/11 defects within d<=1 of collar, 100% Ricci-flat lobe interiors) and s4 (28+36 lobes, 6-edge collar, 19/21 defects on collar), proving free-topology cooling can trap incipient connected-sum surfaces M1#M2.",
        "confidence": 1.0,
        "source_ref": "reports/negative_results/adversarial_review_exp050.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    for h_id, rel in [("H086a", "Contradicts"), ("H086b", "Contradicts"), ("H086c", "Supports")]:
        s1_edges.append({
            "source": "exp:EXP-050",
            "target": "hyp:" + h_id,
            "type": rel,
            "evidence": f"EXP-050 pre-registered gate {h_id} outcome independently verified on 48/48 graphs (max_raw_diff=0.0) and audited.",
            "confidence": 1.0,
            "source_ref": "results/EXP-050/summary.json",
            "date": TODAY,
            "epistemic_status": "OBSERVED",
        })
    s1_nodes.append({
        "id": "eq:unconstrained_flat_surface_fission_theorem",
        "type": "Equation",
        "label": "Theorem 18: Asymptotic Equilibrium Topological Fission of Unconstrained Flat 2-Manifolds (P_eq(conn) -> 0 as exp(-Omega(sqrt(N))); Sub-Extensive Component-Penalty Cure)",
        "epistemic_status": "DERIVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-052",
        "type": "Experiment",
        "label": "EXP-052: Unconstrained-Topology PT Macro-Fusion, Two-Universe Hysteresis & Theorem 18 Equilibrium Fission (3/3 Gates PASS: H088a/b/c OBSERVED)",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "eq:unconstrained_flat_surface_fission_theorem",
        "target": "exp:EXP-052",
        "type": "Supports",
        "evidence": "Proves universal single-component upper bound a_N <= (5/2) sigma_1(N)/N, explicit exp(sqrt(N)/(3 sqrt(2))) multi-component growth via diagonal-6-q-0 (|Aut|=24), asymptotic fission P_eq(conn)->0 (crossing <50% at N=96: 36.08%, N=120: 24.50%), and sub-extensive cure beta*alpha(N) >= ln N + 2 ln(1+ln N) + omega(1); independently audited & certified [DERIVED] (proved_theorems=18).",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/unconstrained_flat_surface_fission_theorem.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:EXP-052",
        "target": "exp:EXP-050",
        "type": "Depends on",
        "evidence": "Unconstrained R=12 PT (T in [0.28, 1.35], zero connectivity guards, all-1024-graph N=5 PT Boltzmann verified) fuses 12/12 balanced two-lobe ER starts (9/12 combined N=48 flat crystals) while exact two-tori starts lock 12/12 in 2 components (paired p=2.441e-4, round trips 0.33/0.0 vs 4.0/5.5); 36/36 + EGF verified max_raw_diff=0.0, 2/2 bit-exact replays.",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-052/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    for h_id in ("H088a", "H088b", "H088c"):
        s1_edges.append({
            "source": "exp:EXP-052",
            "target": "hyp:" + h_id,
            "type": "Supports",
            "evidence": f"EXP-052 pre-registered gate {h_id} PASSED and independently audited (36/36 + EGF max_raw_diff=0.0, 2/2 bit-exact replays).",
            "confidence": 1.0,
            "source_ref": "results/EXP-052/summary.json",
            "date": TODAY,
            "epistemic_status": "OBSERVED",
        })
    s1_nodes.append({
        "id": "eq:dimension_free_wedge_ricci_quantization_theorem",
        "type": "Equation",
        "label": "Theorem 19: Exact Mixed-Degree Ollivier-Ricci Law kappa=1/d_u+(1+M)/d_v-1, Even-Degree Dimensional Staircase & Sharp Curvature-Forced 3->4 Valence Jump",
        "epistemic_status": "DERIVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-054",
        "type": "Experiment",
        "label": "EXP-054: Zero-Target-Degree Dimensional Staircase (1D/2D/3D) & Curvature-Forced 3->4 Jump (H089a/b/c strict REFUTED; 8/8 1D, 7/16 2D vs 0/16 ctrl, 8/8 3->4 jump)",
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "cex:octahedral_link_non_cubical_3d",
        "type": "Counterexample",
        "label": "Local 3D Octahedral Vertex Links K_{2,2,2} Under 2-Hop Congestion Do Not Automatically Close 3-Cubes Q_3 (EXP-054 dim3_r11 s3: 4/6 Octahedral Vertices in 0 Cubes)",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "eq:dimension_free_wedge_ricci_quantization_theorem",
        "target": "exp:EXP-054",
        "type": "Supports",
        "evidence": "Proves exact mixed-degree curvature formula (verified across 4,495 edges / 143 graphs to 4.44e-16), complete classification of flat bipartite (0,2)-graphs into 2D-regular cross-polytopal complexes & {2,4}-mixed diagonal-boundary strips, zero-target-degree staircase r in (4D-2,4D), and sharp discharging threshold gamma > 72(6-r)alpha for 3->4 valence jump; audited & certified [DERIVED] (proved_theorems=19).",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:EXP-054",
        "target": "exp:EXP-052",
        "type": "Depends on",
        "evidence": "Deletes explicit target degree 4 completely via pure 1-hop wedge cost alpha*C(d_i,2): 8/8 exact 1D cycles, 7/16 exact 2D crystals vs 0/16 spinless ctrl (p=0.0078), 8/8 paired curvature-forced 3->4 jumps at r=5.75 (d4: 11.1%->60.8%, p=0.0078, 4.06x rms drop), and 4/4 3D <d>=5.74 with octahedral links; all 3 gates strictly REFUTED on 1-run/metastability/sc=1 margins (60/60 verified max_raw_diff=6.22e-15, 2/2 replays).",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-054/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "cex:octahedral_link_non_cubical_3d",
        "target": "exp:EXP-054",
        "type": "Supports",
        "evidence": "Role 6 dissection of dim3_r11 N=38 s3 showed 4/6 exact K_{2,2,2} octahedral vertices lie in 0 3-cubes and only 1 total Q_3 exists (vs 38 cubes in Cay(Z_38,{+-1,+-7,+-11})), proving local 2-hop flatness is strictly weaker in 3D than 2D.",
        "confidence": 1.0,
        "source_ref": "reports/negative_results/adversarial_review_exp054.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    for h_id in ("H089a", "H089b", "H089c"):
        s1_edges.append({
            "source": "exp:EXP-054",
            "target": "hyp:" + h_id,
            "type": "Contradicts",
            "evidence": f"EXP-054 pre-registered gate {h_id} strictly REFUTED (zero goalpost moving; 60/60 verified max_raw_diff=6.22e-15, 2/2 bit-exact replays).",
            "confidence": 1.0,
            "source_ref": "results/EXP-054/summary.json",
            "date": TODAY,
            "epistemic_status": "OBSERVED",
        })
    s1_nodes.append({
        "id": "eq:strictly_local_topological_conservation_theorem",
        "type": "Equation",
        "label": "Theorem 20: Exact Proposal Symmetry, Connected-Component Partition Conservation & Single-Universe Ergodicity of Strictly Local Radius-3 Graph Dynamics (L2+L3+LS)",
        "epistemic_status": "DERIVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-056",
        "type": "Experiment",
        "label": "EXP-056: 100% Strictly Local Radius-3 Single-Universe 2D Crystallization (50/50 zero-Tarjan conn; 6/10 N=36 & 2/6 N=48 zero-Wolff crystals; 10/10 vs 0/10 local barrier; H090a/b/c strict REFUTED)",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "eq:strictly_local_topological_conservation_theorem",
        "target": "exp:EXP-056",
        "type": "Supports",
        "evidence": "Proves exact Q(G->G')=Q(G'->G) (Hastings=1, zero global |E|), exact component-partition conservation Pi(G')=Pi(G) (zero Tarjan/BFS), irreducibility & single-universe ergodicity on C_N for all N>=3, p_2>0, and necessity of L2 (K_{1,N-1} fixed point); brute-force verified in exact rational arithmetic across 16,127 transitions (0 errors) and certified [DERIVED] (proved_theorems=20).",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/strictly_local_topological_conservation_theorem.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:EXP-056",
        "target": "exp:EXP-052",
        "type": "Depends on",
        "evidence": "Dynamically bypasses Theorem 18 equilibrium fission via strictly local topological conservation (50/50 connected, 0 Tarjan/BFS, 0 global moves, 0 Wolff on primary): 6/10 N=36 & 2/6 N=48 exact flat 2D crystals (6/6 exact MILP optima 12..16), 10/10 vs 0/10 local barrier p=0.000977, 0/16 spinless ctrl; all 3 strict composite gates REFUTED (50/50 verified max_raw_diff=6.66e-16, 2/2 bit-exact replays).",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-056/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    for h_id in ("H090a", "H090b", "H090c"):
        s1_edges.append({
            "source": "exp:EXP-056",
            "target": "hyp:" + h_id,
            "type": "Contradicts",
            "evidence": f"EXP-056 pre-registered composite gate {h_id} strictly REFUTED (zero goalpost moving; 50/50 verified max_raw_diff=6.66e-16, 2/2 bit-exact replays).",
            "confidence": 1.0,
            "source_ref": "results/EXP-056/summary.json",
            "date": TODAY,
            "epistemic_status": "OBSERVED",
        })
    s1_nodes.append({
        "id": "eq:coordinate_free_emergent_surface_reversibility_theorem",
        "type": "Equation",
        "label": "Theorem 21: Coordinate-Free Reversible Dynamics (ISPG & CF-Q2R), Exact Lieb-Robinson Cones, Dispersionless Solitons, 6-Half-Step Breathers & 3-Way Holonomy Trichotomy on Emergent Flat 2D Surfaces",
        "epistemic_status": "DERIVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-058",
        "type": "Experiment",
        "label": "EXP-058: Coordinate-Free Reversible Waves, Solitons, Breathers & Topological Holonomy on All 47 Self-Grown Flat 2D Surfaces (H091a/b OBSERVED, H091c strict REFUTED 4/5; REALITY held 0/4 static substrate)",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "eq:coordinate_free_emergent_surface_reversibility_theorem",
        "target": "exp:EXP-058",
        "type": "Supports",
        "evidence": "Proves exact bijectivity, R-involution symmetry, permutation equivariance, unit-speed Lieb-Robinson cones, dispersionless 2-particle parallel solitons, 6-half-step CF-Q2R square breathers, chiral obstruction on Klein bottles (w_1!=0), and exact 3-way holonomy trichotomy (mu_Mob=1/q on all axial Klein bottles); independently verified across all 1,048 A01 surfaces & 13 adversarial graphs (0 exceptions) and certified [DERIVED] (proved_theorems=21).",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    s1_edges.append({
        "source": "exp:EXP-058",
        "target": "exp:EXP-046",
        "type": "Depends on",
        "evidence": "Evaluates ISPG and CF-Q2R across all 47 archived self-grown flat 2D surfaces (EXP-046/048/050/054) + 6 canonical + 47 bip-RRG-4 controls: 0 reversibility/lightcone errors, 47/47 solitons vs 0.170 active R-PG control (p=7.11e-15), 47/47 breathers (41/41 non-tied, p=4.55e-13), CF-Q2R 2D cone suppression (46/47, p=3.41e-13), 53/53 holonomy trichotomy. REALITY held at 0/4 (static substrate).",
        "confidence": 1.0,
        "source_ref": "experiments/EXP-058/SPECIFICATION.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    for h_id, rel in (("H091a", "Supports"), ("H091b", "Supports"), ("H091c", "Contradicts")):
        s1_edges.append({
            "source": "exp:EXP-058",
            "target": "hyp:" + h_id,
            "type": rel,
            "evidence": f"EXP-058 pre-registered gate {h_id}: {'OBSERVED' if rel == 'Supports' else 'strictly REFUTED (4/5 sub-checks; control active_frac=0.363 vs <0.35)'} (100/100 verified max_num_diff=0.0, 4/4 bit-exact movie replays).",
            "confidence": 1.0,
            "source_ref": "results/EXP-058/summary.json",
            "date": TODAY,
            "epistemic_status": "OBSERVED",
        })
    s1_nodes.append({
        "id": "eq:all_to_all_emergent_locality_theorem",
        "type": "Equation",
        "label": "Theorem 22: Continuous-to-Discrete Hypercube Collapse & Universal Expander vs 2D Spatial Locality Separation (b(G_N)<=2*sqrt(2N)+2 vs Theta(N))",
        "epistemic_status": "DERIVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-060",
        "type": "Experiment",
        "label": "EXP-060: Dense All-to-All Continuous-to-Discrete Self-Wiring (H092a/c OBSERVED, H092b strict REFUTED; LOCALITY held 2/4 on Phase-2 erasure & exact MILP p=0.059)",
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "eq:discrete_einstein_hilbert_backreaction_theorem",
        "type": "Equation",
        "label": "Theorem 23: Strictly Local Discrete Einstein-Hilbert Dynamics (Kawasaki Symmetry, Quadratic-Completion Gravity, Sharp R_v<=1 Triangle-Free Cap & Non-Collapse Stability; Lean 4 Core Verified)",
        "epistemic_status": "DERIVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-062",
        "type": "Experiment",
        "label": "EXP-062: Bidirectional Matter-Curvature Back-Reaction & Curvature-Mediated Gravity (16/16 Dir-1 wells, 7/7 curved captures, N=48 6/6 80.6% binding; H093a/b/c strict REFUTED on cap metastability & polaron self-trapping; REALITY held 0/4)",
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "eq:barrier_free_wedge_local_dynamics_theorem",
        "type": "Equation",
        "label": "Theorem 24: Barrier-Free Wedge Frustrated-Edge Annihilation & Exact Bipartite Magnetization-Defect Lower Bound sum|d_v-k|>=k|M| (Lean 4 Kernel-Verified)",
        "epistemic_status": "DERIVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-064",
        "type": "Experiment",
        "label": "EXP-064: Unified Zero-Target-4 + 100% Strictly Local Dynamics (H094c OBSERVED 8/8 vs 1/8 p=0.0078; 40/40 zero-Tarjan conn; 8/8 exact Lean 4 bound saturation; H094a/b strict REFUTED)",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.extend([
        {
            "source": "eq:all_to_all_emergent_locality_theorem",
            "target": "exp:EXP-060",
            "type": "Supports",
            "evidence": "Verified across 526/526 bipartite A01 surfaces, 189/189 even-N in [18,64], and 8/8 odd-q axial Klein bottles (0 counterexamples); certified [DERIVED] (proved_theorems=22).",
            "confidence": 1.0,
            "source_ref": "mathematics/proofs/all_to_all_emergent_locality_theorem.md",
            "date": TODAY,
            "epistemic_status": "DERIVED",
        },
        {
            "source": "eq:discrete_einstein_hilbert_backreaction_theorem",
            "target": "exp:EXP-062",
            "type": "Supports",
            "evidence": "Sharp ORC upper bounds verified via SciPy HiGHS LP across 1,772 graphs / 22,845 edges (0 violations); core algebraic identities verified in Lean 4 DiscreteEinsteinHilbert.lean; certified [DERIVED] (proved_theorems=23).",
            "confidence": 1.0,
            "source_ref": "mathematics/proofs/discrete_einstein_hilbert_backreaction_theorem.md",
            "date": TODAY,
            "epistemic_status": "DERIVED",
        },
        {
            "source": "eq:barrier_free_wedge_local_dynamics_theorem",
            "target": "exp:EXP-064",
            "type": "Supports",
            "evidence": "Parts 1-2 machine-verified in Lean 4.37.1 (zero sorry, zero custom axioms); 8/8 imbalanced EXP-064 runs saturated sum|d_v-4|=4|M| with exact equality; certified [DERIVED] (proved_theorems=24).",
            "confidence": 1.0,
            "source_ref": "mathematics/proofs/barrier_free_wedge_local_dynamics_theorem.md",
            "date": TODAY,
            "epistemic_status": "DERIVED",
        },
    ])
    for exp_id, h_id, rel, src in [
        ("exp:EXP-060", "H092a", "Supports", "results/EXP-060/summary.json"),
        ("exp:EXP-060", "H092b", "Contradicts", "results/EXP-060/summary.json"),
        ("exp:EXP-060", "H092c", "Supports", "results/EXP-060/summary.json"),
        ("exp:EXP-062", "H093a", "Contradicts", "results/EXP-062/summary.json"),
        ("exp:EXP-062", "H093b", "Contradicts", "results/EXP-062/summary.json"),
        ("exp:EXP-062", "H093c", "Contradicts", "results/EXP-062/summary.json"),
        ("exp:EXP-064", "H094a", "Contradicts", "results/EXP-064/summary.json"),
        ("exp:EXP-064", "H094b", "Contradicts", "results/EXP-064/summary.json"),
        ("exp:EXP-064", "H094c", "Supports", "results/EXP-064/summary.json"),
    ]:
        s1_edges.append({
            "source": exp_id,
            "target": "hyp:" + h_id,
            "type": rel,
            "evidence": f"{exp_id} pre-registered gate {h_id}: {'OBSERVED' if rel == 'Supports' else 'strictly REFUTED (zero goalpost moving)'}.",
            "confidence": 1.0,
            "source_ref": src,
            "date": TODAY,
            "epistemic_status": "OBSERVED",
        })
    s1_nodes.extend([
        {
            "id": "exp:EXP-062b",
            "type": "Experiment",
            "label": "EXP-062b: Separation-of-Scales Strictly Local PT Emergent Gravity (H095a/b OBSERVED 10/10 halos & 10/10 bullseye captures; H095c REFUTED on N=36 swap starvation; REALITY held 0/4)",
            "epistemic_status": "OBSERVED",
        },
        {
            "id": "eq:universal_magnetization_gap_pt_theorem",
            "type": "Equation",
            "label": "Theorem 25: Universal Non-Bipartite Magnetization Energy Gap H_ws - N f(4) >= 2*Delta*|M| + (2|J|-Delta)*E_frust & Frustration-H-REMD Base-Energy Cancellation (Lean 4.37.1 Core Verified; 31 Total Lean Proofs)",
            "epistemic_status": "DERIVED",
        },
        {
            "id": "exp:EXP-068",
            "type": "Experiment",
            "label": "EXP-068: Frustration-Interpolating Strictly Local H-REMD (42/42 conn & Lean gap OK, 1st N=48 zero-target-4 zero-Wolff flat crystal diagonal-6-8-0, H097a/b/c strict REFUTED)",
            "epistemic_status": "OBSERVED",
        },
    ])
    s1_edges.append({
        "source": "eq:universal_magnetization_gap_pt_theorem",
        "target": "exp:EXP-068",
        "type": "Supports",
        "evidence": "7 new core theorems verified in Lean 4.37.1 MagnetizationEnergyGap.lean (31 total, zero sorry, zero custom axioms); 32,768 N=5 states verified with min_slack=0.0; 42/42 EXP-068 runs obeyed bound with 14/14 exact saturation; certified [DERIVED] (proved_theorems=25).",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/universal_magnetization_gap_pt_theorem.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    for exp_id, h_id, rel, src in [
        ("exp:EXP-062b", "H095a", "Supports", "results/EXP-062b/summary.json"),
        ("exp:EXP-062b", "H095b", "Supports", "results/EXP-062b/summary.json"),
        ("exp:EXP-062b", "H095c", "Contradicts", "results/EXP-062b/summary.json"),
        ("exp:EXP-068", "H097a", "Contradicts", "results/EXP-068/summary.json"),
        ("exp:EXP-068", "H097b", "Contradicts", "results/EXP-068/summary.json"),
        ("exp:EXP-068", "H097c", "Contradicts", "results/EXP-068/summary.json"),
    ]:
        s1_edges.append({
            "source": exp_id,
            "target": "hyp:" + h_id,
            "type": rel,
            "evidence": f"{exp_id} pre-registered gate {h_id}: {'OBSERVED' if rel == 'Supports' else 'strictly REFUTED (zero goalpost moving)'}.",
            "confidence": 1.0,
            "source_ref": src,
            "date": TODAY,
            "epistemic_status": "OBSERVED",
        })
    s1_nodes.extend([
        {
            "id": "eq:continuous_plaquette_locality_theorem",
            "type": "Equation",
            "label": "Theorem 26: Continuous Simple-3-Path Plaquette-Flatness Self-Wiring, Exact Hypercube Collapse, 2D Energy Gap (8*beta/5)|N_sq-N|, & Strictly-Local Edge Retention (Lean 4.37.1 Verified; 50 Total Lean Proofs)",
            "epistemic_status": "DERIVED",
        },
        {
            "id": "exp:EXP-066",
            "type": "Experiment",
            "label": "EXP-066: Continuous Plaquette Phase 1 + Strictly-Local Edge-Retaining Phase 2 (H096c OBSERVED 5/5; H096a/b REFUTED on 40s MILP cap & 1/16 retention seed 33.86%; 48/48 standalone opt=True MILP wins; LOCALITY held 2/4)",
            "epistemic_status": "OBSERVED",
        },
    ])
    s1_edges.append({
        "source": "eq:continuous_plaquette_locality_theorem",
        "target": "exp:EXP-066",
        "type": "Supports",
        "evidence": "6 new core theorems verified in Lean 4.37.1 ContinuousPlaquetteLocality.lean (50 total across 10 modules, zero sorry, zero custom axioms); certified [DERIVED] (proved_theorems=26) after Role 6 Part 2(c) revision; 48/48 EXP-066 runs obeyed Lean retention bound.",
        "confidence": 1.0,
        "source_ref": "mathematics/proofs/continuous_plaquette_locality_theorem.md",
        "date": TODAY,
        "epistemic_status": "DERIVED",
    })
    for exp_id, h_id, rel, src in [
        ("exp:EXP-066", "H096a", "Contradicts", "results/EXP-066/summary.json"),
        ("exp:EXP-066", "H096b", "Contradicts", "results/EXP-066/summary.json"),
        ("exp:EXP-066", "H096c", "Supports", "results/EXP-066/summary.json"),
    ]:
        s1_edges.append({
            "source": exp_id,
            "target": "hyp:" + h_id,
            "type": rel,
            "evidence": f"{exp_id} pre-registered gate {h_id}: {'OBSERVED' if rel == 'Supports' else 'strictly REFUTED (zero goalpost moving)'}.",
            "confidence": 1.0,
            "source_ref": src,
            "date": TODAY,
            "epistemic_status": "OBSERVED",
        })
    s1_nodes.append({
        "id": "exp:EXP-066b",
        "type": "Experiment",
        "label": "EXP-066b: Interior-Band Continuous Plaquette Self-Wiring & Strictly-Local 2D Emergence (3/3 PASS 22/22 checks, 48/48 opt=True MILP, 56.8%/52.8% edge retention; promotes LOCALITY 2/4 -> 3/4, Ledger 15/28)",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "eq:continuous_plaquette_locality_theorem",
        "target": "exp:EXP-066b",
        "type": "Supports",
        "evidence": "EXP-066b executed Theorem #26 in the strict interior band J1=-108 (r=7.714) on fresh seeds, passing 22/22 pre-registered checks (H100a/b/c OBSERVED), 48/48 opt=True MILP, 0 check_066b mismatches, and hostile Role 6 audit promoting LOCALITY 2/4 -> 3/4 (15/28).",
        "confidence": 1.0,
        "source_ref": "reports/negative_results/adversarial_review_exp066b.md",
        "date": TODAY,
        "epistemic_status": "OBSERVED",
    })
    for exp_id, h_id, rel, src in [
        ("exp:EXP-066b", "H100a", "Supports", "results/EXP-066b/summary.json"),
        ("exp:EXP-066b", "H100b", "Supports", "results/EXP-066b/summary.json"),
        ("exp:EXP-066b", "H100c", "Supports", "results/EXP-066b/summary.json"),
    ]:
        s1_edges.append({
            "source": exp_id,
            "target": "hyp:" + h_id,
            "type": rel,
            "evidence": f"{exp_id} pre-registered gate {h_id}: OBSERVED (zero threshold relaxation; Role 6 audited).",
            "confidence": 1.0,
            "source_ref": src,
            "date": TODAY,
            "epistemic_status": "OBSERVED",
        })
    s1_nodes.append({
        "id": "exp:EXP-070", "type": "Experiment",
        "label": "EXP-070 joint spin and wedge scaling in replica exchange",
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-062c", "type": "Experiment",
        "label": "EXP-062c curvature coupling at a common temperature",
        "epistemic_status": "OBSERVED",
    })
    s1_edges.append({
        "source": "eq:discrete_einstein_hilbert_backreaction_theorem",
        "target": "exp:EXP-062c", "type": "Supports",
        "evidence": "At common temperature the shared geometry terms cancel from the swap exponent.",
        "confidence": 1.0, "source_ref": "mathematics/lean/EmergenceProofs/GHremdCancellation.lean",
        "date": "2026-12-29", "epistemic_status": "DERIVED",
    })
    for suffix, title in (("d", "Curvature feedback against two point controls"),
                          ("e", "Follow-up at equal field weight")):
        s1_nodes.append({
            "id": "exp:EXP-062" + suffix, "type": "Experiment",
            "label": title, "epistemic_status": "OBSERVED",
        })
    s1_nodes.append({
        "id": "exp:EXP-070b", "type": "Experiment",
        "label": "Replica exchange at equal local effort", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-070c", "type": "Experiment",
        "label": "Swap order and balanced endpoints without like-sign edges", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-070d", "type": "Experiment",
        "label": "Time spent balanced without like-sign edges", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-070e", "type": "Experiment",
        "label": "Early and late exchanges from identical checkpoints", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-070f", "type": "Experiment",
        "label": "Marked walker delivery with pre-offer selection", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-070g", "type": "Experiment",
        "label": "Exact first visits under independent offers", "epistemic_status": "DERIVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-070h", "type": "Experiment",
        "label": "Offer order from slot five in networks", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-070i", "type": "Experiment",
        "label": "Exchange link comparison on archived starts", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-071", "type": "Experiment",
        "label": "Reversible mixing on self-grown surfaces", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-072", "type": "Experiment",
        "label": "Three spin rules on every self-grown network", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-073", "type": "Experiment",
        "label": "Growth of order on networks of 64 and 144 vertices", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-070j", "type": "Experiment",
        "label": "Replica spacing and visits from slot five", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-074", "type": "Experiment",
        "label": "Cooling time and flat surfaces of 64 and 100 vertices", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-075", "type": "Experiment",
        "label": "Waiting at one temperature for flat surfaces of 100 and 144 vertices", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-076", "type": "Experiment",
        "label": "A moving pattern on self-grown sheets", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-077", "type": "Experiment",
        "label": "Shapes of first perfect sheets against a census", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-071b", "type": "Experiment",
        "label": "Two rewind errors with intrinsic and random local pairings", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-078", "type": "Experiment",
        "label": "Walkers that need links and write links", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-079", "type": "Experiment",
        "label": "First shapes against a forecast from escape rates", "epistemic_status": "REFUTED",
    })
    s1_nodes.append({
        "id": "exp:EXP-071c", "type": "Experiment",
        "label": "Residual contrast from two conserved counts", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-081", "type": "Experiment",
        "label": "Head-on collisions of lines are rewinds", "epistemic_status": "DERIVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-084", "type": "Experiment",
        "label": "Development comparison of matched sheets missed the travel power target at 100 dots",
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-083", "type": "Experiment",
        "label": "Sheet shape and shortcuts both move the spectral slope", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-071d", "type": "Experiment",
        "label": "Conditional dispersion after two neighboring errors", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-066c", "type": "Experiment",
        "label": "Beyond-N=64 self-wiring scaling (N=80), strictly-local exact flat closure (9/16), and the memory-erasure wall",
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-080", "type": "Experiment",
        "label": "Two walkers that change each other through rewritten links", "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-085", "type": "Experiment",
        "label": "Unselected multi-size scaling N=64..256 hits Shortcut-Torus Scaling Wall (0/3 gates)",
        "epistemic_status": "REFUTED",
    })
    s1_nodes.append({
        "id": "exp:EXP-066d", "type": "Experiment",
        "label": "Initial-coupling synaptic inertia closes 16/24 flat sheets with memory intact and confirms Lean 4 ceiling mu*=12.5 (3/3 gates)",
        "epistemic_status": "OBSERVED",
    })
    s1_nodes.append({
        "id": "exp:EXP-086", "type": "Experiment",
        "label": "L1 V-funnel Ricci flatness cures 256-node hubs (94.5% flat, slope 0.43) but hits Weak-Neck Pinch Wall blocking spin crossing (0/3 gates)",
        "epistemic_status": "REFUTED",
    })
    for h in registry["hypotheses"]:
        if h["experiment"] in {"EXP-086", "EXP-066d", "EXP-085", "EXP-080", "EXP-066c", "EXP-071d", "EXP-071c", "EXP-078", "EXP-079", "EXP-071b", "EXP-077", "EXP-076", "EXP-075", "EXP-074", "EXP-070j", "EXP-073", "EXP-072", "EXP-070", "EXP-062c", "EXP-062d", "EXP-062e", "EXP-070b", "EXP-070c", "EXP-070d", "EXP-070e", "EXP-070f", "EXP-070g", "EXP-070h", "EXP-070i", "EXP-071"}:
            exp = h["experiment"]
            s1_edges.append({
                "source": "exp:" + exp, "target": "hyp:" + h["id"],
                "type": "Supports" if h["status"] == "supported" else "Contradicts",
                "evidence": h["title"], "confidence": 1.0,
                "source_ref": ("reports/verification/070h_links/summary.json" if exp == "EXP-070i"
                               else f"results/{exp}/summary.json"),
                "date": "2027-01-02" if exp in {"EXP-066c", "EXP-066d", "EXP-080", "EXP-085", "EXP-086"} else "2027-01-01" if exp in {"EXP-071d", "EXP-071c", "EXP-071b", "EXP-078", "EXP-079"} else "2026-12-31" if exp in {"EXP-077", "EXP-076", "EXP-070j", "EXP-074", "EXP-075"} else "2026-12-30" if exp in {"EXP-070b", "EXP-070c", "EXP-070d", "EXP-070e", "EXP-070f", "EXP-070g", "EXP-070h", "EXP-070i", "EXP-071", "EXP-072", "EXP-073"} else "2026-12-29",
                "epistemic_status": "DERIVED" if exp == "EXP-070g" else "OBSERVED",
            })
    build_initial_knowledge_graph(Path(__file__).resolve().parents[2], extra_nodes=s1_nodes, extra_edges=s1_edges)
