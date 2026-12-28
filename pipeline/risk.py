"""Retrospective comparison on unseen members. Only aggregates leave data/."""
import os
from pathlib import Path

# Small dense fits run faster without competing for every processor.
os.environ["OMP_NUM_THREADS"] = "3"
os.environ["OPENBLAS_NUM_THREADS"] = "2"

import duckdb
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from evaluate import compare, write_report
from settings import RISK_BOOTSTRAPS, SPLIT_SEED, SPLIT_TENTHS, TEST_YEAR, TRAIN_THROUGH

ROOT = Path(__file__).resolve().parents[1]
SEED = SPLIT_SEED
FEATURES = [f"{name}_{months}" for months in (3, 12) for name in (
    "spend", "visits", "ed", "stays", "recency", "drugs", "drug_days", "conditions"
)]


def split(frame):
    # Assign whole histories first, then intersect each group with its scoring years.
    members = np.random.default_rng(SEED).permutation(np.unique(frame.member_id))
    train, valid, test = np.split(members, [len(members)*n//10 for n in SPLIT_TENTHS])
    year = frame.rank_date.dt.year
    masks = (year <= TRAIN_THROUGH, year == TRAIN_THROUGH + 1, year == TEST_YEAR)
    return [frame.loc[mask & frame.member_id.isin(group)].reset_index(drop=True)
            for mask, group in zip(masks, (train, valid, test))]


def features(rows):
    # Missing recency means no discharge in that window. Reserve a larger value.
    values = rows[FEATURES].fillna({"recency_3": 93, "recency_12": 367})
    return np.log1p(values.to_numpy(dtype=float))


def check_timing(db, last_rank, next_rank):
    # Even a stay starting on day 89 might be billed weeks after discharge.
    last_bill = db.execute("""
        SELECT max(known_day) FROM clean.claims
        WHERE kind='inpatient' AND first_day < ? + 90
    """, [int(last_rank)]).fetchone()[0]
    if max(last_bill, last_rank + 89 + 45) >= next_rank:
        raise ValueError("Outcome information crosses the next scoring boundary")


def train_models(train, valid, tuning_months):
    x, v = features(train), features(valid)
    trials = {
        "Logistic": {f"C={c}": make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=500))
                     for c in (0.01, 1.0)},
        "Boosted trees": {f"{leaves} leaves": HistGradientBoostingClassifier(
            max_leaf_nodes=leaves, learning_rate=0.07, max_iter=100, l2_regularization=1,
            early_stopping=False, random_state=SEED) for leaves in (7, 15)}
    }
    fitted, tuning = {}, []
    for name, settings in trials.items():
        best = -1
        for setting, model in settings.items():
            model.fit(x, train.target)
            prob = model.predict_proba(v)[:, 1]
            ap = average_precision_score(valid.target[tuning_months], prob[tuning_months])
            tuning.append((name, setting, ap, average_precision_score(valid.target, prob)))
            print(name, setting, "validation AP", round(ap, 5), flush=True)
            if ap > best:
                fitted[name], best = model, ap
    return fitted, tuning


def stay_score(rows):
    # Dense ranks preserve the order of (stays, spending) and leave exact ties tied.
    pairs = rows[["stays_12", "spend_12"]].to_numpy()
    return np.unique(pairs, axis=0, return_inverse=True)[1].ravel()


def rankings(train, test, fitted):
    # Keep the raw ordering for simple rules. Learn a monotone mapping on
    # training members solely to put them on a probability scale for calibration.
    predictions = {}
    for name, col in (("Spending", "spend_12"), ("Stay count", "stays_12"), ("Visits", "visits_12")):
        mapping = IsotonicRegression(out_of_bounds="clip").fit(train[col], train.target)
        rank = stay_score(test) if name == "Stay count" else test[col].to_numpy()
        predictions[name] = (rank, mapping.predict(test[col]))
    # A lottery has no individual probability estimate. Its order is redrawn in compare.
    predictions["By lot"] = (None, np.full(len(test), train.target.mean()))
    x = features(test)
    for name, model in fitted.items():
        probability = model.predict_proba(x)[:, 1]
        predictions[name] = (probability, probability)
    return predictions


def main():
    with duckdb.connect(str(ROOT / "data" / "care.duckdb"), read_only=True) as db:
        db.execute("SET threads=3")
        rows = db.execute("SELECT * FROM marts.monthly ORDER BY member_id, rank_day").df()
        train, valid, test = split(rows)
        tuning_months = valid.rank_date.dt.month.between(5, 8)
        selection = valid[tuning_months]
        check_timing(db, train.rank_day.max(), selection.rank_day.min())
        check_timing(db, selection.rank_day.max(), test.rank_day.min())
        # One stay can appear in several monthly targets. Count it once per member.
        unique = db.execute("""
            SELECT m.member_id, count(DISTINCT s.first_day) AS n
            FROM marts.monthly m JOIN clean.stays s ON m.member_id = s.member_id
            WHERE year(m.rank_date)=2022 AND s.first_day BETWEEN m.rank_day AND m.rank_day+89
            GROUP BY m.member_id
        """).df().set_index("member_id").n
    sizes = [(label, part.member_id.nunique(), len(part), int(part.target.sum()))
             for label, part in zip(("Through 2020", "2021 (full year)", "May–August 2021 (subset)", "2022"),
                                    (train, valid, selection, test))]
    print("Member-months per split", [row[2] for row in sizes], flush=True)
    fitted, tuning = train_models(train, valid, tuning_months)
    scores = rankings(train, test, fitted)
    report = compare(test, scores, unique, seed=SEED, repeats=RISK_BOOTSTRAPS)
    write_report(ROOT / "results" / "risk.md", sizes, tuning, report)


if __name__ == "__main__":
    main()
