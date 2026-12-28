# Which members would make the call list?

All people and call effects are made up. No real calls took place. The comparison cannot show whether outreach prevents hospital stays.

With 100 places per month in 2022, the best of the seven rules changed with the assumed effect. The table uses the simulator's mean number of stays avoided per 1,000 offers. Unanswered calls use a place.

The simulation uses a drug gap to set the chance of an answer and the gain in worlds B and D. One learned list gets that exact flag. The other gets only the 16 risk inputs, including drug counts and days covered. Both see the same lotteries. The comparison checks how well the method ranks members without advance knowledge of the gap definition.

| World | Assumption | Highest mean in the simulation | Risk | Learned benefit, told about drug gaps | Learned benefit, general inputs |
| --- | --- | --- | ---: | ---: | ---: |
| A | Gain rises with prior stays | Stay count (79.3) | 69.2 | 71.7 | 73.1 |
| B | Gain depends on drug gaps | Learned benefit, told about drug gaps (65.3) | 60.7 | 65.3 | 57.6 |
| C | Calls do nothing | All seven tied (0.0) | 0.0 | 0.0 | 0.0 |
| D | A prior stay rules out gain, otherwise a drug gap helps most | Learned benefit, told about drug gaps (36.0) | 27.4 | 36.0 | 24.7 |

Risk finished within **10.2 stays per 1,000 offers** of the highest simulated mean among the seven lists in every world at 100 calls per month. This comparison uses unrounded means and the invented effects. The [proposal](../DECISIONS.md) to draw 100 calls from the highest-risk 120 was not tested.

**The lottery is noisy.** 28 of 28 lottery intervals include zero. In world C the true effect is exactly zero, but the mean estimate for Risk × reach is 18.1. Treat a difference in simulated truth as a property of the chosen formulas and this group of members.

![Four worlds comparing mean lottery estimates with simulated truth](lists.png)

## If the world is unknown

One way to compare the rules is to look at each rule's largest mean loss across worlds. Loss is the shortfall from the best possible annual schedule with hindsight, measured in stays per 1,000 offers. **Learned benefit, told about drug gaps** had the smallest such shortfall (32.5). This criterion gives no world a probability.

| Rule | A loss | B loss | C loss | D loss | Largest loss |
| --- | ---: | ---: | ---: | ---: | ---: |
| By lot | 81.1 | 83.8 | 0.0 | 49.7 | **83.8** |
| Spending | 37.3 | 55.9 | 0.0 | 42.3 | **55.9** |
| Stay count | 15.2 | 52.1 | 0.0 | 53.5 | **53.5** |
| Risk | 25.3 | 37.1 | 0.0 | 29.9 | **37.1** |
| Risk × reach | 26.3 | 40.8 | 0.0 | 31.2 | **40.8** |
| Learned benefit, told about drug gaps | 22.8 | 32.5 | 0.0 | 21.2 | **32.5** |
| Learned benefit, general inputs | 21.4 | 40.2 | 0.0 | 32.5 | **40.2** |

## Lottery estimates and truth

All entries are per 1,000 offers. Values are means with the middle 95% of 200 repeated lotteries in brackets. Each repeat redraws the schedules, offers, answers and removals, refits the reach and benefit models, and redraws the random lists. Members and recorded claims stay fixed. These intervals describe variation between repeats. A single number means the value did not vary.

Truth is the expected number of recorded stays removed for the selected people. It uses the known simulated chance of an answer times the gain for each existing stay. The hindsight schedule maximizes this sum jointly across the year under the same monthly capacity and 90-day wait. It knows future stays, so it is an upper bound.

### A · Gain rises with prior stays

The hindsight schedule reaches **94.5**.

| Rule | Lottery estimate | Truth | Loss against hindsight |
| --- | ---: | ---: | ---: |
| By lot | 18.0 [-83.1, 113.4] | 13.3 [6.6, 20.4] | 81.1 [74.1, 87.9] |
| Spending | 56.5 [-128.3, 258.1] | 57.2 | 37.3 |
| Stay count | 81.7 [-67.9, 262.3] | 79.3 | 15.2 |
| Risk | 81.3 [-96.0, 275.5] | 69.2 | 25.3 |
| Risk × reach | 83.4 [-86.7, 287.5] | 68.2 [67.8, 68.5] | 26.3 [26.0, 26.7] |
| Learned benefit, told about drug gaps | 77.1 [-111.9, 251.8] | 71.7 [66.8, 76.1] | 22.8 [18.4, 27.7] |
| Learned benefit, general inputs | 77.6 [-117.7, 267.0] | 73.1 [70.4, 76.2] | 21.4 [18.2, 24.1] |

### B · Gain depends on drug gaps

The hindsight schedule reaches **97.8**.

