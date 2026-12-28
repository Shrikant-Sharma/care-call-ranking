# Which members would make the call list?

All people and call effects are made up. No real calls took place. The comparison cannot show whether outreach prevents hospital stays.

With 100 places per month in 2022, the best of the seven rules changed with the assumed effect. The table uses the simulator's mean number of stays avoided per 1,000 offers. Unanswered calls use a place.

The simulation uses a drug gap to set the chance of an answer and the gain in worlds B and D. One learned list gets that exact flag. The other gets only the 16 risk inputs, including drug counts and days covered. Both see the same lotteries. The comparison checks how well the method ranks members without advance knowledge of the gap definition.

| World | Assumption | Highest mean in the simulation | Risk | Learned benefit, told about drug gaps | Learned benefit, general inputs |
| --- | --- | --- | ---: | ---: | ---: |
| A | Gain rises with prior stays | Stay count (79.3) | 69.2 | 71.5 | 73.0 |
| B | Gain depends on drug gaps | Learned benefit, told about drug gaps (65.3) | 60.7 | 65.3 | 57.8 |
| C | Calls do nothing | All seven tied (0.0) | 0.0 | 0.0 | 0.0 |
| D | A prior stay rules out gain, otherwise a drug gap helps most | Learned benefit, told about drug gaps (36.1) | 27.4 | 36.1 | 25.2 |

Risk finished within **10.2 stays per 1,000 offers** of the highest simulated mean among the seven lists in every world at 100 calls per month. This comparison uses unrounded means and the invented effects. The [proposal](../DECISIONS.md) to draw 100 calls from the highest-risk 120 was not tested. [It would have to run for years](draw.md).

**One lottery can't separate the rules.** Two lists are compared inside the same lottery, because their errors move together. In 84 of 84 such differences the middle 95% of the lotteries includes zero ([against risk](#against-risk-in-one-lottery)). Averaged over 2,000 lotteries, the estimate comes within 4.4 of the truth for every rule and world. In world C, where no call helps, the average farthest from zero is -4.1 (Risk). Treat a difference in simulated truth as a property of the chosen formulas and this group of members.

![Four worlds comparing mean lottery estimates with simulated truth](lists.png)

## If the world is unknown

One way to compare the rules is to look at each rule's largest mean loss across worlds. Loss is the shortfall from the best possible annual schedule with hindsight, measured in stays per 1,000 offers. **Learned benefit, told about drug gaps** had the smallest such shortfall (32.5). This criterion gives no world a probability.

| Rule | A loss | B loss | C loss | D loss | Largest loss |
| --- | ---: | ---: | ---: | ---: | ---: |
| By lot | 81.0 | 83.9 | 0.0 | 49.8 | **83.9** |
| Spending | 37.3 | 55.9 | 0.0 | 42.3 | **55.9** |
| Stay count | 15.2 | 52.1 | 0.0 | 53.5 | **53.5** |
| Risk | 25.3 | 37.1 | 0.0 | 29.9 | **37.1** |
| Risk × reach | 26.3 | 40.8 | 0.0 | 31.2 | **40.8** |
| Learned benefit, told about drug gaps | 23.0 | 32.5 | 0.0 | 21.2 | **32.5** |
| Learned benefit, general inputs | 21.5 | 40.0 | 0.0 | 32.1 | **40.0** |

## Against risk in one lottery

The estimate for a rule minus the estimate for risk in the same lottery, per 1,000 offers. Values are means with the middle 95% of the 2,000 differences in brackets. Above zero favors the rule.

