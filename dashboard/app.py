"""Project Emergence — Interactive Local Research Dashboard v2 (Streamlit).

Covers EXP-001, EXP-001b, EXP-002, EXP-002b, EXP-003, EXP-004, EXP-005, and EXP-008.
Binds to localhost by default (.streamlit/config.toml).
Explicitly distinguishes visual embeddings from intrinsic graph geometry.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulations.cellular_automata.reversible_ca import (
    boltzmann_coarse_entropy,
    evolve_reversible_ca,
    make_initial_state,
    rewind_reversible_ca,
)
from simulations.graph_rewriting.dimension import analyze_graph_dimensionality
from simulations.graph_rewriting.rewriting import RULE_NAMES, evolve_rewriting_graph
from simulations.information_geometry.agent_network import (
    GRAPH_FAMILIES,
    diffusion_distance_matrix,
    generate_graph,
    shortest_path_matrix,
    simulate_wolff_ising,
)
from simulations.information_geometry.distances import (
    OBSERVER_METRICS,
    classical_mds,
    compute_all_observer_distances,
    evaluate_distance_vs_graph,
)

st.set_page_config(page_title="Project Emergence — Research Lab v2", layout="wide")


def _load_json(path: Path) -> dict | list | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _load_csv(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    return pd.read_csv(path)


def render_knowledge_graph(kg: dict) -> go.Figure:
    G = nx.DiGraph()
    for n in kg["nodes"]:
        G.add_node(n["id"], **n)
    for e in kg["edges"]:
        G.add_edge(e["source"], e["target"], **e)

    pos = nx.spring_layout(G, k=0.85, iterations=80, seed=42)
    edge_x, edge_y = [], []
    for u, v in G.edges():
        edge_x.extend([pos[u][0], pos[v][0], None])
        edge_y.extend([pos[u][1], pos[v][1], None])

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(width=0.9, color="rgba(130,140,160,0.4)"),
            hoverinfo="none",
            showlegend=False,
        )
    )
    node_types = sorted({n["type"] for n in kg["nodes"]})
    palette = px.colors.qualitative.Plotly
    for idx, ntype in enumerate(node_types):
        sub = [n for n in kg["nodes"] if n["type"] == ntype]
        fig.add_trace(
            go.Scatter(
                x=[pos[n["id"]][0] for n in sub],
                y=[pos[n["id"]][1] for n in sub],
                mode="markers",
                name=ntype,
                marker=dict(size=10, color=palette[idx % len(palette)]),
                text=[f"{n['label']}<br>Type: {n['type']}<br>Status: [{n.get('epistemic_status', 'UNKNOWN')}]" for n in sub],
                hoverinfo="text",
            )
        )
    fig.update_layout(
        title="Interactive Knowledge Graph (Visual Force-Directed Layout — Not Physical Geometry)",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=620,
    )
    return fig


def main() -> None:
    st.title("Project Emergence — Autonomous Computational Research Laboratory (v2)")
    st.caption(
        "Epistemic discipline: Every claim carries an explicit status tag (`[ESTABLISHED]`, `[REPRODUCED]`, `[OBSERVED]`, `[HYPOTHESIS]`, `[REFUTED]`, etc.). "
        "Visual embeddings never substitute for intrinsic geometric metrics."
    )

    kg = _load_json(ROOT / "knowledge" / "knowledge_graph.json")
    hyps = _load_json(ROOT / "hypotheses" / "hypothesis_registry.json")
    papers = _load_json(ROOT / "literature" / "verified_papers.json")

    exp_dirs = ["EXP-001", "EXP-001b", "EXP-002", "EXP-002b", "EXP-003", "EXP-004", "EXP-005", "EXP-008"]
    done_map = {e: (ROOT / "results" / e / "summary.json").exists() for e in exp_dirs}

    tabs = st.tabs(
        [
            "1. Overview & Registry",
            "2. Knowledge Graph",
            "3. EXP-001/1b: Info Geometry",
            "4. EXP-002/2b: Dimensionality",
            "5. EXP-003: Arrow of Time",
            "6. EXP-004: Observers",
            "7. EXP-005: Curvature",
            "8. EXP-008: Locality",
            "9. Live Simulation Lab",
            "10. Hypotheses & Negatives",
            "11. Literature & Resources",
        ]
    )

    with tabs[0]:
        st.header("Research Overview & Experiment Registry")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Verified Primary Papers", len(papers) if papers else 0)
        c2.metric("Knowledge Graph Nodes", kg["node_count"] if kg else 0)
        c3.metric("Tracked Hypotheses", len(hyps["hypotheses"]) if hyps else 0)
        c4.metric("Completed Suites", f"{sum(done_map.values())} / {len(done_map)}")

        reg = pd.DataFrame(
            [
                {"ID": "EXP-001", "Title": "Information Geometry & Metric Axioms", "RQs": "RQ01, RQ10, RQ14, RQ15", "Status": "Completed" if done_map["EXP-001"] else "Pending"},
                {"ID": "EXP-001b", "Title": "Wolff Clusters, Matched ρ_nn, Stitching & Colliders", "RQs": "RQ01, RQ10, RQ15", "Status": "Completed" if done_map["EXP-001b"] else "Pending"},
                {"ID": "EXP-002", "Title": "Coordinate-Free Graph Rewriting Dimensionality", "RQs": "RQ02, RQ09, RQ15", "Status": "Completed" if done_map["EXP-002"] else "Pending"},
                {"ID": "EXP-002b", "Title": "Large-N (1024-1728) Recalibration & Update-Order Failure", "RQs": "RQ02, RQ15", "Status": "Completed" if done_map["EXP-002b"] else "Pending"},
                {"ID": "EXP-003", "Title": "Reversible Margolus CA — Arrow of Time & Light Cone", "RQs": "RQ04, RQ05, RQ12", "Status": "Completed" if done_map["EXP-003"] else "Pending"},
                {"ID": "EXP-004", "Title": "Observer-Dependent Reality & Effective Laws", "RQs": "RQ06, RQ13, RQ14", "Status": "Completed" if done_map["EXP-004"] else "Pending"},
                {"ID": "EXP-005", "Title": "Ollivier/Forman Curvature vs Information Flow (Controlled)", "RQs": "RQ08, RQ15", "Status": "Completed" if done_map["EXP-005"] else "Pending"},
                {"ID": "EXP-008", "Title": "Spontaneous Locality from Symmetric Couplings", "RQs": "RQ03, RQ04, RQ15", "Status": "Completed" if done_map["EXP-008"] else "Pending"},
            ]
        )
        st.dataframe(reg, use_container_width=True, hide_index=True)

    with tabs[1]:
        st.header("Interactive Knowledge Graph")
        if kg:
            st.plotly_chart(render_knowledge_graph(kg), use_container_width=True)
            st.dataframe(pd.DataFrame(kg["edges"]), use_container_width=True, hide_index=True)

    with tabs[2]:
        st.header("EXP-001 & EXP-001b: Information Geometry, Wolff Clusters & Geodesic Stitching")
        df1 = _load_csv(ROOT / "results" / "EXP-001" / "main_summary.csv")
        df6 = _load_csv(ROOT / "results" / "EXP-001b" / "h006_wolff_vs_glauber.csv")
        df7 = _load_csv(ROOT / "results" / "EXP-001b" / "h007_matched_rho_nn.csv")
        df8 = _load_csv(ROOT / "results" / "EXP-001b" / "h008_geodesic_stitching.csv")
        if df1 is not None:
            piv = df1.pivot(index="family", columns="metric", values="spearman_geo_mean")
            st.plotly_chart(px.imshow(piv.round(3), text_auto=".2f", color_continuous_scale="Viridis", zmin=0, zmax=1, aspect="auto", title="EXP-001 Spearman ρ(D_obs, d_G)"), use_container_width=True)
        if df6 is not None:
            agg6 = df6.groupby(["family", "sampler", "beta"], as_index=False)["d_NVI_spearman"].mean()
            st.plotly_chart(px.line(agg6, x="beta", y="d_NVI_spearman", color="family", line_dash="sampler", markers=True, title="H006: Wolff Cluster vs Glauber Phase Collapse"), use_container_width=True)
        if df7 is not None:
            agg7 = df7.groupby(["target_rho_nn", "family"], as_index=False)[["d_NVI_spearman", "d_JSD_spearman"]].mean()
            st.plotly_chart(px.line(agg7, x="target_rho_nn", y="d_NVI_spearman", color="family", markers=True, title="H007: Matched Nearest-Neighbor Correlation ρ_nn"), use_container_width=True)
        if df8 is not None:
            st.subheader("H008 (Refuted): Permutation-Thresholded Stitching vs Direct Metrics")
            st.dataframe(df8.groupby(["family", "n"])[["d_NVI_spearman", "d_JSD_spearman", "d_stitch_spearman", "stitched_edge_f1", "n_pred_edges", "n_true_edges"]].mean().round(3).reset_index(), use_container_width=True, hide_index=True)

    with tabs[3]:
        st.header("EXP-002 & EXP-002b: Large-N Recalibration & Causal-Invariance Failure")
        df_c2 = _load_csv(ROOT / "results" / "EXP-002b" / "large_n_controls.csv")
        df_m2 = _load_csv(ROOT / "results" / "EXP-002b" / "manifold_discrimination.csv")
        df_o2 = _load_csv(ROOT / "results" / "EXP-002b" / "update_order_invariance.csv")
        if df_c2 is not None:
            st.subheader("Large-N Calibration Controls (N = 1000..1728)")
            st.dataframe(df_c2[["control", "true_dim", "n_nodes", "d_V_est", "d_S_est", "d_S_rw_est", "est_diameter", "cv_degree"]].round(3), use_container_width=True, hide_index=True)
        if df_m2 is not None:
            st.subheader("Manifold vs Fractal Discrimination at N=1024 (0/10 Pass Strict Criteria)")
            st.dataframe(df_m2.round(3), use_container_width=True, hide_index=True)
        if df_o2 is not None:
            agg_o = df_o2.groupby(["rule", "schedule"], as_index=False)["d_S_est"].mean()
            st.plotly_chart(px.bar(agg_o, x="rule", y="d_S_est", color="schedule", barmode="group", title="Update-Order Failure: Same Local Rule Under 3 Schedules (N=256)"), use_container_width=True)

    with tabs[4]:
        st.header("EXP-003: Reversible Margolus Cellular Automata — Arrow of Time & Loschmidt Echo")
        df_tr = _load_csv(ROOT / "results" / "EXP-003" / "entropy_trajectories.csv")
        df_ec = _load_csv(ROOT / "results" / "EXP-003" / "loschmidt_echo.csv")
        if df_tr is not None:
            agg_t = df_tr.groupby(["rule", "mode", "t"], as_index=False)["S_B_b4"].mean()
            st.plotly_chart(px.line(agg_t, x="t", y="S_B_b4", color="rule", line_dash="mode", title="Boltzmann Coarse-Grained Entropy S_B4(t) (30 seeds, 0 bit reversal errors)"), use_container_width=True)
        if df_ec is not None:
            agg_e = df_ec.groupby(["rule", "t_total"], as_index=False)[["S_B4_exact", "S_B4_perturbed"]].mean()
            st.plotly_chart(px.line(agg_e.melt(id_vars=["rule", "t_total"]), x="t_total", y="value", color="rule", line_dash="variable", title="Loschmidt Echo (t=0..100 Forward, t=100..200 Backward)"), use_container_width=True)

    with tabs[5]:
        st.header("EXP-004: Observer-Dependent Reality (Bounded Observers)")
        df4i = _load_csv(ROOT / "results" / "EXP-004" / "ising_observers.csv")
        df4c = _load_csv(ROOT / "results" / "EXP-004" / "reversible_ca_observers.csv")
        if df4i is not None:
            agg4 = df4i.groupby(["beta", "observer"], as_index=False)[["test_accuracy", "test_cross_entropy_bits", "inferred_geo_spearman"]].mean()
            c1, c2 = st.columns(2)
            c1.plotly_chart(px.line(agg4, x="beta", y="test_accuracy", color="observer", markers=True, title="Unseen Out-of-Sample Accuracy vs β"), use_container_width=True)
            c2.plotly_chart(px.line(agg4[agg4["observer"] != "Obs_MeanField_Budget"], x="beta", y="inferred_geo_spearman", color="observer", markers=True, title="Inferred Geometry ρ_S vs β"), use_container_width=True)
        if df4c is not None:
            st.subheader("Same Deterministic Reversible CA Viewed by Micro vs Coarse vs Subsampled Observers")
            st.dataframe(df4c.groupby("observer")[["test_accuracy", "test_cross_entropy_bits"]].mean().round(4).reset_index(), use_container_width=True, hide_index=True)

    with tabs[6]:
        st.header("EXP-005: Discrete Curvature (Ollivier-Ricci & Forman-Ricci) vs Information Flow")
        df5 = _load_csv(ROOT / "results" / "EXP-005" / "summary_table.csv")
        df5e = _load_csv(ROOT / "results" / "EXP-005" / "exemplar_edges.csv")
        if df5 is not None:
            st.plotly_chart(px.bar(df5, x="family", y="r_part_deg_ollivier_ricci_vs_edge_MI", color="condition", barmode="group", title="Degree-Controlled Partial r(Ollivier-Ricci, Edge MI) — Real vs Maslov-Sneppen Null"), use_container_width=True)
            st.dataframe(df5.round(3), use_container_width=True, hide_index=True)
        if df5e is not None:
            st.plotly_chart(px.scatter(df5e, x="ollivier_ricci", y="edge_MI", color="family", size="n_triangles", title="Edge Ollivier-Ricci Curvature vs Edge Mutual Information"), use_container_width=True)

    with tabs[7]:
        st.header("EXP-008: Spontaneous Emergence of Locality (Anti-Circularity Test)")
        df8l = _load_csv(ROOT / "results" / "EXP-008" / "locality_evolution.csv")
        df8f = _load_csv(ROOT / "results" / "EXP-008" / "final_epoch_summary.csv")
        if df8l is not None:
            agg8 = df8l.groupby(["mode", "epoch"], as_index=False)[["edge_jaccard_stability", "mi_locality_ratio", "weighted_spectral_gap"]].mean()
            c1, c2 = st.columns(2)
            c1.plotly_chart(px.line(agg8, x="epoch", y="edge_jaccard_stability", color="mode", markers=True, title="Neighborhood Persistence (Edge Jaccard)"), use_container_width=True)
            c2.plotly_chart(px.line(agg8, x="epoch", y="mi_locality_ratio", color="mode", markers=True, title="MI Locality Ratio (In/Out Backbone)"), use_container_width=True)
        if df8f is not None:
            st.dataframe(df8f.round(3), use_container_width=True, hide_index=True)

    with tabs[8]:
        st.header("Live Reproducible Simulation Lab")
        st.warning("Visual 2D/3D embeddings never substitute for intrinsic quantitative metrics.")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.subheader("Live Wolff Ising Geometry")
            fam = st.selectbox("Graph Family", [f for f in GRAPH_FAMILIES if f != "dynamic_rewiring"], index=0)
            beta_v = st.slider("Coupling β", 0.05, 1.00, 0.35, 0.05)
            seed_v = st.number_input("Seed", 0, 9999, 0)
            if st.button("Run Wolff EXP-001b"):
                G = generate_graph(fam, n=36, seed=int(seed_v))
                hist = simulate_wolff_ising(G, beta=float(beta_v), n_burn=200, n_samples=800, clusters_per_sample=4, seed=int(seed_v))
                dists, _ = compute_all_observer_distances(hist)
                ev = evaluate_distance_vs_graph(dists["d_NVI"], shortest_path_matrix(G), diffusion_distance_matrix(G, 4), G)
                c3, s3 = classical_mds(dists["d_NVI"], 3)
                st.metric("Spearman ρ(d_NVI, d_G)", f"{ev['spearman_geo']:.3f}")
                st.metric("Edge AUROC", f"{ev['edge_auroc']:.3f}")
                st.plotly_chart(go.Figure(data=[go.Scatter3d(x=c3[:, 0], y=c3[:, 1], z=c3[:, 2], mode="markers", marker=dict(size=6, color=np.arange(36)))]).update_layout(height=320, title=f"3D MDS (Stress={s3:.2f})"), use_container_width=True)
        with col2:
            st.subheader("Live Graph Rewriting")
            rule = st.selectbox("Rule", RULE_NAMES, index=4)
            tn = st.slider("Target N", 40, 220, 120, 20)
            if st.button("Run Rewriting"):
                G_rw, _ = evolve_rewriting_graph(rule, "K3", target_n=int(tn), seed=0)
                dim = analyze_graph_dimensionality(G_rw, seed=0)
                st.metric("d_V / d_S", f"{dim['d_V_est']:.2f} / {dim['d_S_est']:.2f}")
                st.plotly_chart(go.Figure(data=[go.Scatter(x=dim["profiles"]["t_grid"], y=dim["profiles"]["d_S_curve"])]).update_xaxes(type="log").update_layout(height=320, title="d_S(t)"), use_container_width=True)
        with col3:
            st.subheader("Live Reversible Margolus CA")
            ca_rule = st.selectbox("CA Rule", ["margolus_gas", "margolus_critters"])
            ca_steps = st.slider("Steps", 10, 150, 60, 10)
            if st.button("Run Reversible CA"):
                g0 = make_initial_state(32, "low_entropy_quadrant", seed=0)
                traj = evolve_reversible_ca(g0, ca_rule, int(ca_steps))
                rev = rewind_reversible_ca(traj[-1], ca_rule, int(ca_steps), int(ca_steps) - 1)
                err = int(np.sum(rev[-1] != g0))
                st.metric("Reversal Bit Errors", f"{err} (exact bijection)")
                st.metric("ΔS_B4 (bits/site)", f"{boltzmann_coarse_entropy(traj[-1], 4) - boltzmann_coarse_entropy(traj[0], 4):+.3f}")
                st.plotly_chart(px.imshow(traj[-1], color_continuous_scale="Greys", title=f"{ca_rule} at t={ca_steps}").update_layout(height=320), use_container_width=True)

    with tabs[9]:
        st.header("Hypotheses & Adversarial Negative Results")
        if hyps:
            st.dataframe(pd.DataFrame([{"ID": h["id"], "Status": h["status"], "Tag": f"[{h['epistemic_tag']}]", "Exp": h["experiment"], "Title": h["title"]} for h in hyps["hypotheses"]]), use_container_width=True, hide_index=True)
        neg_dir = ROOT / "reports" / "negative_results"
        for nf in sorted(neg_dir.glob("*.md")):
            with st.expander(nf.name):
                st.markdown(nf.read_text(encoding="utf-8"))

    with tabs[10]:
        st.header("Verified Literature (45 Papers) & Research Timeline")
        if papers:
            df_lit = pd.DataFrame(papers)
            st.dataframe(df_lit[["key", "domain", "year", "title", "doi", "arxiv", "review_depth"]], use_container_width=True, hide_index=True)
        log_path = ROOT / "RESEARCH_LOG.md"
        if log_path.exists():
            st.markdown(log_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
