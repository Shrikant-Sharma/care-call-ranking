"""Fetch the CMS synthetic RIF release, keeping all source files out of Git."""
import shutil
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

DATA = Path(__file__).resolve().parents[1] / "data"
BASE = "https://data.cms.gov/sites/default/files/2023-04/"
SOURCES = {
    "beneficiary.zip": "250e6ca0-3515-4767-957c-5528bfcee75c/All%20Beneficiary%20Years.zip",
    "claims.zip": "f67c2406-4413-4ace-817d-b170cbdd0a3e/All%20FFS%20Claims.zip",
    "pde.csv": "a3969dcf-0799-49fe-8380-9eef788d5ac4/pde.csv",
}
LINES = {
    "carrier": 1121004, "dme": 103828, "hha": 6215, "hospice": 12107,
    "inpatient": 58066, "outpatient": 575092, "snf": 12548,
}
ENROLLMENT = [5975, 6288, 6613, 7002, 7446, 7837, 8246, 8671, 9179, 9660, 10000]
EXPECTED = {**LINES, "pde": 515520}
EXPECTED.update({f"beneficiary_{y}": n for y, n in enumerate(ENROLLMENT, 2015)})


def download():
    DATA.mkdir(exist_ok=True)
    for name, url in SOURCES.items():
        path = DATA / name
        if not path.exists():
            print("Downloading", name, flush=True)
            temp = path.with_suffix(".part")
            with urlopen(BASE + url, timeout=180) as source, temp.open("wb") as dest:
                shutil.copyfileobj(source, dest, 1024 * 1024)
            temp.replace(path)
        if path.suffix == ".zip":
            with ZipFile(path) as archive:
                for entry in archive.infolist():
                    out = DATA / Path(entry.filename).name.lower()
                    if out.suffix != ".csv" or out.stem not in EXPECTED:
                        continue
                    if out.exists() and out.stat().st_size == entry.file_size:
                        continue
                    with archive.open(entry) as source, out.with_suffix(".part").open("wb") as dest:
                        shutil.copyfileobj(source, dest, 1024 * 1024)
                    out.with_suffix(".part").replace(out)


def check_counts():
    # The guide mixes line and claim counts. Check the actual release before filtering.
    for stem, expected in EXPECTED.items():
        with (DATA / f"{stem}.csv").open("rb") as stream:
            next(stream)
            count = sum(chunk.count(b"\n") for chunk in iter(lambda: stream.read(2**20), b""))
            stream.seek(-1, 2)
            count += stream.read() != b"\n"
        if count != expected:
            raise ValueError(f"{stem}: expected {expected:,} rows, found {count:,}")
    print(f"Checked {len(EXPECTED)} files and {sum(EXPECTED.values()):,} rows.", flush=True)


if __name__ == "__main__":
    download()
    check_counts()
