"""Stress the phase scheduler with connected background and repeated requests."""

from multiprocessing import Pool
import json
import numpy as np
from skin import episode
from recall import segment
from weak import schedule, LEVEL


def stagger(state):
    # A 55-tick delay leaves 74 ticks after phase 41. Reserve 6 ticks
    # to the cue, 39 to the final target and two ticks of margin.
    starts = (40 + state[3]) % 59
    for earliest in sorted(set(starts)):
        offsets = (starts - earliest) % 59
        if np.all(offsets.max() - offsets <= 27 + 5 * np.arange(3, -1, -1)):
            return int(earliest), offsets
    return None, None


def repeated(seed, arms=("direct", "settle", "settle_late", "stagger", "stagger_late")):
    w = episode(seed, tutor=[0, 8, 24, 34], ticks=44)[0]
    z = w * 0
    rows = []
    for arm in arms:
        state = []
        episode(seed, weights=w, cue=None, phase=1000, ticks=180, save=state)
        for trial, gap in enumerate(
            np.random.default_rng(seed + 60000).integers(1, 60, 12)
        ):
            state, _ = segment(seed, state, w, int(gap))
            # Fixed extra settling time in exploratory arms, no external drive.
            rest = 120 if arm.startswith("settle") else 0
            if rest:
                state, _ = segment(seed, state, z, rest)
            start, offsets = (
                stagger(state) if arm.startswith("stagger") else schedule(state)
            )
            r = dict(seed=seed, trial=trial, arm=arm, events=[], rest=rest)
            if start is not None:
                pulses = start + offsets
                delay = int(pulses.max()) + 6
                if arm.endswith("late"):
                    pulses += 4
                for t in range(delay):
                    new = []
                    episode(
                        seed,
                        weights=z,
                        cue=None,
                        resume=state,
                        save=new,
                        ticks=1,
                        ext=((t >= pulses) & (t < pulses + 2)) * LEVEL,
                    )
                    state = new
                state, e = segment(seed, state, w, 65, 0, gate="fresh" in arm)
                r.update(wait=rest + delay, events=e)
            else:
                state, _ = segment(seed, state, w, 65)
            rows.append(r)
    return rows


if __name__ == "__main__":
    with Pool(6) as pool, open("repeat_weak.jsonl", "w") as f:
        for batch in pool.imap(repeated, range(100, 132)):
            for r in batch:
                print(json.dumps(r), file=f)
