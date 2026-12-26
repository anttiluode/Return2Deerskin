"""Check fractional advance clocks against RATE_PLAN.md."""

import json
from collections import Counter
import numpy as np
from phase import MIX
from round9 import probe
from skin import episode


def trial(seed, p, q, initial):
    w = episode(seed, tutor=np.cumsum([0] + MIX), ticks=44, rate=(p, q, initial))[0]
    return probe(seed, w)


if __name__ == "__main__":
    with open("rates.jsonl", "w") as out:
        for p, q in [(1, 2), (2, 3), (3, 4)]:
            for initial in (0, q - 1):
                counts = Counter()
                for seed in range(32):
                    beats = trial(seed, p, q, initial)
                    counts[tuple(beats)] += 1
                    print(
                        json.dumps(
                            dict(seed=seed, p=p, q=q, initial=initial, beats=beats)
                        ),
                        file=out,
                    )
                print(p, q, initial, counts)