| Rule minus risk | A | B | C | D |
| --- | ---: | ---: | ---: | ---: |
| By lot | -54.9 [-272.8, 173.6] | -45.2 [-271.6, 176.2] | 1.7 [-232.9, 236.0] | -18.2 [-250.0, 207.0] |
| Spending | -10.0 [-258.6, 249.8] | -15.7 [-278.0, 246.5] | 3.7 [-261.2, 275.4] | -8.5 [-273.2, 253.1] |
| Stay count | 10.6 [-198.6, 228.5] | -14.6 [-227.6, 204.8] | 1.0 [-223.5, 232.7] | -23.0 [-246.0, 203.6] |
| Risk × reach | -0.4 [-79.9, 82.4] | -3.3 [-83.2, 77.3] | 0.5 [-85.1, 87.8] | -0.8 [-83.4, 83.2] |
| Learned benefit, told about drug gaps | 2.4 [-175.1, 171.3] | 6.2 [-187.7, 187.9] | 1.7 [-227.8, 226.7] | 10.5 [-213.2, 241.7] |
| Learned benefit, general inputs | 3.2 [-163.2, 173.7] | -3.7 [-169.6, 166.6] | 1.9 [-222.9, 224.0] | -0.2 [-219.9, 219.2] |

## Lottery estimates and truth

All entries are per 1,000 offers. Values are means with the middle 95% of 2,000 repeated lotteries in brackets. Each repeat redraws the schedules, offers, answers and removals, refits the reach and benefit models, and redraws the random lists. Members and recorded claims stay fixed. These intervals describe variation between repeats. A single number means the value did not vary.

Truth is the expected number of recorded stays removed for the selected people. It uses the known simulated chance of an answer times the gain for each existing stay. The hindsight schedule maximizes this sum jointly across the year under the same monthly capacity and 90-day wait. It knows future stays, so it is an upper bound.

### A · Gain rises with prior stays

The hindsight schedule reaches **94.5**.

| Rule | Lottery estimate | Truth | Loss against hindsight |
| --- | ---: | ---: | ---: |
| By lot | 11.2 [-90.9, 115.2] | 13.4 [6.7, 21.2] | 81.0 [73.2, 87.8] |
| Spending | 56.1 [-117.1, 236.4] | 57.2 | 37.3 |
| Stay count | 76.7 [-95.8, 247.6] | 79.3 | 15.2 |
| Risk | 66.1 [-145.2, 273.7] | 69.2 | 25.3 |
| Risk × reach | 65.6 [-142.0, 273.4] | 68.2 [67.8, 68.7] | 26.3 [25.8, 26.7] |
| Learned benefit, told about drug gaps | 68.5 [-119.5, 241.4] | 71.5 [66.7, 75.8] | 23.0 [18.7, 27.7] |
| Learned benefit, general inputs | 69.3 [-122.1, 251.4] | 73.0 [70.3, 76.1] | 21.5 [18.4, 24.2] |

### B · Gain depends on drug gaps

The hindsight schedule reaches **97.8**.

| Rule | Lottery estimate | Truth | Loss against hindsight |
| --- | ---: | ---: | ---: |
| By lot | 11.9 [-96.4, 121.4] | 13.9 [8.8, 19.9] | 83.9 [77.9, 89.0] |
| Spending | 41.4 [-134.2, 229.4] | 41.9 | 55.9 |
| Stay count | 42.5 [-141.9, 232.0] | 45.8 | 52.1 |
| Risk | 57.1 [-156.4, 272.9] | 60.7 | 37.1 |
| Risk × reach | 53.8 [-155.1, 271.7] | 57.0 [56.3, 57.3] | 40.8 [40.5, 41.5] |
| Learned benefit, told about drug gaps | 63.2 [-132.4, 248.4] | 65.3 [57.9, 69.7] | 32.5 [28.1, 39.9] |
| Learned benefit, general inputs | 53.4 [-161.6, 250.8] | 57.8 [51.7, 62.9] | 40.0 [34.9, 46.1] |

### C · Calls do nothing

The hindsight schedule reaches **0.0**.

| Rule | Lottery estimate | Truth | Loss against hindsight |
| --- | ---: | ---: | ---: |
| By lot | -2.4 [-114.7, 109.8] | 0.0 | 0.0 |
| Spending | -0.4 [-182.7, 195.9] | 0.0 | 0.0 |
| Stay count | -3.1 [-190.9, 195.6] | 0.0 | 0.0 |
| Risk | -4.1 [-223.2, 213.5] | 0.0 | 0.0 |
| Risk × reach | -3.6 [-216.9, 221.3] | 0.0 | 0.0 |
| Learned benefit, told about drug gaps | -2.4 [-161.6, 149.3] | 0.0 | 0.0 |
| Learned benefit, general inputs | -2.2 [-166.6, 157.6] | 0.0 | 0.0 |

