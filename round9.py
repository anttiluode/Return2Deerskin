"""Teaching interventions and source competition. Run from repository root."""

import json
from copy import deepcopy
from collections import Counter
import numpy as np
from phase import first, MIX
from skin import SIZE, MID, episode


def ring(east=False):
    y, x = np.indices((SIZE, SIZE)) - MID
    mask = np.zeros((4, SIZE, SIZE), bool)
    mask[1] = (abs(y) + abs(x) == 4) & ((x > 0) if east else True)
    return mask


def probe(seed, w, order=range(4)):
    events = episode(seed, weights=w, phase=1000, cue=order[0], ticks=65)[1]
    return first(events, order)


def run(seed):
    row = dict(seed=seed)
    for name, options in [
        ("warm", {}),
        ("half", dict(slow=True)),
        ("ring", dict(cold=ring())),
        ("east", dict(cold=ring(True))),
        ("short_ring", dict(cold=ring())),
        ("short", {}),
    ]:
        gaps = [8] * 3 if name.startswith("short") else MIX
        w = episode(seed, tutor=np.cumsum([0] + gaps), ticks=sum(gaps) + 10, **options)[
            0
        ]
        row[name] = probe(seed, w)
    state = []
    w = episode(seed, tutor=[0, 8, 16, 24], ticks=34, save=state)[0]
    y, x = np.indices((SIZE, SIZE)) - MID
    for n in range(5):
        reset = state.copy()

        reset[1] = deepcopy(state[1])
        if n == 4:
            reset[1].age[:3, abs(y) + abs(x) <= 3] = 0
        else:
            reset[1].age[:n] = 0
        row["clear" + str(n)] = first(
            episode(seed, weights=w, resume=reset, ticks=65)[1]
        )
    order = np.random.default_rng(40000 + seed).permutation(4).tolist()
    row["order"] = order
    schedule = np.empty(4, int)
    schedule[order] = np.cumsum([0] + MIX)
    for name, tau in [("competitive", 8), ("equal", np.inf)]:
        w = episode(seed, tutor=schedule, competition=tau, ticks=44)[0]
        row[name] = probe(seed, w, order)
        # Exploratory: start on the second speaker without the first wave.
        row[name + "_suffix"] = probe(seed, w, order[1:])
        row[name + "_mass"] = w.sum((2, 3)).tolist()
        if name == "competitive":
            row["rotated"] = probe(seed, np.roll(w, 1, axis=1), order)
    return row


if __name__ == "__main__":
    from multiprocessing import Pool

    with Pool(5) as pool:
        rows = pool.map(run, range(32))
    with open("round9.jsonl", "w") as f:
        for r in rows:
            print(json.dumps(r), file=f)
    for key in rows[0]:
        if key != "seed" and not key.endswith("_mass"):
            print(key, Counter(tuple(r[key]) for r in rows).most_common(4))
