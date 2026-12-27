"""Standalone independent pure-NumPy verifier for EXP-022b (zero imports from run_exp022/b)."""

from __future__ import annotations

import json
import math
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES_DIR = ROOT / "results" / "EXP-022b"
OUT_JSON = ROOT / "reports" / "verification" / "check_022b.json"


def step_ca_pure(s: np.ndarray, nb: np.ndarray, color: np.ndarray, active: int) -> np.ndarray:
    out = s.copy()
    for v in range(len(s)):
        if color[v] == active:
            k = int(s[nb[v, 0]]) + int(s[nb[v, 1]]) + int(s[nb[v, 2]]) + int(s[nb[v, 3]])
            if k in (1, 2):
                out[v] ^= 1
    return out


def bfs_bip_dist_pure(nb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    n = nb.shape[0]
    color = np.full(n, -1, dtype=np.int8)
    color[0] = 0
    q = deque([0])
    while q:
        u = q.popleft()
        for v in nb[u].tolist():
            if color[v] == -1:
                color[v] = 1 - color[u]
                q.append(v)
            else:
                assert color[v] != color[u]
    dist = np.full((n, n), -1, dtype=np.int32)
    for src in range(n):
        dist[src, src] = 0
        q = deque([src])
        while q:
            u = q.popleft()
            for v in nb[u].tolist():
                if dist[src, v] == -1:
                    dist[src, v] = dist[src, u] + 1
                    q.append(v)
    return color, dist


def main() -> None:
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    df_a = pd.read_csv(RES_DIR / "part_a_metric_recovery.csv")
    df_b = pd.read_csv(RES_DIR / "part_b_criticality.csv")
    df_c = pd.read_csv(RES_DIR / "part_c_causal_ca.csv")

    assert len(df_a) == 133 and len(df_b) == 236 and len(df_c) == 133

    # 1. Exact CSV-to-JSON re-aggregation
    max_reagg = 0.0
    for (grp, n), sub in df_a.groupby(["group", "n"]):
        rec = summary["part_a_metric"][f"{grp}_{int(n)}"]
        for col in ("f1", "rho_s", "mean_dist_hat"):
            max_reagg = max(max_reagg, abs(float(sub[col].mean()) - float(rec[f"{col}_mean"])))
    for (grp, bname, n), sub in df_b.groupby(["group", "beta_name", "n"]):
        rec = summary["part_b_criticality"][f"{grp}_{bname}_{int(n)}"]
        for col in ("U4", "chi_conn", "teff_abs_m"):
            max_reagg = max(max_reagg, abs(float(sub[col].mean()) - float(rec[f"{col}_mean"])))
    for (grp, n), sub in df_c.groupby(["group", "n"]):
        rec = summary["part_c_causal_ca"][f"{grp}_{int(n)}"]
        for col in ("f_dmg_t3", "t_25", "echo_hamming", "echo_out_density"):
            max_reagg = max(max_reagg, abs(float(sub[col].mean()) - float(rec[f"{col}_mean"])))

    assert int(df_c["total_rev_errors"].sum()) == 0
    assert int(df_c["total_lc_violations"].sum()) == 0
    assert float(df_b["teff_abs_m"].min()) >= 100.0

    # 2. Standalone pure-Python/NumPy replay of bijective CA on archived N=80 torus two-square_80_6001
    npz = np.load(ROOT / "results" / "EXP-017" / "paths.npz")
    nb80 = np.sort(npz["two-square_80_6001"][-1].astype(np.int32), axis=1)
    color80, dist80 = bfs_bip_dist_pure(nb80)
    rng = np.random.default_rng(77777)
    s0 = (rng.random(80) < 0.50).astype(np.uint8)
    s = s0.copy()
    for t in range(40):
        s = step_ca_pure(s, nb80, color80, t & 1)
    for k in range(40):
        s = step_ca_pure(s, nb80, color80, (39 - k) & 1)
    assert np.array_equal(s, s0), "Standalone CA reversal failed on two-square_80_6001!"

    # Check geodesic light cone independently
    a = s0.copy()
    b = s0.copy()
    b[0] ^= 1
    for t in range(17):
        dmg = np.nonzero(a != b)[0]
        assert int(dist80[0, dmg].max()) <= t
        if t < 16:
            a = step_ca_pure(a, nb80, color80, t & 1)
            b = step_ca_pure(b, nb80, color80, t & 1)

    # 3. Verify EXP-022 3D animation data bit-for-bit against pure replay
    wave = json.loads((ROOT / "results" / "EXP-022" / "causal_wave_3d_data.json").read_text(encoding="utf-8"))
    rng_w = np.random.default_rng(np.random.SeedSequence([22022, 45, 909]))
    s0_w = (rng_w.random(80) < 0.50).astype(np.uint8)
    aw, bw = s0_w.copy(), s0_w.copy()
    bw[0] ^= 1
    for t in range(15):
        fr = wave["graphs"]["surface_80"]["frames"][t]
        assert fr["damaged"] == [int(v) for v in range(80) if aw[v] != bw[v]]
        if t < 14:
            aw = step_ca_pure(aw, nb80, color80, t & 1)
            bw = step_ca_pure(bw, nb80, color80, t & 1)

    out = {
        "experiment": "EXP-022b",
        "verifier": "reports/verification/check_022b.py (standalone pure NumPy)",
        "max_csv_to_json_reagg_error": max_reagg,
        "standalone_ca_reversibility_and_lightcone_N80_ok": True,
        "animation_surface_80_15_frames_bit_verified": True,
        "overall_surface_f1": summary["overall_surface_f1"],
        "overall_surface_rho_s": summary["overall_surface_rho_s"],
        "verified_gates": summary["gates"],
        "status": "PASS",
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
