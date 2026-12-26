import json
from pathlib import Path
import unittest
import numpy as np
from audit import exact, rows
from pac import orbit, pack
from selector import select, ORDERS, GAPS
from gn.core import run


class RippleTests(unittest.TestCase):
    def test_packed_history(self):
        for d in (3, 4, 5):
            states, wave = orbit(d)
            trace = run(pack(states, range(59)), 59)
            np.testing.assert_array_equal(
                trace, wave[(np.arange(59)[:, None] + np.arange(59)) % 59]
            )

    def test_delay_is_phase_sensitive(self):
        states, _ = orbit(4)
        for p in (32, 33, 34, 36, 37, 38):
            self.assertEqual(select(pack(states, [p]), 0)[0], int(p > 34))
            self.assertEqual(select(pack(states, [p], 4), 0)[0], int(p <= 34))
            self.assertEqual(select(pack(states, [p], 8), 0)[0], int(p > 34))
            self.assertEqual(select(pack(states, [p]), None)[0], 1)

    def test_matched_reference(self):
        for r in json.loads(Path("ripple_recall.json").read_text()):
            self.assertEqual(len(r["rows"]), 59)
            for x in r["rows"]:
                self.assertEqual(x["clock"], x["native"])
                self.assertEqual(x["blank_clock"], x["blank"])

    def test_records(self):
        trials = json.loads(Path("selector.json").read_text())["trials"]
        self.assertEqual(len(trials), 384)
        for r in trials:
            address = r["address"]
            expected = np.cumsum([5] + GAPS[address]).tolist()
            actual = [
                next(t for j, t in r["events"] if j == i) for i in ORDERS[address]
            ]
            self.assertEqual(actual, expected)
        self.assertEqual(sum(r["controls"]["no_pulse"] for r in trials), 192)
        self.assertEqual(sum(r["controls"]["swapped"] for r in trials), 0)
        data = rows("weak")
        self.assertEqual(len(data), 1888)
        self.assertTrue(all(x["aligned"] == [5, 13, 29, 39] for x in data))
        self.assertTrue(
            all(x[k] != x["aligned"] for x in data for k in ("late", "none", "flat"))
        )
        for arm, count in [
            ("stagger", 382),
            ("stagger_fresh", 382),
            ("stagger_fresh_late", 0),
        ]:
            armrows = [x for x in rows("weak_holdout") if x["arm"] == arm]
            self.assertEqual(len(armrows), 384)
            self.assertEqual(sum(exact(x["events"]) for x in armrows), count)
