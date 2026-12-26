"""Closed-loop phase scheduling using past onsets, without clearing the sheets."""

import json
from multiprocessing import Pool
from gn.core import q_of, S4, QMIN
from running import warm
from phase import first
from pac import LEVEL
from skin import episode


def schedule(state):
    starts = (40 + state[3]) % 59
    for earliest in sorted(set(starts)):
        offsets = (starts - earliest) % 59
        if offsets.max() <= 25:
            return int(earliest), offsets
    return None, None


def flatten(col):
    return 1.15625 - S4[0, q_of(col.pipe[0]) - QMIN]


def test(seed, state, offsets, w, mode):
    delay = int(offsets.max()) + 6
    pulses = offsets + (4 if mode == "late" else 0)
    zero = w * 0
    for t in range(delay):
        on = (t >= pulses) & (t < pulses + 2)
        ext = on * LEVEL if mode != "none" else 0
        if mode == "flat":
            ext = ext + on * flatten(state[0])
        out = []
        episode(seed, resume=state, cue=None, weights=zero, ticks=1, ext=ext, save=out)
        state = out
    return first(episode(seed, resume=state, weights=w, ticks=40)[1])


def sweep(seed):
    w = episode(seed, tutor=[0, 8, 24, 34], ticks=44)[0]
    states, _ = warm(seed, 40, w * 0)
    cache = {}
    rows = []
    for k in range(59):
        earliest, offsets = schedule(states[k])
        row = dict(seed=seed, offset=k)
        if earliest is not None:
            start = k + earliest
            key = (start, *offsets)
            if key not in cache:
                cache[key] = {
                    mode: test(seed, states[start], offsets, w, mode)
                    for mode in ("aligned", "late", "none", "flat")
                }
            row.update(cache[key])
            row.update(
                wait=earliest + int(offsets.max()) + 6,
                pulses=(earliest + offsets).tolist(),
            )
        rows.append(row)
    return rows


if __name__ == "__main__":
    with Pool(6) as pool, open("weak.jsonl", "w") as f:
        for batch in pool.imap(sweep, range(32)):
            for row in batch:
                print(json.dumps(row), file=f)
