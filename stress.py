"""Follow-up: search for counterexamples before exhaustive confirmation."""

import json
from multiprocessing import Pool
import numpy as np
from running import warm
from phase import first
from skin import episode
from recall import segment


def test_hold(seed, state, w, h):
    if h:
        after = []
        episode(
            seed, resume=state, cue=None, weights=w * 0, ext=4.0, ticks=h, save=after
        )
    else:
        after = state
    return first(episode(seed, resume=after, weights=w, ticks=40)[1])


def shorter(recovery):
    w = episode(0, tutor=[0, 8, 24, 34], ticks=44)[0]
    states, _ = warm(0, recovery, w * 0)
    failures = []
    for h in range(max(16, recovery)):
        for k in [37, *range(37), *range(38, 59)]:
            times = test_hold(0, states[k], w, h)
            if times != [5, 13, 29, 39]:
                failures.append([h, k, times])
                break
    return dict(recovery=recovery, failures=failures)


def scan(args):
    seed, recovery, h = args
    w = episode(seed, tutor=[0, 8, 24, 34], ticks=44)[0]
    states, _ = warm(seed, recovery, w * 0)
    return dict(
        seed=seed,
        recovery=recovery,
        hold=h,
        times=[test_hold(seed, s, w, h) for s in states[:59]],
    )


def competition(seed):
    order = np.random.default_rng(40000 + seed).permutation(4).tolist()
    schedule = np.empty(4, int)
    schedule[order] = [0, 8, 24, 34]
    learned = episode(seed, tutor=schedule, competition=8, ticks=44)[0]
    rows = []
    for arm, w in [
        ("learned", learned),
        ("rotated", np.roll(learned, 1, axis=1)),
        ("zero", learned * 0),
    ]:
        state = []
        episode(seed, weights=w, cue=None, phase=1000, ticks=180, save=state)
        for i, g in enumerate(np.random.default_rng(seed + 60000).integers(1, 60, 12)):
            state, _ = segment(seed, state, w, int(g))
            after = []
            prep = episode(
                seed,
                resume=state,
                cue=None,
                weights=w * 0,
                ext=4.0,
                ticks=40,
                save=after,
            )[1]
            state, e = segment(seed, after, w, 65, order[0])
            rows.append(
                dict(seed=seed, trial=i, order=order, arm=arm, events=e, prep=prep)
            )
    return rows


if __name__ == "__main__":
    with Pool(6) as pool:
        data = pool.map(shorter, [8, 20, 40])
        print([(r["recovery"], len(r["failures"])) for r in data], flush=True)
        with open("shorter.json", "w") as f:
            json.dump(data, f)
        with open("competition.jsonl", "w") as f:
            for batch in pool.imap(competition, range(100, 132)):
                for row in batch:
                    print(json.dumps(row), file=f)
        with open("duration.jsonl", "w") as f:
            for row in pool.imap(
                scan,
                [
                    (s, r, h)
                    for r, h in [(8, 8), (8, 16), (20, 20), (40, 40)]
                    for s in range(32)
                ],
            ):
                print(json.dumps(row), file=f)
                f.flush()
