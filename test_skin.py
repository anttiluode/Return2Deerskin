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


    def test_continuation(self):
        # Split during a two-tick stimulus, preserving the pending tick.
        w = episode(0, tutor=[0, 8, 24, 34])[0]
        state = []
        first = episode(0, weights=w, ticks=9, save=state)[1]
        rest = episode(0, weights=w, cue=None, resume=state, ticks=116)[1]
        whole = episode(0, weights=w, ticks=125)[1]
        self.assertEqual(first + [(i,t+9,d) for i,t,d in rest], whole)
        self.assertEqual(rest, episode(0, weights=w, cue=None, resume=state, ticks=116)[1])

    def test_spontaneous(self):
        from controls import metrics
        events = [(1,1,False)] + [(i,5+8*i,False) for i in range(4)]
        self.assertEqual(metrics(events, [8]*3, None),
                         dict(order=False, exact=False, anywhere=True, linked=False))
