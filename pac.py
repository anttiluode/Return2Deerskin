"""Round 11. Phase zero is the step that produces an autonomous onset."""

from copy import deepcopy
import json
import numpy as np
from gn.core import Colony, S4, QMIN, run, beats
from skin import STIM

WINDOW = {3: 52, 4: 50, 5: 48}
LEVEL = 0.2 * float(S4[6, -9 - QMIN])


def orbit(d):
    c = Colony(1, d=d, W=WINDOW[d])
    run(c, 800)
    y = run(deepcopy(c), 200)[:, 0]
    ix = beats(y[:, None])[0]
    assert np.all(np.diff(ix) == 59)
    run(c, int(ix[0]))
    states = []
    values = []
    for _ in range(59):
        states.append(deepcopy(c))
        values.append(c.step()[0])
    assert np.array_equal(values, run(c, 59)[:, 0])
    return states, np.array(values)


def pack(states, phases, shift=0):
    # Independent loops, no lateral weights. Rotate histories to a common write cursor.
    example = states[0]
    c = Colony(len(phases), d=example.d, W=example.L)
    c.count = 2 * c.L
    for i, p in enumerate(phases):
        a = states[p]
        c.hist[i] = np.roll(a.hist[0], -(a.count % a.L))
        c.pipe[:, i] = states[(p + shift) % 59].pipe[:, 0]
        c.own[i] = a.own[0]
    return c


def onset(states, shift=0, level=0, forced=False):
    c = pack(states, range(59), shift)
    high = c.own > 3
    # Match P1: first high sample in the observation, even if a beat began earlier.
    first = np.full(59, -1)
    for t in range(1, 151):
        high = (
            c.step(
                ext=level if t <= 2 else None, force=STIM if forced and t <= 2 else None
            )
            > 3
        )
        first[(first < 0) & high] = t
        if np.all(first > 0):
            break
    assert min(first) > 0
    return first


def mi(x):
    p = x / x.sum()
    return float(np.sum(p[p > 0] * np.log(len(x) * p[p > 0])) / np.log(len(x)))


def amplitude(y, d):
    # One period local Fourier amplitude. Exclude windows touching either beat edge for interior.
    return np.array(
        [abs(np.fft.rfft(np.roll(y, -i)[: 2 * d])[1]) / d for i in range(len(y))]
    )


def measure(d):
    states, y = orbit(d)
    base = onset(states)
    a = amplitude(y, d)
    delays = {}
    for shift in (0, d, 2 * d):
        ref = onset(states, shift)
        weak = onset(states, shift, LEVEL)
        delays[str(shift)] = dict(
            untreated=(ref - base).tolist(),
            weak=(weak - ref).tolist(),
            stronger=(onset(states, shift, LEVEL * 1.05) - ref).tolist(),
        )
    forced = onset(states, forced=True)
    latency = int(np.median(forced[8:40]))
    assert latency == d + 1
    # Stable interior, before the final d silent samples.
    interior = a[5 * d : 59 - 3 * d + 1]
    core = y[5 * d : 59 - d]
    periods = [k for k in range(1, 13) if np.array_equal(core[k:], core[:-k])]
    edgefree = a[2 : 59 - 3 * d + 1]
    return dict(
        d=d,
        W=WINDOW[d],
        latency=latency,
        period=periods[0],
        wave=y.tolist(),
        amplitude=a.tolist(),
        MI=mi(a),
        edgefree_MI=mi(edgefree),
        interior_MI=mi(interior),
        template_MI=mi(amplitude(np.mean(np.tile(y, (8, 1)), axis=0), d)),
        delays=delays,
        forced=forced.tolist(),
    )


if __name__ == "__main__":
    data = [measure(d) for d in WINDOW]
    with open("pac.json", "w") as f:
        json.dump(data, f, indent=1)
    for r in data:
        print(r["d"], r["period"], r["MI"], r["edgefree_MI"], r["interior_MI"])
        for k, v in r["delays"].items():
            print(
                k,
                "untreated changes",
                np.flatnonzero(v["untreated"])[0:10],
                "weak",
                "".join("+" if x > 40 else "." if x == 0 else "?" for x in v["weak"]),
            )
