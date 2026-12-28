"""Check temporal separation and the distinction between lists and calls."""
import sys
import unittest
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from evaluate import assess, lottery, replay
from risk import check_timing, features, FEATURES, rankings, split
from settings import LOT_DRAWS, LOT_SEED


class TestRisk(unittest.TestCase):
    def test_stay_ties_visits_and_random_probabilities(self):
        rows = pd.DataFrame({key: np.zeros(4) for key in FEATURES})
        rows["target"] = [0, 1, 0, 0]
        rows["stays_12"] = [1, 1, 0, 1]
        rows["spend_12"] = [10, 20, 5000, 10]
        rows["visits_12"] = [4, 3, 1, 2]
        scores = rankings(rows, rows, {})
        stay = scores["Stay count"][0]
        panel = np.arange(4).reshape(1, 4)
        calls, top, wide = replay(panel, [0], stay, batch=1, shortlist=3)
        self.assertEqual(calls.tolist(), [1])
        self.assertEqual(top.tolist(), [1])
        self.assertEqual(wide.tolist(), [1, 0, 3])
        self.assertEqual(stay[0], stay[3])
        self.assertEqual(scores["Visits"][0].tolist(), [4, 3, 1, 2])
        self.assertIsNone(scores["By lot"][0])
        np.testing.assert_allclose(scores["By lot"][1], .25)

    def test_lottery_averages_independent_rankings(self):
        panel = np.arange(120).reshape(1, 120)
        target = np.arange(120) % 3 == 0
        p = np.full(120, .25)
        self.assertEqual(LOT_DRAWS, 200)
        result = lottery(panel, [0], p, target, target, 40, np.random.default_rng(LOT_SEED), LOT_DRAWS)
        rng = np.random.default_rng(LOT_SEED)
        trials = [assess(panel, [0], rng.random(120), p, target, target, 40) for _ in range(LOT_DRAWS)]
        for key in ("hits", "ap", "precision", "capture", "top_recall", "wide_recall"):
            self.assertAlmostEqual(result[key], np.mean([trial[key] for trial in trials]))

    def test_whole_members_in_separate_years(self):
        rows = pd.DataFrame({
            "member_id": np.repeat(np.arange(50), 4),
            "rank_date": pd.to_datetime(["2019-01-01", "2020-01-01", "2021-01-01", "2022-01-01"] * 50)
        })
        train, valid, test = split(rows)
        groups = [set(part.member_id) for part in (train, valid, test)]
        self.assertEqual([len(group) for group in groups], [30, 10, 10])
        self.assertEqual(len(set.union(*groups)), 50)
        self.assertEqual(set(train.rank_date.dt.year), {2019, 2020})
        self.assertEqual(set(valid.rank_date.dt.year), {2021})
        self.assertEqual(set(test.rank_date.dt.year), {2022})

    def test_late_claim_blocks_next_split(self):
        with duckdb.connect() as db:
            db.execute("CREATE SCHEMA clean")
            db.execute("""CREATE TABLE clean.claims AS
                          SELECT 'inpatient' AS kind, 89 AS first_day, 150 AS known_day""")
            with self.assertRaises(ValueError):
                check_timing(db, 0, 145)
            check_timing(db, 0, 151)

    def test_only_history_enters_model(self):
        rows = pd.DataFrame({name: [0] for name in FEATURES})
        rows["target"], rows["stay_starts"], rows["member_id"] = 1, 4, 42
        x = features(rows)
        self.assertEqual(x.shape, (1, 16))
        self.assertTrue(np.all(x == 0))

    def test_cooldown_and_shortlists(self):
        panel = np.arange(20).reshape(5, 4)
        scores = np.tile([4, 3, 2, 1], 5)
        calls, top, wide = replay(panel, [0, 30, 59, 89, 90], scores, batch=1, shortlist=2)
        self.assertEqual(calls.tolist(), [0, 5, 10, 15, 16])
        self.assertEqual(top.tolist(), [0, 4, 8, 12, 16])
        self.assertEqual(wide.tolist(), [0, 1, 4, 5, 8, 9, 12, 13, 16, 17])

    def test_missing_month_and_ties(self):
        panel = np.array([[-1, 0, 1], [2, 3, 4]])
        calls, _, _ = replay(panel, [0, 31], np.ones(5), batch=1)
        self.assertEqual(calls.tolist(), [0, 2])

    def test_bootstrap_clones_keep_separate_call_histories(self):
        panel = np.array([[0, 0], [1, 1]])
        calls, _, _ = replay(panel, [0, 31], np.ones(2), batch=1)
        self.assertEqual(calls.tolist(), [0, 1])