### D · A prior stay rules out gain, otherwise a drug gap helps most

The hindsight schedule reaches **57.2**.

| Rule | Lottery estimate | Truth | Loss against hindsight |
| --- | ---: | ---: | ---: |
| By lot | 5.3 [-103.6, 115.7] | 7.4 [3.7, 11.9] | 49.8 [45.4, 53.5] |
| Spending | 15.0 [-163.2, 205.6] | 14.9 | 42.3 |
| Stay count | 0.5 [-184.2, 198.8] | 3.8 | 53.5 |
| Risk | 23.5 [-191.8, 245.5] | 27.4 | 29.9 |
| Risk × reach | 22.7 [-190.1, 244.9] | 26.1 [25.5, 26.2] | 31.2 [31.0, 31.7] |
| Learned benefit, told about drug gaps | 34.0 [-115.6, 183.6] | 36.1 [28.2, 40.6] | 21.2 [16.6, 29.0] |
| Learned benefit, general inputs | 23.3 [-137.7, 177.3] | 25.2 [10.5, 31.6] | 32.1 [25.7, 46.7] |

## Names in common

The average monthly number of shared names out of 100 compares lists for the same month in the same repeat. Each policy keeps its own call history. Pairwise counts can change even when the rules agree about who is at high risk.

| Lists compared | A | B | C | D |
| --- | ---: | ---: | ---: | ---: |
| By lot and Spending | 5.9 [4.7, 7.3] | 5.9 [4.7, 7.3] | 5.9 [4.7, 7.3] | 5.9 [4.7, 7.3] |
| By lot and Stay count | 5.9 [4.6, 7.2] | 5.9 [4.6, 7.2] | 5.9 [4.6, 7.2] | 5.9 [4.6, 7.2] |
| By lot and Risk | 5.9 [4.6, 7.3] | 5.9 [4.6, 7.3] | 5.9 [4.6, 7.3] | 5.9 [4.6, 7.3] |
| By lot and Risk × reach | 5.9 [4.6, 7.2] | 5.9 [4.6, 7.2] | 5.9 [4.6, 7.2] | 5.9 [4.6, 7.2] |
| By lot and Learned benefit, told about drug gaps | 5.9 [4.6, 7.2] | 5.9 [4.6, 7.2] | 5.9 [4.7, 7.3] | 5.9 [4.6, 7.3] |
| By lot and Learned benefit, general inputs | 5.9 [4.7, 7.2] | 5.9 [4.7, 7.2] | 5.9 [4.6, 7.2] | 5.9 [4.6, 7.3] |
| Spending and Stay count | 23.2 | 23.2 | 23.2 | 23.2 |
| Spending and Risk | 23.4 | 23.4 | 23.4 | 23.4 |
| Spending and Risk × reach | 24.2 [23.6, 24.8] | 24.2 [23.6, 24.8] | 24.2 [23.6, 24.8] | 24.2 [23.6, 24.8] |
| Spending and Learned benefit, told about drug gaps | 18.5 [12.9, 24.2] | 17.6 [13.2, 20.6] | 15.1 [5.3, 27.8] | 10.9 [6.0, 17.2] |
| Spending and Learned benefit, general inputs | 15.6 [13.2, 18.5] | 16.1 [12.9, 19.1] | 11.9 [3.5, 22.0] | 13.5 [7.2, 22.8] |
| Stay count and Risk | 19.9 | 19.9 | 19.9 | 19.9 |
| Stay count and Risk × reach | 14.5 [14.2, 14.9] | 14.5 [14.2, 14.9] | 14.5 [14.2, 14.9] | 14.5 [14.2, 14.9] |
| Stay count and Learned benefit, told about drug gaps | 42.2 [33.2, 53.0] | 31.2 [19.5, 40.2] | 27.2 [6.7, 45.4] | 13.0 [1.7, 28.2] |
| Stay count and Learned benefit, general inputs | 42.1 [36.5, 49.0] | 33.9 [21.8, 41.0] | 17.0 [1.8, 41.2] | 10.6 [1.0, 32.8] |
| Risk and Risk × reach | 75.4 [74.0, 77.0] | 75.4 [74.0, 77.0] | 75.4 [74.0, 77.0] | 75.4 [74.0, 77.0] |
| Risk and Learned benefit, told about drug gaps | 25.2 [17.2, 37.2] | 26.0 [20.2, 29.8] | 18.4 [5.2, 34.2] | 19.9 [12.2, 27.8] |
| Risk and Learned benefit, general inputs | 21.5 [18.2, 27.0] | 28.5 [22.2, 35.5] | 16.2 [2.5, 32.4] | 23.9 [10.4, 38.4] |
| Risk × reach and Learned benefit, told about drug gaps | 19.6 [12.6, 30.8] | 20.8 [16.1, 23.8] | 15.2 [4.1, 31.2] | 17.6 [10.9, 23.5] |
| Risk × reach and Learned benefit, general inputs | 17.2 [13.9, 21.9] | 24.2 [17.7, 31.1] | 15.3 [2.3, 31.7] | 24.4 [10.5, 38.0] |
| Learned benefit, told about drug gaps and Learned benefit, general inputs | 42.7 [35.9, 52.1] | 39.0 [25.4, 49.0] | 22.6 [6.3, 44.3] | 25.2 [11.2, 38.9] |

