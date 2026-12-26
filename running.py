"""Round 10. Times in prep are relative to request, in response relative to A."""

import json
from multiprocessing import Pool
import numpy as np
from phase import first
from skin import episode

TARGET = [5, 13, 29, 39]


def warm(seed, recovery, zero):
    states = []
    log = []
    for t in range(119):
        state = []
        _, events, _ = episode(
            seed,
            weights=zero,
            cue=None,
            phase=1000,
            recovery=recovery,
            ticks=1 if t else 180,
            resume=states[-1] if states else None,
            save=state,
        )
        if t:
            log.extend((i, t) for i, _, _ in events)
        states.append(state)
    return states, log


def prepare(seed, state, zero):
    after = []
    _, events, _ = episode(
        seed, weights=zero, cue=slice(None), ticks=14, resume=state, save=after
    )
    return after, [(i, t) for i, t, _ in events]


def read(seed, state, w, ticks=65, save=None):
    e = episode(seed, resume=state, weights=w, ticks=ticks, save=save)[1]
    return first(e), [(i, t) for i, t, _ in e]


def sweep(seed):
    w = episode(seed, tutor=[0, 8, 24, 34], ticks=44)[0]
    zero = np.zeros_like(w)
    rows = []
    for recovery in (8, 40):
        states, log = warm(seed, recovery, zero)
        # Reuse identical continuations for coincident cue times.
        cache = {}
        for k in range(59):
            row = dict(seed=seed, offset=k, recovery=recovery)
            ready = next(
                (
                    d
                    for d in range(60)
                    if np.all((-states[k + d][3] >= 4) & (-states[k + d][3] <= 19))
                ),
                None,
            )
            for name, d in [("immediate", 0), ("wait", 14), ("passive", ready)]:
                if d is None:
                    row[name] = None
                    continue
                if k + d not in cache:
                    cache[k + d] = read(seed, states[k + d], w)
                row[name] = cache[k + d][0]
            row["delay"] = ready
            row["background"] = [(i, t - k) for i, t in log if k < t <= k + 59]
            after, row["prep"] = prepare(seed, states[k], zero)
            row["pulse"], row["events"] = read(seed, after, w)
            row["zero"] = read(seed, after, zero)[0]
            rows.append(row)
    return rows


if __name__ == "__main__":
    with Pool(6) as pool, open("running.jsonl", "w") as f:
        for rows in pool.imap(sweep, range(32)):
            for r in rows:
                print(json.dumps(r), file=f)
            f.flush()