| Rule | Lottery estimate | Truth | Loss against hindsight |
| --- | ---: | ---: | ---: |
| By lot | 17.9 [-94.1, 115.6] | 14.0 [9.4, 20.8] | 83.8 [77.0, 88.4] |
| Spending | 42.0 [-157.9, 249.0] | 41.9 | 55.9 |
| Stay count | 52.3 [-129.1, 236.1] | 45.8 | 52.1 |
| Risk | 74.3 [-110.1, 278.9] | 60.7 | 37.1 |
| Risk × reach | 73.7 [-107.0, 285.5] | 57.0 [56.3, 57.3] | 40.8 [40.5, 41.6] |
| Learned benefit, told about drug gaps | 76.0 [-97.1, 267.6] | 65.3 [57.3, 69.5] | 32.5 [28.3, 40.5] |
| Learned benefit, general inputs | 66.6 [-100.0, 292.2] | 57.6 [52.0, 62.5] | 40.2 [35.3, 45.8] |

### C · Calls do nothing

The hindsight schedule reaches **0.0**.

| Rule | Lottery estimate | Truth | Loss against hindsight |
| --- | ---: | ---: | ---: |
| By lot | 4.3 [-101.3, 109.4] | 0.0 | 0.0 |
| Spending | 2.6 [-182.9, 217.2] | 0.0 | 0.0 |
| Stay count | 8.4 [-187.6, 200.7] | 0.0 | 0.0 |
| Risk | 15.3 [-199.9, 208.6] | 0.0 | 0.0 |
| Risk × reach | 18.1 [-163.6, 227.6] | 0.0 | 0.0 |
| Learned benefit, told about drug gaps | 6.0 [-144.6, 158.9] | 0.0 | 0.0 |
| Learned benefit, general inputs | 4.7 [-130.2, 146.1] | 0.0 | 0.0 |

### D · A prior stay rules out gain, otherwise a drug gap helps most

The hindsight schedule reaches **57.2**.

| Rule | Lottery estimate | Truth | Loss against hindsight |
| --- | ---: | ---: | ---: |
| By lot | 11.6 [-102.8, 118.7] | 7.5 [4.0, 11.6] | 49.7 [45.7, 53.2] |
| Spending | 17.6 [-168.6, 219.6] | 14.9 | 42.3 |
| Stay count | 12.2 [-180.9, 206.2] | 3.8 | 53.5 |
| Risk | 42.2 [-154.8, 251.3] | 27.4 | 29.9 |
| Risk × reach | 43.9 [-139.2, 243.1] | 26.0 [25.5, 26.2] | 31.2 [31.0, 31.7] |
| Learned benefit, told about drug gaps | 40.9 [-109.8, 172.4] | 36.0 [27.3, 40.7] | 21.2 [16.6, 29.9] |
| Learned benefit, general inputs | 27.6 [-133.6, 175.7] | 24.7 [9.4, 31.4] | 32.5 [25.8, 47.8] |

## Names in common

The average monthly number of shared names out of 100 compares lists for the same month in the same repeat. Each policy keeps its own call history. Pairwise counts can change even when the rules agree about who is at high risk.

