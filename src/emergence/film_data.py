"""Recorded snapshots for the interactive figures. Every frame comes from an archived run.

Positions are for drawing only and no measurement uses them. They come from film_layouts.py,
which places the dots from the recorded links alone.
"""
from __future__ import annotations

import base64
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LAYOUTS = ROOT/"reports/notebook/layouts"
SAMPLE = 300  # Dense wirings are drawn with this many evenly spaced links.

OFF = "Signs switched off"
# gif stem: (folder, file, [(arm, panel title, show signs)], extra sentence for the figure)
NETS = {
    "exp024-coevolving-spin-graph": ("EXP-024", "coevolving_movie_data.json", [
        ("ferro_soft_deg", "Same signs attract", True), ("antiferro_soft_deg", "Opposite signs attract", True),
        ("antiferro_cn2_soft_deg", "Opposite signs, extra shared neighbors cost more", True)]),
    "exp026-highq-fragmentation": ("EXP-026", "coevolving_movie_data.json", [
        ("ferro_q384", "Same signs attract", False), ("antiferro_q384", "Opposite signs attract", False),
        ("antiferro_q384_cn2", "Opposite signs, extra shared neighbors cost more", False)]),
    "exp028-ccm-vs-ricci-flat": ("EXP-028", "ccm_movie_data.json", [
        ("ccm_lamas_no_hastings", "Odds of undoing ignored", False), ("ccm_lamas_exact_mh", "Odds of undoing included", False),
        ("ricci_flat_exact_mh", "Flat links favored", False)]),
    "exp030-af-ricci-flat": ("EXP-030", "af_ricci_movie_data.json", [
        ("af_only_null", "Signs only", True), ("pure_ricci_flat", "Flat links only", False), ("af_ricci_flat", "Signs and flat links", True)]),
    "exp032-q1-deep-ricci-flat": ("EXP-032", "q1_deep_movie_data.json", [
        ("af_q1_only_null", "Signs only", True), ("pure_deep_ricci_flat", "Flat links only", False), ("af_q1_deep_ricci_flat", "Signs and flat links", True)]),
    "exp034-pt-wolff-ricci-flat": ("EXP-034", "pt_wolff_movie_data.json", [
        ("sa_af_ricci_ctrl", "A single cooling copy", True), ("pt_wolff_af_ricci", "Copies exchange places", True),
        ("pt_wolff_balanced", "Copies exchange, stronger signs", True)]),
    "exp036-cn2-ricci-crystallization": ("EXP-036", "cn2_ricci_movie_data.json", [
        ("no_cn2_af_ricci_sa_wolff", "No penalty for extra shared neighbors", True), ("cn2_pure_ricci_sa", OFF, False),
        ("cn2_af_ricci_sa_wolff", "All three terms", True)]),
    "exp038-gentle-cn2-crystallization": ("EXP-038", "gentle_cn2_movie_data.json", [
        ("no_spin_eta05_null", OFF, False), ("pure_3term_eta00", "No penalty for extra shared neighbors", True),
        ("gentle_cn2_eta05", "Small penalty for extra shared neighbors", True)]),
    "exp040-cyclic-warm-crystallization": ("EXP-040", "cyclic_warm_movie_data.json", [
        ("no_spin_cyclic_null", OFF, False), ("cyclic_warm_eta10", "Stronger cap", True), ("cyclic_warm_eta05", "Gentle cap", True)]),
    "exp042-phase0-cyclic-warm-n48": ("EXP-042", "phase0_movie_data.json", [
        ("no_spin_phase0_null", OFF, False), ("phase0_cyclic_eta05", "Opposite signs attract", True)]),
    "exp044-local-zswitch-crystallization": ("EXP-044", "zsw_movie_data.json", [
        ("no_spin_zsw_null", OFF, False), ("local_zsw_eta30", "Opposite signs attract", True)]),
    "exp046-8wave-local-zswitch": ("EXP-046", "wave8_movie_data.json", [
        ("no_spin_8w_null", OFF, False), ("local_zsw_8w_eta20", "Opposite signs attract", True)]),
    "exp048-n64-burgers-scaling": ("EXP-048", "burgers8_movie_data.json", [
        ("edge_reward_j0_ctrl", "Links rewarded, signs off", False), ("local_zsw_b8w_eta20", "Opposite signs attract", True)]),
    "exp050-free-topology-n64": ("EXP-050", "free_movie_data.json", [
        ("free_conn_edge_ctrl", "Links rewarded, signs off", False), ("free_conn_b8w_eta20", "Opposite signs attract", True)]),
    "exp052-macro-fusion-vs-two-tori": ("EXP-052", "pt_fusion_movie_data.json", [
        ("pt_from_two_lobe_er", "Start from two random pieces", True), ("pt_from_two_tori", "Start from two finished sheets", True)]),
    "exp054-1d-2d-3d-staircase": ("EXP-054", "staircase_movie_data.json", [
        ("dim1_r3_N36", "Reward ratio 3", True), ("dim2_r7_N36", "Reward ratio 7", True),
        ("odd_r575_g60_N36", "Ratio 5.75, strong flatness term", True), ("dim3_r11_N38", "Reward ratio 11", True)]),
    "exp056-strictly-local-crystallization": ("EXP-056", "movie_trajectories.json", [
        ("strictly_local_j65_N36_s0", "One sign at a time", True), ("local_plus_wolff_j65_N36_s0", "Groups of signs too", True),
        ("strictly_local_j3_barrier_N36_s0", "Weaker sign rule", True), ("strictly_local_edge_ctrl_N36_s0", OFF, False)]),
    "exp060-all-to-all-self-wiring": ("EXP-060", "movie_data.json", [
        ("af_info_ricci", "Opposite signs and flat links", True), ("hebb_pos_ricci", "Same signs and flat links", True),
        ("hebb_pos_pure", "Same signs only", True)]),
    "exp062-matter-curvature-backreaction": ("EXP-062", "movie_trajectories.json", [
        ("coupled_2p_N36_s0", "Two particles sense curvature", False), ("null_g0_2p_N36_s0", "Curvature ignored", False),
        ("frozen_flat_g65_2p_N36_s0", "Network frozen flat", False), ("coupled_1p_halo_N36_s0", "One particle", False)]),
    "exp062b-pt-gravity-binding": ("EXP-062b", "movie_trajectories.json", [
        ("coupled_2p_N36_s0", "Two particles sense curvature", False), ("null_g0_2p_N36_s0", "Curvature ignored", False),
        ("frozen_flat_g395_2p_N36_s0", "Network frozen flat", False), ("coupled_1p_halo_N36_s0", "One particle", False)]),
    "exp062c-ghremd-gravity-binding": ("EXP-062c", "movie_trajectories.json", [
        ("coupled_2p_N36_s0", "Two particles sense curvature", False), ("null_g0_2p_N36_s0", "Curvature ignored", False),
        ("frozen_flat_g475_2p_N36_s0", "Network frozen flat", False), ("coupled_1p_halo_N36_s0", "One particle", False)]),
    "exp064-wedge-local-crystallization": ("EXP-064", "movie_trajectories.json", [
        ("unified_wedge_local_2d_N36_s0", "Cost per pair of links", True), ("target4_barrier_local_ref_N36_s0", "Four neighbors requested", True),
        ("unified_wedge_local_ctrl_N36_s0", OFF, False)]),
    "exp066-all-to-all-phase1-to-2d": ("EXP-066", "movie_data.json", [
        ("af_plaq_local", "Opposite signs and squares", True), ("af_ablate_b0", "Squares not rewarded", True),
        ("hebb_pos_plaq", "Same signs and squares", True)]),
    "exp068-hremd-crystallization": ("EXP-068", "movie_trajectories.json", [
        ("hremd_wedge_local_2d_N36_s0", "Copies exchange places", True), ("single_replica_wedge_local_ref_N36_s0", "A single cooling copy", True),
        ("hremd_wedge_spinless_ctrl_N36_s0", "Copies exchange, signs off", False)]),
}


