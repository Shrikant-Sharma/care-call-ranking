"""Check the comparison with BigQuery without a cloud account."""
import sys
import unittest
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from cloud import MADE, ROOT, fingerprint, keep, source, whole

TABLE = """CREATE TABLE t AS SELECT * FROM (VALUES
    (-101::BIGINT, DATE '2022-01-01', 12.50::DECIMAL(16,2), 'carrier', true, 3),
    (-102::BIGINT, DATE '2022-02-01', 0.00::DECIMAL(16,2), 'hospice', false, NULL)
) AS v(member_id, rank_date, paid, kind, eligible, recency)"""


class TestCloud(unittest.TestCase):
    def total(self, change=None):
        with duckdb.connect() as db:
            db.execute(TABLE)
            if change:
                db.execute(change)
            columns = [row[:2] for row in db.execute("DESCRIBE t").fetchall()]
            return db.execute(fingerprint("t", columns, cloud=False)).fetchone()

    def test_any_changed_value_is_noticed(self):
        for change in ("member_id = member_id - 1", "rank_date = rank_date + 1", "paid = paid + 0.01",
                       "kind = 'outpatient'", "eligible = NOT eligible", "recency = 0"):
            with self.subTest(change=change):
                self.assertNotEqual(self.total(), self.total(f"UPDATE t SET {change} WHERE kind = 'hospice'"))

    def test_values_moved_between_rows_are_noticed(self):
        swapped = "UPDATE t SET paid = CASE WHEN kind = 'carrier' THEN 0 ELSE 12.50 END"
        self.assertNotEqual(self.total(), self.total(swapped))

    def test_order_of_rows_does_not_matter(self):
        self.assertEqual(self.total(), self.total("CREATE OR REPLACE TABLE t AS SELECT * FROM t ORDER BY paid"))

    def test_both_databases_hash_text_alike(self):
        # GoogleSQL returns bytes from MD5 and needs TO_HEX. DuckDB returns the same hex text.
        self.assertEqual(whole("kind", "VARCHAR", True).replace("TO_HEX(MD5(kind))", "md5(kind)"),
                         whole("kind", "VARCHAR", False))

    def test_a_table_of_unknown_origin_stops_the_run(self):
        ours = source("project-a", "CREATE TABLE t AS SELECT 1")
        made = {"t": {"source": ours}}
        self.assertTrue(keep("t", True, made, ours))
        self.assertFalse(keep("t", False, made, ours))
        self.assertFalse(keep("t", False, {}, ours))
        for other in (source("project-b", "CREATE TABLE t AS SELECT 1"), source("project-a", "CREATE TABLE t AS SELECT 2")):
            with self.assertRaises(SystemExit):
                keep("t", True, made, other)
        with self.assertRaises(SystemExit):
            keep("t", True, {}, ours)

    def test_each_sql_file_makes_the_tables_compared(self):
        self.assertEqual(list(MADE), sorted(path.name for path in (ROOT / "sql").glob("*.sql")))
        for script, names in MADE.items():
            statements = duckdb.extract_statements((ROOT / "sql" / script).read_text(encoding="utf-8"))
            self.assertEqual(len(statements), len(names))
            for statement, name in zip(statements, names):
                self.assertIn(f"CREATE TABLE {name} AS", statement.query)


if __name__ == "__main__":
    unittest.main()
