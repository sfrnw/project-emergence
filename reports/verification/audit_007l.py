"""Independent Role 6 replay of EXP-007l. Python standard library and NumPy only."""
import csv
import json
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parents[2] / "results" / "EXP-007l"
# Phase 1 in-memory reconstruction, before comparison to archived contacts.
A = {
    "critters": {(85,95), (85,98), (86,96), (86,97)},
    "c4comp_1_0_0_3": {(72,95), (72,96), (72,97)},
    "c4comp_1_1_0_3": {(121,96), (121,97), (121,98)},
    "conway_life": {(101,90), (102,90), (102,91), (103,89), (103,91)},
    "highlife": {(101,89), (101,90), (102,90), (102,91), (103,89)},
}
N = 192
NEIGHBORS = set(product(range(-1, 2), repeat=2)) - {(0, 0)}


def read(name):
    with (DATA / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def shift(s, dr, dc, n=N):
    return {((r+dr) % n, (c+dc) % n) for r, c in s}


def rot(s, k, flip=False):
    if flip:
        s = {(r, N-1-c) for r, c in s}
    for _ in range(k):
        s = {(N-1-c, r) for r, c in s}
    return s


@lru_cache(None)
def block(rule, phase, cells):
    m = np.full((2, 2), phase, dtype=np.uint8)
    for x in cells:
        m[x] ^= 1
    mass = int(m.sum())
    if mass == 2:
        if rule == "c4comp_1_1_0_3" and m[0,0] == m[1,1]:
            m = np.rot90(m)
    else:
        turns = {1: -1, 3: 1}.get(mass, 0) if rule.startswith("c4") else 2*(mass == 3)
        m = 1 - np.rot90(m, turns)
    return np.argwhere(m == phase).tolist()


def trajectory(rule, start, duration=144, n=N):
    frames = [start]
    for t in range(duration):
        s = frames[-1]
        if rule.endswith("life"):
            counts = Counter(((r+i)%n, (c+j)%n) for r,c in s for i,j in NEIGHBORS)
            nxt = {x for x,v in counts.items() if v == 3 or (v == 2 and x in s)
                   or (v == 6 and rule == "highlife" and x not in s)}
        else:
            blocks = defaultdict(set)
            for r,c in s:
                i,j = (r-t)%2, (c-t)%2
                blocks[r-i,c-j].add((i,j))
            nxt = {((r+i)%n,(c+j)%n) for (r,c),cells in blocks.items()
                   for i,j in block(rule, t%2, frozenset(cells))}
        frames.append(nxt)
    return frames


def aligned(frames, phases, step):
    """Match the first frame then evolve each candidate in isolation.
    Require all ticks, including halo and disjoint coverage for a pair."""
    found = []
    for pattern, rule in phases:
        r,c = min(pattern)
        for y,x in frames[0]:
            if (y-r)%step or (x-c)%step:
                continue
            start = shift(pattern, y-r, x-c)
            if not start <= frames[0]:
                continue
            test = trajectory(rule, start, 40)
            if all(a <= b and not any(((u+i)%N,(v+j)%N) in b-a
                                       for u,v in a for i,j in NEIGHBORS)
                   for a,b in zip(test, frames, strict=True)):
                found.append(test)
    pair = any(all(not (a & b) and a | b == f for a,b,f in zip(i,j,frames,strict=True))
               for i,j in combinations(found,2))
    return int(bool(found)), int(pair)


def photons(frames):
    def isolated(s):
        return {(r,c) for r,c in s if all(((r+i)%N,(c+j)%N) not in s for i,j in NEIGHBORS)}
    sample = list(map(isolated,frames[::2]))
    return sum(any(all(((r+k*i)%N,(c+k*j)%N) in frame for k,frame in enumerate(sample))
                   for i,j in product(range(-2,3), repeat=2) if i or j) for r,c in sample[0])


def symmetry(a,b,phase,step):
    keys = []
    for flip,k in product([True,False],range(4)):
        p,q = (rot(shift(s,-phase,-phase), k, flip) for s in (a,b))
        dr,dc = (min(z)//step*step for z in zip(*(p|q)))
        keys.append(tuple(sorted(tuple(sorted(shift(s,-dr,-dc))) for s in (p,q))))
    return phase,min(keys)


def placements(rule,a,step):
    def com(frame):
        return np.mean(list(frame),axis=0)
    for k in (1,2):
        rot_a = trajectory(rule,rot(a[0], k),4)
        for dl in range(4//step):
            initial = rot_a[0 if rule.startswith("c4") else dl*step]
            diff = com(a[24])-com(trajectory(rule,initial,24)[24])
            dr,dc = (int(round(d/step))*step for d in diff)
            if rule.startswith("c4") and dl:
                extra = rot_a[2]
                vr,vc = np.sign(com(extra)-com(initial)).astype(int).tolist()
                dr,dc = dr+2*vr,dc+2*vc
            limit,control = (10,32) if step == 2 else (18,48)
            for b in [*range(-limit,limit+1),-control,control]:
                i,j = (0,2*b) if step == 2 else (-(b//2 + b%2), -(b//2))
                yield (rule,90*k,dl,b), shift(initial,dr+i,dc+j)


def row_id(row):
    return (row["rule_id"],int(row["angle_deg"]),int(row["dl"]),int(row["offset_b"]))


def replay():
    raw = read("phase2_assignments")
    rows = {row_id(r):r for r in raw}
    assert len(rows) == len(raw) == 900
    meta = json.loads((DATA/"phase1_templates.json").read_text())
    groups = defaultdict(list)
    totals = {}
    for rule,start in A.items():
        step = 1 if rule.endswith("life") else 2
        a = trajectory(rule,start)
        p = meta[rule]["selected_period"]
        assert p == (2 if rule.startswith("c4") else 4)
        assert shift(start,*meta[rule]["selected_dr_dc"]) == a[p]
        periods = [t for t in range(1,p+1) if any(
            all(shift(a[k],u,v)==a[k+t] for k in range(len(a)-t))
            for u,v in product(range(-t,t+1),repeat=2) if u or v)]
        assert min(t for t in periods if t % step == 0) == p
        assert min(periods) == (1 if rule.startswith("c4") else 4)
        ballistic = 0
        for r,c in product([16,17],repeat=2):
            s = trajectory(rule,{(r,c)},16,32)
            ballistic += any(all(shift(s[0],i*y,i*x,32) == s[2*i] for i in range(1,9))
                             for x,y in product(range(-2,3),repeat=2) if x or y)
        assert ballistic == 4*rule.startswith("c4")
        phases = [(rot(a[i],k,f),rule) for i in range(0,p,step)
                  for k in range(4) for f in range(1 if rule.startswith("c4") else 2)]
        contacts, controls, head, peak = 0,0,0,0
        for key,b0 in placements(rule,a,step):
            row = rows.pop(key)
            b = trajectory(rule,b0)
            s = trajectory(rule,start | b0)
            overlap = {i for i in range(1,49) if a[i] & b[i]}
            dev = {i for i in range(1,49) if a[i] | b[i] != s[i]}
            fc = min(overlap | dev,default=-1)
            lo = 56 if fc < 0 else 40 + fc + (fc%step)
            hi = lo+40
            late = s[lo:hi+1]
            single,pair = aligned(late,phases,step)
            count = photons(late)
            mass = max(abs(len(x)-len(s[0])) for x in s)
            peak = max(peak,mass)
            exact = int(all(s[i] == a[i] | b[i] for i in range(lo,hi+1)))
            for field,value in dict(first_contact_tick=fc, true_contact=int(fc>0),
                    deviation_ticks=len(dev), overlap_ticks=len(overlap),
                    eval_t_start=lo, eval_t_end=hi, exact_late_superposition=exact,
                    tracker_any_aligned=single, tracker_pair_aligned=pair,
                    full_orbit_any=single, full_orbit_pair=pair,
                    n_free_1cell_photons=count, has_free_1cell_photons=int(count>0),
                    max_mass_error=mass).items():
                assert int(row[field]) == value, (key,field,row[field],value)
            if key in {("conway_life",90,1,0), ("conway_life",90,3,-1)}:
                assert not single and not pair
                assert aligned(s[fc+43:fc+84],phases,step)[0]
            if row["arm"] == "off_path":
                controls += 1
                assert fc == -1 and exact and pair
            if fc > 0:
                contacts += 1
                head += key[1]==180
                margin = (18 if step == 1 else 10)-abs(key[3])
                assert margin >= (4 if step == 1 else 3)
                groups[rule,symmetry(a[fc-1],b[fc-1],(fc-1)%step,step)].append(row)
        assert controls == 16//step
        totals[rule] = dict(foreground_period=min(periods),phase_period=p,ballistic=ballistic,controls=controls,contacts=contacts,
                            head_on=head,peak_mass_error=peak)
    assert not rows
    unique = read("phase2_unique_classes")
    archived = {(r["rule_id"],r["symmetry_class_key"]):r for r in unique}
    assert len(archived)==len(unique)==len(groups)==161
    for (rule,_),members in groups.items():
        r = members[0]
        record = archived.pop((rule,r["symmetry_class_key"]))
        assert len(members) == int(record["n_members"])
        for field in ("symmetry_class_key","tracker_any_aligned","tracker_pair_aligned",
                      "full_orbit_any","full_orbit_pair","has_free_1cell_photons","channel"):
            assert all(x[field] == record[field] for x in members)
    assert not archived
    for rule in A:
        part = [r for r in unique if r["rule_id"]==rule]
        totals[rule].update(classes=len(part),head_classes=sum(r["angle_deg"]=="180" for r in part),
             any=sum(int(r["full_orbit_any"]) for r in part),
             pairs=sum(int(r["full_orbit_pair"]) for r in part),
             photons=sum(int(r["has_free_1cell_photons"]) for r in part))
    return totals


def calibration():
    nulls = read("phase1_nulls")
    assert len(set((x["source_rule"],x["rep"]) for x in nulls)) == len(nulls) == 120
    assert all(int(x["raw_tracks"])==int(x["vac_tracks"])==0 for x in nulls)
    cases = read("phase1_bystanders")
    assert len(set((x["rule_id"],x["r"],x["c"]) for x in cases)) == len(cases) == 58
    for row in cases:
        rule = row["rule_id"]
        n = int(row["board_size"])
        assert n == (192 if rule=="critters" else 96)
        a = A[rule] if n==192 else {(32,33),(33,34),(34,32),(34,33),(34,34)}
        b = shift(set(product(range(2),repeat=2)),int(row["r"]),int(row["c"]),n)
        runs = [trajectory(rule,s,n//2,n) for s in (a,b,a|b)]
        assert all(not x&y and x|y==z for x,y,z in zip(*runs,strict=True))
        assert row["true_contact"]=="0" and row["exact_unperturbed"]=="1"


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for this replay")
    calibration()
    print(json.dumps(replay(),indent=2))