def load(folder, name):
    return json.loads((ROOT/"results"/folder/name).read_text(encoding="utf-8"))


def settle(x, before=None):
    x = np.asarray(x, float)
    x = x-x.mean(0)
    x /= np.sqrt((x**2).sum(1)).max() or 1
    if before is not None and before.shape == x.shape:
        u, _, vt = np.linalg.svd(x.T @ before)
        x = x @ (u @ vt)
    return x


def pack(x):
    return [int(v) for v in np.round(100*x).ravel()]


def pieces(n, links):
    group = list(range(n))
    def top(v):
        while group[v] != v:
            v = group[v]
        return v
    for a, b, *_ in links:
        group[top(a)] = top(b)
    return len({top(v) for v in range(n)})


def moment(fr, k, total):
    for key, word in (("step", "steps"), ("sweep", "sweeps"), ("round", "rounds")):
        if key in fr:
            return f"{fr[key]:,} {word}" if fr[key] else "start"
    if k == 0:
        return "start"
    warm = f" · temperature {fr['T']:.2f}" if "T" in fr else ""
    return f"snapshot {k+1} of {total}{warm}"


def network_panel(frames, title, signs):
    out, before = [], None
    for fr in frames:
        x = settle(fr.get("positions") or fr["pts"], before)
        before = x
        n = len(x)
        if "edge_flat" in fr:
            links = [(a, b, int(bool(f))) for (a, b, *_), f in zip(fr["edges"], fr["edge_flat"])]
        elif len(fr["edges"][0]) == 3:
            links = [(a, b, int(abs(c) < 1e-9)) for a, b, c in fr["edges"]]
        else:
            links = [(a, b, 1) for a, b in fr["edges"]]
        if len({tuple(sorted(q[:2])) for q in links}) != len(links) or max(max(q[:2]) for q in links) >= n:
            raise ValueError(f"Bad links in {title}")
        judged = "edge_flat" in fr or len(fr["edges"][0]) == 3
        count, flat, parts = len(links), sum(q[2] for q in links), pieces(n, links)
        if "edge_retained" in fr:
            links = [(a, b, 2 if keep else f) for (a, b, f), keep in zip(links, fr["edge_retained"])]
        note = f"{count} links"
        if judged:
            note += f" · {100*flat/count:.0f}% flat"
        if parts > 1:
            note += f" · {parts} pieces"
        if "phi" in fr:
            own = [i for i, v in enumerate(fr["phi"]) if v]
            note = f"particles {fr['d12']} step{'s' if fr['d12'] != 1 else ''} apart" if len(own) == 2 else note
        if count > SAMPLE:
            links = [links[int(i)] for i in np.linspace(0, count-1, SAMPLE)]
            note += f" ({SAMPLE} drawn)"
        item = dict(x=pack(x), l=[v for q in links for v in q], s=note)
        spin = fr.get("spin0") or fr.get("spins")
        if signs:
            if set(spin) - {-1, 1}:
                raise ValueError("Unexpected sign")
            item["g"] = [int(v > 0) for v in spin]
        elif "comp_id" in fr:
            item["g"] = [int(v) % 4 for v in fr["comp_id"]]
        if "phi" in fr:
            item["m"] = own
            item["h"] = [i for i, v in enumerate(fr["R"]) if v > 1e-9]
        out.append(item)
    return dict(title=title, n=n, f=out, kind="sign" if signs else "piece" if "comp_id" in frames[0] else "none")


