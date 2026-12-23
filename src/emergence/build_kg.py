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
        {"id": "hyp:H015", "type": "Hypothesis", "label": "H015: N-scaled Wolff + FWER precision-matrix geodesic stitching restores rho_S > 0.95 at N=144..256 (linear-response paramagnetic Ising)", "epistemic_status": "REPRODUCED"},
        {"id": "hyp:H016", "type": "Hypothesis", "label": "H016: Coordinate-free lateral inhibition / L1 sparsity yields connected low-k_eff locality without clique fragmentation", "epistemic_status": "REFUTED"},
        {"id": "hyp:H017", "type": "Hypothesis", "label": "H017: Cross-substrate universality (2D Ising FSS reproduced; RBN K=2 reproduced; Life SOC refuted; Noisy Majority awaiting L^2 equilibration)", "epistemic_status": "UNKNOWN"},
        {"id": "hyp:H018", "type": "Hypothesis", "label": "H018: Spontaneous coherent ballistic gliders emerge in Conway/HighLife vs 0.000 nulls; Critters & perturbation survival awaiting Session 5 fix", "epistemic_status": "UNKNOWN"},
        {"id": "hyp:H019", "type": "Hypothesis", "label": "H019: Pure 1-Edge Confluent No-Go Proposition (Robertson-Seymour / Dorogovtsev / Kigami synthesis) vs non-circular multi-edge schedule instability", "epistemic_status": "DERIVED"},
        {"id": "hyp:H020", "type": "Hypothesis", "label": "H020: Subcritical partial-correlation plasticity breaks Sparsity-Connectivity-Clustering dilemma", "epistemic_status": "REFUTED"},
        # Session 3 & 4 Experiments, Theorems, Observations, Counterexamples
        {"id": "exp:EXP-001c", "type": "Experiment", "label": "EXP-001c: Precision Stitching (invalidated by O(1/N) Wolff bug) & Odd-Wolff Parity Check", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-001d", "type": "Experiment", "label": "EXP-001d: N-Scaled Wolff + FWER Precision Stitching (N=16..256) & Bern(2/3) d_TV_ind Counterexample", "epistemic_status": "REPRODUCED"},
        {"id": "exp:EXP-002c", "type": "Experiment", "label": "EXP-002c: RTX A500 GPU N=4096 Controls, Fixed ER-1024 & Confluent Diamond (C02/C03 vetoed circular)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-002d", "type": "Experiment", "label": "EXP-002d: Non-Circular Pure-Graph Confluent Rules (Exact Isomorphism) vs Multi-Edge Schedule Instability (GPU 512 probes)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-006", "type": "Experiment", "label": "EXP-006: Cross-Substrate Universality — Kauffman RBN K=2 & Conway Life SOC Falsification", "epistemic_status": "REPRODUCED"},
        {"id": "exp:EXP-006b", "type": "Experiment", "label": "EXP-006b: Multi-L (L=16..48) 2D Ising FSS, Periodic FK Clusters & Local-Sweep Critical Slowing Down", "epistemic_status": "REPRODUCED"},
        {"id": "exp:EXP-007b", "type": "Experiment", "label": "EXP-007b: White-Noise-Immune Periodic Glider Tracker (0.000 on Nulls; Conway/HighLife Ballistic Gliders)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-008b", "type": "Experiment", "label": "EXP-008b: Out-of-Sample L1 & 2-Hop Lateral Inhibition Plasticity Audit (H016 Refuted)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-008c", "type": "Experiment", "label": "EXP-008c: Subcritical OOS Conditional Cross-Entropy & Partial-Correlation Plasticity (Dimerization Collapse)", "epistemic_status": "OBSERVED"},
        {"id": "eq:sym_binary_metric_thm", "type": "Equation", "label": "Symmetric-Binary Metric Lemma (Z2 Hamming quotient, cf. Deza & Laurent 1997): For P(X_i=1)=1/2, d_TV_ind = 1-|rho| = 2 min_{s=+-1} P(S_i != s S_j) is an exact pseudometric", "epistemic_status": "DERIVED"},
        {"id": "eq:pure_edge_nogo_thm", "type": "Equation", "label": "Pure 1-Edge Confluent No-Go Proposition (cf. Robertson-Seymour 1986; Dorogovtsev et al. 2002; Kigami 2001): d_H=1 => tw<=O(1) & d_S<2; d_H>=2 => max deg = d_0 d_H^g -> inf", "epistemic_status": "DERIVED"},
        {"id": "obs:exp001d_fwer_stitch", "type": "Observation", "label": "N-scaled Wolff + 3-shuffle FWER ridge precision stitching achieves F1=0.998-1.000 and rho_S=0.994-1.000 at N=256 across all 4 graph families", "epistemic_status": "REPRODUCED"},
        {"id": "cex:bern23_dtv_ind", "type": "Counterexample", "label": "Bern(2/3) biased AND-collider breaks d_TV_ind triangle inequality by exact 5/27=18.52% (empirical 18.45%), while all 5 proven metrics pass 0%", "epistemic_status": "DERIVED"},
        {"id": "cex:exp002c_circular_faces", "type": "Counterexample", "label": "EXP-002c C02/C03 quad/tri subdivisions hardcoded explicit 2D CW-complex face lists on S^2 (vetoed 100% circular)", "epistemic_status": "ESTABLISHED"},
        {"id": "obs:exp002d_nogo_and_swing", "type": "Observation", "label": "Pure 1-edge confluent C01/C04/C05 are 100% isomorphic across schedules (max_deg=2*2^g blowup for d_H=2); non-circular multi-edge R05/R07/W01 swing 1.80-6.40 dims across schedules", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp006b_ising_fss", "type": "Observation", "label": "2D Wolff Ising (L=16..48) yields gamma/nu=1.776+-0.050 (theory 1.75), U4=0.608-0.611 (theory 0.6107), periodic FK discrete KS=0.0088-0.0132, disordered LLR=-0.0269", "epistemic_status": "REPRODUCED"},
        {"id": "cex:exp006b_critical_slowing", "type": "Counterexample", "label": "Local single-spin 2D Noisy Majority at 1000 sweeps suffers Model-A critical slowing down (T_eff=4.9 at L=48 -> apparent gamma/nu=0.876), resolved by L^2-scaled sweeps", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp007b_zero_null_gliders", "type": "Observation", "label": "Periodic rigid ballistic tracker gives exact 0.000 gliders on IID white noise, margolus_gas, and random_bs_null, while detecting 0.55-0.60/soup in Conway Life & 0.40-0.55 in HighLife", "epistemic_status": "OBSERVED"},
        {"id": "cex:critters_k2_bug", "type": "Counterexample", "label": "Bug in reversible_ca.py flipped k==2 blocks in margolus_critters (omitting Toffoli-Margolus k==2 identity); true Critters increases 40-step 1-bit damage from 1 to 851 cells", "epistemic_status": "OBSERVED"},
        {"id": "cex:exp008c_sinkhorn_dimers", "type": "Counterexample", "label": "Subcritical (cap=0.85) Birkhoff-Sinkhorn + L1 plasticity collapses all 4 rules (including partial-correlation) into 17-18 isolated dimers (k_eff=1.05-2.09, lcc=0.08), beaten by random rewiring", "epistemic_status": "OBSERVED"},
        # Session 5 Experiments, Observations, Counterexamples & Session 6 Hypotheses
        {"id": "hyp:H021", "type": "Hypothesis", "label": "H021: True Toffoli-Margolus Critters (k==2 fixed) restores chaotic Loschmidt breakdown (EXP-003b reproduced); stride=4 glider radiation in Session 6", "epistemic_status": "REPRODUCED"},
        {"id": "hyp:H022", "type": "Hypothesis", "label": "H022: L^2-equilibrated 2D Noisy Majority matches universal Ising Binder U4*=0.611 & discrete Hurwitz-zeta FK KS<=0.013", "epistemic_status": "OBSERVED"},
        {"id": "hyp:H023", "type": "Hypothesis", "label": "H023: p-Adic Bruhat-Tits boundary ultrametricity fails below Kesten-Stigum beta_c^KS=0.8814 (EXP-009) while UPGMA recovers 87-100% bulk clades", "epistemic_status": "REFUTED"},
        {"id": "hyp:H024", "type": "Hypothesis", "label": "H024: Concave-return Shannon-entropy-homeostatic plasticity breaks Sinkhorn dimerization", "epistemic_status": "REFUTED"},
        {"id": "exp:EXP-003b", "type": "Experiment", "label": "EXP-003b: True Toffoli-Margolus Critters (k==2 fixed) Chaotic Loschmidt Echo & Arrow of Time", "epistemic_status": "REPRODUCED"},
        {"id": "exp:EXP-006c", "type": "Experiment", "label": "EXP-006c: L^2-Equilibrated 2D Noisy Majority Universality & Exact Discrete Hurwitz-Zeta FK Audit", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-007c", "type": "Experiment", "label": "EXP-007c: True Critters Uniform Soups vs Strict >=50% Overlap Perturbation Survival", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-008d", "type": "Experiment", "label": "EXP-008d: Concave Entropy-Homeostatic Plasticity Audit (H024 Refuted — Bimodal Loophole)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-009", "type": "Experiment", "label": "EXP-009 (RQ07): p-Adic Bruhat-Tits Trees — Bulk Clade Recovery vs Kesten-Stigum & Bounded-Metric Trap", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp003b_critters_chaos", "type": "Observation", "label": "True Critters (k==2 fixed) has 0 reversal errors, 0 light-cone violations, chaotic 1-bit Loschmidt H=0.2651 & echo irreversibility +0.3449 bits/site (107x gas)", "epistemic_status": "REPRODUCED"},
        {"id": "obs:exp006c_majority_binder", "type": "Observation", "label": "L^2-equilibrated 2D Noisy Majority locks onto exact Ising Binder plateau U4=0.6081-0.6084 (T_eff>=49.2); discrete Hurwitz-zeta FK KS=0.0088-0.0132", "epistemic_status": "REPRODUCED"},
        {"id": "obs:exp007c_liouville_past", "type": "Observation", "label": "True Critters emits 0.00 gliders in uniform equilibrium soups (even at stride=4) yet radiates 4.3-6.7 gliders/droplet from low-entropy vacuum droplets (empirical confirmation of Liouville's Theorem & Past Hypothesis)", "epistemic_status": "OBSERVED"},
        {"id": "cex:exp008d_bimodal_loophole", "type": "Counterexample", "label": "Scalar Shannon-entropy homeostasis (k_eff=4) is bypassed by bimodal 70%-dimer + 25%-uniform-background weights, creating a fake K_36 spectral gap (0.17-0.25) despite lcc=0.08-0.18", "epistemic_status": "OBSERVED"},
        {"id": "cex:exp009_spurious_ultrametric", "type": "Counterexample", "label": "Bounded d_NVI/d_JSD_prof saturate near 1.0 making Euclidean 1D/2D boundaries falsely 100% ultrametric; sub-Kesten-Stigum beta=0.55 buries -log|rho| under noise while beta=1.10 rescues p-adic geometry", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp009_bulk_clades", "type": "Observation", "label": "Purely from boundary spins, UPGMA recovers 87.3% binary p=2 h=5 bulk clades and 100.0% (12/12) exact recall of ternary p=3 h=3 hidden bulk clades", "epistemic_status": "OBSERVED"},
        {"id": "hyp:H025", "type": "Hypothesis", "label": "H025: Pairwise -log|rho| p-adic separation tracks finite-depth SNR cutoff (not asymptotic Kesten-Stigum); high-SNR separation beta=1.20 observed", "epistemic_status": "OBSERVED"},
        {"id": "hyp:H026", "type": "Hypothesis", "label": "H026: Box-constrained Birkhoff (W_ij<=cap/4) breaks dimerization -> connected sparse small-world locality (H026a observed, 8/8 at N=64); 2D manifold H026b refuted (diam~ln N)", "epistemic_status": "OBSERVED"},
        {"id": "hyp:H027", "type": "Hypothesis", "label": "H027: Stride=4 dual-phase tracker empirically confirms Liouville's Theorem & Past Hypothesis (3.73/droplet vs 0.00 soup) & 0.000 nulls; random_bs RNG fix in EXP-007e", "epistemic_status": "OBSERVED"},
        # Session 6 Experiments, Observations, Counterexamples & Session 7 Hypotheses
        {"id": "exp:EXP-007d", "type": "Experiment", "label": "EXP-007d: Dual-Phase stride=4 Tracker — Liouville Past-Hypothesis Critters Droplets & Exact 0.000 IoU Null", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-008e", "type": "Experiment", "label": "EXP-008e: Box-Constrained Birkhoff (W_ij<=cap/4) & Renyi-2 Homeostasis (Locality Breakthrough vs Small-World Scaling)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-009b", "type": "Experiment", "label": "EXP-009b: p-Adic Boundary Geometry beta-Sweep — High-SNR Separation vs Finite-Depth SNR Cutoff", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp008e_birkhoff_locality", "type": "Observation", "label": "birkhoff_box_cap_mi passes H026a coordinate-freely (12/15 at N=36, 8/8 at N=64, lcc=0.969-1.000, CE=+0.0222) as clustered small-world network (diam 6.0->6.5 ~ ln N, not 2D manifold)", "epistemic_status": "OBSERVED"},
        {"id": "cex:renyi_finite_alpha_loophole", "type": "Counterexample", "label": "Every finite-order Renyi H_alpha homeostasis (H_1, H_2) admits a bimodal dimer+background loophole (p1=0.489, q_bg=0.511 => k_2=4.05); only H_inf box cap closes it", "epistemic_status": "DERIVED"},
        {"id": "obs:exp009b_high_snr_padic", "type": "Observation", "label": "At beta=1.20, unbounded -log|rho| cleanly separates p-adic trees (ultra=0.901-0.981, delta=0.029-0.043, recall=1.000) from Euclidean rings (0.228, 0.155) via finite-depth SNR cutoff", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp007d_liouville_confirmed", "type": "Observation", "label": "Dual-phase stride=4 confirms 0.000 false gliders (90/90 nulls), 0.000 empty-point IoU null (180/180), and Critters radiating 3.73 gliders/droplet (str=0.990) vs 0.00 uniform soup", "epistemic_status": "OBSERVED"},
        {"id": "hyp:H028", "type": "Hypothesis", "label": "H028: Trugenberger 4-cycle plaquette reinforcement minus 3-cycle inhibition + box-Birkhoff yields 2D manifold scaling", "epistemic_status": "REFUTED"},
        {"id": "hyp:H029", "type": "Hypothesis", "label": "H029: Exact global Tree Belief Propagation reproduces the true asymptotic Kesten-Stigum transition across h=2..30 (p=3 plateau 0.308 vs p=2 decay 0.0016 bits)", "epistemic_status": "REPRODUCED"},
        {"id": "hyp:H030", "type": "Hypothesis", "label": "H030: Explicit B/S replay & near-field r=3 glider survival settles Stage 5 OBJECTS to 4/4 (vetoed: r=3 non-interacting; active oscillator/scattering test in Session 8)", "epistemic_status": "UNKNOWN"},
        # Session 7 Experiments, Observations, Counterexamples & Session 8 Hypotheses
        {"id": "exp:EXP-008f", "type": "Experiment", "label": "EXP-008f: 4-Cycle Plaquette Plasticity (K_{a,b} collapse) & Scale-Invariant Box-Birkhoff Long-Epoch Audit (K_5-Clique Gas)", "epistemic_status": "OBSERVED"},
        {"id": "exp:EXP-009c", "type": "Experiment", "label": "EXP-009c: Exact Global Tree Belief Propagation — Asymptotic Kesten-Stigum Transition (h=2..30)", "epistemic_status": "REPRODUCED"},
        {"id": "exp:EXP-007e", "type": "Experiment", "label": "EXP-007e: Explicit (b_mask, s_mask) Replay & Near-Field r=3 Audit (Vetoed Non-Interacting)", "epistemic_status": "OBSERVED"},
        {"id": "cex:exp008f_k5_clique_gas", "type": "Counterexample", "label": "Long-epoch (ep=120) box-Birkhoff MI (W_ij<=cap/k) shatters lcc 0.97->0.24 into 17.7 detached K_5 cliques (K_{k+1}-clique gas observation); 4-cycle plaquettes collapse into bipartite K_{a,b} blocks", "epistemic_status": "OBSERVED"},
        {"id": "obs:exp009c_asymptotic_ks", "type": "Observation", "label": "At matched beta=0.78, exact tree BP decays p=2 -> 0.0016 bits (h=30) while p=3 plateaus at 0.308 bits (acc=0.772, >10^10x single-leaf pairwise MI)", "epistemic_status": "REPRODUCED"},
        {"id": "cex:exp007e_non_interacting_r3", "type": "Counterexample", "label": "Flipping 1 bit at (y+3,x+3) never interacts with gliders in 84-92% of trials (dies at t0+1 in Life or flies past in Critters); direct in-path collisions destroy 95%+ minimal solitons", "epistemic_status": "OBSERVED"},
        {"id": "hyp:H031", "type": "Hypothesis", "label": "H031: Explicitly optimizing global algebraic connectivity (Fiedler lambda_2 gradient / effective-resistance penalty) prevents K_5-clique detachment in EXP-008g", "epistemic_status": "HYPOTHESIS"},
        {"id": "hyp:H032", "type": "Hypothesis", "label": "H032: Active non-frozen (period>=2) coherent object census + genuine two-body glider scattering / Ollivier-curvature integration closes Stage 5 OBJECTS to 4/4 (EXP-007f)", "epistemic_status": "HYPOTHESIS"},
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
        {"source": "cex:bern23_dtv_ind", "target": "eq:sym_binary_metric_thm", "type": "Supports", "evidence": "Asymmetric Bern(2/3) AND-collider proves symmetry is strictly necessary: d_TV_ind fails triangle inequality by 5/27=18.52% (measured 18.45%).", "confidence": 0.99, "source_ref": "results/EXP-001d/summary.json", "date": TODAY, "epistemic_status": "DERIVED"},
        {"source": "obs:exp001d_fwer_stitch", "target": "hyp:H015", "type": "Supports", "evidence": "Fixes EXP-001c O(1/N) Wolff bug: FWER precision stitching recovers F1=0.998-1.000 & rho_S=0.994-1.000 across 4 graph families at N=256.", "confidence": 0.97, "source_ref": "results/EXP-001d/summary.json", "date": TODAY, "epistemic_status": "REPRODUCED"},
        {"source": "obs:exp001d_fwer_stitch", "target": "concept:ising_structure_learning", "type": "Is reproduced by", "evidence": "Linear-response inverse covariance recovery on paramagnetic Ising models reproduces classical graphical model structure learning.", "confidence": 0.98, "source_ref": "reports/negative_results/adversarial_review_session4.md", "date": TODAY, "epistemic_status": "REPRODUCED"},
        {"source": "eq:pure_edge_nogo_thm", "target": "hyp:H019", "type": "Supports", "evidence": "Proves no pure 1-edge confluent substitution yields a bounded-degree d>=2 manifold (d_H=1 => tw<=O(1), d_S<2; d_H>=2 => max_deg=d_0 d_H^g).", "confidence": 0.99, "source_ref": "mathematics/proofs/pure_edge_confluent_nogo_theorem.md", "date": TODAY, "epistemic_status": "DERIVED"},
        {"source": "obs:exp002d_nogo_and_swing", "target": "eq:pure_edge_nogo_thm", "type": "Supports", "evidence": "GPU EXP-002d verifies exact isomorphism and 2*2^g hub blowup on C04/C05 and 1.80-6.40 schedule swings on R05/R07/W01.", "confidence": 0.98, "source_ref": "results/EXP-002d/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:exp002c_circular_faces", "target": "rq:RQ15", "type": "Supports", "evidence": "Demonstrates circularity trap of encoding 2D CW-complex faces inside graph rewriting rules.", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session3.md", "date": TODAY, "epistemic_status": "ESTABLISHED"},
        {"source": "obs:exp006b_ising_fss", "target": "hyp:H017", "type": "Supports", "evidence": "2D Wolff Ising cleanly reproduces gamma/nu=1.776+-0.050, U4=0.608-0.611, and disordered LLR=-0.0269.", "confidence": 0.98, "source_ref": "results/EXP-006b/summary.json", "date": TODAY, "epistemic_status": "REPRODUCED"},
        {"source": "cex:exp006b_critical_slowing", "target": "hyp:H017", "type": "Depends on", "evidence": "Local-sweep 2D Noisy Majority requires L^2-scaled equilibration to overcome Model-A critical slowing down (tau ~ L^2.17).", "confidence": 0.98, "source_ref": "reports/negative_results/adversarial_review_session4.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp007b_zero_null_gliders", "target": "hyp:H018", "type": "Supports", "evidence": "Strict periodic rigid ballistic tracker eliminates 100% of white-noise hallucinations and isolates Conway/HighLife gliders.", "confidence": 0.97, "source_ref": "results/EXP-007b/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:critters_k2_bug", "target": "hyp:H018", "type": "Contradicts", "evidence": "Buggy k==2 inversion in reversible_ca.py invalidated Critters dynamics in EXP-003 and EXP-007b; must re-run in Session 5.", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session4.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:exp008c_sinkhorn_dimers", "target": "hyp:H020", "type": "Contradicts", "evidence": "All 4 coordinate-free plasticity rules (0/60 pass) collapse to isolated dimers under Sinkhorn + L1, beaten by random rewiring.", "confidence": 0.99, "source_ref": "results/EXP-008c/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "hyp:H023", "target": "theory:padic_holography", "type": "Is analogous to", "evidence": "EXP-009 tests classical ultrametric / Gromov delta-hyperbolic information geometry on hierarchical Bruhat-Tits trees (RQ07).", "confidence": 0.90, "source_ref": "results/EXP-009/summary.json", "date": TODAY, "epistemic_status": "ANALOGY"},
        # Session 5 Edges
        {"source": "obs:exp003b_critters_chaos", "target": "hyp:H021", "type": "Supports", "evidence": "True Critters (k==2 fixed) achieves 0 reversal errors, 0 light-cone violations, chaotic Loschmidt H=0.2651 & 107x stronger echo irreversibility than gas.", "confidence": 0.99, "source_ref": "results/EXP-003b/summary.json", "date": TODAY, "epistemic_status": "REPRODUCED"},
        {"source": "obs:exp006c_majority_binder", "target": "hyp:H022", "type": "Supports", "evidence": "L^2-equilibrated 2D Noisy Majority matches universal Ising U4=0.6081-0.6084 (T_eff>=49.2); discrete FK KS drops 16x to 0.0088-0.0132.", "confidence": 0.96, "source_ref": "results/EXP-006c/summary.json", "date": TODAY, "epistemic_status": "REPRODUCED"},
        {"source": "obs:exp007c_liouville_past", "target": "rq:RQ15", "type": "Supports", "evidence": "Reversible Critters cannot condense gliders from uniform maximum-entropy soups (0/80) but radiates 4.3-6.7 gliders/droplet out of equilibrium.", "confidence": 0.97, "source_ref": "reports/negative_results/adversarial_review_session5.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:exp008d_bimodal_loophole", "target": "hyp:H024", "type": "Contradicts", "evidence": "All 3 concave entropy-homeostatic plasticity rules pass 0/45 trials by exploiting a bimodal 70%-dimer + 25%-background loophole.", "confidence": 0.99, "source_ref": "results/EXP-008d/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:exp009_spurious_ultrametric", "target": "hyp:H023", "type": "Contradicts", "evidence": "Bounded d_NVI falsely marks Euclidean rings 100% ultrametric; sub-Kesten-Stigum beta=0.55 buries -log|rho| under noise (rescued above beta_c^KS=0.8814).", "confidence": 0.98, "source_ref": "reports/negative_results/adversarial_review_session5.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp009_bulk_clades", "target": "hyp:H023", "type": "Supports", "evidence": "UPGMA from boundary spins recovers 87.3% p=2 h=5 clades and 100% (12/12) exact recall of ternary p=3 h=3 hidden bulk clades.", "confidence": 0.97, "source_ref": "results/EXP-009/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        # Session 6 Edges
        {"source": "obs:exp008e_birkhoff_locality", "target": "hyp:H026", "type": "Supports", "evidence": "Box-capped Birkhoff MI passes H026a coordinate-freely (12/15 at N=36, 8/8 at N=64) while N-scaling (diam 6.0->6.5) refutes 2D manifold H026b.", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session6.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "cex:renyi_finite_alpha_loophole", "target": "hyp:H026", "type": "Contradicts", "evidence": "Renyi-2 homeostasis fails 0/15 via bimodal dimer+background loophole (p1=0.489 => k_2=4.05); only l_inf box cap closes it.", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session6.md", "date": TODAY, "epistemic_status": "DERIVED"},
        {"source": "obs:exp009b_high_snr_padic", "target": "hyp:H025", "type": "Supports", "evidence": "High-SNR unbounded -log|rho| cleanly separates p-adic trees from Euclidean boundaries via finite-depth SNR cutoff (not asymptotic KS).", "confidence": 0.98, "source_ref": "results/EXP-009b/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp007d_liouville_confirmed", "target": "hyp:H027", "type": "Supports", "evidence": "Dual-phase stride=4 proves 0.000 nulls and 3.73 gliders/droplet vs 0.00 uniform soup in true reversible Critters.", "confidence": 0.99, "source_ref": "results/EXP-007d/summary.json", "date": TODAY, "epistemic_status": "OBSERVED"},
        # Session 7 Edges
        {"source": "cex:exp008f_k5_clique_gas", "target": "hyp:H028", "type": "Contradicts", "evidence": "4-cycle plaquettes collapse into bipartite K_{a,b} blocks; box-Birkhoff MI shatters at ep=120 into 17.7 detached K_5 cliques (lcc=0.237).", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session7.md", "date": TODAY, "epistemic_status": "OBSERVED"},
        {"source": "obs:exp009c_asymptotic_ks", "target": "hyp:H029", "type": "Supports", "evidence": "Exact tree BP (h=2..30) confirms true asymptotic Kesten-Stigum transition at beta=0.78 (p=3 plateau 0.308 vs p=2 decay 0.0016 bits).", "confidence": 0.99, "source_ref": "results/EXP-009c/summary.json", "date": TODAY, "epistemic_status": "REPRODUCED"},
        {"source": "cex:exp007e_non_interacting_r3", "target": "hyp:H030", "type": "Contradicts", "evidence": "near_field_r3 failed to interact with gliders in 84-92% of trials; birthless random_bs_null beat Critters on static survival.", "confidence": 0.99, "source_ref": "reports/negative_results/adversarial_review_session7.md", "date": TODAY, "epistemic_status": "OBSERVED"},
    ]
    build_initial_knowledge_graph(Path(__file__).resolve().parents[2], extra_nodes=s1_nodes, extra_edges=s1_edges)
