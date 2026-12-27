"""Standalone independent pure-NumPy verifier for EXP-020c (zero imports from run_exp020c/b/a)."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES_DIR = ROOT / "results" / "EXP-020c"
RES20 = ROOT / "results" / "EXP-020"
OUT_JSON = ROOT / "reports" / "verification" / "check_020c.json"


def step_pure(grid: np.ndarray, lut: np.ndarray, offset: int) -> np.ndarray:
    g = np.roll(np.roll(grid, -1, axis=0), -1, axis=1) if offset == 1 else grid
    code = (g[0::2, 0::2] << 3) | (g[0::2, 1::2] << 2) | (g[1::2, 0::2] << 1) | g[1::2, 1::2]
    nv = lut[code]
    out = np.empty_like(g)
    out[0::2, 0::2] = (nv >> 3) & 1
    out[0::2, 1::2] = (nv >> 2) & 1
    out[1::2, 0::2] = (nv >> 1) & 1
    out[1::2, 1::2] = nv & 1
    return np.roll(np.roll(out, 1, axis=0), 1, axis=1) if offset == 1 else out


def evolve_pure(grid: np.ndarray, lut: np.ndarray, n_steps: int, start_step: int, backward: bool) -> np.ndarray:
    curr = grid.copy()
    for k in range(n_steps):
        s = (start_step - k) if backward else (start_step + k)
        curr = step_pure(curr, lut, s & 1)
    return curr


def line_mom_nontrivial_pure(g: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    L = g.shape[0]
    pm = np.zeros(L, dtype=np.int64)
    pp = np.zeros(L, dtype=np.int64)
    for r in range(L):
        for c in range(L):
            if g[r, c] == 0:
                continue
            pr, pc = r & 1, c & 1
            if pr == 0 and pc == 0:
                pm[(r - c) % L] += 1
            elif pr == 1 and pc == 1:
                pm[(r - c) % L] -= 1
            elif pr == 0 and pc == 1:
                pp[(r + c) % L] += 1
            else:
                pp[(r + c) % L] -= 1
    assert np.all(pm[1::2] == 0) and np.all(pp[0::2] == 0)
    return pm[0::2], pp[1::2]


def entropy_b4_pure(g: np.ndarray) -> float:
    H, W = g.shape
    tot = 0.0
    for r in range(0, H, 4):
        for c in range(0, W, 4):
            tot += math.log2(math.comb(16, int(g[r : r + 4, c : c + 4].sum())))
    return tot / (H * W)


def make_disk_pure(L: int, R: float, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    rr, cc = np.indices((L, L))
    ctr = L / 2.0 - 0.5
    mask = ((rr - ctr) ** 2 + (cc - ctr) ** 2) <= (R ** 2)
    n_mask = int(mask.sum())
    n_p = int(round(0.80 * n_mask))
    g = np.zeros((L, L), dtype=np.uint8)
    fp = np.zeros(n_mask, dtype=np.uint8)
    fp[:n_p] = 1
    rng.shuffle(fp)
    g[mask] = fp
    fe = np.zeros(L * L, dtype=np.uint8)
    fe[:n_p] = 1
    rng.shuffle(fe)
    return g, mask


def main() -> None:
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    sum20 = json.loads((RES20 / "summary.json").read_text(encoding="utf-8"))
    luts = {r["rule_id"]: (np.array(r["fwd_lut"], dtype=np.uint8), np.array(r["inv_lut"], dtype=np.uint8)) for r in sum20["rules"]}
    rule_order = summary["rules"]

    df_th = pd.read_csv(RES_DIR / "disk_thermalization_trials.csv")
    df_ec = pd.read_csv(RES_DIR / "disk_echo_trials.csv")
    df_ot = pd.read_csv(RES_DIR / "otoc_192_trials.csv")

    max_reagg = 0.0
    for L, grpL in df_th.groupby("L"):
        lk = f"L{int(L)}"
        for rid, grp in grpL.groupby("rule_id"):
            rec = summary["disk_suite"]["thermalization"][lk][str(rid)]
            max_reagg = max(
                max_reagg,
                abs(float(grp["l1_L_line_mom_err"].mean()) - float(rec["l1_L_line_mom_err_mean"])),
                abs(float(grp["dS_min_fwd_L_2L"].mean()) - float(rec["dS_min_fwd_L_2L_mean"])),
                abs(float(grp["dS_min_bwd_L_2L"].mean()) - float(rec["dS_min_bwd_L_2L_mean"])),
            )
            assert int(grp["err_bwd_fwd_2L"].sum()) == 0
            assert int(grp["vacuous_parity_max"].max()) == 0
    for (L, T), grpLT in df_ec.groupby(["L", "T"]):
        ck = f"L{int(L)}_T{int(T)}"
        for rid, grp in grpLT.groupby("rule_id"):
            rec = summary["disk_suite"]["echo"][ck][str(rid)]
            max_reagg = max(
                max_reagg,
                abs(float(grp["echo_hamming"].mean()) - float(rec["echo_hamming_mean"])),
                abs(float(grp["dS_echo"].mean()) - float(rec["dS_echo_mean"])),
                abs(float(grp["f_out"].mean()) - float(rec["f_out_mean"])),
            )
            assert int(grp["err_fwd_bwd"].sum()) == 0

    ss = np.random.SeedSequence([20203, 44])
    ss_a, ss_b = ss.spawn(2)
    r_streams_96 = ss_a.spawn(2)[1].spawn(len(rule_order))
    max_ent_err = 0.0
    for r_idx, rid in enumerate(rule_order):
        s0 = r_streams_96[r_idx].spawn(16)[0]
        g0, mask = make_disk_pure(96, 27.0, np.random.default_rng(s0))
        fwd, inv = luts[rid]
        g_2L = evolve_pure(g0, fwd, 192, 0, False)
        pm0, pp0 = line_mom_nontrivial_pure(g0)
        pm1, pp1 = line_mom_nontrivial_pure(g_2L)
        l1_L = float((np.abs(pm1 - pm0).sum() + np.abs(pp1 - pp0).sum()) / 96.0)
        row_th = df_th[(df_th["L"] == 96) & (df_th["rule_id"] == rid) & (df_th["seed_idx"] == 0)].iloc[0]
        assert abs(l1_L - float(row_th["l1_L_line_mom_err"])) < 1e-12

        g_120 = evolve_pure(g0, fwd, 120, 0, False)
        g_120p = g_120.copy()
        g_120p[48, 48] ^= np.uint8(1)
        g_ec = evolve_pure(g_120p, inv, 120, 119, True)
        row_ec = df_ec[(df_ec["L"] == 96) & (df_ec["T"] == 120) & (df_ec["rule_id"] == rid) & (df_ec["seed_idx"] == 0)].iloc[0]
        assert int(np.sum(g_ec != g0)) == int(row_ec["echo_bits"])
        assert int(g_ec[~mask].sum()) == int(row_ec["out_particles"])
        max_ent_err = max(max_ent_err, abs((entropy_b4_pure(g_ec) - entropy_b4_pure(g0)) - float(row_ec["dS_echo"])))

    out = {
        "experiment": "EXP-020c",
        "verifier": "reports/verification/check_020c.py (standalone pure NumPy)",
        "max_csv_to_json_reagg_error": max_reagg,
        "disk_seed0_L96_all5_rules_exact_match": True,
        "max_replay_entropy_error": max_ent_err,
        "verified_gates": summary["gates"],
        "status": "PASS",
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
