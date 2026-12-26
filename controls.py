"""Run from the repo root. Each JSONL row retains all probe onsets."""
import json
from itertools import product
from pathlib import Path
import numpy as np
from skin import PATTERNS, episode, score


def metrics(events, gaps, cue):
    times = [{t for j,t,_ in events if i == j} for i in range(4)]
    first = [min(s, default=None) for s in times]
    ordered = None not in first and all(a < b for a,b in zip(first, first[1:]))
    exact = ordered and np.diff(first).tolist() == gaps
    offsets = np.cumsum([0]+gaps)
    anywhere = any(all(t+d in s for s,d in zip(times, offsets)) for t in times[0])
    linked = score(events, spontaneous=cue is None) == gaps
    return dict(order=ordered, exact=exact, anywhere=anywhere, linked=linked)


def run():
    totals = {}
    with Path("controls.jsonl").open("w") as out:
        for name in ("8", "16", "mixed"):
            gaps = PATTERNS[name]
            for seed in range(32):
                state = []
                w, _, _ = episode(seed, tutor=np.cumsum([0]+gaps),
                                  ticks=sum(gaps)+10, save=state)
                for restart, zero, cue in product([False, True], [False, True], [None, 0]):
                    key = " ".join([name, "restart" if restart else "continuous",
                                    "zero" if zero else "intact", "free" if cue is None else "cue"])
                    events = episode(seed, weights=w*0 if zero else w, cue=cue, ticks=125,
                                     phase=1000, resume=None if restart else state)[1]
                    m = metrics(events, gaps, cue)
                    print(json.dumps(dict(condition=key, seed=seed, events=events, **m)), file=out)
                    counts = totals.setdefault(key, dict.fromkeys(m, 0))
                    for metric, hit in m.items():
                        counts[metric] += int(hit)
    for k,v in totals.items():
        print(k, *v.values())


if __name__ == "__main__":
    run()