| Lists compared | A | B | C | D |
| --- | ---: | ---: | ---: | ---: |
| By lot and Spending | 5.9 [4.9, 7.5] | 5.9 [4.9, 7.5] | 5.9 [4.9, 7.5] | 5.9 [4.9, 7.5] |
| By lot and Stay count | 5.9 [4.5, 7.2] | 5.9 [4.5, 7.2] | 5.9 [4.5, 7.2] | 5.9 [4.5, 7.2] |
| By lot and Risk | 5.9 [4.4, 7.4] | 5.9 [4.4, 7.4] | 5.9 [4.4, 7.4] | 5.9 [4.4, 7.4] |
| By lot and Risk × reach | 5.9 [4.3, 7.4] | 5.9 [4.3, 7.4] | 5.9 [4.3, 7.4] | 5.9 [4.3, 7.4] |
| By lot and Learned benefit, told about drug gaps | 5.9 [4.7, 7.3] | 5.9 [4.6, 7.1] | 6.0 [4.8, 7.3] | 5.9 [4.5, 7.3] |
| By lot and Learned benefit, general inputs | 5.9 [4.7, 7.1] | 5.9 [4.6, 7.2] | 5.9 [4.6, 7.1] | 5.9 [4.7, 7.5] |
| Spending and Stay count | 23.2 | 23.2 | 23.2 | 23.2 |
| Spending and Risk | 23.4 | 23.4 | 23.4 | 23.4 |
| Spending and Risk × reach | 24.1 [23.6, 24.7] | 24.1 [23.6, 24.7] | 24.1 [23.6, 24.7] | 24.1 [23.6, 24.7] |
| Spending and Learned benefit, told about drug gaps | 18.2 [13.1, 23.7] | 17.6 [13.7, 20.4] | 14.7 [5.7, 26.3] | 10.9 [6.2, 16.2] |
| Spending and Learned benefit, general inputs | 15.4 [13.0, 17.7] | 16.1 [12.2, 18.8] | 12.0 [2.8, 22.3] | 13.5 [6.8, 24.2] |
| Stay count and Risk | 19.9 | 19.9 | 19.9 | 19.9 |
| Stay count and Risk × reach | 14.5 [14.2, 14.9] | 14.5 [14.2, 14.9] | 14.5 [14.2, 14.9] | 14.5 [14.2, 14.9] |
| Stay count and Learned benefit, told about drug gaps | 42.4 [31.9, 55.8] | 31.5 [20.2, 40.3] | 27.9 [8.9, 46.6] | 13.4 [2.0, 27.2] |
| Stay count and Learned benefit, general inputs | 41.9 [35.5, 48.8] | 34.3 [22.7, 40.5] | 18.5 [1.6, 42.4] | 11.8 [0.8, 33.8] |
| Risk and Risk × reach | 75.4 [73.9, 76.9] | 75.4 [73.9, 76.9] | 75.4 [73.9, 76.9] | 75.4 [73.9, 76.9] |
| Risk and Learned benefit, told about drug gaps | 25.1 [17.2, 38.5] | 26.0 [19.2, 29.9] | 18.4 [4.9, 34.3] | 20.1 [11.6, 28.1] |
| Risk and Learned benefit, general inputs | 21.3 [17.8, 26.1] | 28.1 [22.2, 35.0] | 16.3 [2.0, 32.4] | 23.9 [12.4, 38.5] |
| Risk × reach and Learned benefit, told about drug gaps | 19.4 [12.6, 31.3] | 20.8 [14.3, 23.7] | 15.1 [4.4, 31.9] | 17.6 [9.7, 23.4] |
| Risk × reach and Learned benefit, general inputs | 17.0 [13.7, 21.4] | 23.9 [18.1, 29.8] | 15.3 [1.7, 30.3] | 24.2 [12.4, 36.8] |
| Learned benefit, told about drug gaps and Learned benefit, general inputs | 43.1 [36.1, 55.6] | 39.6 [27.0, 49.7] | 24.1 [5.6, 46.0] | 25.0 [10.5, 38.1] |

## How the benefit models compare

Each learned rule averages the two models' predicted counts in each arm before ranking. The general version removes the gap split from the separate models. Its single model uses all 16 risk inputs, so differences reflect the whole input choice. Both use the same training lotteries. Neither sees the test outcomes. Entries are simulated stays avoided per 1,000 offers.

| Rule | Prediction method | A | B | C | D |
| --- | --- | ---: | ---: | ---: | ---: |
| Learned benefit, told about drug gaps | Equal blend | 71.7 [66.8, 76.1] | 65.3 [57.3, 69.5] | 0.0 | 36.0 [27.3, 40.7] |
| Learned benefit, told about drug gaps | Separate arm models | 73.4 [65.7, 79.7] | 65.3 [60.8, 68.7] | 0.0 | 34.8 [32.8, 37.6] |
| Learned benefit, told about drug gaps | One model with offer | 69.9 [66.2, 73.9] | 61.4 [51.3, 66.2] | 0.0 | 29.1 [17.1, 38.4] |
| Learned benefit, general inputs | Equal blend | 73.1 [70.4, 76.2] | 57.6 [52.0, 62.5] | 0.0 | 24.7 [9.4, 31.4] |
| Learned benefit, general inputs | Separate arm models | 75.2 [67.8, 77.2] | 38.6 [33.4, 42.7] | 0.0 | 10.2 [1.0, 14.7] |
| Learned benefit, general inputs | One model with offer | 72.1 [68.7, 74.3] | 57.5 [52.8, 62.5] | 0.0 | 23.2 [8.7, 30.3] |

## How the comparison works

- Models learn on training members through 2020. The 2022 test members never enter a fit. Spending and stay count use the previous 12 months. Spending breaks ties in stay count. Risk is the [boosted tree probability](risk.md). Risk × reach multiplies it by the chance of answering learned from offers in the training lottery.

- Each rule starts in January with an empty call history and selects from all eligible test members, regardless of their inclusion in the evaluation lottery. An offer blocks the member for 90 days. A member can return on day 90. Recorded histories stay fixed.

- After locking the seven lists, use the same original gap-aware predictions for all lottery estimates so the same selection always receives the same score. To estimate a list's effect, start with the two predicted counts for each selected member-month, control minus offer. For a control in the test lottery, add `8 × (observed stays − predicted control stays)`. For an offered member, subtract `8 × (observed stays − predicted offered stays)`. The weight is eight because each arm observes one eighth of eligible windows on average. Only about 150 of 1,200 list entries per arm supply this correction. A few repeated stays can move the estimate substantially.

- Average these corrected differences over the entire list and multiply by 1,000. Keep negative estimates. Only after all lists and lottery estimates are complete does the comparison use the hidden truth. See the [lottery design](../docs/lottery.md) and [frozen settings](../pipeline/settings.py).
