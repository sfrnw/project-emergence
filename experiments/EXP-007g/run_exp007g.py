"""Prospective calibration on a specified Life glider. No candidate selection."""
from pathlib import Path
import csv
import json

import numpy as np
from scipy.ndimage import convolve

OUT = Path(__file__).resolve().parents[2] / "results/EXP-007g"
ARMS = ("sham", "internal", "single", "block", "off_path")
KERNEL = np.ones((3, 3), dtype=np.uint8)
KERNEL[1, 1] = 0


def step(board):
    neighbors = convolve(board, KERNEL, mode="wrap")
    return ((neighbors == 3) | ((neighbors == 2) & (board == 1))).astype(np.uint8)


def trajectory(start, ticks=48):
    frames = [start]
    for _ in range(ticks):
        frames.append(step(frames[-1]))
    return np.stack(frames)


def glider():
    board = np.zeros((96, 96), dtype=np.uint8)
    board[32:35, 32:35] = [[0, 1, 0], [0, 0, 1], [1, 1, 1]]
    return board


def assign(board, arm):
    out = board.copy()
    if arm == "internal":
        out[tuple(np.argwhere(board)[0])] = 0
    elif arm in ("single", "block", "off_path"):
        col = 65 if arm == "off_path" else 39
        width = 1 if arm == "single" else 2
        patch = out[39:39+width, col:col+width]
        assert not patch.any()
        patch[:] = 1
    elif arm != "sham":
        raise ValueError(arm)
    return out


def measure(ref, trial):
    missing = ((ref[1:32] == 1) & (trial[1:32] == 0)).any(axis=(1, 2))
    hits = np.flatnonzero(missing) + 1
    changes = []
    for frame, altered in zip(ref, trial, strict=True):
        y, x = np.where(frame)
        assert min(y.min(), x.min()) >= 2 and max(y.max(), x.max()) <= 93
        box = np.s_[y.min()-2:y.max()+3, x.min()-2:x.max()+3]
        changes.append(not np.array_equal(frame[box], altered[box]))
    return {"contact": int(bool(hits.size)), "first_contact": int(hits[0]) if hits.size else None,
            "early_box_difference": int(any(changes[1:32])),
            "recovered": int(not any(changes[32:49]))}


def main():
    empty = np.zeros_like(glider())
    assert not step(assign(empty, "single")).any()
    block = assign(empty, "block")
    assert np.array_equal(step(block), block)
    phases = trajectory(glider(), 7)
    assert np.array_equal(phases[4:], np.roll(phases[:4], (1, 1), axis=(1, 2)))
    rows = []
    for phase in range(4):
        ref = trajectory(phases[phase])
        for arm in ARMS:
            start = assign(phases[phase], arm)
            original = trajectory(start)
            for rotation in range(4):
                trial = trajectory(np.rot90(start, rotation))
                assert np.array_equal(trial, np.rot90(original, rotation, axes=(1, 2)))
                result = measure(np.rot90(ref, rotation, axes=(1, 2)), trial)
                rows.append(dict(phase=phase, rotation=rotation, arm=arm, **result))
    summary = {}
    for arm in ARMS:
        sub = [row for row in rows if row["arm"] == arm]
        hit = [row for row in sub if row["contact"]]
        summary[arm] = {"assigned": len(sub), "contacts": len(hit),
                        "recovered": sum(row["recovered"] for row in sub),
                        "recovered_after_contact": sum(row["recovered"] for row in hit) if hit else None}
    passed = all(summary[a]["contacts"] == 0 and summary[a]["recovered"] == 16
                 for a in ("sham", "off_path", "single"))
    passed = passed and summary["internal"]["contacts"] == 16 and summary["block"]["contacts"] >= 12
    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT / "assignments.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    report = {"experiment": "EXP-007g", "calibration_pass": passed, "arms": summary}
    (OUT / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
