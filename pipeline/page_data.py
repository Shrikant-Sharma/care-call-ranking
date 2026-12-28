"""Recompute the capacity choices offline. Streamlit needs only the small summary."""
import json

from risk import ROOT, features, stay_score
from lists import calendar, estimate_effect, oracle, select
from simulate import Lottery, cohorts, fit, fit_counts, general_inputs, streams
import settings as cfg

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits

CAPACITIES = (50, cfg.CALLS, 150, 200)


def example(train, test, model, january):
    # A hand-written history, never a CMS row. Insert it after existing ties
    # for illustration only, outside both the experiment and the reported lists.
    story = dict(spend_3=1240, spend_12=36000, visits_3=2, visits_12=12,
                 ed_3=0, ed_12=1, stays_3=0, stays_12=2, recency_3=None, recency_12=168,
                 drugs_3=2, drugs_12=4, drug_days_3=105, drug_days_12=510,
                 conditions_3=2, conditions_12=3, gap=True)
    history = test.iloc[january][list(story)]
    pool = pd.concat([history, pd.DataFrame([story]).astype(history.dtypes)], ignore_index=True)
    rng = streams(0)
    trial = Lottery(train).draw(rng["train"])
    reach, _, _, told = fit(cfg.design(train), cfg.design(pool), trial)
    _, _, general = fit_counts(general_inputs(train), general_inputs(pool), trial)
    risk = model.predict_proba(features(pool))[:, 1]
    tickets = rng["ranking"].random(len(test) + 1)
    fixed = [np.r_[tickets[january], tickets[-1]], pool.spend_12.to_numpy(),
             stay_score(pool), risk, risk * reach]
    result = dict(candidates=len(pool), risk=risk[-1], reach=reach[-1],
                  spending=story["spend_12"], visits=story["visits_12"], stays=story["stays_12"],
                  ranks={})
    for w, world in enumerate(cfg.WORLDS):
        benefits = [m[0, :, w] - m[1, :, w] for m in (told, general)]
        scores = fixed + benefits
        result["ranks"][world] = {
            "places": [1 + int(np.sum(s[:-1] >= s[-1])) for s in scores],
            "benefits": [float(b[-1]) for b in benefits],
        }
    return result


def stats(values):
    return [round(float(x), 4) for x in (values.mean(), *np.quantile(values, cfg.QUANTILES))]


def build():
    train, test = cohorts()
    days, panel = calendar(test)
    model = HistGradientBoostingClassifier(**cfg.RISK_MODEL).fit(features(train), train.target)
    risk = model.predict_proba(features(test))[:, 1]
    data = dict(year=cfg.TEST_YEAR, repeats=cfg.REPEATS, scale=cfg.SCALE, wait=cfg.WAIT_DAYS,
                rules=cfg.RULES, example=example(train, test, model, panel[0][panel[0] >= 0]),
                results={})
    x, z = cfg.design(train), cfg.design(test)
    plain_x, plain_z = general_inputs(train), general_inputs(test)
    training, evaluation = Lottery(train), Lottery(test)
    # Simulate once per repeat. Every capacity uses the same observed data.
    shape = (cfg.REPEATS, len(cfg.WORLDS), len(cfg.RULES))
    picks = {k: np.empty((*shape, len(days)*k), dtype=np.int32) for k in CAPACITIES}
    estimates = {k: np.empty(shape) for k in CAPACITIES}
    fixed = {k: [select(days, panel, score, k) for score in
                 (test.spend_12.to_numpy(), stay_score(test), risk)] for k in CAPACITIES}

    for rep in range(cfg.REPEATS):
        rng = streams(rep)
        trial = training.draw(rng["train"])
        reach, _, _, told = fit(x, z, trial)
        _, _, general = fit_counts(plain_x, plain_z, trial)
        tickets = rng["ranking"].random(len(test))
        for k in CAPACITIES:
            # Replaying from January matters. A shorter list changes later eligibility.
            lot = select(days, panel, tickets, k)
            reachable = select(days, panel, risk * reach, k)
            for w in range(len(cfg.WORLDS)):
                learned = [select(days, panel, p[0, :, w] - p[1, :, w], k) for p in (told, general)]
                picks[k][rep, w] = [lot, *fixed[k], reachable, *learned]
        effect = estimate_effect(evaluation.draw(rng["test"]), told)
        for k in CAPACITIES:
            for w in range(len(cfg.WORLDS)):
                estimates[k][rep, w] = effect[picks[k][rep, w], w].mean(axis=1) * cfg.SCALE
        if (rep + 1) % 50 == 0:
            print(f"Replayed {rep + 1} lotteries at all capacities", flush=True)

    value = (evaluation.starts * evaluation.reach)[:, None] * evaluation.gain
    for k in CAPACITIES:
        best = oracle(test, value, capacity=k)
        selected_by_risk = np.zeros(len(test), dtype=bool)
        selected_by_risk[fixed[k][2]] = True
        data["results"][str(k)] = {}
        for w, world in enumerate(cfg.WORLDS):
            rows = []
            for j in range(len(cfg.RULES)):
                idx = picks[k][:, w, j]
                truth = value[idx, w].mean(axis=1) * cfg.SCALE
                shared = selected_by_risk[idx].sum(axis=1).mean() / len(days)
                rows.append(dict(truth=stats(truth), estimate=stats(estimates[k][:, w, j]),
                                 loss=round(float(best[w] - truth.mean()), 4),
                                 shared=round(float(shared), 2)))
            data["results"][str(k)][world] = rows
        print(f"Checked the annual schedule for {k} calls a month", flush=True)
    return data


if __name__ == "__main__":
    with threadpool_limits(limits=1, user_api="blas"):
        result = build()
    (ROOT / "results" / "page.json").write_text(
        json.dumps(result, ensure_ascii=False, allow_nan=False, indent=1) + "\n", encoding="utf-8"
    )
