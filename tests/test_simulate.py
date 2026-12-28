"""Invented histories only. No outcome truth is an input to the learners."""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import settings as cfg
from simulate import Lottery, fit, fit_counts, general_inputs, streams
from risk import FEATURES, features


def histories():
    people, months = 83, 24
    ids = np.repeat(np.arange(people), months)
    dates = np.tile(pd.date_range("2019-01-01", periods=months, freq="MS"), people)
    return pd.DataFrame(dict(member_id=ids, rank_date=dates, stay_starts=ids % 5,
                             visits_12=ids % 8, drugs_12=ids % 3, gap=ids % 2 == 0,
                             ed_12=ids % 3, stays_12=ids % 4, stays_3=ids % 2,
                             spend_12=ids * 100))


class TestLottery(unittest.TestCase):
    def setUp(self):
        self.rows = histories()
        self.lottery = Lottery(self.rows)
        self.trial = self.lottery.draw(streams(0)["train"])

    def test_both_arms_respect_wait_and_monthly_balance(self):
        trial = self.trial
        sampled = self.rows.iloc[trial.rows].assign(offer=trial.offered)
        days = sampled.groupby("member_id").rank_date.diff().dt.days.dropna()
        self.assertGreaterEqual(days.min(), cfg.WAIT_DAYS)
        by_month = sampled.groupby("rank_date").offer
        self.assertTrue(((2 * by_month.sum() - by_month.size()).abs() <= 1).all())
        self.assertFalse((trial.answered & ~trial.offered).any())

    def test_only_existing_stays_disappear(self):
        t = self.trial
        original = self.rows.stay_starts.to_numpy()[t.rows]
        self.assertTrue(((t.observed >= 0) & (t.observed <= original[:, None])).all())
        self.assertTrue((t.observed[~t.answered] == original[~t.answered, None]).all())
        np.testing.assert_array_equal(t.observed[:, 2], original)
        prior = self.rows.stays_12.to_numpy()[t.rows] > 0
        np.testing.assert_array_equal(t.observed[prior, 3], original[prior])

    def test_reach_gates_all_deletions(self):
        self.lottery.reach[:] = 1
        self.lottery.gain[:] = 1
        t = self.lottery.draw(streams(1)["train"])
        np.testing.assert_array_equal(t.answered, t.offered)
        self.assertTrue((t.observed[t.offered] == 0).all())
        self.lottery.reach[:] = 0
        t = self.lottery.draw(streams(1)["train"])
        self.assertTrue((t.observed == self.lottery.starts[t.rows, None]).all())

    def test_history_only_and_no_reach_labels_for_controls(self):
        x = cfg.design(self.rows)
        other = cfg.design(self.rows.assign(stay_starts=999))
        a = fit(x, x, self.trial)
        self.trial.answered[~self.trial.offered] = True
        b = fit(x, other, self.trial)
        for left, right in zip(a, b):
            np.testing.assert_allclose(left, right)
        self.assertTrue(((a[0] >= 0) & (a[0] <= 1)).all())
        np.testing.assert_allclose(a[3], (a[1] + a[2]) / 2)

    def test_world_formulas(self):
        x = self.rows.iloc[:4].copy()
        x["gap"], x["stays_12"] = [False, True, False, True], [0, 0, 1, 1]
        gain = cfg.gains(x)
        self.assertGreater(gain["A"][2], gain["A"][0])
        self.assertGreater(gain["B"][1], gain["B"][0])
        self.assertEqual(gain["B"][1], gain["B"][3])
        self.assertTrue((gain["C"] == 0).all())
        self.assertTrue((gain["D"][2:] == 0).all())
        self.assertEqual(gain["D"].argmax(), 1)

    def test_general_learners_have_only_risk_inputs(self):
        rows = self.rows.copy()
        for name in set(FEATURES) - set(rows.columns):
            rows[name] = np.arange(len(rows)) % 7
        design = general_inputs(rows)
        restricted = general_inputs(rows[FEATURES])
        changed = general_inputs(rows.assign(gap=~rows.gap, stay_starts=999))
        for x, y, z in zip(design, restricted, changed):
            np.testing.assert_array_equal(x, y)
            np.testing.assert_array_equal(x, z)
        cells, single = design
        np.testing.assert_array_equal(cells, cfg.design(rows)[0] // 2)
        self.assertEqual(single.shape[1], 17)
        np.testing.assert_array_equal(single[:, 1:], features(rows))
        original = fit_counts(design, design, self.trial)
        for a, b in zip(original, fit_counts(changed, changed, self.trial)):
            np.testing.assert_array_equal(a, b)
