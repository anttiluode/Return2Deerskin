"""Synchronized phase sweep. Same A cue time within a pair; only weak pulse time changes."""

import json
import numpy as np
from multiprocessing import Pool
from pac import WINDOW, LEVEL, orbit, pack
from skin import Skin, episode
from weak import flatten
from phase import first


class Clock:
    """Featureless 59-tick pacemaker. Pending autonomous beats already in flight still arrive."""

    def __init__(self, d, phase):
        self.d = d
        self.t = 0
        self.due = np.full(4, (-phase) % 59 + 1)
        self.end = np.full(4, int(phase == 1))
        self.prev_force = np.zeros(4, bool)
        self.queue = []

    def step(self, ext=None, force=None):
        self.t += 1
        active = ~np.isnan(force)
        triggered = active & ~self.prev_force
        self.prev_force = active
        self.queue.append(triggered)
        arrivals = (
            self.queue[-self.d - 1] if len(self.queue) > self.d else np.zeros(4, bool)
        )
        beat = (self.due == self.t) | arrivals
        self.end[beat] = self.t + 1
        self.due[beat] = self.t + 59
        return 4.0 * (self.end >= self.t)


def state_at(states, p, d, clock=False):
    col = Clock(d, p) if clock else pack(states, [p] * 4)
    skin = Skin(0)
    # Replay the preceding two cycles onto the sheet without readout.
    for t in range(-118, 0):
        skin.advance(np.full(4, (t + p) % 59 == 0))
    return [
        col,
        skin,
        np.full(4, p in (1, 2)),
        np.full(4, 1 - (p or 59)),
        np.zeros(4, bool),
        np.full(4, -100),
    ]


def sweep(d):
    states, _ = orbit(d)
    zero = np.zeros((4, 25, 25))
    # Teach from a fresh sheet, free of any preceding waves.
    initial = state_at(states, 10, d)
    initial[1] = Skin(0)
    w = episode(0, tutor=[0, 8, 24, 34], resume=initial, ticks=44)[0]
    target = [d + 1 + x for x in (0, 8, 24, 34)]
    rows = []
    for p in range(59):
        native = state_at(states, p, d)
        row = dict(phase=p)
        for name, offset in [
            ("native", None),
            ("clock", None),
            ("early", 0),
            ("late", d),
            ("stronger", 0),
            ("flat", 0),
            ("flat_only", 0),
            ("blank", None),
            ("blank_clock", None),
        ]:
            start = (
                state_at(states, p, d, True)
                if name.endswith("clock")
                else native.copy()
            )
            if name.startswith("blank"):
                start[1] = Skin(0)
            for k in range(d + 2):
                out = []
                level = (
                    LEVEL if offset is not None and offset <= k < offset + 2 else None
                )
                if name in ("flat", "flat_only") and k < 2:
                    level = flatten(start[0]) + (LEVEL if name == "flat" else 0)
                if name == "stronger" and level is not None:
                    level *= 1.05
                episode(
                    0,
                    weights=zero,
                    cue=None,
                    ext=level,
                    resume=start,
                    ticks=1,
                    save=out,
                )
                start = out
            row[name] = first(episode(0, weights=w, resume=start, ticks=41)[1])
        rows.append(row)
    return dict(d=d, target=target, rows=rows)


if __name__ == "__main__":
    with Pool(3) as pool:
        data = pool.map(sweep, WINDOW)
    with open("ripple_recall.json", "w") as f:
        json.dump(data, f)
    for result in data:
        print(result["d"])
        for key in (
            "native",
            "clock",
            "early",
            "late",
            "stronger",
            "flat",
            "flat_only",
            "blank",
            "blank_clock",
        ):
            hits = [r["phase"] for r in result["rows"] if r[key] == result["target"]]
            print(key, hits)
