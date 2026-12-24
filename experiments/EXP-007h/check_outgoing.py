"""Post hoc check of every late frame using translated isolated orbits, without component tracking."""
from collections import Counter
import csv
from itertools import combinations
from pathlib import Path

import numpy as np
import run_exp007h as sim


def reference_template(rule):
    seeds = np.random.SeedSequence([717, 17]).spawn(6)[0].spawn(4)
    examples = []
    for seed in seeds:
        init = sim.make_localized_droplet(64, 64, 20, .35, np.random.default_rng(seed))
        fg = sim.to_foreground_traj(sim.evolve_rule(init, rule, 160), rule)
        examples.extend(sim.census_tracks(fg, rule)[1])
    counts = Counter(t["family_id"] for t in examples)
    best = min(counts, key=lambda fid: (-counts[fid], fid))
    return next(t for t in examples if t["family_id"] == best)


def full_matches(late, orbits, step):
    """Align each orbit to one occupied site then verify its full support through tick 96."""
    matches = set()
    for orbit in orbits:
        t, y, x = orbit
        for r, c in zip(*np.nonzero(late[0])):
            dy, dx = r - y[0], c - x[0]
            if dy % step or dx % step:
                continue
            rows, cols = (y + dy) % 96, (x + dx) % 96
            if late[t, rows, cols].all():
                matches.add(frozenset(np.ravel_multi_index((t, rows, cols), late.shape)))
    pair = any(a.isdisjoint(b) and len(a) + len(b) == late.sum()
               for a, b in combinations(matches, 2))
    return int(bool(matches)), int(pair)


def check(rule, cases):
    template = reference_template(rule)
    assert template["period"] == 4
    a = sim._place_soliton_on_96(template["mask"], template["r0"], template["c0"],
                                template["dr"], template["dc"], 4, rule)
    step = 2 if rule["is_margolus"] else 1

    def forward(board):
        return sim.to_foreground_traj(sim.evolve_rule(np.ascontiguousarray(board), rule, 96), rule)

    orbit_a = forward(a)
    refs = [np.nonzero(np.rot90(orbit_a[p:p+41], k, axes=(1, 2)))
            for p in range(0, 4, step) for k in range(4)]
    signatures = set()
    for row in cases:
        b0 = np.rot90(a, int(row["angle_deg"]) // 90)
        b = np.roll(forward(b0)[2*int(row["dl"])],
                    (int(row["shift_cells_r"]), int(row["shift_cells_c"])), (0, 1))
        orbit_b, trial = forward(b), forward(a | b)
        overlap = [t for t in range(1, 49) if (orbit_a[t] & orbit_b[t]).any()]
        deviation = [t for t in range(1, 49)
                     if not np.array_equal(trial[t], orbit_a[t] | orbit_b[t])]
        first = min(overlap + deviation, default=None)
        assert bool(first) == bool(int(row["true_contact"]))
        if first:
            assert first == int(float(row["first_contact_tick"]))
            # Last pre-contact ordered pair. Include the Margolus partition phase.
            signatures.add(((first-1) % step, sim._canonical_pair_key(
                orbit_a[first-1], orbit_b[first-1], rule["is_margolus"])))
        any_full, pair_full = full_matches(trial[56:], refs, step)
        yield {key: row[key] for key in ("rule_id", "angle_deg", "offset_b", "dl", "true_contact",
               "any_mobile_soliton_survived", "two_body_elastic_pair_survival")} | {
                   "overlap_ticks": len(overlap), "deviation_ticks": len(deviation),
                   "exact_late_superposition": int(np.array_equal(
                       trial[56:], orbit_a[56:] | orbit_b[56:])),
                   "any_full_orbit": any_full, "exact_full_pair": pair_full}
    print(rule["rule_id"], "distinct ordered precontact signatures", len(signatures))


def main():
    directory = Path(__file__).resolve().parents[2] / "reports/verification/objects/corrected"
    with (directory/"phase3_scattering.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out = []
    for rule in sim.build_benchmark_rules():
        cases = [r for r in rows if r["rule_id"] == rule["rule_id"]]
        result = list(check(rule, cases))
        out.extend(result)
        print(Counter((r["true_contact"], r["any_full_orbit"], r["exact_full_pair"],
                       r["two_body_elastic_pair_survival"]) for r in result))
    with (directory/"full_orbits.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)


if __name__ == "__main__":
    main()