def still_panel(title, positions, edges, items, groups=None):
    """A fixed network with changing marks. The geometry is stored once."""
    x = settle(positions)
    links = [v for e in edges for v in (e[0], e[1], 1 if len(e) < 3 or not e[2] else 0)]
    frames = [dict(it) for it in items]
    frames[0].update(x=pack(x), l=links)
    if groups:
        frames[0]["g"] = groups
    return dict(title=title, n=len(x), f=frames, kind="sign" if groups else "none")


def bits(cells, side):
    a = np.zeros(side*side, np.uint8)
    a[np.asarray(cells, int)] = 1
    return base64.b64encode(np.packbits(a).tobytes()).decode()


def networks():
    return [*NETS, "closing-torus", "exp019-sphere-vs-sheet", "exp022-3d-causal-wave", "exp047-single-rule-causal-wave",
            "exp058-unified-reality-wave", "exp072-spins", "exp073-growth", "exp074-patience", "exp075-waiting", "exp076-particles", "exp077-shapes", "exp079-first", "exp066c-closure-wall", "exp066d-memory", "exp085-growth", "exp086-rules", "handles-run", "sheet-dissolves", "reversal-detour", "reversal-starts", "a04-split", "a05-recovery"]


def film(stem, raw=False):
    """Return panels, one label per frame and the archived source."""
    if stem == "cover":
        full = film("exp052-macro-fusion-vs-two-tori")
        return dict(full, panels=full["panels"][:1])
    data = record(stem)
    if raw or stem not in networks():
        return data
    saved = json.loads((LAYOUTS/f"{stem}.json").read_text(encoding="utf-8"))
    for panel, rows in zip(data["panels"], saved, strict=True):
        for f, x in zip([f for f in panel["f"] if "l" in f], rows, strict=True):
            if len(x) != 3*panel["n"]:
                raise ValueError(f"Run film_layouts for {stem}")
            f["x"] = x
    return data