## How the benefit models compare

Each learned rule averages the two models' predicted counts in each arm before ranking. The general version removes the gap split from the separate models. Its single model uses all 16 risk inputs, so differences reflect the whole input choice. Both use the same training lotteries. Neither sees the test outcomes. Entries are simulated stays avoided per 1,000 offers.

| Rule | Prediction method | A | B | C | D |
| --- | --- | ---: | ---: | ---: | ---: |
| Learned benefit, told about drug gaps | Equal blend | 71.5 [66.7, 75.8] | 65.3 [57.9, 69.7] | 0.0 | 36.1 [28.2, 40.6] |
| Learned benefit, told about drug gaps | Separate arm models | 73.1 [64.3, 79.7] | 65.2 [58.5, 69.4] | 0.0 | 34.8 [32.4, 37.6] |
| Learned benefit, told about drug gaps | One model with offer | 69.8 [66.1, 73.8] | 61.8 [52.5, 66.4] | 0.0 | 29.3 [15.1, 38.6] |
| Learned benefit, general inputs | Equal blend | 73.0 [70.3, 76.1] | 57.8 [51.7, 62.9] | 0.0 | 25.2 [10.5, 31.6] |
| Learned benefit, general inputs | Separate arm models | 75.1 [67.8, 77.2] | 38.5 [32.4, 42.7] | 0.0 | 10.6 [1.5, 14.7] |
| Learned benefit, general inputs | One model with offer | 72.2 [69.0, 74.6] | 57.6 [51.5, 62.7] | 0.0 | 23.7 [8.2, 30.5] |

## How the comparison works

- Models learn on training members through 2020. The 2022 test members never enter a fit. Spending and stay count use the previous 12 months. Spending breaks ties in stay count. Risk is the [boosted tree probability](risk.md). Risk × reach multiplies it by the chance of answering learned from offers in the training lottery.

- Each rule starts in January with an empty call history and selects from all eligible test members, regardless of their inclusion in the evaluation lottery. An offer blocks the member for 90 days. A member can return on day 90. Recorded histories stay fixed.

- After locking the seven lists, use the same original gap-aware predictions for all lottery estimates so the same selection always receives the same score. To estimate a list's effect, start with the two predicted counts for each selected member-month, control minus offer. For a control in the test lottery, add `8 × (observed stays − predicted control stays)`. For an offered member, subtract `8 × (observed stays − predicted offered stays)`. The weight is eight because each arm observes one eighth of eligible windows on average. Only about 150 of 1,200 list entries per arm supply this correction. A few repeated stays can move the estimate substantially.

- Average these corrected differences over the entire list and multiply by 1,000. Keep negative estimates. Only after all lists and lottery estimates are complete does the comparison use the hidden truth. See the [lottery design](../docs/lottery.md) and [frozen settings](../pipeline/settings.py).
