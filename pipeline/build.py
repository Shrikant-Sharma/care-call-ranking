"""Load complete CMS files (or complete histories for a small member sample)."""
import argparse
import tempfile
from pathlib import Path
from time import monotonic

import duckdb

from get_data import DATA, EXPECTED, LINES, check_counts

ROOT = DATA.parent
CSV = "read_csv(?, delim='|', header=true, quote='', all_varchar=true)"
EPOCH = "DATE '1970-01-01'"


def day(column):
    # Integer days let the same window arithmetic run in DuckDB and GoogleSQL.
    return f"(strptime({column}, '%d-%b-%Y')::date - {EPOCH})"


def load(db, sample):
    # Only this input adapter knows the CMS text formats or uses DuckDB syntax.
    sources = [str(DATA / f"beneficiary_{y}.csv") for y in range(2015, 2026)]
    db.execute(f"CREATE TEMP TABLE annual AS SELECT * FROM {CSV}", [sources])
    limit = "LIMIT 200" if sample else ""
    db.execute(f"""
        CREATE TEMP TABLE members AS
        SELECT DISTINCT BENE_ID FROM annual ORDER BY hash(BENE_ID), BENE_ID {limit}
    """)
    months = ", ".join(f"MDCR_ENTLMT_BUYIN_IND_{i:02}" for i in range(1, 13))
    db.execute(f"""
        CREATE TABLE raw.enrollment AS
        WITH expanded AS (
            SELECT BENE_ID::BIGINT AS member_id,
                make_date(BENE_ENROLLMT_REF_YR::INT, right(field, 2)::INT, 1) AS rank_date,
                {day("COVSTART")} AS start_day
            FROM annual UNPIVOT (indicator FOR field IN ({months}))
            SEMI JOIN members USING (BENE_ID)
            WHERE indicator IN ('1','3','A','C')
        )
        SELECT member_id, rank_date, rank_date - {EPOCH} AS rank_day,
            (rank_date - INTERVAL 3 MONTH)::DATE - {EPOCH} AS from_3,
            (rank_date - INTERVAL 12 MONTH)::DATE - {EPOCH} AS from_12,
            (rank_date + INTERVAL 1 MONTH)::DATE - {EPOCH} AS next_month
        FROM expanded WHERE rank_date - {EPOCH} >= start_day
    """)
    db.execute("DROP TABLE annual")
    db.execute(f"""
        CREATE TABLE raw.fills AS
        SELECT BENE_ID::BIGINT AS member_id, PDE_ID::BIGINT AS fill_id,
            {day("SRVC_DT")} AS fill_day, PROD_SRVC_ID AS drug,
            DAYS_SUPLY_NUM::INT AS supply, CVRD_D_PLAN_PD_AMT::DECIMAL(16,2) AS paid
        FROM {CSV} SEMI JOIN members USING (BENE_ID)
    """, [str(DATA / "pde.csv")])
    for i, kind in enumerate(LINES):
        professional = kind in ("carrier", "dme")
        number = "LINE_NUM" if professional else "CLM_LINE_NUM"
        # Equipment alone does not establish an emergency encounter.
        ed = {"carrier": "LINE_PLACE_OF_SRVC_CD = '23'",
              "outpatient": "REV_CNTR LIKE '045%' OR REV_CNTR = '0981'",
              "inpatient": "REV_CNTR LIKE '045%' OR REV_CNTR = '0981'"}.get(kind, "FALSE")
        dx = ["PRNCPAL_DGNS_CD"] + [
            f"ICD_DGNS_CD{n}" for n in range(1, 13 if professional else 26)
        ]
        insert = "INSERT INTO raw.lines" if i else "CREATE TABLE raw.lines AS"
        db.execute(f"""
            {insert}
            SELECT BENE_ID::BIGINT AS member_id, '{kind}' AS kind,
                CLM_ID::BIGINT AS claim_id, {number}::INT AS line_no,
                {day("CLM_FROM_DT")} AS first_day, {day("CLM_THRU_DT")} AS last_day,
                CLM_PMT_AMT::DECIMAL(16,2) AS paid,
                CASE WHEN {ed} THEN 1 ELSE 0 END AS emergency,
                concat_ws('|', '', {", ".join(dx)}) AS dx
            FROM {CSV} SEMI JOIN members USING (BENE_ID)
        """, [str(DATA / f"{kind}.csv")])
    if not sample:
        counts = dict(db.execute("SELECT kind, count(*) FROM raw.lines GROUP BY kind").fetchall())
        counts["pde"] = db.execute("SELECT count(*) FROM raw.fills").fetchone()[0]
        if counts != {name: EXPECTED[name] for name in [*LINES, "pde"]}:
            raise ValueError("Source rows were lost while linking member identifiers")


def report(db):
    def number(sql):
        return f"{db.execute(sql).fetchone()[0]:,}"

    months = " FROM clean.months"
    return f"""# Coverage and follow-up

All people are synthetic. These counts describe the downloaded CMS files only.

| Measure | Count | Limit |
| --- | ---: | --- |
| Medical lines | {number("SELECT count(*) FROM raw.lines")} | Payments repeat across lines. |
| Claims | {number("SELECT count(*) FROM clean.claims")} | Each header contributes once. |
| Prescription fills | {number("SELECT count(*) FROM raw.fills")} | Fills are visible only under Part D. |
| Hospital stays | {number("SELECT count(*) FROM clean.stays")} | Includes all observed starts, even outside scoring months. |
| Covered firsts of months | {number("SELECT count(*)" + months)} | Requires Part A on the ranking day. |
| Excluded for short follow-up | {number("SELECT count(*)" + months + " WHERE NOT eligible")} | Includes the end of inpatient observation on March 2, 2023. |
| Of those, also missing continuous cover | {number("SELECT count(*)" + months + " WHERE cover_end < rank_day + 90")} | A subset of the exclusions above. |
| Eligible member-months | {number("SELECT count(*) FROM marts.monthly")} | Needs 90 observable days from the ranking date. |
| Distinct eligible members | {number("SELECT count(DISTINCT member_id) FROM marts.monthly")} | Members can appear in many months. |
| Months with a stay start | {number("SELECT sum(target) FROM marts.monthly")} | Consecutive prediction windows overlap. |
"""


def build(sample):
    check_counts()
    started = monotonic()
    path = DATA / ("sample.duckdb" if sample else "care.duckdb")
    # Only replace a previous good build once every query has succeeded.
    with tempfile.TemporaryDirectory(dir=DATA) as tmp:
        fresh = Path(tmp) / path.name
        with duckdb.connect(str(fresh)) as db:
            db.execute("SET threads=3; SET memory_limit='2GB'; SET preserve_insertion_order=false")
            for schema in ("raw", "clean", "marts"):
                db.execute(f"CREATE SCHEMA {schema}")
            load(db, sample)
            for script in sorted((ROOT / "sql").glob("*.sql")):
                print(f"{monotonic()-started:.1f}s  {script.name}", flush=True)
                db.execute(script.read_text(encoding="utf-8"))
            if not sample:
                summary = report(db)
        fresh.replace(path)
    if not sample:
        (ROOT / "results" / "coverage.md").write_text(summary, encoding="utf-8")
    print(path, f"built in {monotonic()-started:.1f}s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", action="store_true", help="Use 200 members for a local check")
    build(parser.parse_args().sample)
