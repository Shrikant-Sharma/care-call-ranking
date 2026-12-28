# Which rankings find upcoming stays?

All members are made up. Calls are hypothetical. This test measures who later had a stay. It cannot measure whether a call would help.

**Boosted trees** ranked first on average precision in May–August 2021. In the 2022 test, **401 of 757 distinct stays** began within 90 days of a member's place on this model's list. It filled 1,200 places across the year, 100 each month.

Stays were concentrated among a few members. The 12 members with at least 10 stays accounted for 211 of the 757 stays. For 16.2% of the model's list entries, the member had at least one stay in the following 90 days.

Compared with ranking by **spending**, the difference in stays captured was +95 [+48, +144]. The model captured more stays.

Compared with ranking by **stay count**, the difference in stays captured was +65 [+25, +99]. The model captured more stays.

Compared with ranking by **visits**, the difference in stays captured was +39 [+8, +70]. The model captured more stays.

Brackets show 95% percentile intervals from 500 paired resamples of whole test members. Each resample replays the rankings and waiting periods. Intervals hold the fitted models fixed.

By lot averages 200 independent draws, each with a fresh random order every month. Its interval uses a new draw for each member resample and shows the uncertainty of a single lottery.

## Monthly calls with a 90-day wait

A member returns to the list after 90 days. January starts with no earlier calls. The outcome window starts on the ranking date and lasts 90 days. Windows for a called member cannot overlap.

| Ranking | Calls | Distinct stays captured | Share of distinct stays | Calls followed by any stay |
| --- | ---: | ---: | ---: | ---: |
| Spending | 1,200 | 306 [194, 432] | 40.4% [31.9%, 48.6%] | 12.6% [10.3%, 14.8%] |
| Stay count | 1,200 | 336 [218, 477] | 44.4% [36.4%, 52.4%] | 12.6% [10.3%, 14.9%] |
| Visits | 1,200 | 362 [245, 496] | 47.8% [38.5%, 55.5%] | 15.2% [12.4%, 17.4%] |
| By lot | 1,200 | 117.8 [83.0, 161.0] | 15.6% [11.6%, 19.3%] | 6.2% [4.8%, 7.6%] |
| Logistic | 1,200 | 375 [258, 503] | 49.5% [41.8%, 56.3%] | 14.7% [11.9%, 16.8%] |
| Boosted trees | 1,200 | 401 [273, 533] | 53.0% [44.4%, 58.5%] | 16.2% [13.3%, 18.6%] |

## Top 100 and top 500 before the waiting period

These are shortlists, with no calls placed. A stay can fall in several windows, giving 1,958 stay starts counted across monthly predictions. Recall is the share of the 1,259 positive member-months in the shortlist. A member can have several stays in one window.

| Ranking | Starts in top 100 | Recall at 100 | Starts in top 500 | Recall at 500 |
| --- | ---: | ---: | ---: | ---: |
| Spending | 304 [221, 400] | 17.5% [14.2%, 21.4%] | 1,190 [795, 1,642] | 47.7% [42.2%, 53.2%] |
| Stay count | 642 [347, 1,009] | 18.0% [13.8%, 21.8%] | 1,228 [856, 1,639] | 51.2% [45.7%, 56.3%] |
| Visits | 475 [216, 814] | 15.2% [11.5%, 19.4%] | 1,322 [951, 1,732] | 56.2% [51.1%, 60.2%] |
| By lot | 117.7 [80.5, 167.0] | 5.9% [4.7%, 7.2%] | 580.0 [450.5, 715.5] | 29.6% [27.2%, 32.0%] |
| Logistic | 764 [430, 1,153] | 21.4% [16.8%, 25.4%] | 1,305 [927, 1,705] | 55.1% [50.2%, 59.3%] |
| Boosted trees | 814 [483, 1,219] | 25.3% [20.7%, 29.4%] | 1,356 [969, 1,763] | 57.7% [53.0%, 61.6%] |

## Ranking and probability accuracy

The observed share of positive member-months was 6.2% [5.5%, 6.8%]. Average precision (AP) rewards high ranks for positives. Higher is better. Brier score is mean squared probability error. Lower is better. The final column measures overprediction in percentage points. Negative values mean underprediction.

