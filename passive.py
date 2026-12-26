"""Passive request scheduling. Store each distinct response once per trajectory."""

from multiprocessing import Pool
import json
import numpy as np
from running import warm
from recall import segment


def eligible(state):
    age = -state[3]
    maximum = 19 + 5 * np.arange(len(age) - 1, -1, -1)
    return bool(np.all((age >= 4) & (age <= maximum)))


def trial(seed):
    from skin import episode

    w = episode(seed, tutor=[0, 8, 24, 34], ticks=44)[0]
    rows = []
    for connected in (False, True):
        states, log = warm(seed, 8, w if connected else w * 0)
        candidates = [t for t, s in enumerate(states) if eligible(s)]
        responses = {}
        schedule = []
        for k in range(59):
            t = next((t for t in candidates if k <= t <= k + 59), None)
            schedule.append(t)
            if t is None or t in responses:
                continue
            responses[t] = {
                name: segment(seed, states[t], m, 40, 0, True)[1]
                for name, m in [("events", w), ("zero", w * 0)]
            }
        rows.append(
            dict(
                seed=seed,
                connected=connected,
                background=log,
                schedule=schedule,
                responses=responses,
            )
        )
    return rows


if __name__ == "__main__":
    with Pool(6) as pool, open("passive.jsonl", "w") as f:
        for rows in pool.imap(trial, [*range(32), *range(132, 196)]):
            for r in rows:
                print(json.dumps(r), file=f)
            f.flush()
