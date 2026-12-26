"""An address bit from the response of one extra, continuously running loop."""

from multiprocessing import Pool
import json
import numpy as np
from gn.core import Colony, run
from pac import LEVEL
from skin import episode
from recall import segment
from copy import deepcopy

ORDERS = ([0, 1, 2, 3], [0, 2, 1, 3])
GAPS = ([8, 16, 10], [10, 8, 16])


def teach(seed, bank):
    schedule = np.empty(4, int)
    schedule[ORDERS[bank]] = np.cumsum([0] + GAPS[bank])
    return episode(seed, tutor=schedule, competition=8, ticks=44)[0]


def align(c):
    # Wait for the next observed rising edge, then reach phase 30.
    prev = c.own[0] > 3
    for wait in range(1, 151):
        now = c.step()[0] > 3
        if now and not prev:
            run(c, 29)
            return wait + 29
        prev = now
    raise RuntimeError("No reference beat")


def select(c, pulse):
    # Only the injected signal sees the cue time. Read out one bit at a fixed deadline.
    hits = []
    for t in range(40):
        level = LEVEL if pulse is not None and pulse <= t < pulse + 2 else 0
        if c.step(ext=level)[0] > 3:
            hits.append(t + 1)
    return int(bool(hits)), hits


def trials(seed):
    rng = np.random.default_rng(seed + 70000)
    slots = [teach(seed, i) for i in range(2)]
    zero = slots[0] * 0
    inputs = [(i, j) for i in (0, 1) for j in (-1, 0, 1) for _ in range(2)]
    rng.shuffle(inputs)
    c = Colony(1)
    run(c, 800)
    state = []
    episode(seed, weights=zero, cue=None, phase=1000, ticks=180, save=state)
    rows = []
    for address, jitter in inputs:
        wait = align(c)
        state, _ = segment(seed, state, zero, wait)
        # Shared preparation in the four-loop colony. The selector receives no hold.
        after = []
        episode(
            seed, resume=state, cue=None, weights=zero, ext=4.0, ticks=40, save=after
        )
        pulse = 3 + 4 * address + jitter
        missing, _ = select(deepcopy(c), None)
        chosen, hits = select(c, pulse)
        state, e = segment(seed, after, slots[chosen], 65, 0)
        run(c, 65)
        times = [next((t for j, t in e if j == i), None) for i in ORDERS[address]]
        target = np.cumsum([5] + GAPS[address]).tolist()
        controls = {}
        for name, slot in [("no_pulse", missing), ("swapped", 1 - chosen)]:
            _, other = segment(seed, after, slots[slot], 41, 0)
            controls[name] = [
                next((t for j, t in other if j == i), None) for i in ORDERS[address]
            ] == target
        rows.append(
            dict(
                controls=controls,
                seed=seed,
                address=address,
                jitter=jitter,
                wait=wait,
                chosen=chosen,
                selector_hits=hits,
                events=e,
                exact=times == target,
            )
        )
    return rows


def counterfactuals():
    # Matched copies of the running address loop. Test a half and whole pipeline shift.
    from pac import orbit, pack

    states, _ = orbit(4)
    rows = []
    for phase in (33, 37, 41, 45):
        for delta in range(-3, 4):
            for shift in (0, 4, 8):
                for cue in (True, False):
                    c = pack(states, [phase + delta], shift)
                    chosen, hits = select(c, 0 if cue else None)
                    rows.append(
                        dict(
                            phase=phase,
                            delta=delta,
                            shift=shift,
                            cue=cue,
                            chosen=chosen,
                            hits=hits,
                        )
                    )
    return rows


if __name__ == "__main__":
    with Pool(6) as pool:
        rows = [r for batch in pool.map(trials, range(200, 232)) for r in batch]
    with open("selector.json", "w") as f:
        json.dump(dict(trials=rows, controls=counterfactuals()), f)
    print(
        "selected",
        sum(r["address"] == r["chosen"] for r in rows),
        "exact",
        sum(r["exact"] for r in rows),
    )
