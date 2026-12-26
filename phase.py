"""Repeated probes of the same freely evolving, disconnected colony."""

from multiprocessing import Pool
import json
import numpy as np
from skin import Skin, episode

MIX = [8, 16, 10]


def first(events, order=range(4)):
    return [next((t for j, t, _ in events if j == i), None) for i in order]


def sweep(seed):
    w = episode(seed, tutor=[0, 8, 24, 34], ticks=44)[0]
    zero = np.zeros_like(w)
    snapshots = []
    for offset in range(59):
        state = []
        episode(
            seed,
            weights=zero,
            cue=None,
            phase=1000,
            ticks=1 if offset else 180,
            resume=snapshots[-1] if snapshots else None,
            save=state,
        )
        snapshots.append(state)
    rows = []
    for k in np.random.default_rng(30000 + seed).permutation(59):
        row = dict(seed=seed, offset=int(k))
        cleared = snapshots[k].copy()
        cleared[1] = Skin(seed)
        for name, masks in [("intact", w), ("zero", zero), ("cleared", w)]:
            start = cleared if name == "cleared" else snapshots[k]
            events = episode(seed, weights=masks, ticks=65, resume=start)[1]
            row[name] = first(events)
            row[name + "_all"] = [[i, t] for i, t, _ in events]
        rows.append(row)
    return rows


if __name__ == "__main__":
    with Pool(6) as pool, open("phase.jsonl", "w") as out:
        for rows in pool.imap(sweep, range(32)):
            for row in rows:
                print(json.dumps(row), file=out)
