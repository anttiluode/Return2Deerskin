import json
import unittest
import numpy as np
from round9 import run, ring
from skin import Skin


class RoundNine(unittest.TestCase):
    def test_one_tick_delay(self):
        sheet = Skin(0)
        sheet.open[:] = True
        beats = np.array([True, True, False, False])
        sheet.advance(beats, ring())
        for tick in range(1, 7):
            f = sheet.advance(beats & False, ring())
            self.assertEqual(bool(f[0, 12, 17]), tick == 5)
            self.assertEqual(bool(f[1, 12, 17]), tick == 6)

    def test_interventions(self):
        r = run(0)
        self.assertEqual(r["ring"], [5, 13, 28, 38])
        self.assertEqual(r["short_ring"], r["short"])
        self.assertEqual(r["clear4"], r["short"])
        self.assertEqual(r["half"], [5, 11, 21, 28])
        self.assertEqual(r["competitive_suffix"], [5, 21, 31])
        self.assertNotEqual(r["equal_suffix"], [5, 21, 31])
        for a, b in zip(r["order"], r["order"][1:]):
            self.assertGreater(r["competitive_mass"][b][a], 0.5)

    def test_phase_pairs(self):
        with open("phase.jsonl") as stream:
            rows = list(map(json.loads, stream))
        self.assertEqual(len(rows), 32 * 59)
        self.assertEqual(len({(r["seed"], r["offset"]) for r in rows}), 32 * 59)
        for r in rows:
            for k in ("intact", "zero", "cleared"):
                times = [
                    next((t for j, t in r[k + "_all"] if i == j), None)
                    for i in range(4)
                ]
                self.assertEqual(times, r[k])

    def test_clocks(self):
        with open("rates.jsonl") as stream:
            rows = list(map(json.loads, stream))
        self.assertEqual(len(rows), 192)
        for r in rows:
            expected = [5]
            for gap in (8, 16, 10):
                steps = ((gap - 5) * r["p"] + r["initial"]) // r["q"]
                expected.append(expected[-1] + 5 + steps)
            self.assertEqual(r["beats"], expected)
