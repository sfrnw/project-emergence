"""Project Emergence — Interactive Local Research Dashboard (Streamlit).

Binds to localhost by default (.streamlit/config.toml).
Explicitly distinguishes visual embeddings from intrinsic graph geometry.
"""

from __future__ import annotations

import json
import os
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

from simulations.graph_rewriting.dimension import analyze_graph_dimensionality
from simulations.graph_rewriting.rewriting import RULE_NAMES, evolve_rewriting_graph
from simulations.information_geometry.agent_network import (
    GRAPH_FAMILIES,
    diffusion_distance_matrix,
    generate_graph,
    shortest_path_matrix,
    simulate_glauber_ising,
)
from simulations.information_geometry.distances import (
    OBSERVER_METRICS,
    classical_mds,
    compute_all_observer_distances,
    evaluate_distance_vs_graph,
)

st.set_page_config(page_title="Project Emergence — Research Lab", layout="wide")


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

    pos = nx.spring_layout(G, k=0.9, iterations=80, seed=42)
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
            line=dict(width=1.0, color="rgba(130,140,160,0.45)"),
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
        title="Interactive Knowledge Graph (Force-Directed Layout — Visual Graph Only, Not Physical Geometry)",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=620,
    )
    return fig


def main() -> None:
    st.title("Project Emergence — Autonomous Computational Research Laboratory")
    st.caption(
        "Epistemic discipline: Every result is tagged explicitly (`[ESTABLISHED]`, `[OBSERVED]`, `[HYPOTHESIS]`, `[REFUTED]`, etc.). "
        "Visual 2D/3D embeddings never substitute for intrinsic metric measurements."
    )

    kg = _load_json(ROOT / "knowledge" / "knowledge_graph.json")
    hyps = _load_json(ROOT / "hypotheses" / "hypothesis_registry.json")
    papers = _load_json(ROOT / "literature" / "verified_papers.json")
    exp1_sum = _load_json(ROOT / "results" / "EXP-001" / "summary.json")
    exp2_sum = _load_json(ROOT / "results" / "EXP-002" / "summary.json")
    df_exp1 = _load_csv(ROOT / "results" / "EXP-001" / "main_summary.csv")
    df_beta = _load_csv(ROOT / "results" / "EXP-001" / "beta_sweep.csv")
    df_exp2_main = _load_csv(ROOT / "results" / "EXP-002" / "main_trials.csv")
    df_exp2_ctrl = _load_csv(ROOT / "results" / "EXP-002" / "controls.csv")
    exp1_prov = _load_json(ROOT / "results" / "EXP-001" / "provenance.json")
    exp2_prov = _load_json(ROOT / "results" / "EXP-002" / "provenance.json")

    tabs = st.tabs(
        [
            "1. Overview & Progress",
            "2. Knowledge Graph",
            "3. EXP-001: Info Geometry & Entropy",
            "4. EXP-002: Emergent Dimensionality",
            "5. Live Simulation Lab",
            "6. Hypotheses & Negative Results",
            "7. Literature Library",
            "8. Resources & Timeline",
        ]
    )

    # TAB 1: Overview, Active Hypotheses, Progress, Experiment Registry
    with tabs[0]:
        st.header("Research Overview & Progress")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Verified Primary Papers", len(papers) if papers else 0)
        c2.metric("Knowledge Graph Nodes", kg["node_count"] if kg else 0)
        c3.metric("Tracked Hypotheses", len(hyps["hypotheses"]) if hyps else 0)
        completed_exps = int(exp1_sum is not None) + int(exp2_sum is not None)
        c4.metric("Completed Experiments", f"{completed_exps} / 8")

        st.subheader("Central Working Hypothesis `[HYPOTHESIS]`")
        st.info(
            "Can spatial distance, dimensionality, locality, causality, entropy, and physical regularities emerge "
            "from discrete relational computational rules without being implicitly encoded? "
            "Negative results and failure boundaries (RQ15) are treated as primary scientific outputs."
        )

        st.subheader("Experiment Registry")
        reg = pd.DataFrame(
            [
                {"ID": "EXP-001", "Title": "Emergent Geometry from Information", "RQs": "RQ01, RQ10, RQ14, RQ15", "Status": "Completed" if exp1_sum else "Pending"},
                {"ID": "EXP-002", "Title": "Emergent Dimensionality (Graph Rewriting)", "RQs": "RQ02, RQ09, RQ15", "Status": "Completed" if exp2_sum else "Pending"},
                {"ID": "EXP-003", "Title": "Emergent Arrow of Time (Reversible CA)", "RQs": "RQ05, RQ12", "Status": "Planned"},
                {"ID": "EXP-004", "Title": "Observer-Dependent Reality", "RQs": "RQ06, RQ13, RQ14", "Status": "Planned"},
                {"ID": "EXP-005", "Title": "Information and Curvature", "RQs": "RQ08", "Status": "Planned"},
                {"ID": "EXP-006", "Title": "Universality Across Substrates", "RQs": "RQ09, RQ10", "Status": "Planned"},
                {"ID": "EXP-007", "Title": "Emergence of Persistent Objects", "RQs": "RQ11, RQ12", "Status": "Planned"},
                {"ID": "EXP-008", "Title": "Emergence of Locality", "RQs": "RQ03, RQ04, RQ15", "Status": "Planned"},
            ]
        )
        st.dataframe(reg, use_container_width=True, hide_index=True)

    # TAB 2: Interactive Knowledge Graph
    with tabs[1]:
        st.header("Interactive Knowledge Graph")
        if kg:
            st.plotly_chart(render_knowledge_graph(kg), use_container_width=True)
            st.subheader("Edge Provenance Table")
            st.dataframe(pd.DataFrame(kg["edges"]), use_container_width=True, hide_index=True)
        else:
            st.warning("knowledge_graph.json not found.")

    # TAB 3: EXP-001 Results, Entropy & Uncertainty
    with tabs[2]:
        st.header("EXP-001: Emergent Geometry from Information, Entropy & Statistical Uncertainty")
        if df_exp1 is not None:
            piv = df_exp1.pivot(index="family", columns="metric", values="spearman_geo_mean")
            fig_hm = px.imshow(piv.round(3), text_auto=".2f", color_continuous_scale="Viridis", zmin=0, zmax=1, aspect="auto")
            st.plotly_chart(fig_hm, use_container_width=True)

            metric_sel = st.selectbox("Inspect 95% Bootstrap CIs & Null Comparisons for Metric:", OBSERVER_METRICS, index=1)
            sub = df_exp1[df_exp1["metric"] == metric_sel]
            fig_ci = go.Figure()
            fig_ci.add_trace(
                go.Bar(
                    x=sub["family"],
                    y=sub["spearman_geo_mean"],
                    error_y=dict(
                        type="data",
                        symmetric=False,
                        array=sub["spearman_geo_ci95_hi"] - sub["spearman_geo_mean"],
                        arrayminus=sub["spearman_geo_mean"] - sub["spearman_geo_ci95_lo"],
                    ),
                    name="Real Dynamics (95% Bootstrap CI)",
                )
            )
            fig_ci.add_trace(go.Bar(x=sub["family"], y=sub["shuffled_spearman_geo_mean"], name="Shuffled-History Control"))
            fig_ci.add_trace(go.Bar(x=sub["family"], y=sub["randgraph_spearman_geo_mean"], name="Randomized-Graph Control"))
            fig_ci.update_layout(barmode="group", yaxis_title="Spearman ρ(D_obs, d_G)", title=f"Real vs. Null Controls ({metric_sel})")
            st.plotly_chart(fig_ci, use_container_width=True)

            if df_beta is not None:
                st.subheader("Entropy & Two-Sided Phase Collapse Across Coupling β")
                b_agg = df_beta[df_beta["metric"] == "d_NVI"].groupby(["family", "beta"], as_index=False).agg(
                    spearman_geo=("spearman_geo", "mean"),
                    mean_entropy=("mean_entropy", "mean"),
                    frozen_fraction=("frozen_fraction", "mean"),
                )
                c1, c2 = st.columns(2)
                c1.plotly_chart(px.line(b_agg, x="beta", y="spearman_geo", color="family", markers=True, title="Geodesic Recovery vs β"), use_container_width=True)
                c2.plotly_chart(px.line(b_agg, x="beta", y="mean_entropy", color="family", markers=True, title="Mean Node Entropy H(X) vs β"), use_container_width=True)

            st.subheader("Full Statistical Table (30 seeds/family)")
            st.dataframe(df_exp1, use_container_width=True, hide_index=True)
        else:
            st.info("Run EXP-001 to populate this view.")

    # TAB 4: EXP-002 Dimensionality Measurements
    with tabs[3]:
        st.header("EXP-002: Emergent Dimensionality (Full Unbiased Distribution)")
        if df_exp2_main is not None:
            valid = df_exp2_main[~df_exp2_main["halted_early"]]
            fig_d = px.scatter(
                valid,
                x="d_V_est",
                y="d_S_est",
                color="rule",
                symbol="init_graph",
                hover_data=["d_B_est", "dv_ds_gap", "exp_minus_pow_r2", "is_exponential_growth"],
                title="Volume-Growth Dimension d_V vs. Spectral Dimension d_S (All Rules, Zero Cherry-Picking)",
            )
            fig_d.add_hline(y=3.0, line_dash="dot", line_color="red")
            st.plotly_chart(fig_d, use_container_width=True)

            if df_exp2_ctrl is not None:
                st.subheader("Calibration Controls (Known Continuum / Non-Euclidean Dimensions)")
                st.dataframe(df_exp2_ctrl, use_container_width=True, hide_index=True)

            rule_sum_df = _load_csv(ROOT / "results" / "EXP-002" / "rule_summary.csv")
            if rule_sum_df is not None:
                st.subheader("Rule-Level Summary")
                st.dataframe(rule_sum_df, use_container_width=True, hide_index=True)
        else:
            st.info("Run EXP-002 to populate this view.")

    # TAB 5: Live Simulation & Graph Evolution Lab
    with tabs[4]:
        st.header("Live Reproducible Simulation Lab")
        st.warning(
            "**Methodological reminder**: 2D/3D MDS and spring layouts below are visual projections only. "
            "Always judge emergent geometry from intrinsic quantitative metrics (Spearman ρ, AUROC, triangle violations, d_V, d_S)."
        )
        col_a, col_b = st.columns(2)

        with col_a:
            st.subheader("Live EXP-001: Binary Agents on Hidden Graph")
            fam = st.selectbox("Hidden Graph Family", [f for f in GRAPH_FAMILIES if f != "dynamic_rewiring"], index=0)
            n_val = st.select_slider("Nodes N", options=[16, 25, 36, 49], value=36)
            beta_val = st.slider("Coupling β", 0.05, 1.00, 0.30, 0.05)
            t_val = st.select_slider("Recorded Samples T", options=[200, 500, 1000, 1500], value=800)
            seed_val = st.number_input("Random Seed", min_value=0, max_value=9999, value=0)
            metric_choice = st.selectbox("Observer Distance", OBSERVER_METRICS, index=1)

            if st.button("Run Live EXP-001 Simulation"):
                G = generate_graph(fam, n=int(n_val), seed=int(seed_val))
                hist = simulate_glauber_ising(G, beta=float(beta_val), n_burn=150, n_samples=int(t_val), thin=2, seed=int(seed_val))
                dists, meta = compute_all_observer_distances(hist)
                D_geo = shortest_path_matrix(G)
                D_diff = diffusion_distance_matrix(G, tau=4)
                ev = evaluate_distance_vs_graph(dists[metric_choice], D_geo, D_diff, G)
                coords3, s3 = classical_mds(dists[metric_choice], n_components=3)

                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Spearman ρ(D, d_G)", f"{ev['spearman_geo']:.3f}")
                m2.metric("Edge AUROC", f"{ev['edge_auroc']:.3f}")
                m3.metric("Triangle Viol. %", f"{100*ev['triangle_violation_rate']:.2f}%")
                m4.metric("Mean H(X) bits", f"{meta['mean_entropy']:.3f}")

                fig3d = go.Figure(
                    data=[
                        go.Scatter3d(
                            x=coords3[:, 0],
                            y=coords3[:, 1],
                            z=coords3[:, 2],
                            mode="markers",
                            marker=dict(size=6, color=np.arange(len(coords3)), colorscale="Viridis"),
                            text=[f"Agent {i}" for i in range(len(coords3))],
                        )
                    ]
                )
                fig3d.update_layout(title=f"3D MDS Embedding of {metric_choice} (Stress-1={s3:.3f}; Visual Only)", height=420)
                st.plotly_chart(fig3d, use_container_width=True)

        with col_b:
            st.subheader("Live EXP-002: Coordinate-Free Graph Rewriting")
            rule = st.selectbox("Local Rewriting Rule", RULE_NAMES, index=4)
            init_g = st.selectbox("Initial Seed Graph", ["K3", "C4", "K4"], index=0)
            target_n = st.slider("Target Nodes N", 40, 220, 120, 20)
            rw_seed = st.number_input("Rewriting Seed", min_value=0, max_value=9999, value=0)

            if st.button("Run Live Graph Rewriting"):
                G_rw, rmeta = evolve_rewriting_graph(rule, init_name=init_g, target_n=int(target_n), seed=int(rw_seed))
                if rmeta["halted_early"]:
                    st.warning(f"Rule halted early at {G_rw.number_of_nodes()} nodes (no matching local motif).")
                else:
                    dim = analyze_graph_dimensionality(G_rw, seed=int(rw_seed))
                    k1, k2, k3 = st.columns(3)
                    k1.metric("Volume Dim d_V", f"{dim['d_V_est']:.2f}")
                    k2.metric("Spectral Dim d_S", f"{dim['d_S_est']:.2f}")
                    k3.metric("Exp? (ΔR²>0.02)", str(dim["is_exponential_growth"]))
                    prof = dim["profiles"]
                    fig_sp = go.Figure()
                    fig_sp.add_trace(go.Scatter(x=prof["t_grid"], y=prof["d_S_curve"], mode="lines", name="d_S(t)"))
                    fig_sp.update_xaxes(type="log", title_text="Diffusion Time t")
                    fig_sp.update_yaxes(title_text="Spectral Dimension d_S(t)")
                    fig_sp.update_layout(title=f"Spectral Dimension Flow: {rule} (N={G_rw.number_of_nodes()})", height=420)
                    st.plotly_chart(fig_sp, use_container_width=True)

    # TAB 6: Hypothesis Comparison & Negative Results
    with tabs[5]:
        st.header("Hypothesis Registry & Negative Results")
        if hyps:
            rows = []
            for h in hyps["hypotheses"]:
                rows.append(
                    {
                        "ID": h["id"],
                        "Status": h["status"],
                        "Epistemic Tag": f"[{h['epistemic_tag']}]",
                        "Experiment": h["experiment"],
                        "Title": h["title"],
                        "Info Gain": h["scores"]["expected_info_gain"],
                        "Falsifiability": h["scores"]["falsifiability"],
                        "Triviality Risk": h["scores"]["risk_of_triviality"],
                    }
                )
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        neg_dir = ROOT / "reports" / "negative_results"
        neg_files = sorted(neg_dir.glob("*.md")) if neg_dir.exists() else []
        st.subheader("Documented Negative Results & Failure Boundaries")
        if neg_files:
            for nf in neg_files:
                with st.expander(nf.name):
                    st.markdown(nf.read_text(encoding="utf-8"))
        else:
            st.info("Negative result reports will appear here after adversarial review.")

    # TAB 7: Literature Library
    with tabs[6]:
        st.header("Verified Primary Literature Library")
        if papers:
            df_lit = pd.DataFrame(papers)
            dom_filter = st.multiselect("Filter by Domain", sorted(df_lit["domain"].unique()), default=sorted(df_lit["domain"].unique()))
            q = st.text_input("Search Title / Authors / Contribution")
            view = df_lit[df_lit["domain"].isin(dom_filter)]
            if q.strip():
                mask = (
                    view["title"].str.contains(q, case=False, na=False)
                    | view["contribution"].str.contains(q, case=False, na=False)
                )
                view = view[mask]
            st.dataframe(
                view[["key", "domain", "year", "title", "doi", "arxiv", "publication_status", "review_depth", "limitations"]],
                use_container_width=True,
                hide_index=True,
            )

    # TAB 8: Resource Utilization & Discovery Timeline
    with tabs[7]:
        st.header("Computational Resources & Timeline")
        c1, c2 = st.columns(2)
        if exp1_prov:
            c1.subheader("EXP-001 Provenance")
            c1.json(exp1_prov)
        if exp2_prov:
            c2.subheader("EXP-002 Provenance")
            c2.json(exp2_prov)

        log_path = ROOT / "RESEARCH_LOG.md"
        if log_path.exists():
            st.subheader("Timeline of Sessions & Findings")
            st.markdown(log_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
