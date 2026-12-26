"""Audit the recorded onsets independently of the simulator."""

from statistics import median
import json


def rows(name):
    with open(name + ".jsonl") as f:
        return list(map(json.loads, f))


def exact(events, short=False):
    if events is None:
        return False
    times = [next((t for j, t in events if i == j), None) for i in range(4)]
    return times == ([5, 13, 21, 29] if short else [5, 13, 29, 39])


def audit():
    target = [5, 13, 29, 39]
    old = {(r["seed"], r["offset"]): r["intact"] for r in rows("phase")}
    base = rows("running")
    assert len(base) == 3776
    for recovery in (40, 8):
        batch = [r for r in base if r["recovery"] == recovery]
        assert {(r["seed"], r["offset"]) for r in batch} == set(old)
        if recovery == 40:
            assert all(old[r["seed"], r["offset"]] == r["immediate"] for r in batch)
        print(
            "Recovery",
            recovery,
            {
                k: sum(r[k] == target for r in batch)
                for k in ("immediate", "wait", "passive", "pulse", "zero")
            },
        )
    pairs = rows("paired")
    assert len(pairs) == 1888
    print(
        "Follow-up",
        {
            k: sum(exact(r[k]) for r in pairs)
            for k in ("pulse", "pulse_zero", "immediate", "passive")
        },
    )
    for arm in ("gated", "short", "open", "zero"):
        batch = [r for r in rows("repeated") if r["arm"] == arm]
        assert len(batch) == 384
        print(arm, sum(exact(r["events"], arm == "short") for r in batch))
    inhibition = rows("inhibit")
    for arm in ("paired", "hold", "wait"):
        b = [r for r in inhibition if r["arm"] == arm]
        print(
            arm,
            len(b),
            "exact",
            sum(exact(r["events"]) for r in b),
            "prep beats present",
            sum(bool(r["prep"]) for r in b),
            "occupied",
            sum(r["occupied"] > 0 for r in b),
            "active",
            sum(r["active"] > 0 for r in b),
            "zero hits",
            sum(exact(r.get("zero")) for r in b),
        )
    data = rows("passive")
    for unseen in (False, True):
        for connected in (False, True):
            waits = []
            hits = zero = total = 0
            for r in data:
                if (r["seed"] >= 132) != unseen or r["connected"] != connected:
                    continue
                for k, t in enumerate(r["schedule"]):
                    total += 1
                    if t is None:
                        continue
                    assert 0 <= t - k <= 59
                    waits.append(t - k)
                    a = r["responses"][str(t)]
                    hits += exact(a["events"])
                    zero += exact(a["zero"])
            print(
                "unseen",
                unseen,
                "connected",
                connected,
                "hits",
                hits,
                "of",
                total,
                "zero",
                zero,
                "timeouts",
                total - len(waits),
                "median",
                median(waits) if waits else None,
                "max",
                max(waits, default=None),
            )


if __name__ == "__main__":
    audit()
