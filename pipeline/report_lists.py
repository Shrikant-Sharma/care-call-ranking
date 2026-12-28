"""Write the aggregate comparison without exporting any member-level rows."""
from itertools import combinations

import numpy as np

import settings as cfg
from plot_lists import plot


def summary(x):
    low, high = np.quantile(x, cfg.QUANTILES)
    avg = f"{x.mean():.1f}"
    return avg if np.ptp(x) < 1e-9 else f"{avg} [{low:.1f}, {high:.1f}]"


def includes_zero(x):
    low, high = np.quantile(x, cfg.QUANTILES)
    return low <= 0 <= high


def report(folder, estimates, truth, loss, best, overlap):
    rules = cfg.RULES
    n = len(rules)
    titles = ("Gain rises with prior stays", "Gain depends on drug gaps", "Calls do nothing",
              "A prior stay rules out gain, otherwise a drug gap helps most")
    plot(folder / "lists.png", estimates[:, :, :n], truth[:, :, :n])
    averages = truth[:, :, :n].mean(axis=0)
    # The README compares usable rules. The hindsight bound below is different.
    behind = averages.max(axis=1) - averages[:, rules.index("Risk")]
    worst = loss[:, :, :n].mean(axis=0).max(axis=0)
    most_robust = int(worst.argmin())
    null = estimates[:, 2, :n].mean(axis=0)
    # Every list is scored on the same test lottery, so compare two lists inside a lottery first
    # and look at the spread of that difference. Separate intervals would overstate the noise.
    against = estimates[:, :, :n] - estimates[:, :, [rules.index("Risk")]]
    others = [i for i in range(n) if rules[i] != "Risk"]
    tied = sum(includes_zero(estimates[:, w, i] - estimates[:, w, j])
               for w in range(len(cfg.WORLDS)) for i, j in combinations(range(n), 2))
    pairs = len(cfg.WORLDS) * n * (n - 1) // 2
    noisy = int(np.abs(null).argmax())
    gap = np.abs(estimates[:, :, :n].mean(axis=0) - averages).max()
    lines = [
        "# Which members would make the call list?", "",
        "All people and call effects are made up. No real calls took place. The comparison cannot "
        "show whether outreach prevents hospital stays.", "",
        f"With {cfg.CALLS} places per month in {cfg.TEST_YEAR}, the best of the seven rules changed "
        "with the assumed effect. The table uses the simulator's mean number of stays avoided per "
        f"{cfg.SCALE:,} offers. Unanswered calls use a place.", "",
        "The simulation uses a drug gap to set the chance of an answer and the gain in worlds B and D. "
        "One learned list gets that exact flag. The other gets only the 16 risk inputs, including "
        "drug counts and days covered. Both see the same lotteries. The comparison checks how well "
        "the method ranks members without advance knowledge of the gap definition.", "",
        f"| World | Assumption | Highest mean in the simulation | Risk | {rules[5]} | {rules[6]} |",
        "| --- | --- | --- | ---: | ---: | ---: |",
    ]
    for w, name in enumerate(cfg.WORLDS):
        top = averages[w].argmax()
        label = "All seven tied" if np.ptp(averages[w]) < 1e-9 else rules[top]
        lines.append(f"| {name} | {titles[w]} | {label} ({averages[w, top]:.1f}) | "
                     f"{averages[w, 3]:.1f} | {averages[w, 5]:.1f} | {averages[w, 6]:.1f} |")
    lines += [
        "", f"Risk finished within **{behind.max():.1f} stays per {cfg.SCALE:,} offers** of the "
        f"highest simulated mean among the seven lists in every world at {cfg.CALLS} calls per month. "
        "This comparison uses unrounded means and the invented effects. "
        "The [proposal](../DECISIONS.md) to draw 100 calls from the highest-risk 120 was not tested. "
        "[It would have to run for years](draw.md).",
        "", f"**One lottery can't separate the rules.** Two lists are compared inside the same lottery, "
        f"because their errors move together. In {tied} of {pairs} such differences the middle 95% of the "
        f"lotteries includes zero ([against risk](#against-risk-in-one-lottery)). "
        f"Averaged over {cfg.REPEATS:,} lotteries, the estimate comes within "
        f"{gap:.1f} of the truth for every rule and world. In world C, where no call helps, "
        f"the average farthest from zero is {null[noisy]:.1f} ({rules[noisy]}). Treat a difference in "
        "simulated truth as a property of the chosen formulas and this group of members.", "",
        "![Four worlds comparing mean lottery estimates with simulated truth](lists.png)", "",
        "## If the world is unknown", "",
        "One way to compare the rules is to look at each rule's largest mean loss across worlds. "
        "Loss is the shortfall from the best possible annual schedule with hindsight, measured in "
        f"stays per {cfg.SCALE:,} offers. **{rules[most_robust]}** had the smallest such shortfall "
        f"({worst[most_robust]:.1f}). This criterion gives no world a probability.", "",
        "| Rule | A loss | B loss | C loss | D loss | Largest loss |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for i, rule in enumerate(rules):
        cells = " | ".join(f"{value:.1f}" for value in loss[:, :, i].mean(axis=0))
        lines.append(f"| {rule} | {cells} | **{worst[i]:.1f}** |")
    lines += [
        "", "## Against risk in one lottery", "",
        f"The estimate for a rule minus the estimate for risk in the same lottery, per {cfg.SCALE:,} offers. "
        f"Values are means with the middle 95% of the {cfg.REPEATS:,} differences in brackets. "
        "Above zero favors the rule.", "",
        "| Rule minus risk | " + " | ".join(cfg.WORLDS) + " |",
        "| --- |" + " ---: |" * len(cfg.WORLDS),
        *(f"| {rules[i]} | " + " | ".join(summary(col) for col in against[:, :, i].T) + " |" for i in others),
        "", "## Lottery estimates and truth", "",
        f"All entries are per {cfg.SCALE:,} offers. Values are means with the middle 95% of "
        f"{cfg.REPEATS:,} repeated lotteries in brackets. Each repeat redraws the schedules, offers, "
        "answers and removals, refits the reach and benefit models, and redraws the random lists. "
        "Members and recorded claims stay fixed. These intervals describe variation between repeats. "
        "A single number means the value did not vary.", "",
        "Truth is the expected number of recorded stays removed for the selected people. "
        "It uses the known simulated chance of an answer times the gain for each existing stay. "
        "The hindsight schedule maximizes this sum jointly across the year under the same monthly "
        "capacity and 90-day wait. It knows future stays, so it is an upper bound.", "",
    ]
    for w, name in enumerate(cfg.WORLDS):
        lines += [
            f"### {name} · {titles[w]}", "",
            f"The hindsight schedule reaches **{best[w]:.1f}**.", "",
            "| Rule | Lottery estimate | Truth | Loss against hindsight |",
            "| --- | ---: | ---: | ---: |",
        ]
        for i, rule in enumerate(rules):
            cells = " | ".join(summary(a[:, w, i]) for a in (estimates, truth, loss))
            lines.append(f"| {rule} | {cells} |")
        lines.append("")
    lines += [
        "## Names in common", "",
        "The average monthly number of shared names out of 100 compares lists for the same month "
        "in the same repeat. Each policy keeps its own call history. Pairwise counts can change "
        "even when the rules agree about who is at high risk.", "",
        "| Lists compared | A | B | C | D |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for i, j in combinations(range(n), 2):
        cells = " | ".join(summary(col) for col in overlap[:, :, i, j].T)
        lines.append(f"| {rules[i]} and {rules[j]} | {cells} |")
    lines += [
        "", "## How the benefit models compare", "",
        "Each learned rule averages the two models' predicted counts in each arm before ranking. "
        "The general version removes the gap split from the separate models. Its single model uses "
        "all 16 risk inputs, so differences reflect the whole input choice. "
        "Both use the same training lotteries. Neither sees the test outcomes. "
        "Entries are simulated stays avoided per 1,000 offers.", "",
        "| Rule | Prediction method | A | B | C | D |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for rule, indices in ((rules[5], (5, n, n+1)), (rules[6], (6, n+2, n+3))):
        for i, label in zip(indices, ("Equal blend", "Separate arm models", "One model with offer")):
            cells = " | ".join(summary(col) for col in truth[:, :, i].T)
            lines.append(f"| {rule} | {label} | {cells} |")
    lines += [
        "", "## How the comparison works", "",
        "- Models learn on training members through 2020. The 2022 test members never enter a fit. "
        "Spending and stay count use the previous 12 months. Spending breaks ties in stay count. "
        "Risk is the [boosted tree probability](risk.md). Risk × reach multiplies it by the chance "
        "of answering learned from offers in the training lottery.", "",
        "- Each rule starts in January with an empty call history and selects from all eligible "
        "test members, regardless of their inclusion in the evaluation lottery. An offer blocks "
        "the member for 90 days. A member can return on day 90. Recorded histories stay fixed.", "",
        "- After locking the seven lists, use the same original gap-aware predictions for all "
        "lottery estimates so the same selection always receives the same score. "
        "To estimate a list's effect, start with the two predicted counts for each selected "
        "member-month, control minus offer. For a control in the test lottery, add "
        "`8 × (observed stays − predicted control stays)`. For an offered member, subtract "
        "`8 × (observed stays − predicted offered stays)`. The weight is eight "
        "because each arm observes one eighth of eligible windows on average. Only about 150 of "
        "1,200 list entries per arm supply this correction. A few repeated stays can move the estimate substantially.", "",
        "- Average these corrected differences over the entire list and multiply by 1,000. "
        "Keep negative estimates. Only after all lists and lottery estimates are complete does the "
        "comparison use the hidden truth. See the [lottery design](../docs/lottery.md) and "
        "[frozen settings](../pipeline/settings.py).",
    ]
    (folder / "lists.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
