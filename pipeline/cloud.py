"""Run the same SQL files in a BigQuery sandbox and compare every table with DuckDB.

Needs the three datasets from infra/ and a personal sign-in. See infra/README.md.
    python pipeline/cloud.py YOUR-PROJECT-ID
Only totals are written to results/. To conserve the sandbox allowance, a table
that this version of sql/ already made in the same project is not made again.
"""
import argparse
import hashlib
import json

import duckdb

from get_data import DATA

ROOT = DATA.parent
RAW = ("raw.enrollment", "raw.lines", "raw.fills")
MADE = {
    "01_claims.sql": ("clean.claims", "clean.months"),
    "02_stays.sql": ("clean.episodes", "clean.stays"),
    "03_drugs.sql": ("marts.drug_days",),
    "04_monthly.sql": ("marts.monthly",),
}
WEIGHTS = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)


def whole(name, kind, cloud):
    """One whole number for one value, the same in both databases."""
    if kind == "DATE":
        return (f"EXTRACT(YEAR FROM {name}) * 10000 + EXTRACT(MONTH FROM {name}) * 100"
                f" + EXTRACT(DAY FROM {name})")
    if kind == "BOOLEAN":
        return f"CASE WHEN {name} THEN 1 WHEN NOT {name} THEN 0 END"
    if kind == "VARCHAR":
        digest = f"TO_HEX(MD5({name}))" if cloud else f"md5({name})"
        return f"CAST(CONCAT('0x', SUBSTR({digest}, 1, 8)) AS INT64)"
    if kind.startswith("DECIMAL"):
        return f"CAST({name} * 100 AS INT64)"
    return name


def fingerprint(table, columns, cloud):
    """Count the rows and add up one number per row, made from all its columns."""
    if len(columns) > len(WEIGHTS):
        raise ValueError(f"{table} has more columns than weights")
    row = " + ".join(f"{weight} * COALESCE({whole(name, kind, cloud)}, -7)"
                     for weight, (name, kind) in zip(WEIGHTS, columns))
    # Squaring makes it matter which values stand together in one row.
    return (f"SELECT COUNT(*) AS n, SUM(MOD(r * r, 1000000009)) AS total "
            f"FROM (SELECT MOD({row}, 1000000007) AS r FROM {table}) AS numbers")


def source(project, statement):
    """Names the project and the exact SQL that made a table."""
    return hashlib.sha256(f"{project}\n{statement}".encode()).hexdigest()


def keep(name, exists, made, wanted):
    """True for a table that this SQL made in this project. A table of any other origin stops the run."""
    if exists and made.get(name, {}).get("source") != wanted:
        raise SystemExit(f"{name} already exists, but data/cloud/made.json does not show that this project "
                         "and this version of sql/ made it. Remove the table there and start again.")
    return exists


def load(db, client, bigquery, name, folder):
    """Send one raw table once. An unfinished load leaves no table behind."""
    path = folder / f"{name}.parquet"
    db.execute(f"COPY {name} TO '{path.as_posix()}' (FORMAT parquet, COMPRESSION zstd)")
    settings = bigquery.LoadJobConfig(source_format="PARQUET", write_disposition="WRITE_EMPTY")
    with path.open("rb") as file:
        client.load_table_from_file(file, f"{client.project}.{name}", job_config=settings).result()
    print("Loaded", name, flush=True)


def report(tables, made):
    days = sorted({entry["day"] for entry in made.values()})
    read = sum(entry["bytes"] for entry in made.values()) / 1e6
    seconds = sum(entry["seconds"] for entry in made.values())
    lines = [
        "# The same SQL in BigQuery", "",
        "All people are synthetic. These are totals of the CMS files only.", "",
        f"The files in [sql/](../sql) ran unchanged in a BigQuery sandbox, a Google Cloud project "
        f"without billing ({' and '.join(days)}). [Terraform](../infra/main.tf) had made its datasets. "
        f"The {len(made)} statements read {read:,.0f} MB and took {seconds:,.0f} seconds in all. "
        "**Row counts and checksums matched DuckDB for every table.**", "",
        "| Table | Rows in DuckDB | Rows in BigQuery | All columns |",
        "| --- | ---: | ---: | --- |",
        *(f"| {name} | {here:,} | {there:,} | same checksum |" for name, here, there in tables), "",
        "For the checksum, every value becomes a whole number. The numbers of a row are weighed by "
        "column, added and squared, and all rows are added up. Different tables can have the same "
        "checksum, so this check cannot prove that every row matches.", "",
        "The models, the lists and the page run on a laptop. Sandbox tables vanish after 60 days, so "
        "this page is the record of the run. [The script](../pipeline/cloud.py) stops without writing "
        "it if a row count or checksum differs.",
    ]
    return "\n".join(lines) + "\n"


def run(project):
    from google.api_core.exceptions import NotFound
    from google.cloud import bigquery

    client = bigquery.Client(project=project, location="US")

    def present(name):
        try:
            return client.get_table(f"{project}.{name}")
        except NotFound:
            return None

    folder = DATA / "cloud"
    folder.mkdir(exist_ok=True)
    notes = folder / "made.json"
    made = json.loads(notes.read_text(encoding="utf-8")) if notes.exists() else {}
    tables = []
    with duckdb.connect(str(DATA / "care.duckdb"), read_only=True) as db:
        for name in RAW:
            if not present(name):
                load(db, client, bigquery, name, folder)
        for script, names in MADE.items():
            text = (ROOT / "sql" / script).read_text(encoding="utf-8")
            for name, statement in zip(names, duckdb.extract_statements(text), strict=True):
                wanted = source(project, statement.query)
                if keep(name, bool(present(name)), made, wanted):
                    continue
                job = client.query(statement.query)
                job.result()
                made[name] = dict(source=wanted, day=f"{job.ended:%Y-%m-%d}", bytes=job.total_bytes_processed,
                                  seconds=(job.ended - job.started).total_seconds())
                notes.write_text(json.dumps(made, indent=1), encoding="utf-8")
                print("Made", name, flush=True)
        for name in (*RAW, *(name for names in MADE.values() for name in names)):
            columns = [(row[0], row[1]) for row in db.execute(f"DESCRIBE {name}").fetchall()]
            here = db.execute(fingerprint(name, columns, cloud=False)).fetchone()
            there = next(iter(client.query(fingerprint(name, columns, cloud=True)).result())).values()
            if [int(x) for x in here] != [int(x) for x in there]:
                raise SystemExit(f"{name} differs: DuckDB {here}, BigQuery {tuple(there)}")
            tables.append((name, int(here[0]), int(there[0])))
            print("Same in both:", name, f"{int(here[0]):,} rows", flush=True)
    (ROOT / "results" / "bigquery.md").write_text(report(tables, made), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", help="ID of the Google Cloud project with the sandbox")
    run(parser.parse_args().project)
