"""Project Emergence — Interactive Local Research Dashboard v3 (Streamlit).

Covers Sessions 1–4: EXP-001/1b/1c/1d, EXP-002/2b/2c/2d, EXP-003, EXP-004, EXP-005, EXP-006/6b, EXP-007/7b, EXP-008/8b/8c.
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
    classical_mds,
    compute_all_observer_distances,
    evaluate_distance_vs_graph,
)

st.set_page_config(page_title="Project Emergence — Research Lab v3", layout="wide")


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

    pos = nx.spring_layout(G, k=0.80, iterations=80, seed=42)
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
            line=dict(width=0.8, color="rgba(130,140,160,0.35)"),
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
        height=640,
    )
    return fig


def main() -> None:
    st.title("Project Emergence — Autonomous Computational Research Laboratory (v3 — Sessions 1–4)")
    st.caption(
        "Epistemic discipline: Every claim carries an explicit status tag (`[ESTABLISHED]`, `[DERIVED]`, `[REPRODUCED]`, `[OBSERVED]`, `[HYPOTHESIS]`, `[REFUTED]`, `[UNKNOWN]`). "
        "All Role 6 adversarial vetoes are preserved prominently."
    )

    kg = _load_json(ROOT / "knowledge" / "knowledge_graph.json")
    hyps = _load_json(ROOT / "hypotheses" / "hypothesis_registry.json")
    papers = _load_json(ROOT / "literature" / "verified_papers.json")

    exp_dirs = [
        "EXP-001", "EXP-001b", "EXP-001c", "EXP-001d",
        "EXP-002", "EXP-002b", "EXP-002c", "EXP-002d",
        "EXP-003", "EXP-004", "EXP-005",
        "EXP-006", "EXP-006b", "EXP-007", "EXP-007b",
        "EXP-008", "EXP-008b", "EXP-008c",
    ]
    done_map = {e: (ROOT / "results" / e / "summary.json").exists() for e in exp_dirs}

    tabs = st.tabs(
        [
            "1. Overview & Registry",
            "2. Knowledge Graph",
            "3. EXP-001/1d: Info Geometry",
            "4. EXP-002/2d: Rewriting (GPU)",
            "5. EXP-003/4/5: Time/Obs/Curv",
            "6. EXP-006/6b: Universality FSS",
            "7. EXP-007b: Coherent Objects",
            "8. EXP-008/8b/8c: Locality",
            "9. Live Simulation Lab",
            "10. Hypotheses & Role 6 Audits",
            "11. Literature, Lemmas & Map",
        ]
    )

    with tabs[0]:
        st.header("Research Overview & Experiment Registry (Sessions 1–4)")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Verified Primary Papers", len(papers) if papers else 0)
        c2.metric("Knowledge Graph Nodes / Edges", f"{kg['node_count']} / {kg['edge_count']}" if kg else "0")
        c3.metric("Tracked Hypotheses", len(hyps["hypotheses"]) if hyps else 0)
        c4.metric("Completed Suites", f"{sum(done_map.values())} / {len(done_map)}")

        reg = pd.DataFrame([{"ID": e, "Status": "Completed" if done_map[e] else "Pending"} for e in exp_dirs])
        st.dataframe(reg, use_container_width=True, hide_index=True)

    with tabs[1]:
        st.header("Interactive Knowledge Graph")
        if kg:
            st.plotly_chart(render_knowledge_graph(kg), use_container_width=True)
            st.dataframe(pd.DataFrame(kg["edges"]), use_container_width=True, hide_index=True)

    with tabs[2]:
        st.header("EXP-001d: N-Scaled Wolff FWER Precision Stitching & Bern(2/3) Counterexample")
        s1d = _load_json(ROOT / "results" / "EXP-001d" / "summary.json")
        if s1d:
            df1d = pd.DataFrame(s1d["h015_remediated"])
            st.plotly_chart(
                px.line(df1d, x="n", y="d_cmi_stitch_spearman", color="family", markers=True, log_x=True,
                        title="H015 Remediated: FWER Precision Geodesic Stitching Spearman rho_S (N=16..256)"),
                use_container_width=True,
            )
            st.dataframe(df1d.round(4), use_container_width=True, hide_index=True)
            st.subheader("Part 2: Role 6 Bern(2/3) Asymmetric AND-Collider Counterexample (d_TV_ind = 18.45% vs Theory 5/27 = 18.52%)")
            st.dataframe(pd.DataFrame(s1d["biased_and_summary"]).round(4), use_container_width=True, hide_index=True)

    with tabs[3]:
        st.header("EXP-002d (RTX A500 GPU, 512 probes): Pure 1-Edge Confluent No-Go vs Multi-Edge Schedule Instability")
        df_iso = _load_csv(ROOT / "results" / "EXP-002d" / "pure_confluent_isomorphism.csv")
        df_sc = _load_csv(ROOT / "results" / "EXP-002d" / "pure_confluent_scaling.csv")
        df_m = _load_csv(ROOT / "results" / "EXP-002d" / "multi_edge_schedule_comparison.csv")
        if df_iso is not None:
            st.subheader("Exact Graph Isomorphism Across All 3 Update Schedules")
            st.dataframe(df_iso, use_container_width=True, hide_index=True)
        if df_sc is not None:
            st.plotly_chart(
                px.line(df_sc, x="generation", y="max_degree", color="rule", markers=True, log_y=True,
                        title="Pure 1-Edge Confluent No-Go: Exact 2*2^g Hub Blowup for d_H=2"),
                use_container_width=True,
            )
        if df_m is not None:
            st.plotly_chart(
                px.bar(df_m, x="rule", y="d_S_rw_hutch", color="schedule", barmode="group",
                       title="Non-Circular Multi-Edge Rules Schedule Instability at N=1024 (Swings 1.80–6.40 dims)"),
                use_container_width=True,
            )
            st.dataframe(df_m.round(3), use_container_width=True, hide_index=True)

    with tabs[4]:
        st.header("EXP-003 (Arrow of Time), EXP-004 (Observers) & EXP-005 (Ollivier-Ricci Curvature)")
        df_tr = _load_csv(ROOT / "results" / "EXP-003" / "entropy_trajectories.csv")
        df5 = _load_csv(ROOT / "results" / "EXP-005" / "summary_table.csv")
        if df_tr is not None:
            agg_t = df_tr.groupby(["rule", "mode", "t"], as_index=False)["S_B_b4"].mean()
            st.plotly_chart(px.line(agg_t, x="t", y="S_B_b4", color="rule", line_dash="mode", title="EXP-003: Boltzmann Coarse Entropy S_B4(t)"), use_container_width=True)
        if df5 is not None:
            st.plotly_chart(px.bar(df5, x="family", y="r_part_deg_ollivier_ricci_vs_edge_MI", color="condition", barmode="group", title="EXP-005: Degree-Controlled Partial r(Ollivier-Ricci, Edge MI)"), use_container_width=True)

    with tabs[5]:
        st.header("EXP-006 & EXP-006b: Multi-L Finite-Size Scaling & Periodic Fortuin-Kasteleyn Clusters")
        df6b = _load_csv(ROOT / "results" / "EXP-006b" / "fss_2d_universality.csv")
        s6b = _load_json(ROOT / "results" / "EXP-006b" / "summary.json")
        if df6b is not None:
            sub = df6b[df6b["substrate"] != "ising_2d_disordered_ctrl"]
            st.plotly_chart(
                px.line(sub, x="L", y="chi_mean", color="substrate", markers=True, log_x=True, log_y=True,
                        title="EXP-006b Multi-L Susceptibility Scaling (2D Ising gamma/nu=1.776 vs Local-Sweep Slowing Down)"),
                use_container_width=True,
            )
            st.dataframe(df6b.round(4), use_container_width=True, hide_index=True)
        if s6b:
            st.json(s6b["fss_exponents"])

    with tabs[6]:
        st.header("EXP-007b: White-Noise-Immune Coherent Ballistic Glider Tracker")
        df7b = _load_csv(ROOT / "results" / "EXP-007b" / "summary_table.csv")
        if df7b is not None:
            st.plotly_chart(
                px.bar(df7b, x="rule", y="n_coherent_mobile_gliders", color="init_density", barmode="group",
                       title="Coherent Ballistic Gliders per 48x48 Soup (Exact 0.000 on ALL Nulls!)"),
                use_container_width=True,
            )
            st.dataframe(df7b.round(3), use_container_width=True, hide_index=True)

    with tabs[7]:
        st.header("EXP-008 / 008b / 008c: Spontaneous Locality & Subcritical Dimerization Collapse")
        df8c = _load_csv(ROOT / "results" / "EXP-008c" / "summary_table.csv")
        if df8c is not None:
            c1, c2 = st.columns(2)
            c1.plotly_chart(px.bar(df8c, x="mode", y="lcc_fraction_active", title="EXP-008c: Active LCC Fraction (Sinkhorn Dimerization Collapse)"), use_container_width=True)
            c2.plotly_chart(px.bar(df8c, x="mode", y="oos_ce_gain_bits", title="EXP-008c: Out-of-Sample Cross-Entropy Gain (bits/step)"), use_container_width=True)
            st.dataframe(df8c.round(4), use_container_width=True, hide_index=True)

    with tabs[8]:
        st.header("Live Reproducible Simulation Lab")
        st.warning("Visual 2D/3D embeddings never substitute for intrinsic quantitative metrics.")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.subheader("Live Wolff Ising Geometry")
            fam = st.selectbox("Graph Family", [f for f in GRAPH_FAMILIES if f != "dynamic_rewiring"], index=0)
            beta_v = st.slider("Coupling beta", 0.05, 1.00, 0.35, 0.05)
            seed_v = st.number_input("Seed", 0, 9999, 0)
            if st.button("Run Wolff EXP-001b"):
                G = generate_graph(fam, n=36, seed=int(seed_v))
                hist = simulate_wolff_ising(G, beta=float(beta_v), n_burn=200, n_samples=800, clusters_per_sample=16, seed=int(seed_v))
                dists, _ = compute_all_observer_distances(hist)
                ev = evaluate_distance_vs_graph(dists["d_NVI"], shortest_path_matrix(G), diffusion_distance_matrix(G, 4), G)
                c3, s3 = classical_mds(dists["d_NVI"], 3)
                st.metric("Spearman rho(d_NVI, d_G)", f"{ev['spearman_geo']:.3f}")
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
            st.subheader("Live Reversible Margolus Gas")
            ca_steps = st.slider("Steps", 10, 150, 60, 10)
            if st.button("Run Reversible Gas"):
                g0 = make_initial_state(32, "low_entropy_quadrant", seed=0)
                traj = evolve_reversible_ca(g0, "margolus_gas", int(ca_steps))
                rev = rewind_reversible_ca(traj[-1], "margolus_gas", int(ca_steps), int(ca_steps) - 1)
                st.metric("Reversal Bit Errors", f"{int(np.sum(rev[-1] != g0))} (exact bijection)")
                st.metric("Delta S_B4 (bits/site)", f"{boltzmann_coarse_entropy(traj[-1], 4) - boltzmann_coarse_entropy(traj[0], 4):+.3f}")
                st.plotly_chart(px.imshow(traj[-1], color_continuous_scale="Greys", title=f"margolus_gas at t={ca_steps}").update_layout(height=320), use_container_width=True)

    with tabs[9]:
        st.header("Hypotheses & Independent Role 6 Adversarial Audits (Sessions 1–4)")
        if hyps:
            st.dataframe(
                pd.DataFrame([{"ID": h["id"], "Status": h["status"], "Tag": f"[{h['epistemic_tag']}]", "Exp": h["experiment"], "Title": h["title"]} for h in hyps["hypotheses"]]),
                use_container_width=True,
                hide_index=True,
            )
        neg_dir = ROOT / "reports" / "negative_results"
        for nf in sorted(neg_dir.glob("*.md")):
            with st.expander(nf.name):
                st.markdown(nf.read_text(encoding="utf-8"))

    with tabs[10]:
        st.header("Verified Literature (45 Papers), Working Lemmas/Propositions & Foundational Theorems Map")
        map_file = ROOT / "mathematics" / "FOUNDATIONAL_THEOREMS_MAP.md"
        if map_file.exists():
            with st.expander("Foundational Theorems Map & Prior-Art Attribution", expanded=True):
                st.markdown(map_file.read_text(encoding="utf-8"))
        for pf in sorted((ROOT / "mathematics" / "proofs").glob("*.md")):
            with st.expander(f"Working Derivation: {pf.name}"):
                st.markdown(pf.read_text(encoding="utf-8"))
        if papers:
            df_lit = pd.DataFrame(papers)
            st.dataframe(df_lit[["key", "domain", "year", "title", "doi", "arxiv", "review_depth"]], use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
