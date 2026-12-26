"""Spatial replay with the reduced ecg.json loops."""
import json
from pathlib import Path
import numpy as np
from gn.core import Colony

SIZE = 25
MID = SIZE // 2
STIM = -0.28
PATTERNS = {str(g): [g]*3 for g in (5, 6, 8, 10, 12, 14, 16)}
PATTERNS["mixed"] = [8, 16, 10]


class Skin:
    """One excitable lattice per speaker. No wraparound or event queue."""

    def __init__(self, seed):
        self.open = np.random.default_rng(seed).random((4, SIZE, SIZE)) >= .12
        self.open[:, MID-1:MID+2, MID-1:MID+2] = True
        self.recovery = 40
        self.age = np.zeros_like(self.open, dtype=np.int16)

    def advance(self, beats, cold=None):
        a = self.age
        f = a == 1
        near = np.zeros_like(f)
        near[:, 1:] |= f[:, :-1]
        near[:, :-1] |= f[:, 1:]
        near[:, :, 1:] |= f[:, :, :-1]
        near[:, :, :-1] |= f[:, :, 1:]
        ready = (a == 0) & self.open & near
        a[a > 0] += 1
        a[a > self.recovery] = 0
        # A cold cell spends one extra tick in transit before firing.
        if cold is not None:
            a[a == -1] = 1
            a[ready & cold] = -1
            ready &= ~cold
        a[ready] = 1
        a[beats, MID, MID] = 1
        return a == 1


def episode(seed, tutor=None, weights=None, cue=0, cut=False, trace=False, slow=False,
            wall=False, phase=0, idle=0, ticks=None, resume=None, save=None,
            cold=None, competition=None, rate=None, recovery=40, fresh_sources=False, ext=None):
    if rate is not None:
        p, q, initial = rate
        if not (0 < p <= q and 0 <= initial < q) or slow or cold is not None or tutor is None:
            raise ValueError("Use a single fractional clock during teaching")
        clock = np.full(4, initial, dtype=int)
    skin = Skin(seed)
    skin.recovery = recovery
    if cut:
        skin.open[:, MID-1:MID+2, MID-1:MID+2] = False
    if wall:
        y, x = np.indices((SIZE, SIZE)) - MID
        skin.open[1, (np.maximum(abs(x), abs(y)) == 4) & ~((y == -4) & (x == 0))] = False
    col = Colony(4, rng=np.random.default_rng(seed + 10000 + phase))
    for _ in range(idle):
        col.step()
    memory = np.zeros_like(skin.open, dtype=float)
    if competition is not None:
        memory = np.zeros((4, *skin.open.shape))
    prev = col.own > 3 if idle else np.zeros(4, bool)
    last = np.full(4, -100)
    pending = np.zeros(4, bool)
    start = np.full(4, -100)
    if resume is not None:
        from copy import deepcopy
        col, skin, prev, last, pending, start = deepcopy(resume)
    events = []
    frames = []
    if ticks is None:
        ticks = 125 if cue is None else 90
    for t in range(ticks):
        # The front visible at the end of the last step drives this step.
        front = skin.age == 1
        if fresh_sources:
            front &= (last > 0)[:, None, None]
        fire = np.zeros(4, bool)
        if tutor is not None:
            for i, tick in enumerate(tutor):
                if tick == t:
                    fire[i] = True
                    if competition is not None:
                        # Each nonempty wave gets one vote split over its cells.
                        votes = front / np.maximum(1, front.sum((1,2), keepdims=True))
                        votes[i] = 0
                        votes *= np.exp((last - t) / competition)[:, None, None]
                        memory[i] += votes
                    elif i:
                        memory[i-1] = front[i-1]
        else:
            if weights.ndim == 4:
                fire = (front * weights).sum(axis=(1,2,3)) > .5
            else:
                drive = (front * weights).sum(axis=(1, 2))
                fire[1:] = drive[:-1] > .5
            fire &= (t - last >= 10) & (t - start >= 10)
            if t == 0 and cue is not None:
                fire[cue] = True
        start[fire] = t
        high = col.step(ext=ext, force=np.where(fire | pending, STIM, np.nan)) > 3
        pending = fire
        on = high & ~prev
        prev = high
        last[on] = t + 1
        for i in np.flatnonzero(on):
            events.append((int(i), t+1, bool(t+1-start[i] == 5)))
        if slow or rate is not None:
            if rate is None:
                hold = ((t + 1 - last) % 2 == 1) & ~on
            else:
                clock += p
                hold = (clock < q) & ~on
                clock %= q
                clock[on] = initial
            old = skin.age[hold].copy()
            skin.advance(on)
            skin.age[hold] = old
            wave = skin.age == 1
        else:
            wave = skin.advance(on, cold)
        if trace:
            frames.append([np.flatnonzero(x).tolist() for x in wave])
    if save is not None:
        save.extend([col, skin, prev, last - ticks, pending, start - ticks])
    total = memory.sum(axis=tuple(range(1, memory.ndim)), keepdims=True)
    memory /= np.where(total > 0, total, 1)
    return memory, events, frames


def score(events, spontaneous=False):
    first = [next((t for j, t, driven in events if j == i and (driven or (i == 0 and spontaneous))), None)
             for i in range(4)]
    if None in first or (not spontaneous and first[0] != 5):
        return None
    hops = np.diff(first)
    return hops.tolist() if np.all(hops > 0) else None


def experiment(n=32):
    report = {}
    for name, gaps in PATTERNS.items():
        rows = {k: [] for k in ('intact', 'shuffle', 'cut', 'silent', 'slow')}
        for seed in range(n):
            w, _, _ = episode(seed, tutor=np.cumsum([0]+gaps))
            shuffled = w.copy()
            rng = np.random.default_rng(seed+20000)
            for layer in shuffled:
                rng.shuffle(layer.reshape(-1))
            for condition in rows:
                _, events, _ = episode(seed, weights=shuffled if condition == 'shuffle' else w,
                                       cut=condition == 'cut', slow=condition == 'slow',
                                       cue=None if condition == 'silent' else 0)
                rows[condition].append(score(events, condition == 'silent'))
        report[name] = rows
        print(name, {k: (v.count(gaps), sum(x is not None for x in v)) for k,v in rows.items()})
    return report


if __name__ == '__main__':
    Path('results.json').write_text(json.dumps(experiment(), indent=1)+'\n')
