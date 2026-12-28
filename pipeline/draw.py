"""How long the proposed monthly draw would have to run before it answers.

    python pipeline/draw.py
Arithmetic on the test members of one year in the four made-up worlds. Nothing here was tried on people.
"""
from statistics import NormalDist

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

import settings as cfg
from lists import calendar, select
from risk import ROOT, features
from simulate import Lottery, cohorts


def years_needed(effect, error):
    """Years until a real effect is found four times out of five, with a 5% risk of a false find."""
    sides = NormalDist().inv_cdf(1 - cfg.DRAW_ALPHA / 2) + NormalDist().inv_cdf(cfg.DRAW_POWER)
    return (sides * error / effect) ** 2


def one_year(starts, reach, gain, left_out, called):
    """Mean stays avoided for each call, and the standard error of that mean after a year of draws.

    An answered call removes each stay with probability gain, so the counts of the called vary a little less.
    """
    effect = (starts * reach * gain).mean()
    second = (1 - reach) * starts**2 + reach * ((starts * (1 - gain))**2 + starts * gain * (1 - gain))
    spread = second.mean() - (starts.mean() - effect)**2
    return effect, np.sqrt(starts.var() / left_out + spread / called)


def compare(days, panel, risk, people):
    """One result for each pool and world, in stays per 1,000 calls."""
    plain = select(days, panel, risk)
    results = []
    for pool in cfg.DRAW_POOLS:
        # Everyone drawn waits 90 days, called or not. The people left out stay without a call that long.
        rows = select(days, panel, risk, pool)
        starts, reach, gain = people.starts[rows], people.reach[rows], people.gain[rows]
        months = len(days)
        for w, world in enumerate(cfg.WORLDS):
            effect, error = one_year(starts, reach, gain[:, w], months * (pool - cfg.CALLS), months * cfg.CALLS)
            best = (people.starts[plain] * people.reach[plain] * people.gain[plain, w]).mean()
            results.append(dict(pool=pool, world=world, without=starts.mean() * cfg.SCALE,
                                effect=effect * cfg.SCALE, error=error * cfg.SCALE,
                                years=years_needed(effect, error) if effect else None,
                                cost=(best - effect) * cfg.SCALE))
    return results


def report(results):
    worlds = [w for w in cfg.WORLDS if any(r["years"] for r in results if r["world"] == w)]
    lines = [
        "# How long would the monthly draw take?", "",
        "All people and call effects are made up. This is arithmetic, not a test.", "",
        f"The [proposal](../DECISIONS.md) draws {cfg.CALLS} calls a month from the people at highest risk and compares "
        "their hospital stays in the next 90 days with those of the people left out. Everyone drawn waits 90 days "
        "before the next draw, called or not. The table uses the test members of "
        f"{cfg.TEST_YEAR} and the [invented effects](../docs/lottery.md). Years are what it takes to find the effect "
        f"{cfg.DRAW_POWER:.0%} of the time with a two-sided {cfg.DRAW_ALPHA:.0%} test, if every year looks like this one. "
        "World C has no effect to find.", "",
        f"Without a call, the {results[0]['pool']} people at highest risk have {results[0]['without']:.0f} stays per "
        f"{cfg.SCALE:,} people in those 90 days.", "",
        "| Drawn from | Left out each month | World | Stays avoided per 1,000 calls | Standard error after one year | "
        "Years needed | Given up against calling the top 100 |",
        "| ---: | ---: | --- | ---: | ---: | ---: | ---: |",
    ]
    for r in results:
        if r["world"] in worlds:
            lines.append(f"| {r['pool']} | {r['pool'] - cfg.CALLS} | {r['world']} | {r['effect']:.1f} | "
                         f"{r['error']:.0f} | {r['years']:.0f} | {r['cost']:.1f} |")
    first = [r for r in results if r["pool"] == cfg.DRAW_POOLS[0] and r["world"] in worlds]
    lines += [
        "", f"**Drawn from {cfg.DRAW_POOLS[0]}, the answer takes {min(r['years'] for r in first):.0f} to "
        f"{max(r['years'] for r in first):.0f} years.** After one year the standard error is larger than the effect "
        "itself. A wider draw is faster because more people are left out, but it gives some calls to people with "
        "less to gain. A plan with ten times the members would need about a tenth of the time.", "",
        "Run `python pipeline/draw.py` to make this page again.",
    ]
    return "\n".join(lines) + "\n"


def main():
    train, test = cohorts()
    days, panel = calendar(test)
    model = HistGradientBoostingClassifier(**cfg.RISK_MODEL).fit(features(train), train.target)
    text = report(compare(days, panel, model.predict_proba(features(test))[:, 1], Lottery(test)))
    (ROOT / "results" / "draw.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
