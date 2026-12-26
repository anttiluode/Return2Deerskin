import unittest
import numpy as np
from skin import Skin, episode, score


class Tests(unittest.TestCase):
    def test_local(self):
        s = Skin(0)
        s.open[:] = True
        src = np.array([True, False, False, False])
        self.assertEqual(s.advance(src).sum(), 1)
        for t in range(1, 13):
            wave = s.advance(src & False)
            self.assertEqual(wave.sum(), 4*t)
            self.assertFalse(wave[1:].any())
        self.assertFalse(s.advance(src & False)[0, 0, 12])

    def test_mixed(self):
        w, _, _ = episode(0, tutor=[0, 8, 24, 34])
        for options, expected in [({}, [8, 16, 10]), (dict(cut=True), None),
                                  (dict(slow=True), None)]:
            self.assertEqual(score(episode(0, weights=w, **options)[1]), expected)

    def test_speed(self):
        w = episode(0, tutor=[0, 8, 16, 24])[0]
        self.assertEqual(score(episode(0, weights=w, slow=True)[1]), [11]*3)

    def test_source(self):
        w, _, _ = episode(0, tutor=[0, 5, 10, 15])
        self.assertEqual(score(episode(0, weights=w, cut=True)[1]), [5]*3)

