"""Nonoverlapping randomized offers and training-only benefit models."""
from dataclasses import dataclass

import duckdb
import numpy as np

import settings as cfg
from risk import FEATURES, ROOT, features, split


def cohorts():
    # A gap ends at the observable cutoff. A later, unreported refill cannot
    # modify the flag. No recorded drug history means there is no gap signal.
    with duckdb.connect(str(ROOT / "data" / "care.duckdb"), read_only=True) as db:
        db.execute("SET threads=3; SET memory_limit='2GB'")
        rows = db.execute("""
            WITH products AS (
                SELECT m.member_id, m.rank_day, f.drug
                FROM clean.months m JOIN raw.fills f USING (member_id)
                WHERE m.eligible AND f.fill_day BETWEEN m.from_12 AND m.rank_day - $delay
                GROUP BY m.member_id, m.rank_day, f.drug
                HAVING count(*) >= $fills
                   AND max(f.fill_day + f.supply - 1) <= m.rank_day - $delay - $gap
            )
            SELECT m.*, p.member_id IS NOT NULL AS gap
            FROM marts.monthly m
            LEFT JOIN (SELECT DISTINCT member_id, rank_day FROM products) p
                USING (member_id, rank_day)
            ORDER BY m.member_id, m.rank_day
        """, {"delay": cfg.DELAY, "fills": cfg.MIN_FILLS, "gap": cfg.GAP_DAYS}).df()
    train, _, test = split(rows)
    if set(train.member_id) & set(test.member_id):
        raise ValueError("Members crossed splits")
    return train, test


@dataclass
class Trial:
    rows: np.ndarray
    offered: np.ndarray
    answered: np.ndarray
    observed: np.ndarray  # remaining stay counts, one column per world


class Lottery:
    """Keep untreated outcomes and the generating probabilities out of fit()."""

    def __init__(self, rows):
        self.member, members = rows.member_id.factorize()
        self.n = len(members)
        self.months = [(date.month, idx) for date, idx in rows.groupby("rank_date").indices.items()]
        self.starts = rows.stay_starts.to_numpy()
        self.reach = cfg.reach_probability(rows)
        gain = cfg.gains(rows)
        self.gain = np.column_stack([gain[w] for w in cfg.WORLDS])

    def draw(self, rng):
        # Calendar phases avoid a synchronized January draw that would leave
        # the following months empty. Both arms keep the same assigned phase.
        phase = rng.integers(cfg.PHASES, size=self.n)
        groups, offers = [], []
        for month, idx in self.months:
            pool = idx[phase[self.member[idx]] == (month - 1) % cfg.PHASES]
            groups.append(rng.permutation(pool))
            n = int(len(pool) * cfg.OFFER + rng.random())
            offers.append(np.arange(len(pool)) < n)
        rows, offered = np.concatenate(groups), np.concatenate(offers)
        answered = offered & (rng.random(len(rows)) < self.reach[rows])
        # Share a reach draw and a uniform per existing stay across worlds.
        # Thinning is conditional on a single answer for the whole call.
        starts = self.starts[rows]
        owner = np.repeat(np.arange(len(rows)), starts * answered)
        uniform = rng.random(len(owner))
        removed = np.column_stack([
            np.bincount(owner[uniform < self.gain[rows[owner], j]], minlength=len(rows))
            for j in range(len(cfg.WORLDS))
        ])
        return Trial(rows, offered, answered, starts[:, None] - removed)


def ridge(x, y):
    penalty = np.eye(x.shape[1]) * cfg.RIDGE
    penalty[0, 0] = 0
    return np.linalg.solve(x.T @ x + penalty, x.T @ y)


def fit(train_design, test_design, trial):
    """Use only training lottery labels. Output shapes are arm, test row, world."""
    reach, test_reach = train_design[2][trial.rows], test_design[2]
    offered = trial.offered
    # An unoffered member had no opportunity to answer.
    reach_coef = ridge(reach[offered], trial.answered[offered].astype(float))
    predicted_reach = np.clip(test_reach @ reach_coef, 0, 1)
    return predicted_reach, *fit_counts(train_design[:2], test_design[:2], trial)


def general_inputs(rows):
    # Pass only the risk model's columns across the input boundary.
    history = rows[FEATURES]
    return cfg.general_design(history, features(history))


def fit_counts(train_design, test_design, trial):
    """Use exactly the same two estimators for each set of history inputs."""
    cells, single = (a[trial.rows] for a in train_design)
    test_cells, test_single = test_design
    offered, y = trial.offered, trial.observed

    # T learner. Estimate separate smoothed mean counts in each history cell.
    arms = []
    size = max(cells.max(), test_cells.max()) + 1
    for group in (~offered, offered):
        n = np.bincount(cells[group], minlength=size)
        totals = np.column_stack([np.bincount(cells[group], weights=col, minlength=size)
                                  for col in y[group].T])
        mean = (totals + cfg.T_PRIOR * y[group].mean(axis=0)) / (n[:, None] + cfg.T_PRIOR)
        arms.append(mean[test_cells])

    # S learner. One shared model per world includes offer and interactions.
    x = np.column_stack([single, single * offered[:, None]])
    base, increment = np.split(ridge(x, y), 2)
    pooled = np.maximum(0, [test_single @ base, test_single @ (base + increment)])
    separate = np.stack(arms)
    blended = cfg.T_WEIGHT * separate + (1 - cfg.T_WEIGHT) * pooled
    return separate, pooled, blended


def streams(repeat):
    seeds = np.random.SeedSequence([cfg.SEED, repeat]).spawn(len(cfg.STREAMS))
    return {key: np.random.default_rng(seed) for key, seed in zip(cfg.STREAMS, seeds)}


if __name__ == "__main__":
    train, test = cohorts()
    trial = Lottery(train).draw(streams(0)["train"])
    reach, _, _, benefit = fit(cfg.design(train), cfg.design(test), trial)
    print("Training windows, offers and answers", len(trial.rows), trial.offered.sum(),
          trial.answered.sum())
    print("Test rows scored in each world", len(reach))
    if not np.isfinite(benefit).all():
        raise ValueError("Invalid benefit prediction")
