"""Check the arithmetic of the monthly draw against repeated draws of invented people."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from draw import one_year, years_needed


class TestDraw(unittest.TestCase):
    def test_twice_the_effect_needs_a_quarter_of_the_time(self):
        self.assertAlmostEqual(years_needed(1, 1), 7.849, places=3)
        self.assertAlmostEqual(years_needed(2, 1), years_needed(1, 1) / 4)

    def test_effect_and_error_match_repeated_draws(self):
        rng = np.random.default_rng(5)
        people = 3_000
        starts, reach, gain = rng.poisson(0.5, people), rng.uniform(0.2, 0.8, people), rng.uniform(0, 0.7, people)
        effect, error = one_year(starts, reach, gain, left_out=200, called=600)
        left_out = starts[rng.integers(people, size=(4_000, 200))].mean(axis=1)
        called = rng.integers(people, size=(4_000, 600))
        answered = rng.random(called.shape) < reach[called]
        removed = np.where(answered, rng.binomial(starts[called], gain[called]), 0)
        found = left_out - (starts[called] - removed).mean(axis=1)
        self.assertAlmostEqual(found.mean(), effect, delta=4 * error / np.sqrt(len(found)))
        self.assertAlmostEqual(found.std() / error, 1, delta=0.05)


if __name__ == "__main__":
    unittest.main()