def record(stem):
    if stem in ("reversal-detour", "reversal-starts"):
        source = "research/astra/valence/paired/route.json"
        route = json.loads((ROOT / source).read_text(encoding="utf-8"))
        if stem == "reversal-starts":
            source = "research/astra/valence/lift/side8.json"
            paths = json.loads((ROOT / source).read_text(encoding="utf-8"))
            ring = (2, 9, 16, 15, 6, 63, 48, 57)
            prefix = []
            for mask in max(paths["routes"].values(), key=len):
                near = sorted(site for bit, site in enumerate(ring) if mask & (1 << bit))
                w, k, c = paths["costs"][str(mask)]
                prefix.append([near, False, True, 1440*(w+2*c)+k])
            if prefix[-1] != route[0]:
                raise ValueError("The route does not start at the common triple")
            route = prefix[:-1]+route
        frames, labels = [], []
        grid = {tuple(sorted((8*x+y, 8*((x+dx)%8)+(y+dy)%8)))
                for x in range(8) for y in range(8) for dx, dy in [(1, 0), (0, 1)]}
        for step, (near, cut, plus, units) in enumerate(route):
            edges = {e for e in grid if 0 not in e and not (cut and e == (1, 9))}
            edges.update((0, i) for i in near)
            links = [v for i, j in sorted(edges) for v in (i, j, 2 if (i, j) == (1, 9) else 1)]
            groups = [int(plus)] + [sum(divmod(i, 8))%2 for i in range(1, 64)]
            note = f"Energy {units/1440:.3f} · Link 1–9 " + ("open" if cut else "present")
            frames.append(dict(l=links, g=groups, s=note))
            labels.append(f"Move {step} · Sign at 0 " + ("+" if plus else "−"))
        return dict(panels=[dict(title="One link opens and closes", n=64, f=frames, kind="sign")],
                    labels=labels, source=source)
    if stem in NETS:
        folder, name, arms = NETS[stem]
        data = load(folder, name)
        data = data.get("arms", data)
        runs = [data[a]["frames"] if isinstance(data[a], dict) else data[a] for a, _, _ in arms]
        longest = max(runs, key=len)
        panels = [network_panel(fr, title, signs) for fr, (_, title, signs) in zip(runs, arms)]
        labels = [moment(fr, k, len(longest)) for k, fr in enumerate(longest)]
        return dict(panels=panels, labels=labels, source=f"results/{folder}/{name}")
    if stem == "closing-torus":
        from emergence.build_public_dashboard import closing_panel
        panels, before = [], None
        run = closing_panel()[0]
        frames = []
        for fr in run["f"]:
            before = settle(fr["x"], before)
            frames.append(dict(x=pack(before), l=[v for q in fr["e"] for v in q], s=fr["k"]))
        return dict(panels=[dict(title="80 dots, 160 links", n=run["n"], f=frames, kind="none")],
                    labels=[f"{fr['t']:,} sweeps" if fr["t"] else "start" for fr in run["f"]], source="results/EXP-017/film.npz")
    if stem == "exp019-sphere-vs-sheet":
        d = load("EXP-019", "crossover_movie_data.json")
        # Some rungs of the ladder kept no visit counts. Show only the measured ones.
        curve = [r for r in d["curve"] if r["total"]]
        def share(row, key):
            return dict(s=f"{100*row[key]/row['total']:.1f}% of visits")
        panels = [still_panel("Flat sheet", d["torus"]["positions"], d["torus"]["edges"], [share(r, "flat") for r in curve]),
                  still_panel("Spherical surface", d["sphere"]["positions"], d["sphere"]["edges"], [share(r, "sphere") for r in curve])]
        return dict(panels=panels, labels=[f"cooling strength {r['beta']:.2f}" for r in curve], source="results/EXP-019/crossover_movie_data.json")
    if stem == "exp022-3d-causal-wave":
        d = load("EXP-022", "causal_wave_3d_data.json")["graphs"]
        panels = [still_panel(title, g["positions"], g["edges"], [dict(h=f["damaged"], s=f"{f['n_damaged']} of {g['n']} dots differ") for f in g["frames"]])
                  for g, title in ((d["surface_80"], "Surface"), (d["rrg4_80"], "Random wiring"))]
        return dict(panels=panels, labels=[f"step {f['t']}" for f in d["surface_80"]["frames"]], source="results/EXP-022/causal_wave_3d_data.json")
    if stem == "exp047-single-rule-causal-wave":
        d = load("EXP-047", "wave_movie_data.json")["traces"]
        panels, labels = [], None
        for key, title in (("local_zsw_8w_eta20_N48_s5", "Surface grown by the rule"), ("matched_bip_rrg4_N48_s5", "Random wiring")):
            g = d[key]
            items = [dict(h=[i for i, v in enumerate(f["diff"]) if v], s=f"{f['mass']} of {g['n']} dots differ") for f in g["frames"]]
            if any(len(i["h"]) != f["mass"] for i, f in zip(items, g["frames"])):
                raise ValueError("Damage count differs")
            panels.append(still_panel(title, g["positions"], g["edges"], items))
            labels = [f"step {f['t']}" for f in g["frames"]]
        return dict(panels=panels, labels=labels, source="results/EXP-047/wave_movie_data.json")
    if stem == "exp058-unified-reality-wave":
        d = load("EXP-058", "wave_movie_data.json")["panels"]
        panels = []
        for key, title in (("torus_N64", "Torus"), ("axial_N64", "Klein bottle, straight twist"), ("diag_N64", "Klein bottle, diagonal twist"), ("ctrl_N64", "Shuffled wiring")):
            g = d[key]
            items = [dict(m=[f["u"], f["v"]], s=f"pair {f['dist']} step{'s' if f['dist'] != 1 else ''} apart") for f in g["sol_frames"]]
            panels.append(still_panel(title, g["positions"], g["edges"], items))
        return dict(panels=panels, labels=[f"step {f['t']}" for f in g["sol_frames"]], source="results/EXP-058/wave_movie_data.json")
    if stem == "exp081-crash":
        run = json.loads((ROOT/"reports/verification/crash_081.json").read_text(encoding="utf-8"))
        # The closed sheet is cut open and laid flat. Links across the cut are left out of the drawing.
        place = np.array(run["flat"])
        whole = [e for e in run["edges"] if abs(place[e[0]]-place[e[1]]).sum() == 1]
        panels = []
        for p, title in zip(run["panels"], ("Both ends fit", "Moved over by one dot"), strict=True):
            items = [dict(m=f["now"], h=[v for v in f["before"] if v not in f["now"]], s=f"{len(f['now'])} live dots") for f in p["frames"]]
            panels.append(still_panel(title, np.column_stack([place, 0*place[:, 0]]), whole, items))
        return dict(panels=panels, labels=[f"tick {t}" for t in range(len(run["panels"][0]["frames"]))], source="reports/verification/crash_081.json")
    if stem in ("exp080-slip", "exp080-pair"):
        run = json.loads((ROOT/"reports/verification/slip_080.json").read_text(encoding="utf-8"))
        # The closed sheet is cut open and laid flat. Links across the cut and links longer than one square are left out and counted below.
        place = np.array(run["flat"])
        near = lambda a, b: abs(place[a]-place[b]).max() == 1
        whole = [tuple(e) for e in run["edges"] if abs(place[e[0]]-place[e[1]]).sum() == 1]
        x, panels = pack(settle(np.column_stack([place, 0*place[:, 0]]))), []
        names = (("slip", "One walker, 100 dots"),) if stem == "exp080-slip" else (("alone", "The black walker alone"), ("together", "Both walkers together"))
        for key, title in names:
            frames = []
            # The lone run stops where the sheet is whole again, one tick before the next round begins.
            whole_again = next((i for i, f in enumerate(run[key]) if i > 1 and f["corners"] == 4*run["n"]), len(run[key])-1) if key == "slip" else len(run[key])-1
            for f in run[key][:whole_again+1]:
                cut = {tuple(e) for e in f["cut"]}
                shown = [(a, b) for a, b in f["added"] if near(a, b)]
                links = [(*e, 1) for e in whole if e not in cut]+[(*e, 2) for e in shown]
                words = "a perfect sheet" if f["corners"] == 4*run["n"] else f"{4*run['n']-f['corners']} of {4*run['n']} corners open"
                frames.append(dict(x=x, l=[v for q in links for v in q], m=f["at"][:1], h=f["at"][1:], s=words))
            panels.append(dict(title=title, n=run["n"], f=frames, kind="none"))
        return dict(panels=panels, labels=[f"tick {t}" for t in range(len(panels[0]["f"]))], source="reports/verification/slip_080.json")
    if stem in ("exp066d-memory", "exp085-growth"):
        name = "memory_066d" if stem == "exp066d-memory" else "growth_085"
        run = json.loads((ROOT/f"reports/verification/{name}.json").read_text(encoding="utf-8"))
        parts = run["panels"] if stem == "exp066d-memory" else [run]
        titles = dict(mem0="No memory", mem_int="A small discount for strong starters")
        panels = []
        for p in parts:
            items = []
            for f in p["frames"]:
                flat = f"{100*sum(f['edge_flat'])/len(f['edges']):.0f}% flat"
                kept = f.get("edge_retained") or [False]*len(f["edges"])
                words = f"{sum(kept)} of {p['early']} early links left · {flat}" if "early" in p else f"{len(f['edges'])} links · {flat}"
                items.append(dict(l=[v for (a, b), k, q in zip(f["edges"], kept, f["edge_flat"]) for v in (a, b, 2 if k else int(q))], g=[int(v > 0) for v in f["spin0"]], s=words))
            panels.append(dict(title=titles.get(p.get("arm"), f"{run['n']} dots"), n=run["n"], f=items, kind="sign"))
        if stem == "exp085-growth":
            labels = ["start" if f["stage"] == "start" else "after the hot stage" if f["stage"] == "hot" else f"{f['step']/1e6:.1f} million steps" for f in run["frames"]]
        else:
            labels = ["start", *(f"moment {i} of {len(parts[0]['frames'])-1}" for i in range(1, len(parts[0]["frames"])))]
        return dict(panels=panels, labels=labels, source=f"reports/verification/{name}.json")
    if stem == "exp086-rules":
        # One random start under both rules. The two links between the two halves of the right network are marked.
        import networkx as nx
        panels = []
        with np.load(ROOT/"results/EXP-086/final_graphs.npz") as z:
            for law, title in (("L2", "Squared curvature"), ("L1", "Plain curvature")):
                A, signs = z[f"A_grown_{law}_N256_s5"], z[f"S_grown_{law}_N256_s5"].ravel()
                edges = [tuple(map(int, e)) for e in np.argwhere(np.triu(A))]
                bridge, words = set(), "many shortcuts"
                if law == "L1":
                    size, (one, two) = nx.stoer_wagner(nx.from_numpy_array(A.astype(int)))
                    if size != 2 or sorted(map(len, (one, two))) != [86, 170]:
                        raise ValueError("The two halves differ from the report")
                    bridge, words = {e for e in edges if (e[0] in one) != (e[1] in one)}, "two sheets of 86 and 170 dots, two links between them"
                item = dict(l=[v for e in edges for v in (*e, 2 if e in bridge else 1)], g=[int(v > 0) for v in signs], s=words)
                panels.append(dict(title=title, n=256, f=[item, dict(item)], kind="sign"))
        return dict(panels=panels, labels=["the same random start under both rules"]*2, source="results/EXP-086/final_graphs.npz")
    if stem == "exp078-walkers":
        run = json.loads((ROOT/"reports/verification/walkers_078.json").read_text(encoding="utf-8"))
        # The closed sheet is cut open and laid flat. Links across the cut are left out of the drawing.
        place = np.array(run["flat"])
        whole = [tuple(e) for e in run["edges"] if abs(place[e[0]]-place[e[1]]).sum() == 1]
        x, panels = pack(settle(np.column_stack([place, 0*place[:, 0]]))), []
        for key, title in (("clean", "Clean sheet"), ("marked", "An old trail lies ahead")):
            frames = []
            for f in run[key]:
                cut = {tuple(e) for e in f["cut"]}
                links = [(*e, 1) for e in whole if e not in cut]+[(*e, 2) for e in f["added"]]
                if any(abs(place[a]-place[b]).max() > 2 for a, b in f["added"]):
                    raise ValueError("An extra link crosses the cut")
                extra = len(f["added"])
                frames.append(dict(x=x, l=[v for q in links for v in q], m=f["now"], h=[v for v in f["before"] if v not in f["now"]],
                                   s=f"{extra} extra link{'s' if extra != 1 else ''}"))
            panels.append(dict(title=title, n=144, f=frames, kind="none"))
        return dict(panels=panels, labels=[f"tick {run['every']*t}" for t in range(len(run["clean"]))], source="reports/verification/walkers_078.json")
    if stem == "exp079-first":
        run = json.loads((ROOT/"reports/verification/growth_079.json").read_text(encoding="utf-8"))
        words = dict(start="start", hot="after the hot stage")
        return dict(panels=[network_panel([dict(f, pts=np.eye(run["n"], 3)) for f in run["frames"]], "64 dots", True)],
                    labels=[words.get(f["stage"]) or f"{f['step']:,} steps" for f in run["frames"]], source="reports/verification/growth_079.json")
    if stem == "sheet-dissolves":
        source = "research/astra/valence/limit/film.json"
        run = json.loads((ROOT/source).read_text(encoding="utf-8"))
        return dict(panels=[network_panel([dict(f, pts=np.eye(run["n"], 3)) for f in run["frames"]], "144 dots at one temperature", True)],
                    labels=[f"{f['step']/1e6:g} million steps" if f["step"] else "a perfect sheet" for f in run["frames"]], source=source)
    if stem == "handles-run":
        source = "research/astra/valence/handles/film.json"
        run = json.loads((ROOT/source).read_text(encoding="utf-8"))
        frames = []
        for f in run["frames"]:
            rim = {tuple(e) for e in f["rim"]}
            links = [v for a, b in f["edges"] for v in (a, b, 2 if (a, b) in rim else 1)]
            words = f"{f['h']} extra · larger faces: {len(f['faces'])}" if f["h"] else "a perfect sheet"
            frames.append(dict(l=links, g=[int(v > 0) for v in run["signs"]], s=words))
        return dict(panels=[dict(title="100 dots, 200 links", n=run["n"], f=frames, kind="sign")],
                    labels=[f"{f['step']/1e6:g} million steps" for f in run["frames"]], source=source)
    if stem == "exp066c-closure-wall":
        source = "results/EXP-066c/final_graphs.npz"
        with np.load(ROOT / source) as z:
            A1 = z["A1_af_plaq_N64_s0"]
            S1 = z["S1_af_plaq_N64_s0"][0]
            Ac = z["A_af_plaq_cool_N64_s0"]
            Sc = z["S_af_plaq_cool_N64_s0"][0]
            Ah = z["A_af_plaq_heal_N64_s0"]
            Sh = z["S_af_plaq_heal_N64_s0"][0]
        panels = []
        specs = [
            ("Stage one (64 dots)", A1, S1, "all-to-all links collapsed to 129 binary links"),
            ("Cool polish (48.8% kept)", Ac, Sc, "48.8% of stage-one links kept · distance match +0.505 · flaws remain"),
            ("Closed flat sheet (13.3% kept)", Ah, Sh, "perfect 8x8 Klein bottle · 13.3% kept · distance match -0.004"),
        ]
        for title, A, S, note_s in specs:
            edges = np.argwhere(np.triu(A) > 0).tolist()
            item = dict(s=note_s)
            panels.append(still_panel(title, np.eye(64, 3), edges, [item, dict(item)], [int(v > 0) for v in S]))
        return dict(panels=panels, labels=["One 64-dot start, two local paths"] * 2, source=source)
    if stem == "exp077-shapes":
        runs = json.loads((ROOT/"results/EXP-077/summary.json").read_text(encoding="utf-8"))["runs"]["100"]
        panels = []
        with np.load(ROOT/"results/EXP-077/graphs.npz") as z:
            for shape, title in (("axial-5-20-1", "A thin tube, loop 6"), ("diagonal-10-10-0", "The commonest, loop 10"), ("torus-50-14-2", "The widest ring, loop 14")):
                run = next(r["run"] for r in runs if r["shape"] == shape)
                A = z[f"A_100_{run}"]
                count = sum(r["shape"] == shape for r in runs)
                item = dict(s=f"grew {count} times in 193 sheets")
                panels.append(still_panel(title, np.eye(100, 3), np.argwhere(np.triu(A)).tolist(), [item, dict(item)]))
        return dict(panels=panels, labels=["three perfect sheets of 100 dots"]*2, source="results/EXP-077/graphs.npz")
    if stem == "exp076-particles":
        runs = json.loads((ROOT/"reports/verification/particles_076.json").read_text(encoding="utf-8"))
        panels = []
        for r, title in zip(runs, ("Perfect sheet, two particles meet", "Bent links, one is thrown back"), strict=True):
            items = [dict(m=f["now"], h=[v for v in f["before"] if v not in f["now"]], s=f"{len(f['now'])} live dots") for f in r["frames"]]
            panels.append(still_panel(title, np.eye(144, 3), r["edges"], items))
        return dict(panels=panels, labels=[f"tick {t}" for t in range(len(runs[0]["frames"]))], source="reports/verification/particles_076.json")
    if stem == "exp075-waiting":
        run = json.loads((ROOT/"reports/verification/growth_075.json").read_text(encoding="utf-8"))
        words = dict(start="start", hot="after the hot stage")
        return dict(panels=[network_panel([dict(f, pts=np.eye(run["n"], 3)) for f in run["frames"]], "144 dots", True)],
                    labels=[words.get(f["stage"]) or f"{f['step']/1e6:.0f} million steps" for f in run["frames"]], source="reports/verification/growth_075.json")
    if stem == "exp074-patience":
        runs = json.loads((ROOT/"reports/verification/growth_074.json").read_text(encoding="utf-8"))
        titles = dict(short="Usual cooling", long="Eight times longer")
        panels = [network_panel([dict(f, pts=np.eye(r["n"], 3)) for f in r["frames"]], titles[r["arm"]], True) for r in runs]
        words = dict(init="start", p0_7="after the hot stage", q_3="final cooling")
        labels = [words.get(f["stage"]) or f"after wave {f['stage'][1]} of 8" for f in runs[0]["frames"]]
        return dict(panels=panels, labels=labels, source="reports/verification/growth_074.json")
    if stem == "exp073-growth":
        run = json.loads((ROOT/"reports/verification/growth_073.json").read_text(encoding="utf-8"))
        # The layout replaces these points before anything is drawn.
        frames = [dict(f, pts=np.eye(run["n"], 3)) for f in run["frames"]]
        return dict(panels=[network_panel(frames, "144 dots", True)], labels=[moment(f, k, len(frames)) for k, f in enumerate(frames)],
                    source="reports/verification/growth_073.json")
    if stem == "exp072-spins":
        d = json.loads((ROOT/"reports/verification/snapshots_072.json").read_text(encoding="utf-8"))["panels"]
        panels = []
        for g, title in zip(d, ("Grown by the rule", "Same dots, shuffled links"), strict=True):
            rows = [set(f["up"]) for f in g["frames"]]
            items = [dict(g=[int(v in up) for v in range(g["n"])], s=f"{max(len(up), g['n']-len(up))} of {g['n']} dots agree") for up in rows]
            # The layout replaces these points before anything is drawn.
            panels.append(still_panel(title, np.eye(g["n"], 3), g["edges"], items, items[0]["g"]))
        return dict(panels=panels, labels=[f"coupling {f['t']:.2f}" for f in d[0]["frames"]], source="reports/verification/snapshots_072.json")
    if stem in ("a04-split", "a05-recovery"):
        folder = "A04" if stem == "a04-split" else "A05"
        page = (ROOT/"research/astra"/folder/"replay.html").read_text(encoding="utf-8")
        data = json.JSONDecoder().raw_decode(page[page.index("const data=")+11:])[0]
        if folder == "A04":
            g = data[0]
            arms, titles = g["reps"][0]["arms"], ("Routes follow the network", "Balanced routes")
        else:
            g = next(q for q in data["graphs"] if q["n"] == 48)
            arms, titles = g["runs"]["D12I"], ("Routes follow the network", "Random routes")
        panels = []
        for arm, title in zip(arms, titles):
            rows = [[int(v) for v in row] for row in arm]
            panels.append(still_panel(title, g["xyz"], g["edges"], [dict(h=[i for i, v in enumerate(r) if v],
                          s=f"{sum(r)} changed bit{'s' if sum(r) != 1 else ''}") for r in rows]))
        word = "tick {} of the rewind" if folder == "A04" else "tick {}"
        return dict(panels=panels, labels=[word.format(t) for t in range(len(arms[0]))], source=f"research/astra/{folder}/replay.html")
    if stem in ("exp020-loschmidt-echo", "exp020b-disk-echo"):
        folder, name = (("EXP-020", "echo_animation_data.json") if "020-" in stem else ("EXP-020b", "disk_echo_animation_data.json"))
        d = load(folder, name)
        titles = dict(critters="Critters", c4comp_1_1_0_3="Second reversible rule", margolus_gas="Colliding gas", free_shift_null="Free motion")
        panels = [dict(title=titles[k], side=d["L"], kind="grid", f=[dict(a=bits(f["live"], d["L"]), d=bits(f["diff"], d["L"]),
                       s=f"{f['damage_bits']:,} cells differ") for f in r["frames"]]) for k, r in d["rules"].items()]
        first = next(iter(d["rules"].values()))["frames"]
        labels = [f"{f['phase'].split('_')[-1]} · step {f['t_display']}" for f in first]
        return dict(panels=panels, labels=labels, source=f"results/{folder}/{name}")
    raise KeyError(stem)


def script(stem):
    return "(window.FILMS=window.FILMS||{})["+json.dumps(stem)+"]="+json.dumps(film(stem), separators=(",", ":"), ensure_ascii=False)+";\n"