| Ranking | AP | Brier | Mean prediction | Prediction minus observed (pp) |
| --- | ---: | ---: | ---: | ---: |
| Spending | 0.1318 [0.0993, 0.1725] | 0.0568 [0.0512, 0.0620] | 6.3% [6.1%, 6.4%] | +0.05 [-0.51, +0.69] |
| Stay count | 0.1636 [0.1183, 0.2148] | 0.0559 [0.0502, 0.0612] | 5.9% [5.7%, 6.1%] | -0.32 [-0.85, +0.28] |
| Visits | 0.1167 [0.0970, 0.1380] | 0.0566 [0.0508, 0.0615] | 6.6% [6.4%, 6.8%] | +0.38 [-0.16, +1.03] |
| By lot | 0.0626 [0.0555, 0.0704] | 0.0583 [0.0520, 0.0638] | 5.7% [5.7%, 5.7%] | -0.47 [-1.10, +0.24] |
| Logistic | 0.1926 [0.1431, 0.2417] | 0.0547 [0.0493, 0.0599] | 6.3% [6.1%, 6.6%] | +0.13 [-0.36, +0.73] |
| Boosted trees | 0.2457 [0.1926, 0.2978] | 0.0528 [0.0476, 0.0576] | 6.3% [6.0%, 6.6%] | +0.06 [-0.43, +0.60] |

### Calibration by predicted risk

Only populated bands are shown. Observed intervals omit resamples with an empty band. Small groups give noisy estimates. The last band includes its upper endpoint.

| Ranking | Risk band | Member-months | Mean prediction | Observed |
| --- | --- | ---: | ---: | ---: |
| Spending | 2.5–5% | 10,038 | 3.98% | 3.97% [3.36%, 4.68%] |
| Spending | 5–10% | 7,753 | 6.54% | 6.59% [5.53%, 7.55%] |
| Spending | 10–20% | 2,430 | 14.31% | 13.37% [10.56%, 15.69%] |
| Spending | 20–100% | 49 | 29.64% | 48.98% [14.29%, 92.76%] |
| Stay count | 2.5–5% | 16,812 | 4.83% | 5.16% [4.55%, 5.73%] |
| Stay count | 5–10% | 2,632 | 7.13% | 7.67% [6.23%, 9.39%] |
| Stay count | 10–20% | 460 | 12.35% | 11.96% [8.21%, 16.75%] |
| Stay count | 20–100% | 366 | 37.56% | 36.89% [25.79%, 48.08%] |
| Visits | 2.5–5% | 12,231 | 3.95% | 3.66% [3.17%, 4.22%] |
| Visits | 5–10% | 3,946 | 7.21% | 6.08% [4.96%, 7.40%] |
| Visits | 10–20% | 4,093 | 13.91% | 13.95% [11.67%, 15.77%] |
| By lot | 5–10% | 20,270 | 5.74% | 6.21% [5.50%, 6.83%] |
| Logistic | 0–2.5% | 78 | 2.29% | 1.28% [0.00%, 4.65%] |
| Logistic | 2.5–5% | 11,302 | 3.89% | 3.58% [3.10%, 4.17%] |
| Logistic | 5–10% | 6,409 | 6.69% | 7.01% [6.05%, 7.84%] |
| Logistic | 10–20% | 2,117 | 13.34% | 12.61% [10.47%, 14.89%] |
| Logistic | 20–100% | 364 | 36.63% | 37.64% [27.17%, 47.39%] |
| Boosted trees | 2.5–5% | 12,454 | 3.67% | 3.46% [2.99%, 3.99%] |
| Boosted trees | 5–10% | 5,307 | 6.87% | 6.56% [5.45%, 7.59%] |
| Boosted trees | 10–20% | 2,085 | 12.71% | 13.33% [10.89%, 15.67%] |
| Boosted trees | 20–100% | 424 | 43.37% | 47.64% [38.48%, 55.79%] |

## How the test was run

A fixed shuffle assigned members to training, validation and testing in a 60/20/20 split. Each group contributed only its assigned years. No member crossed groups. The last training windows extended into 2021. Only May through August 2021 counted for choosing settings. The pipeline checked that the relevant inpatient claims were known before validation and again before January 2022. The full-year validation score is shown for reference only.

| Ranking months | Members | Member-months | With a stay |
| --- | ---: | ---: | ---: |
| Through 2020 | 4,664 | 285,533 | 16,379 |
| 2021 (full year) | 1,650 | 19,288 | 1,221 |
| May–August 2021 (subset) | 1,615 | 6,426 | 434 |
| 2022 | 1,728 | 20,270 | 1,259 |

Both models used the [same history](../docs/data.md) with a 45-day claims delay. Missing time since discharge was set beyond its window. Inputs used log(1 + value) and logistic regression also standardized them. Spending, stay count and visits use the previous 12 months, highest first. Higher spending breaks stay count ties for the lists and AP. A seeded member shuffle resolves remaining list ties. For calibration, a monotone curve fit on training members maps each rule's primary measure to a probability. By lot assigns everyone the training group's observed rate.

The highest May–August AP within each model family chose its settings. Models remained fit on training members only.

| Model | Setting | May–August 2021 AP | Full 2021 AP |
| --- | --- | ---: | ---: |
| Logistic | C=0.01 | 0.15862 | 0.17153 |
| Logistic | C=1.0 | 0.15854 | 0.17164 |
| Boosted trees | 7 leaves | 0.18147 | 0.20948 |
| Boosted trees | 15 leaves | 0.19027 | 0.21322 |
