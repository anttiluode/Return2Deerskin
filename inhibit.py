"""A high external reading during preparation, with original sheet recovery."""

from multiprocessing import Pool
import json
import numpy as np
from running import warm
from recall import segment
from skin import episode


def hold(seed, state, z, ext):
    after = []
    e = episode(seed, resume=state, cue=None, weights=z, ext=ext, ticks=40, save=after)[
        1
    ]
    a = after[1].age
    return after, dict(
        prep=[(i, t) for i, t, _ in e],
        occupied=int((a > 0).sum()),
        active=int((a == 1).sum()),
        damp=int((after[0].var > 0.1).sum()),
    )


def trial(seed):
    w = episode(seed, tutor=[0, 8, 24, 34], ticks=44)[0]
    z = w * 0
    rows = []
    if seed < 32:
        states, _ = warm(seed, 40, z)
        for k, state in enumerate(states[:59]):
            after, row = hold(seed, state, z, 4.0)
            row.update(seed=seed, offset=k, arm="paired")
            row["events"] = segment(seed, after, w, 40, 0)[1]
            row["zero"] = segment(seed, after, z, 40, 0)[1]
            rows.append(row)
    else:
        for arm in ("hold", "wait"):
            state = []
            episode(seed, weights=w, cue=None, phase=1000, ticks=180, save=state)
            for i, g in enumerate(
                np.random.default_rng(seed + 60000).integers(1, 60, 12)
            ):
                state, _ = segment(seed, state, w, int(g))
                after, row = hold(seed, state, z, 4.0 if arm == "hold" else None)
                state, e = segment(seed, after, w, 65, 0)
                row.update(seed=seed, offset=i, arm=arm, events=e)
                rows.append(row)
    return rows


if __name__ == "__main__":
    with Pool(6) as pool, open("inhibit.jsonl", "w") as f:
        for batch in pool.imap(trial, [*range(100, 132), *range(32)]):
            for row in batch:
                print(json.dumps(row), file=f)
            f.flush()
