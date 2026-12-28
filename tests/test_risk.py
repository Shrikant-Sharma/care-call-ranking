"""Check temporal separation and the distinction between lists and calls."""
import sys
import unittest
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from evaluate import replay
from risk import check_timing, features, FEATURES, split


class TestRisk(unittest.TestCase):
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
