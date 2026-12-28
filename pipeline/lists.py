"""Score fixed-capacity lists on independent test lotteries, then reveal truth."""
from risk import ROOT, features, stay_score
from simulate import Lottery, cohorts, fit, fit_counts, general_inputs, streams
import settings as cfg

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits


def calendar(test):
    members = np.random.default_rng(cfg.SPLIT_SEED).permutation(np.unique(test.member_id))
    wide = test.assign(row=np.arange(len(test))).pivot(
        index="rank_day", columns="member_id", values="row"
    ).reindex(columns=members)
    return wide.index.to_numpy(), wide.fillna(-1).to_numpy(dtype=int)


def select(days, panel, score, capacity=cfg.CALLS):
    """Use this policy's own earlier calls to decide who is available."""
    last = np.full(panel.shape[1], -10**8)
    picked = []
    for date, rows in zip(days, panel):
        available = np.flatnonzero((rows >= 0) & (date - last >= cfg.WAIT_DAYS))
        if len(available) < capacity:
            raise ValueError("Insufficient members to fill a monthly list")
        order = np.argsort(-score[rows[available]], kind="stable")
        chosen = available[order[:capacity]]
        picked.append(rows[chosen])
        last[chosen] = date
    return np.concatenate(picked)


def estimate_effect(trial, models):
    """Augment fitted count differences using only randomized test outcomes."""
    control, offer = models
    effect = control - offer
    for arm, mean, probability, sign in (
        (False, control, 1 - cfg.OFFER, 1), (True, offer, cfg.OFFER, -1)
    ):
        mask = trial.offered == arm
        rows = trial.rows[mask]
        residual = trial.observed[mask] - mean[rows]
        # The probability of observing this arm includes the calendar draw.
        effect[rows] += sign * residual * cfg.PHASES / probability
    return effect


def oracle(test, value, capacity=cfg.CALLS):
    """Exact annual benchmark. Future starts are available only to this bound."""
    days = test.rank_day.to_numpy()
    n = len(days)
    unique, month = np.unique(days, return_inverse=True)
    rows, cols = list(month), list(range(n))
    # A clique starts at each member date. Every set of calls less than
    # 90 days apart must fit in one of these windows.
    count = len(unique)
    for idx in test.groupby("member_id").indices.values():
        ordered = idx[np.argsort(days[idx])]
        for i, row in enumerate(ordered):
            window = ordered[i:][days[ordered[i:]] < days[row] + cfg.WAIT_DAYS]
            if len(window) > 1:
                rows.extend([count] * len(window))
                cols.extend(window)
                count += 1
    matrix = coo_matrix((np.ones(len(cols)), (rows, cols)), shape=(count, n)).tocsc()
    lower, upper = np.zeros(count), np.ones(count)
    lower[:len(unique)] = upper[:len(unique)] = capacity
    constraints = LinearConstraint(matrix, lower, upper)
    best = []
    for scores in value.T:
        if not scores.any():
            # The actual policy replays have already demonstrated feasibility.
            best.append(0.0)
            continue
        result = milp(-scores, integrality=1, bounds=Bounds(0, 1), constraints=constraints,
                      options={"mip_rel_gap": cfg.ORACLE_GAP})
        if not result.success:
            raise RuntimeError(result.message)
        chosen = result.x > 0.5
        coverage = matrix @ chosen
        if np.any(coverage < lower) or np.any(coverage > upper):
            raise ValueError("Oracle violates capacity or waiting period")
        best.append(scores[chosen].mean() * cfg.SCALE)
    return np.array(best)


def run():
    train, test = cohorts()
    days, panel = calendar(test)
    x, z = cfg.design(train), cfg.design(test)
    plain_train, plain_test = general_inputs(train), general_inputs(test)
    training, evaluation = Lottery(train), Lottery(test)
    model = HistGradientBoostingClassifier(**cfg.RISK_MODEL).fit(features(train), train.target)
    risk = model.predict_proba(features(test))[:, 1]
    spending = select(days, panel, test.spend_12.to_numpy())
    prior = select(days, panel, stay_score(test))
    sickest = select(days, panel, risk)

    # Keep each pair of individual learners as diagnostics outside the seven rules.
    nw, nr = len(cfg.WORLDS), len(cfg.RULES)
    shape = (cfg.REPEATS, nw, nr + 4)
    choices = np.empty((*shape, len(days) * cfg.CALLS), dtype=np.int32)
    estimates = np.empty(shape)
    overlap = np.empty((cfg.REPEATS, nw, nr, nr))
    for rep in range(cfg.REPEATS):
        rng = streams(rep)
        trial = training.draw(rng["train"])
        reach, separate, pooled, blend = fit(x, z, trial)
        arms, single, general = fit_counts(plain_train, plain_test, trial)
        lot = select(days, panel, rng["ranking"].random(len(test)))
        reachable = select(days, panel, risk * reach)
        for w in range(nw):
            predicted = [select(days, panel, pred[0, :, w] - pred[1, :, w])
                         for pred in (blend, general, separate, pooled, arms, single)]
            choices[rep, w] = [lot, spending, prior, sickest, reachable, *predicted]
            # A row index identifies both a member and a calendar month.
            names = np.zeros((nr, len(test)), dtype=np.float64)
            names[np.arange(nr)[:, None], choices[rep, w, :nr]] = 1
            overlap[rep, w] = (names @ names.T) / len(days)

        # Compare identical choices identically. All seven lists are locked
        # before applying the original common test-lottery correction.
        effect = estimate_effect(evaluation.draw(rng["test"]), blend)
        for w in range(nw):
            estimates[rep, w] = effect[choices[rep, w], w].mean(axis=1) * cfg.SCALE
        if (rep + 1) % 25 == 0:
            print(f"Completed {rep + 1}/{cfg.REPEATS} lotteries", flush=True)

    # Only now compare with the simulator's expected deletions. Never use
    # these outcomes to choose settings, fit a learner or form a policy list.
    value = (evaluation.starts * evaluation.reach)[:, None] * evaluation.gain
    truth = np.empty(shape)
    for w in range(nw):
        truth[:, w] = value[choices[:, w], w].mean(axis=2) * cfg.SCALE
    best = oracle(test, value)
    loss = best[None, :, None] - truth
    if loss.min() < -1e-7 or not np.isfinite(estimates).all():
        raise ValueError("Inconsistent policy values")
    print("Annual optimum verified for each world", flush=True)
    return estimates, truth, loss, best, overlap


if __name__ == "__main__":
    from report_lists import report
    with threadpool_limits(limits=1, user_api="blas"):
        report(ROOT / "results", *run())
