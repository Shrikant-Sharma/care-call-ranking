# Care Call Ranking

**All members are made up.** This project uses synthetic Medicare claims to compare seven ways to choose who gets a nurse's call each month.

## Do members at highest risk have the most to gain?

It depends on how calls work. With 100 calls a month, the risk list trailed the best of the seven lists by **at most 10.2 stays avoided per 1,000 offers** across four [simulated worlds](results/lists.md). In B and D, learned benefit beat risk only when the model got the exact drug-gap flag used to invent the effect.

These averages use the invented effects. When estimated from the lottery alone, every rule's interval included zero. The separate benchmark in the report uses knowledge of future stays.

![Lottery estimates and simulated effects for each ranking rule across four worlds](results/lists.png)

## My decision

I choose risk because I can start without a call experiment. I rank members on the first of the month, allow 45 days for claims to arrive and wait 90 days between calls. I [propose drawing 100 calls from the 120 highest-risk members](DECISIONS.md) to keep measuring what happens with and without an offer. That draw hasn't been tested.

## How it works

| Stage | Method and limit |
| --- | --- |
| [Monthly records](results/coverage.md) | DuckDB merges claim lines and hospital stays. Months need complete follow-up. |
| [Risk](results/risk.md) | Logistic regression and boosted trees predict a stay within 90 days. Test members were absent from training. |
| [Benefit](docs/lottery.md) | Two models learn from random offers to predict stays with and without a call. Both use the same lottery. |
| [Page](page/app.py) | Streamlit reads a small saved summary. Change the world or call capacity and see where a fictional member ranks. |

Synthetic claims cannot establish risk for real people or tell us how many stays calls would prevent.

## Run it

From the project root, use the [documented Python environment](docs/data.md#reproduce). The page works with the saved results alone.

```sh
python -m pip install -r requirements.txt
python -m streamlit run page/app.py
```

To rebuild locally from the public files, run these commands in a separate terminal.

```sh
python pipeline/get_data.py
python pipeline/build.py
python pipeline/risk.py
python pipeline/lists.py
python pipeline/page_data.py
python -m unittest discover -s tests
```

**Optional BigQuery sandbox.** After the local build, follow the [Terraform instructions](infra/README.md). Export `raw.enrollment`, `raw.lines` and `raw.fills` from `data/care.duckdb` as Parquet. Load each table once into `raw` and run the [SQL files](sql/) in order. Scoring stays local. Terraform passed validation. The cloud run remains untested.

**Credits.** Shrikant Sharma developed the plan. Claude helped draft the [brief](BRIEF.md) and decisions. [CMS](https://data.cms.gov/collection/synthetic-medicare-enrollment-fee-for-service-claims-and-prescription-drug-event) supplied the synthetic data. [Codex wrote the code from my prompts; every prompt is in PROMPTS.md](PROMPTS.md). [MIT license for the code](LICENSE).
