# The call lottery

All people are synthetic and all effects are invented. The [frozen settings](../pipeline/settings.py) specify the formulas, random seeds, learners and evaluation. The underlying CMS history stays fixed. The simulation cannot show whether real calls work.

## Who enters

Use the same member split and eligible dates as the [risk comparison](../results/risk.md). Fit on the training members through 2020. Reserve the 2022 test members for evaluation. The intervening year supplied the earlier risk model choice. No list uses future stays, reach outcomes or test lottery assignments.

In each repeat, each member independently draws one of four calendar phases. A member assigned January also enters in May and September if eligible, for example. Every eligible month has a one-in-four chance of entering. This leaves at least 90 days between draws, even for controls. Within each month's pool, shuffle and offer calls to half, randomly rounding either way for odd counts. Each member-month has probability 1/8 of entering either arm separately.

## What happens

Call a product gapped if there were at least two known fills in the prior year and the last day supplied was at least 30 days before the observable cutoff. The cutoff is 45 days before ranking. One such product sets the gap flag. A missing refill could reflect other circumstances, including a change in drug coverage.

Start the answer probability at 46%. Add 20 percentage points for at least three visits in the previous year and 12 points for any recorded drug coverage. Subtract 12 points for a gap and 10 for any emergency visit that year, which [in these files](data.md#definitions) always led to a hospital stay. Draw one answer per offer. A control or unanswered offer keeps every stay.

For an answered offer, independently remove each recorded stay starting in the next 90 days with the probability below. A stay therefore disappears with marginal probability equal to the answer probability times the gain. No new stays can appear. The same uniforms are reused across worlds to compare like with like.

| World | Gain if reached |
| --- | --- |
| A | 3% plus 62 percentage points times the prior year's stay count divided by three, capped at 65% |
| B | 65% with a drug gap, 3% otherwise. Risk does not enter the formula. |
| C | Zero for everyone |
| D | Zero after any stay in the prior year. Otherwise 65% with a gap and 3% without. |

## What the learner can see

Only the training lottery supplies labels. The reach regression fits answer indicators among offered members. The two benefit methods predict **counts remaining** from pre-ranking history, randomized offer and observed stay counts. They never get the gain, the true reach probability, the untreated outcome of an offered person or the number removed.

- The separate models estimate mean counts by prior stays and visit frequency in each arm. The original version also splits these groups by drug gap. Small cells shrink toward that arm's overall mean.
- The single model is a ridge regression with the offer and its interactions with history. Predicted counts have a lower bound of zero.

Average the two predictions in each arm. Rank by predicted count without an offer minus predicted count with an offer. This already includes missed calls. Multiplying by reach again would double-count them. Neither learner changes subsequent claim histories.

## Why compare two learned lists?

**Learned benefit, told about drug gaps** gets the precise flag that affects reach in the simulation and sets the gain in B and D. In practice, an analyst may not know in advance which signals matter or how to define them.

**Learned benefit, general inputs** uses only the risk model's 16 history measures. The separate models keep the prior-stay and visit groups with no gap split. The single model uses the same 16 transformed inputs as the risk model, plus the offer and its interactions. Drug counts and days covered remain available. The comparison tests the full input choice, since the single model also gains other ordinary history measures.

Both versions fit the same two methods on identical training draws, with identical smoothing, penalties and blend weights. All seven lists are fixed before scoring. The original common evaluation adjustment still uses the flag, but cannot affect who gets selected.

## How many repeats

I raised the repeats from 200 to 2,000 on December 28, 2026, after I had seen the results. Averaged over 200 lotteries, an estimate still moved by about 7 stays per 1,000 offers from one set of draws to the next. In the first run, 27 of the 28 averages lay above the truth. That looked like a wrong estimator. A [test](../tests/test_lists.py) shows how the estimator recovers the truth on average in a small example even when both models are wrong. With 2,000 repeats the [averages](../results/lists.md) lie close to the truth. No other setting changed, and neither did my decision.

Run `python pipeline/simulate.py` for a single training draw and a check that both learners score the entire test group. No individual lottery record is written to Git.
