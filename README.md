# Care Call Ranking

A health plan's nurses can call 100 members a month. Who should get those calls? This project compares seven ways to choose using synthetic Medicare claims from CMS. **All members are made up.**

[Open the live page](https://care-call-ranking.streamlit.app/) or [run it locally](#run-it) with the saved results.

## Do members at highest risk have the most to gain?

**The risk model captured 401 of 757 hospital stays (53%).** On members the model never saw, the monthly lists of 100 in 2022 captured more stays than ranking by last year's visits (362), last year's spending (306) or drawing by lot (118 on average). Each list counts stays that began in the following 90 days, so follow-up extends into the next year. [Intervals and more measures](results/risk.md).

**Whether a call helps them is another question, and the answer depends on how calls work.** With 100 calls a month, the risk list trailed the best of the seven lists by **at most 10.2 stays avoided per 1,000 offers** across four [simulated worlds](results/lists.md). In B and D, at that number of calls, learned benefit beat risk only when the model got the exact drug-gap flag used to invent the effect. With 50, 150 or 200 calls it sometimes won there without the flag, by 5 stays at most.

These averages use the invented effects. One lottery can't separate the rules. Even [inside the same lottery](results/lists.md#against-risk-in-one-lottery), the 95% range of each of the 84 differences between two lists includes zero. The separate benchmark in the report uses knowledge of future stays.

![Lottery estimates and simulated effects for each ranking rule across four worlds](results/lists.png)

## My decision

I choose risk because I can start without a call experiment. I rank members on the first of the month, allow 45 days for claims to arrive and wait 90 days between calls. I [propose drawing 100 calls from the 120 highest-risk members](DECISIONS.md) to keep measuring what happens with and without an offer. That draw hasn't been tested. In a plan this small it would need [more than ten years](results/draw.md) to find the effect.

## How it works

| Stage | Method and limit |
| --- | --- |
| [Monthly records](results/coverage.md) | SQL turns 1.9 million claim lines into claims, hospital stays and one row per eligible member and month. Every input of a ranking was known to the plan that day. Follow-up needs [90 days of later coverage](docs/data.md#definitions). |
| [Risk](results/risk.md) | Logistic regression and boosted trees predict a stay within 90 days. Test members were absent from training. |
| [Benefit](docs/lottery.md) | Two models learn from random offers to predict stays with and without a call. Both use the same lottery. |
| [Monthly draw](results/draw.md) | Arithmetic on how long the proposed draw would have to run, and what a wider draw gives up. |
| [BigQuery](results/bigquery.md) | The same SQL ran in the BigQuery sandbox and DuckDB. Row counts and checksums matched for all nine tables. |
| [Page](page/app.py) | Streamlit reads a small saved summary. Change the world or call capacity and see where a fictional member ranks. |

Synthetic claims cannot establish risk for real people or tell us how many stays calls would prevent.

## Run it

You need [Python 3.12 or newer](docs/data.md#reproduce). The page works with the saved results alone.

```sh
python -m pip install -r requirements.txt
python -m streamlit run page/app.py
```

`python run_all.py` rebuilds every local table and result from the public files and runs the tests. It took about 14 minutes with the downloads cached, excluding time the computer was asleep. `python run_all.py --sample` checks the tables with 200 members and runs the tests using the saved results. The [GitHub workflow](.github/workflows/tests.yml) uses that sample. The [BigQuery run](infra/README.md) is optional and needs a Google Cloud project without billing.

**Credits.** Shrikant Sharma developed the plan and made the [decisions](DECISIONS.md), drafted with Claude. [CMS](https://data.cms.gov/collection/synthetic-medicare-enrollment-fee-for-service-claims-and-prescription-drug-event) supplied the synthetic data. Codex and Claude wrote the code. [Every prompt to Codex](PROMPTS.md), [the brief](BRIEF.md) and [the second brief](BRIEF_2.md). [MIT license for the code](LICENSE).
