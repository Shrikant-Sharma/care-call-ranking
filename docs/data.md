# From CMS files to ranking days

All people in these files are made up. I used the [CMS public collection](https://data.cms.gov/collection/synthetic-medicare-enrollment-fee-for-service-claims-and-prescription-drug-event) and its [May 2023 user guide](https://data.cms.gov/sites/default/files/2023-05/d51e1218-68c3-4c7c-9598-0b81f22fe903/User%20Guide%20-%20CMS%20Synthetic%20RIF%20Files%20May%202023_AM508_v2.pdf), especially sections 3, 4 and 6. The downloads contain more enrollment years than the guide's file list. Its figure of 8,671 matches the 2022 file. The annual files together contain 10,000 distinct identifiers.

## Files on disk

The counts exclude headers. The pipe-delimited files join on `BENE_ID`. The [download script](../pipeline/get_data.py) fetches the two ZIP archives and the separate prescription file and verifies each count before filtering.

| Enrollment file | Rows | Enrollment file | Rows |
| --- | ---: | --- | ---: |
| beneficiary_2015.csv | 5,975 | beneficiary_2021.csv | 8,246 |
| beneficiary_2016.csv | 6,288 | beneficiary_2022.csv | 8,671 |
| beneficiary_2017.csv | 6,613 | beneficiary_2023.csv | 9,179 |
| beneficiary_2018.csv | 7,002 | beneficiary_2024.csv | 9,660 |
| beneficiary_2019.csv | 7,446 | beneficiary_2025.csv | 10,000 |
| beneficiary_2020.csv | 7,837 | | |

| Source | Rows | Distinct claims or fills |
| --- | ---: | ---: |
| carrier.csv | 1,121,004 | 90,705 |
| dme.csv | 103,828 | 37,782 |
| hha.csv | 6,215 | 493 |
| hospice.csv | 12,107 | 1,086 |
| inpatient.csv | 58,066 | 20,867 |
| outpatient.csv | 575,092 | 402,653 |
| snf.csv | 12,548 | 1,632 |
| pde.csv | 515,520 | 515,520 |

Medical services start November 18, 2014. The last inpatient day is March 2, 2023 and the last drug fill is March 3. Enrollment indicators run through March 2025. The [coverage report](../results/coverage.md) counts the exclusions.

## Definitions

- **Coverage.** Require Part A on the first of the month. Check the monthly buy-in indicator (1, 3, A or C) and `COVSTART`. A first day before that date is ineligible even if the annual record shows a full year. Keep Part C members because the generator still emits fee-for-service claims. Annual fields about future months never enter the features.
- **Follow-up.** Require continuous coverage and inpatient observation from the ranking day through day 89 inclusive. Count each stay that starts in this interval. The binary outcome flags at least one. A stay already in progress does not qualify. A month can be lost to both the data cutoff and a coverage gap, so count the union once. This rule looks ahead: on the ranking day a plan cannot know who will leave within 90 days. In these files it changes nothing, because all 19,473 months without 90 days of later coverage lie in February and March 2025, two years after the inpatient records end. With real members, rank everyone who is covered that day and treat a later exit as lost follow-up.
- **Claims and spending.** Group by member, source and claim ID. Use the first and last service dates across lines and one copy of `CLM_PMT_AMT`. The last date can differ across equipment lines. Add `CVRD_D_PLAN_PD_AMT` for each fill. These sums measure recorded plan payments. For features, wait 45 days after the last service date or fill. The lookbacks run from the first of the month 3 or 12 calendar months earlier up to the ranking day, excluding that day. Early months have less recorded history.
- **Visits.** Count distinct service start days across outpatient, carrier and inpatient claims. Emergency days use institutional revenue codes 045x or 0981, or carrier place of service 23. In these files only inpatient lines carry one of them (43,089 lines on 16,372 of 20,867 inpatient claims) and no outpatient or carrier line does. An emergency visit here is therefore one that led to a hospital stay. Several bills on a day can represent one visit. Distinct visits on the same day are indistinguishable.
- **Stays.** Merge overlapping and consecutive inclusive inpatient intervals using the greatest prior end date. Repeat the merge on claims known at each ranking date so late claims cannot change earlier features. Count starts within the window and measure days since the most recent discharge within it. Leave recency missing when there is none.
- **Drugs.** Keep product identifiers as strings. Union overlapping supplies per product and clip to the window. Count drugs with any covered days. The table `marts.drug_days` retains the per-product counts and `marts.monthly` sums them. A supply says little about use, and missing Part D enrollment hides fills.
- **Long-term conditions.** Count distinct prefixes I10, E11, I50, N18 and J44 seen in principal or numbered diagnosis fields on known claims ending in the window. This small set is a proxy and cannot establish a diagnosis.

## What the generator loses

CMS generated synthetic histories with Synthea. People had to survive and qualify at the simulation endpoint. Encounters without exportable codes can disappear. The mix of diagnoses, services, payment amounts, line counts and lengths of stays differs from actual Medicare experience. Some fields are constant or randomly assigned. Home health and hospice use are particularly limited. These records cannot validate a clinical score or the effect of an outreach call.

## Reproduce

Use Python 3.12 or newer. The local run used 3.13. `python run_all.py` downloads the files, makes every table and result again and runs the tests. It needs about 1.3 GB of disk. `python run_all.py --sample` does the tables and the tests with 200 members and leaves the results as they are. It selects 200 identifiers before joining their entire histories. Some lack an eligible ranking date.

The Python adapter reads CMS text into typed `raw.enrollment`, `raw.lines` and `raw.fills`. All day keys are integer days since 1970-01-01. The ranking date is also stored as a DATE. Identifiers other than the product code are integers and payments are fixed-point decimals. The same numbered [SQL files](../sql) build the derived tables in order, with no dialect switches. [One script](../pipeline/cloud.py) loads the three typed raw tables into BigQuery, runs the same files there and compares every table with DuckDB. [Row counts and checksums matched for all nine tables](../results/bigquery.md).
