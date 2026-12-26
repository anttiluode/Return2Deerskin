"""Independent seed check after observing early extra beats on four first requests."""

from multiprocessing import Pool
import json
from repeat_weak import repeated


def check(seed):
    return repeated(seed, ("stagger", "stagger_fresh", "stagger_fresh_late"))


if __name__ == "__main__":
    with Pool(6) as pool, open("weak_holdout.jsonl", "w") as f:
        for batch in pool.imap(check, range(300, 332)):
            for r in batch:
                print(json.dumps(r), file=f)
