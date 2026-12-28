"""Replay monthly lists and resample complete test-member histories."""
import numpy as np
from sklearn.metrics import average_precision_score

from settings import LOT_DRAWS, LOT_SEED

BANDS = np.array([0, .025, .05, .10, .20, 1.01])


def replay(panel, days, scores, batch=100, shortlist=500):
    """Each column represents one person, even for a bootstrap copy."""
    last = np.full(panel.shape[1], -10**8)
    calls, top, wide = [], [], []
    for day, month in zip(days, panel):
        candidates = np.flatnonzero(month >= 0)
        # Columns were shuffled independently of outcomes to break ties.
        order = candidates[np.argsort(-scores[month[candidates]], kind="stable")]
        top.extend(month[order[:batch]])
        wide.extend(month[order[:shortlist]])
        chosen = order[day - last[order] >= 90][:batch]
        last[chosen] = day
        calls.extend(month[chosen])
    return [np.asarray(group, dtype=int) for group in (calls, top, wide)]


def assess(panel, days, ranking, probability, target, starts, total):
    rows = panel[panel >= 0]
    calls, top, wide = replay(panel, days, ranking)
    y, p = target[rows], probability[rows]
    # Use raw scores for AP, so calibration cannot change the simple rules' ties.
    hits = starts[calls].sum()
    out = dict(calls=len(calls), hits=hits, capture=hits / total,
               precision=target[calls].mean(), top=starts[top].sum(), wide=starts[wide].sum(),
               top_recall=target[top].sum() / y.sum(), wide_recall=target[wide].sum() / y.sum(),
               ap=average_precision_score(y, ranking[rows]), brier=np.mean((p - y)**2),
               mean=p.mean(), actual=y.mean(), error=np.mean(p - y))
    bins = np.searchsorted(BANDS, p, side="right") - 1
    counts = np.bincount(bins, minlength=len(BANDS)-1)
    observed = np.bincount(bins, weights=y, minlength=len(BANDS)-1)
    for i, n in enumerate(counts):
        out[f"band{i}"] = observed[i] / n if n else np.nan
    return out


def lottery(panel, days, probability, target, starts, total, rng, draws):
    # A resampled member may appear twice. Give each copy its own lottery ticket.
    rows = panel[panel >= 0]
    tickets = np.full_like(panel, -1)
    tickets[panel >= 0] = np.arange(len(rows))
    stats = [assess(tickets, days, rng.random(len(rows)), probability[rows],
                    target[rows], starts[rows], total) for _ in range(draws)]
    return {key: np.mean([draw[key] for draw in stats]) for key in stats[0]}


def compare(test, scores, unique, seed, repeats):
    days = np.sort(test.rank_day.unique())
    members = np.random.default_rng(seed).permutation(np.unique(test.member_id))
    ids = test.assign(row=np.arange(len(test))).pivot(
        index="rank_day", columns="member_id", values="row"
    )
    panel = ids.reindex(index=days, columns=members).fillna(-1).to_numpy(dtype=int)
    totals = unique.reindex(members, fill_value=0).to_numpy()
    y, starts = test.target.to_numpy(), test.stay_starts.to_numpy()
    records = {name: [] for name in scores}
    rng = np.random.default_rng(seed + 1)
    lots = np.random.default_rng(LOT_SEED)
    for i in range(repeats + 1):
        # Paired draws preserve history and let every method see the same people.
        pick = np.arange(len(members)) if i == 0 else rng.integers(len(members), size=len(members))
        sample = panel[:, pick]
        for name, (ranking, prob) in scores.items():
            if ranking is None:
                stats = lottery(sample, days, prob, y, starts, totals[pick].sum(),
                                lots, LOT_DRAWS if i == 0 else 1)
            else:
                stats = assess(sample, days, ranking, prob, y, starts, totals[pick].sum())
            records[name].append(stats)
        if i % 100 == 0:
            print(f"Member resamples {i}/{repeats}", flush=True)
    series = {name: {key: np.array([row[key] for row in rows]) for key in rows[0]}
              for name, rows in records.items()}
    calibration = []
    for name, (_, p) in scores.items():
        for i, (lo, hi) in enumerate(zip(BANDS[:-1], BANDS[1:])):
            mask = (p >= lo) & (p < hi)
            if mask.any():
                band = series[name][f"band{i}"]
                calibration.append((name, lo, min(hi, 1), mask.sum(), p[mask].mean(), band))
    return series, calibration, totals, starts.sum(), repeats


def interval(values, spec=".1%"):
    lo, hi = np.nanquantile(values[1:], [.025, .975])
    return f"{values[0]:{spec}} [{lo:{spec}}, {hi:{spec}}]"


