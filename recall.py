"""Follow-up. All branches use eight-tick recovery. No state clearing."""

import json
from multiprocessing import Pool
import numpy as np

from running import warm
from skin import episode


def segment(seed, state, w, ticks, cue=None, gate=False):
    after = []
    e = episode(
        seed,
        weights=w,
        ticks=ticks,
        phase=1000,
        recovery=8,
        resume=state,
        save=after,
        cue=cue,
        fresh_sources=gate,
    )[1]
    return after, [(i, t) for i, t, _ in e]


def ready(state):
    ages = -state[3]
    return bool(np.all((ages >= 4) & (ages <= 19)))


def paired(seed):
    w = episode(seed, tutor=[0, 8, 24, 34], ticks=44)[0]
    z = w * 0
    states, _ = warm(seed, 8, z)
    rows = []
    cache = {}
    for k in range(59):
        prepared, prep = segment(seed, states[k], z, 18, slice(None))
        d = next((d for d in range(60) if ready(states[k + d])), None)
        r = dict(seed=seed, offset=k, delay=d, prep=prep)
        for key, m in [("pulse", w), ("pulse_zero", z)]:
            r[key] = segment(seed, prepared, m, 40, 0)[1]
        for key, j in [("immediate", k), ("passive", None if d is None else k + d)]:
            if j is None:
                r[key] = None
                continue
            if j not in cache:
                cache[j] = segment(seed, states[j], w, 40, 0, True)[1]
            r[key] = cache[j]
        rows.append(r)
    return rows


def repeated(seed):
    rows = []
    gaps = np.random.default_rng(seed + 60000).integers(1, 60, 12).tolist()
    for arm in ("gated", "open", "zero", "short"):
        tutor = [0, 8, 16, 24] if arm == "short" else [0, 8, 24, 34]
        w = episode(seed, tutor=tutor, ticks=tutor[-1] + 10)[0]
        if arm == "zero":
            w.fill(0)
        state, _ = segment(seed, None, w, 180)
        for trial, gap in enumerate(gaps):
            state, bg = segment(seed, state, w, gap)
            state, prep = segment(
                seed, state, w if arm == "open" else w * 0, 18, slice(None)
            )
            state, events = segment(seed, state, w, 65, 0)
            rows.append(
                dict(
                    seed=seed,
                    trial=trial,
                    arm=arm,
                    gap=gap,
                    background=bg,
                    prep=prep,
                    events=events,
                )
            )
    return rows


if __name__ == "__main__":
    with Pool(6) as pool:
        for name, fn, seeds in [
            ("repeated", repeated, range(100, 132)),
            ("paired", paired, range(32)),
        ]:
            with open(name + ".jsonl", "w") as f:
                for rows in pool.imap(fn, seeds):
                    for row in rows:
                        print(json.dumps(row), file=f)
                    f.flush()
