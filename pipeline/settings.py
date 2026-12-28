"""Frozen design for the four-world lottery and policy comparison.

All probabilities below are invented. Shared training and test lotteries within
a repeat make comparisons paired. Keep the underlying claims history fixed.
"""
import numpy as np

# Reuse the step 4 member split and the previously selected risk model.
SPLIT_SEED = 812
SPLIT_TENTHS = (6, 8)
TRAIN_THROUGH, TEST_YEAR = 2020, 2022
RISK_MODEL = dict(max_leaf_nodes=15, learning_rate=0.07, max_iter=100,
                  l2_regularization=1, early_stopping=False, random_state=SPLIT_SEED)
LOT_DRAWS, LOT_SEED = 200, 14159      # By lot in the risk report
RISK_BOOTSTRAPS = 500
# Raised from 200 to 2,000 on December 28, 2026, after the results were seen.
# The mean of 200 lotteries still moved by about 7 stays from one set of
# draws to the next, too much for a mean that is compared with the truth.
SEED, REPEATS = 65017, 2_000
# Each repeat uses independent streams for training, test and random ranking.
STREAMS = ("train", "test", "ranking")
CALLS, WAIT_DAYS, SCALE = 100, 90, 1000
PHASES = 4       # uniform calendar phase, redrawn per member per repeat
OFFER = 0.5      # randomize rounding for odd monthly pools
QUANTILES = (0.025, 0.975)
WORLDS = ("A", "B", "C", "D")
RULES = ("By lot", "Spending", "Stay count", "Risk", "Risk × reach",
         "Learned benefit, told about drug gaps", "Learned benefit, general inputs")
# Resolve stay count ties by spending, then all remaining ties by the step 4
# seeded member shuffle. Each rule enforces its own wait across the year.
# Truth = original starts * reach * gain. Maximize that sum over the whole
# year with binary decisions, exactly CALLS per month and the same wait.
ORACLE_GAP = 0.0
# Estimate by augmented inverse probability weighting with both randomized
# arms, averaging over all selected calls. Never truncate a negative estimate.
# Intervals are repeat percentiles with the cohort fixed. Overlap is the
# mean number of common names per month, paired by world and repeat.

# Same product filled at least twice over the last year, with its latest
# supply ending at least 30 days before the last observable service date.
DELAY, MIN_FILLS, GAP_DAYS = 45, 2, 30
VISIT_CUT = 3
STAY_CAP = 3
T_PRIOR = 40.0  # pseudo-observations at the arm mean per cell
RIDGE = 50.0    # intercept unpenalized, all other coefficients penalized
T_WEIGHT = 0.5  # equally weight the two count predictions for both learned rules

# The proposed monthly draw. Added on December 28, 2026, after the results.
DRAW_POOLS = (120, 150, 200, 300)  # highest-risk members, of whom CALLS get a call
DRAW_ALPHA, DRAW_POWER = 0.05, 0.8


def reach_probability(x):
    """One Bernoulli answer per offer. No answer means no deletions."""
    return (0.46 + 0.20 * (x.visits_12 >= VISIT_CUT) + 0.12 * (x.drugs_12 > 0)
            - 0.12 * x.gap - 0.10 * (x.ed_12 > 0)).to_numpy()


def gains(x):
    """Deletion probability per existing stay conditional on an answer."""
    prior = x.stays_12.to_numpy()
    gap = x.gap.to_numpy()
    return {
        "A": 0.03 + 0.62 * np.minimum(prior, STAY_CAP) / STAY_CAP,
        "B": 0.03 + 0.62 * gap,
        "C": np.zeros(len(x)),
        "D": (prior == 0) * (0.03 + 0.62 * gap),
    }


def design(x):
    """T cells, single-model covariates and reach covariates, history only."""
    prior = x.stays_12.to_numpy()
    gap = x.gap.to_numpy()
    frequent = (x.visits_12 >= VISIT_CUT).to_numpy()
    cap = np.minimum(prior, STAY_CAP)
    cells = (2 * cap + frequent) * 2 + gap
    reach = np.column_stack([np.ones(len(x)), frequent, x.drugs_12 > 0,
                             gap, x.ed_12 > 0])
    # In the single count regression interact the offer with every column.
    single = np.column_stack([reach, cap, np.log1p(prior), prior > 0,
                              gap * (prior == 0), np.log1p(x.visits_12),
                              np.log1p(x.spend_12), np.log1p(x.stays_3)])
    return cells, single, reach


def general_design(history, risk_inputs):
    """Only risk.FEATURES and their exact risk.features() transformations.

    Keep the original prior-stay and visit splits, removing the gap split.
    Use all 16 risk inputs plus an intercept in the single model. As before,
    interact every column with offer and use T_PRIOR, RIDGE and T_WEIGHT.
    Use the same draws, tie order and post-ranking evaluation for all rules.
    """
    cap = np.minimum(history.stays_12.to_numpy(), STAY_CAP)
    frequent = (history.visits_12 >= VISIT_CUT).to_numpy()
    cells = 2 * cap + frequent
    single = np.column_stack([np.ones(len(history)), risk_inputs])
    return cells, single
