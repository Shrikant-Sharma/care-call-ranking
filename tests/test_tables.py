"""Check the built DuckDB tables on either a member sample or the full release."""

import os
import unittest
from pathlib import Path

import duckdb

DB = Path(os.environ.get("CARE_DB", Path(__file__).resolve().parents[1] / "data" / "care.duckdb"))


class TestTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not DB.is_file():
            raise FileNotFoundError(f"Build the monthly tables first or set CARE_DB. Missing {DB}")
        cls.db = duckdb.connect(str(DB), read_only=True)
        cls.addClassCleanup(cls.db.close)
        cls.db.execute("SET threads=2")
        cls.db.execute("SET memory_limit='2GB'")

    def check(self, violations):
        count = self.db.execute(f"SELECT count(*) FROM ({violations})").fetchone()[0]
        self.assertEqual(count, 0, f"{count} violations of {self._testMethodName}")

    def test_populated(self):
        for table in ("raw.lines", "raw.fills", "raw.enrollment", "marts.monthly"):
            self.assertTrue(self.db.execute(f"SELECT 1 FROM {table} LIMIT 1").fetchone(), table)

    def test_one_claim_per_header(self):
        self.check("""
            WITH headers AS (
                SELECT member_id, kind, claim_id, count(*) FILTER (WHERE line_no=1) AS n
                FROM raw.lines GROUP BY member_id, kind, claim_id
            )
            SELECT member_id, kind, claim_id FROM headers
            FULL JOIN clean.claims c USING (member_id, kind, claim_id)
            GROUP BY member_id, kind, claim_id
            HAVING max(n) IS DISTINCT FROM 1 OR count(c.claim_id) <> 1
        """)

    def test_paid_totals_by_kind(self):
        # The header payment repeats on detail lines.
        self.check("""
            WITH source AS (SELECT kind, sum(paid) AS amount FROM raw.lines
                            WHERE line_no=1 GROUP BY kind),
                 claims AS (SELECT kind, sum(paid) AS amount FROM clean.claims GROUP BY kind)
            SELECT kind FROM source FULL JOIN claims USING (kind)
            WHERE source.amount IS DISTINCT FROM claims.amount
        """)

    def test_unique_fills(self):
        self.check("SELECT fill_id FROM raw.fills GROUP BY fill_id HAVING count(*)<>1 OR fill_id IS NULL")

    def test_claim_dates(self):
        self.check("""
            SELECT 1 FROM clean.claims
            WHERE first_day IS NULL OR last_day IS NULL OR first_day > last_day
               OR known_day IS DISTINCT FROM last_day + 45
        """)

    def test_stays_separated(self):
        self.check("""
            SELECT 1 FROM clean.stays
            QUALIFY first_day <= 1 + lag(last_day) OVER (PARTITION BY member_id ORDER BY first_day)
        """)

    def test_stay_endpoints(self):
        self.check("""
            WITH ip AS (SELECT * FROM clean.claims WHERE kind='inpatient')
            SELECT s.member_id, s.first_day, s.last_day FROM clean.stays s
            FULL JOIN ip ON s.member_id=ip.member_id AND ip.first_day >= s.first_day
                        AND ip.last_day <= s.last_day
            GROUP BY s.member_id, s.first_day, s.last_day
            HAVING min(ip.first_day) IS DISTINCT FROM s.first_day
                OR max(ip.last_day) IS DISTINCT FROM s.last_day
        """)

    def test_covered_months_once(self):
        self.check("""
            SELECT member_id, rank_day FROM raw.enrollment e
            FULL JOIN clean.months m USING (member_id, rank_day)
            GROUP BY member_id, rank_day
            HAVING count(e.rank_date)<>1 OR count(m.rank_date)<>1
        """)

    def test_calendar(self):
        self.check("""
            SELECT 1 FROM clean.months WHERE day(rank_date)<>1
               OR rank_day IS DISTINCT FROM rank_date - DATE '1970-01-01'
               OR from_3 IS DISTINCT FROM (rank_date - INTERVAL 3 MONTH)::DATE - DATE '1970-01-01'
               OR from_12 IS DISTINCT FROM (rank_date - INTERVAL 12 MONTH)::DATE - DATE '1970-01-01'
        """)

    def test_continuous_followup(self):
        self.check("""
            SELECT m.member_id, m.rank_day FROM clean.months m
            JOIN raw.enrollment e ON e.member_id=m.member_id
                                 AND e.rank_day BETWEEN m.rank_day AND m.rank_day+89
            GROUP BY m.member_id, m.rank_day
            HAVING bool_and(m.eligible) IS DISTINCT FROM (
                sum(least(e.next_month,m.rank_day+90)-e.rank_day)=90
                AND min(m.rank_date)+89 <= DATE '2023-03-02'
            )
        """)

    def test_exactly_eligible_member_months(self):
        self.check("""
            WITH expected AS (SELECT * FROM clean.months WHERE eligible)
            SELECT member_id, rank_day FROM expected e
            FULL JOIN marts.monthly m USING (member_id, rank_day)
            GROUP BY member_id, rank_day
            HAVING count(e.rank_date)<>1 OR count(m.rank_date)<>1 OR min(e.rank_date)<>min(m.rank_date)
        """)

    def test_no_future_features(self):
        self.check("SELECT 1 FROM marts.monthly WHERE latest_known_day > rank_day")

    def test_three_month_spending_from_raw(self):
        self.check("""
            WITH events AS (
                SELECT member_id, max(last_day) AS service_day, sum(paid) FILTER (WHERE line_no=1)
                    AS paid FROM raw.lines GROUP BY member_id, kind, claim_id
                UNION ALL
                SELECT member_id, fill_day, paid FROM raw.fills
            )
            SELECT m.member_id, m.rank_day FROM marts.monthly m
            JOIN raw.enrollment e USING (member_id, rank_day)
            LEFT JOIN events v ON m.member_id=v.member_id
                              AND v.service_day BETWEEN e.from_3 AND m.rank_day-45
            GROUP BY m.member_id, m.rank_day
            HAVING min(m.spend_3) IS DISTINCT FROM coalesce(sum(v.paid), 0)
        """)

    def test_drug_coverage(self):
        self.check("""
            SELECT 1 FROM marts.drug_days d LEFT JOIN clean.months m USING (member_id, rank_day)
            WHERE m.rank_date IS NULL OR drug IS NULL OR days_3 IS NULL OR days_12 IS NULL
               OR days_3 NOT BETWEEN 0 AND rank_day-from_3
               OR days_12 NOT BETWEEN 1 AND rank_day-from_12 OR days_3>days_12
        """)

    def test_one_row_per_drug(self):
        self.check("""
            SELECT member_id, rank_day, drug FROM marts.drug_days
            GROUP BY member_id, rank_day, drug HAVING count(*)<>1
        """)

    def test_monthly_drug_totals(self):
        self.check("""
            SELECT m.member_id, m.rank_day FROM marts.monthly m
            LEFT JOIN marts.drug_days d USING (member_id, rank_day)
            GROUP BY m.member_id, m.rank_day
            HAVING min(m.drugs_3) IS DISTINCT FROM count(*) FILTER (WHERE d.days_3>0)
                OR min(m.drugs_12) IS DISTINCT FROM count(d.drug)
                OR min(m.drug_days_3) IS DISTINCT FROM coalesce(sum(d.days_3),0)
                OR min(m.drug_days_12) IS DISTINCT FROM coalesce(sum(d.days_12),0)
        """)

    def test_future_stay_starts(self):
        self.check("""
            SELECT m.member_id, m.rank_day FROM marts.monthly m
            LEFT JOIN clean.stays s ON s.member_id=m.member_id
                                   AND s.first_day>=m.rank_day AND s.first_day<m.rank_day+90
            GROUP BY m.member_id, m.rank_day
            HAVING min(m.stay_starts) IS DISTINCT FROM count(s.first_day)
                OR min(m.target) IS DISTINCT FROM (count(s.first_day)>0)
        """)


if __name__ == "__main__":
    unittest.main()
