"""Invent tiny timelines to exercise cutoffs that aggregates can miss."""
import unittest
from pathlib import Path

import duckdb


class TestBoundaries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db = cls.db = duckdb.connect()
        cls.addClassCleanup(db.close)
        db.execute("""
            CREATE SCHEMA raw;
            CREATE SCHEMA clean;
            CREATE SCHEMA marts;
            CREATE TABLE raw.enrollment AS
            SELECT member_id, d::date AS rank_date, d::date - DATE '1970-01-01' AS rank_day,
              (d - INTERVAL 3 MONTH)::date - DATE '1970-01-01' AS from_3,
              (d - INTERVAL 1 YEAR)::date - DATE '1970-01-01' AS from_12,
              (d + INTERVAL 1 MONTH)::date - DATE '1970-01-01' AS next_month
            FROM range(1, 5) ids(member_id),
                 range(DATE '2020-01-01', DATE '2020-05-01', INTERVAL 1 MONTH) dates(d)
            WHERE NOT (member_id=4 AND month(d)=2);
            CREATE TEMP VIEW origin AS SELECT min(rank_day) AS t FROM raw.enrollment;
            CREATE TABLE raw.lines AS
            SELECT member_id, 'inpatient' AS kind, claim_id, 1 AS line_no,
                   t + lo AS first_day, t + hi AS last_day,
                   10 AS paid, 0 AS emergency, '|I10' AS dx
            FROM origin, (VALUES (1,1,-80,-75), (1,2,-54,-45), (1,3,-75,-44),
                 (1,4,0,1), (1,5,89,89), (2,6,90,90),
                 (3,7,-90,-70), (3,8,-85,-84), (3,9,-69,-60)) v(member_id,claim_id,lo,hi);
            CREATE TABLE raw.fills AS
            SELECT 1 AS member_id, id AS fill_id, t + offset_day AS fill_day,
                   'X' AS drug, supply, 1 AS paid
            FROM origin, (VALUES (1,-100,40), (2,-70,40), (3,-44,44)) v(id,offset_day,supply);
        """)
        for script in sorted((Path(__file__).resolve().parents[1] / "sql").glob("*.sql")):
            db.execute(script.read_text(encoding="utf-8"))

    def january(self, member, columns):
        return self.db.execute(f"""
            SELECT {columns} FROM marts.monthly
            WHERE member_id=? AND rank_date=DATE '2020-01-01'
        """, [member]).fetchone()

    def test_unknown_bridge_does_not_merge_known_stays(self):
        self.assertEqual(self.january(1, "stays_3, recency_3, spend_3, conditions_3"),
                         (2, 45, 21, 1))

    def test_overlapping_supply_clipped_to_window(self):
        self.assertEqual(self.january(1, "drug_days_3, drug_days_12, drugs_3"), (62, 70, 1))

    def test_adjacent_after_nested_claim(self):
        self.assertEqual(self.january(3, "stays_3, recency_3"), (1, 60))

    def test_inclusive_start_exclusive_end(self):
        self.assertEqual(self.january(1, "stay_starts, target"), (2, 1))
        self.assertEqual(self.january(2, "stay_starts, target"), (0, 0))

    def test_interrupted_cover(self):
        self.assertIsNone(self.january(4, "target"))