def write_report(path, sizes, tuning, report):
    series, calibration, totals, windows, repeats = report
    total = totals.sum()
    best = max(tuning, key=lambda row: row[2])[0]
    model = series[best]
    lines = [
        "# Which rankings find upcoming stays?", "",
        "All members are made up. Calls are hypothetical. This test measures who later had a stay. "
        "It cannot measure whether a call would help.", "",
        f"**{best}** ranked first on average precision in May–August 2021. In the 2022 test, "
        f"**{model['hits'][0]:,} of {total:,} distinct stays** began within 90 days of a member's "
        f"place on this model's list. It filled {model['calls'][0]:,} places across the year, 100 each month.", "",
        f"Stays were concentrated among a few members. The {sum(totals >= 10):,} members with at least "
        f"10 stays accounted for {totals[totals >= 10].sum():,} of the {total:,} stays. "
        f"For {model['precision'][0]:.1%} of the model's list entries, the member had at least one stay "
        "in the following 90 days.", "",
    ]
    for name in ("Spending", "Stay count", "Visits"):
        delta = model["hits"] - series[name]["hits"]
        lo, hi = np.quantile(delta[1:], [.025, .975])
        if lo > 0:
            verdict = "The model captured more stays."
        elif hi < 0:
            verdict = "The simple rule captured more stays."
        else:
            verdict = "This test could not separate the two on stays captured. The simple rule did about as well within the uncertainty."
        lines.append(f"Compared with ranking by **{name.lower()}**, the difference in stays captured was "
                     f"{interval(delta, '+.0f')}. {verdict}")
        lines.append("")
    lines += [
        f"Brackets show 95% percentile intervals from {repeats:,} paired resamples of whole test members. "
        "Each resample replays the rankings and waiting periods. Intervals hold the fitted models fixed.", "",
        f"By lot averages {LOT_DRAWS} independent draws, each with a fresh random order every month. "
        "Its interval uses a new draw for each member resample and shows the uncertainty of a single lottery.", "",
        "## Monthly calls with a 90-day wait", "",
        "A member returns to the list after 90 days. January starts with no earlier calls. "
        "The outcome window starts on the ranking date and lasts 90 days. Windows for a called member cannot overlap.", "",
        "| Ranking | Calls | Distinct stays captured | Share of distinct stays | Calls followed by any stay |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for name, s in series.items():
        count = ",.1f" if name == "By lot" else ",.0f"
        lines.append(f"| {name} | {s['calls'][0]:,.0f} | {interval(s['hits'], count)} | "
                     f"{interval(s['capture'])} | {interval(s['precision'])} |")
    lines += [
        "", "## Top 100 and top 500 before the waiting period", "",
        f"These are shortlists, with no calls placed. A stay can fall in several windows, "
        f"giving {windows:,} stay starts counted across monthly predictions. Recall is the share of the "
        f"{sizes[-1][-1]:,} positive member-months in the shortlist. A member can have several stays in one window.", "",
        "| Ranking | Starts in top 100 | Recall at 100 | Starts in top 500 | Recall at 500 |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for name, s in series.items():
        count = ",.1f" if name == "By lot" else ",.0f"
        lines.append(f"| {name} | {interval(s['top'], count)} | {interval(s['top_recall'])} | "
                     f"{interval(s['wide'], count)} | {interval(s['wide_recall'])} |")
    lines += [
        "", "## Ranking and probability accuracy", "",
        f"The observed share of positive member-months was {interval(model['actual'])}. "
        "Average precision (AP) rewards high ranks for positives. Higher is better. "
        "Brier score is mean squared probability error. Lower is better. "
        "The final column measures overprediction in percentage points. Negative values mean underprediction.", "",
        "| Ranking | AP | Brier | Mean prediction | Prediction minus observed (pp) |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for name, s in series.items():
        lines.append(f"| {name} | {interval(s['ap'], '.4f')} | {interval(s['brier'], '.4f')} | "
                     f"{interval(s['mean'])} | {interval(100*s['error'], '+.2f')} |")
    lines += [
        "", "### Calibration by predicted risk", "",
        "Only populated bands are shown. Observed intervals omit resamples with an empty band. "
        "Small groups give noisy estimates. The last band includes its upper endpoint.", "",
        "| Ranking | Risk band | Member-months | Mean prediction | Observed |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for name, lo, hi, n, pred, obs in calibration:
        lines.append(f"| {name} | {100*lo:g}–{100*hi:g}% | {n:,} | {pred:.2%} | {interval(obs, '.2%')} |")
    lines += [
        "", "## How the test was run", "",
        "A fixed shuffle assigned members to training, validation and testing in a 60/20/20 split. "
        "Each group contributed only its assigned years. No member crossed groups. "
        "The last training windows extended into 2021. Only May through August 2021 counted for choosing settings. "
        "The pipeline checked that the relevant inpatient claims were known before validation and again "
        "before January 2022. The full-year validation score is shown for reference only.", "",
        "| Ranking months | Members | Member-months | With a stay |",
        "| --- | ---: | ---: | ---: |",
    ]
    for label, n, rows, pos in sizes:
        lines.append(f"| {label} | {n:,} | {rows:,} | {pos:,} |")
    lines += [
        "", "Both models used the [same history](../docs/data.md) with a 45-day claims delay. "
        "Missing time since discharge was set beyond its window. Inputs used log(1 + value) and logistic regression also standardized them. "
        "Spending, stay count and visits use the previous 12 months, highest first. "
        "Higher spending breaks stay count ties for the lists and AP. A seeded member shuffle resolves remaining list ties. "
        "For calibration, a monotone curve fit on training members maps each rule's primary measure to a probability. "
        "By lot assigns everyone the training group's observed rate.", "",
        "The highest May–August AP within each model family chose its settings. Models remained fit on training members only.", "",
        "| Model | Setting | May–August 2021 AP | Full 2021 AP |",
        "| --- | --- | ---: | ---: |",
    ]
    for name, setting, ap, full in tuning:
        lines.append(f"| {name} | {setting} | {ap:.5f} | {full:.5f} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
