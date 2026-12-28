# Brief: Care Call Ranking

For Codex. Read the whole file before writing anything. Then do the steps in order, one commit for each step, and wait where it says STOP.

How this brief came about: drafted on December 27, 2026 with an AI assistant (Claude) from my plan, then read and changed by me. Say so in PROMPTS.md.

## The goal

A health plan's nurses can call 100 members a month. **Who should be called first: the most expensive, the sickest, or the ones a call can help?** This project ranks them each of these ways on public, made-up Medicare claims, and shows when the choice matters and when it does not.

What it is meant to show: claims data turned into clean monthly tables, a ranking under a fixed number of calls, and the difference between a high risk and a high benefit. On Google Cloud, set up by code.

## Rules

1. All people in the data are made up. Say so in the first lines of the README and on the page. Nothing here says how many real admissions a call prevents.
2. No key, password or service-account file anywhere. I sign in to Google myself with `gcloud auth application-default login`.
3. Nothing that needs a credit card. BigQuery runs in its sandbox. Ask me before anything else.
4. The sandbox gives 10 GiB of storage once, for good: deleting does not give it back. So load each table once, tested first on a small sample in DuckDB on my computer. Its tables vanish after 60 days, so the page and the README must never depend on them.
5. Every number in the README comes from a script that writes it into `results/`, each with its limit beside it.
6. After each prompt of mine, append it to PROMPTS.md word for word, with date and time and one line on what changed.
7. Plain, small code with comments that say why. No feature that this brief does not name.
8. The medical and drug codes in the data belong to others: use the codes, copy no descriptions of them.

## Decided already, and why

These go into DECISIONS.md in my own words. Ask me for each reason when you get there; do not write it for me.

1. The month is the unit: on the first of each month the plan makes one list of 100.
2. A ranking may only use what the plan knew that day. A claim is known 45 days after the visit.
3. Nobody is called twice within 90 days.
4. The effect of a call is made up by a simulation that I describe openly, because no public claims data records such calls.
5. The rule I would use when I do not know which world I am in.

## The data

- **CMS Synthetic Medicare Enrollment, Fee-for-Service Claims, and Prescription Drug Event data**: 8,671 made-up members, from November 2014 to March 2023 by its user guide, with about 1.9 million medical claims and half a million drug fills. No account, no contract. https://data.cms.gov/collection/synthetic-medicare-enrollment-fee-for-service-claims-and-prescription-drug-event
- Read its user guide first and write into `docs/data.md`: the files, the row counts as you find them, and which patterns are lost because the people are made up.
- No data goes into git. `pipeline/get_data.py` downloads into `data/` and checks the counts.

## The steps

### 1. The project

`git init`, MIT license, `.gitignore`, folders `infra/` (Terraform), `sql/`, `pipeline/` (Python 3.12 or newer), `page/`, `results/`, `docs/`, `tests/`. README.md, DECISIONS.md, PROMPTS.md and this file.

### 2. The cloud, by code

Terraform sets up the project's BigQuery datasets (`raw`, `clean`, `marts`) and their expiry. STOP: I make the Google Cloud project and sign in. Then `terraform apply`. `infra/README.md` says how to take everything down again.

### 3. From claim lines to monthly tables, in SQL

- Lines into claims, claims into stays: two hospital claims that touch or overlap are one stay.
- One row for each member and month in which the member was covered: spending, visits, emergency visits, stays, days since the last stay, number of different drugs, days covered by each drug, long-term conditions, all over the last 3 and 12 months and all as known on the first of the month (decision 2).
- The target: a hospital stay that starts in the next 90 days. Months without 90 days of cover after them are left out, and counted.
- The same SQL runs in DuckDB on a sample and in BigQuery on everything. `tests/` holds at least ten checks: no claim counted twice, no value from after the ranking day, every member-month once, totals equal to the raw files.

### 4. The risk

- Two models: a logistic regression and gradient-boosted trees. Train on months through 2020, choose settings on 2021, test on 2022. No member stands on both sides.
- `results/risk.md`: how many of the coming stays are among the 100 called, at the top 100 and top 500; average precision; how well the predicted chance fits the real share; against two simple rules, last year's spending and last year's stays. Intervals from resampling members.
- Say it plainly if a simple rule does as well.

### 5. The benefit

- `pipeline/simulate.py`: each month half of the eligible members, by lot, get the offer of a call. Whether a call is answered and how much it lowers the chance of a stay follow a formula in one settings file. Three worlds: **A** the sickest gain most; **B** the gain has nothing to do with the risk (people with drug gaps gain most); **C** calls do nothing.
- The learner sees only who was offered a call and what happened. The true effects stay hidden until the end.
- Learn the benefit with two simple ways (one model for each group; one model with the offer as an input).

### 6. The lists, compared

- Six ways to fill 100 places: by lot, last year's spending, last year's stays, risk, risk times the chance of being reached, learned benefit.
- For each world: stays avoided for 1,000 calls, estimated from the lottery alone and next to the truth; the loss against the best possible list; how many names two lists share. Intervals over 200 repeats.
- `results/lists.md`, and one picture: six ways, three worlds.
- Then the question for me, STOP: which rule do I take when I do not know the world? Ask me, and put my answer and my reason into DECISIONS.md.

### 7. The page

A small Streamlit page that reads only small files in `results/`: choose the world and the number of calls, see the six lists' results, and one made-up member with the reasons for the place on the list. The first line says that the people are made up. It works on a phone.

### 8. The README, one page

What it does in two sentences; the main result with its limit; the picture; how it is built, as a table; how to run it, with the cloud and without; my decisions; what it cannot say; credits, with "Codex wrote the code from my prompts; every prompt is in PROMPTS.md". Plain words, no praise.

### 9. The last look

A fresh clone runs on the sample in under five minutes without any cloud account and passes every test. No key and no data row anywhere in the history. `python run_all.py` makes every file in `results/` again. Then STOP: I say yes before the repository goes public.

## What it must not claim

- Not that calls prevent a certain number of stays: the effect is made up, by me, on purpose.
- Not that the risk scores hold for real people: patterns in made-up claims are weaker or simpler than in life.
- Not "production" and not "deployed at a health plan".

## Links

- BigQuery sandbox and its limits: https://docs.cloud.google.com/bigquery/docs/sandbox
- Terraform for Google Cloud: https://registry.terraform.io/providers/hashicorp/google/latest/docs
- The data: https://data.cms.gov/collection/synthetic-medicare-enrollment-fee-for-service-claims-and-prescription-drug-event
