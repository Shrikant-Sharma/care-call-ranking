"""Check list replay, inverse probability weighting and the annual bound."""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from lists import calendar, select, estimate_effect, oracle
from simulate import Trial


class TestLists(unittest.TestCase):
    def test_calendar_and_wait(self):
        rows = pd.DataFrame(dict(member_id=np.tile([10, 15, 20, 25], 5),
                                 rank_day=np.repeat([0, 30, 59, 89, 90], 4)))
        days, panel = calendar(rows)
        chosen = select(days, panel, np.tile([4, 3, 2, 1], 5), capacity=1)
        self.assertEqual(chosen.tolist(), [0, 5, 10, 15, 16])
        self.assertEqual(rows.iloc[chosen].groupby("rank_day").size().tolist(), [1]*5)
        with self.assertRaises(ValueError):
            select(days, panel, np.ones(len(rows)), capacity=2)

    def test_estimate_averages_to_truth_with_wrong_models(self):
        # Eight equally likely draws. One control sees three starts, one
        # offer sees one, and six do not observe this policy row at all.
        models = np.array([[[7.0]], [[4.0]]])
        effects = []
        for draw in range(8):
            rows = np.arange(int(draw < 2))
            trial = Trial(rows, np.full(len(rows), draw == 1), np.zeros(len(rows), bool),
                          np.full((len(rows), 1), 3 if draw == 0 else 1))
            effects.append(estimate_effect(trial, models)[0, 0])
        self.assertLess(min(effects), 0)
        self.assertAlmostEqual(np.mean(effects), 2)
        np.testing.assert_array_equal(models.ravel(), [7., 4.])

    def test_oracle_saves_the_best_member_for_later(self):
        # Calling member 1 immediately earns five, but blocks the later ten.
        rows = pd.DataFrame(dict(member_id=[1, 2, 1, 2], rank_day=[0, 0, 31, 31]))
        value = np.array([[5, 0], [4, 0], [10, 0], [0, 0]], dtype=float)
        best = oracle(rows, value, capacity=1)
        np.testing.assert_allclose(best, [7000, 0])

    def test_oracle_allows_exactly_ninety_days(self):
        rows = pd.DataFrame(dict(member_id=[1, 1], rank_day=[0, 90]))
        np.testing.assert_allclose(oracle(rows, np.array([[1.], [2.]]), capacity=1), [1500])
