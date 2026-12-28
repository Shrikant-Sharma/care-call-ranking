"""Make every table and result again, then run the tests.

    python run_all.py            all members, all results
    python run_all.py --sample   200 members, tables and tests only

Both need no account. Only results/bigquery.md comes from pipeline/cloud.py,
which asks for a Google Cloud project.
"""
import os
import subprocess
import sys
from pathlib import Path
from time import monotonic

ROOT = Path(__file__).resolve().parent
sample = sys.argv[1:] == ["--sample"]
if sys.argv[1:] and not sample:
    raise SystemExit(__doc__)

steps = [["pipeline/get_data.py"], ["pipeline/build.py"]]
if sample:
    steps[1].append("--sample")
    os.environ["CARE_DB"] = str(ROOT / "data" / "sample.duckdb")
else:
    os.environ.pop("CARE_DB", None)
    steps += [["pipeline/risk.py"], ["pipeline/lists.py"], ["pipeline/draw.py"], ["pipeline/page_data.py"]]
steps.append(["-m", "unittest", "discover", "-s", "tests"])

for step in steps:
    started = monotonic()
    print("\n>", *step, flush=True)
    subprocess.run([sys.executable, *step], cwd=ROOT, check=True)
    print(f"  {monotonic() - started:.0f} seconds", flush=True)
