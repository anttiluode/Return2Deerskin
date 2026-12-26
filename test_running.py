import unittest
import numpy as np
from audit import rows, exact
from skin import episode
from inhibit import hold
from recall import segment


class RecallTests(unittest.TestCase):
    def test_round9_identical(self):
        old = {(x["seed"], x["offset"]): x["intact"] for x in rows("phase")}
        new = {
            (x["seed"], x["offset"]): x["immediate"]
            for x in rows("running")
            if x["recovery"] == 40
        }
        self.assertEqual(len(old), 1888)
        self.assertEqual(old, new)

    def test_hold_preserves_time(self):
        w = episode(0, tutor=[0, 8, 24, 34], ticks=44)[0]
        state = []
        episode(0, weights=w, cue=None, phase=1000, ticks=180, save=state)
        before = state[1].age.copy()
        after, info = hold(0, state, w * 0, 4.0)
        self.assertEqual(after[0].t, 220)
        self.assertEqual(after[1].recovery, 40)
        self.assertEqual(info["damp"], 4)
        self.assertTrue(np.array_equal(before, state[1].age))
        end, events = segment(0, after, w, 65, 0)
        self.assertEqual(end[0].t, 285)
        self.assertTrue(exact(events))
        self.assertFalse(exact(segment(0, after, w * 0, 65, 0)[1]))

    def test_records(self):
        data = rows("inhibit")
        pairs = [x for x in data if x["arm"] == "paired"]
        self.assertEqual(len(set((x["seed"], x["offset"]) for x in pairs)), 1888)
        self.assertTrue(all(exact(x["events"]) and not exact(x["zero"]) for x in pairs))
        for name, arm in [("inhibit", "hold"), ("repeated", "gated")]:
            armrows = [x for x in rows(name) if x["arm"] == arm]
            self.assertEqual(len(armrows), 384)
            self.assertTrue(all(exact(x["events"]) for x in armrows))

    def test_extra_beat_is_failure(self):
        self.assertFalse(exact([(2, 1), (0, 5), (1, 13), (2, 29), (3, 39)]))
