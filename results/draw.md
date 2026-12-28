# How long would the monthly draw take?

All people and call effects are made up. This is arithmetic, not a test.

The [proposal](../DECISIONS.md) draws 100 calls a month from the people at highest risk and compares their hospital stays in the next 90 days with those of the people left out. Everyone drawn waits 90 days before the next draw, called or not. The table uses the test members of 2022 and the [invented effects](../docs/lottery.md). Years are what it takes to find the effect 80% of the time with a two-sided 5% test, if every year looks like this one. World C has no effect to find.

Without a call, the 120 people at highest risk have 294 stays per 1,000 people in those 90 days.

| Drawn from | Left out each month | World | Stays avoided per 1,000 calls | Standard error after one year | Years needed | Given up against calling the top 100 |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 120 | 20 | A | 59.0 | 71 | 11 | 10.2 |
| 120 | 20 | B | 51.2 | 72 | 15 | 9.5 |
| 120 | 20 | D | 21.3 | 73 | 91 | 6.1 |
| 150 | 50 | A | 48.2 | 44 | 6 | 20.9 |
| 150 | 50 | B | 40.5 | 46 | 10 | 20.2 |
| 150 | 50 | D | 16.6 | 46 | 61 | 10.8 |
| 200 | 100 | A | 37.9 | 31 | 5 | 31.3 |
| 200 | 100 | B | 32.9 | 32 | 8 | 27.8 |
| 200 | 100 | D | 14.1 | 33 | 44 | 13.2 |
| 300 | 200 | A | 25.1 | 22 | 6 | 44.1 |
| 300 | 200 | B | 24.7 | 24 | 7 | 36.0 |
| 300 | 200 | D | 12.0 | 24 | 32 | 15.4 |

**Drawn from 120, the answer takes 11 to 91 years.** After one year the standard error is larger than the effect itself. A wider draw is faster because more people are left out, but it gives some calls to people with less to gain. A plan with ten times the members would need about a tenth of the time.

Run `python pipeline/draw.py` to make this page again.
