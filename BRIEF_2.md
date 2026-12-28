# Second brief: the last steps

For Codex. Drafted on December 28, 2026 with Claude, who also wrote the files that came with it. Say so in PROMPTS.md. The rules of BRIEF.md hold.

## What changed, and why

- **2,000 repeats instead of 200** (`pipeline/settings.py`). In the old picture every estimate lay to the right of the truth, also in world C, where the truth is zero. That was chance, but it looked like a wrong estimator. No other setting changed, and my decision stands. `report_lists.py`, `plot_lists.py` and `page/app.py` changed in wording only.
- **`run_all.py`** makes every table and result again. `--sample` checks the tables and runs all tests with 200 members.
- **`.github/workflows/tests.yml`** runs `python run_all.py --sample` at every push.
- **`pipeline/cloud.py`**, `infra/requirements.txt`, `tests/test_cloud.py`: load the raw tables into BigQuery once, run the same SQL there and compare all nine tables with DuckDB.
- **`page/requirements.txt`** holds only Streamlit, so the free hosting starts faster.
- **README.md, docs/, infra/README.md** are up to date with all this. What they say about BigQuery becomes true in step 2.

## The steps

### 1. The files

1. Copy this folder over the project. Read what changed. If you find a mistake or something you would do another way, tell me before you change it.
2. Keep a copy of `results/lists.md`. Run `python run_all.py` in the project's environment. It takes 10 to 15 minutes.
3. Compare the new `results/lists.md` with the copy. If a mean moved by more than 0.2, stop and tell me.
4. Write the minutes it took into README.md where it says MINUTES. Commit.

### 2. STOP: Google

Install what is missing with winget (`Google.CloudSDK`, `Hashicorp.Terraform`). Then ask me for the project ID. I make the project without billing and sign in myself in the browser. Follow "Run it" in `infra/README.md`. Show me the plan of `terraform apply` before I say yes. Commit `results/bigquery.md`.

If the cloud run can't be done today, take the BigQuery row out of the table in README.md, and in `docs/data.md` write "The cloud run is still open" in place of the link to the result. Then go on.

### 3. The last look

1. A fresh clone in a new folder outside the project: `python run_all.py --sample`, then open the page once.
2. Search the whole history for keys, tokens, passwords, private addresses and data rows.
3. Tell me what a stranger would find wrong or unclear.

### 4. STOP: public

Wait for my yes. Then create the public repository `care-call-ranking` in my account, push `main`, and watch the tests on GitHub until they are green. If the download from CMS fails there, tell me.

- Description: Who should a health plan's nurses call first? Seven ways to rank members on synthetic Medicare claims, with a simulated lottery to measure what a call changes.
- Topics: `uplift-modeling`, `causal-inference`, `healthcare`, `claims-data`, `bigquery`, `terraform`, `duckdb`, `scikit-learn`, `streamlit`
- Website: https://care-call-ranking.streamlit.app

### 5. The page

I put the page on Streamlit's free hosting myself: repository `care-call-ranking`, branch `main`, main file `page/app.py`, address `care-call-ranking`, Python 3.13. When I say it is online, open it, compare three numbers with `results/lists.md`, and click every link in README.md.
