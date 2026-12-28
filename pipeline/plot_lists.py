"""Compare lottery estimates with the known effects in the four simulations."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
import numpy as np

import settings as cfg


def plot(path, estimate, truth):
    estimates, truths = estimate.mean(axis=0), truth.mean(axis=0)
    ink, muted = "#162F42", "#506574"
    orange, teal = "#BC4D12", "#00736B"
    titles = {
        "A": "More gain with more prior stays",
        "B": "More gain with a drug gap",
        "C": "Calls have no effect",
        "D": "No gain after a stay, more for drug gaps otherwise",
    }
    # Share the scale and preserve negative estimates, including in the null world.
    low = min(0, estimates.min(), truths.min())
    high = max(0, estimates.max(), truths.max())
    pad = max(high - low, 1) * .05
    ticks = MaxNLocator(nbins=5).tick_values(low, high)
    ticks = ticks[(ticks >= low - pad / 2) & (ticks <= high + pad / 2)]
    labels = [rule.replace(", ", ",\n") for rule in cfg.RULES]
    heights = np.array([1 + .65 * label.count("\n") for label in labels])
    y = heights.sum() - heights.cumsum() + heights / 2
    fig, axes = plt.subplots(2, 2, figsize=(15.5, 11.5), facecolor="white")
    fig.subplots_adjust(left=.14, right=.87, bottom=.12, top=.748, hspace=.73, wspace=.93)
    fig.text(.04, .937, f"Hospital stays avoided per {cfg.SCALE:,} call offers",
             color=ink, fontsize=23, weight="bold")
    fig.text(.04, .893, f"Simulated effects on made-up members   •   {cfg.TEST_YEAR} test group   •   "
             f"{cfg.CALLS} offers per month   •   {cfg.WAIT_DAYS} days between offers",
             color=muted, fontsize=12)
    fig.legend(handles=[
        Line2D([], [], marker="D", markersize=6, linestyle="", color=orange,
               label="Lottery estimate"),
        Line2D([], [], marker="o", markersize=10, linestyle="", markeredgewidth=2,
               markerfacecolor="white", color=teal, label="Simulation truth"),
    ], loc="upper right", bbox_to_anchor=(.975, .97), ncol=2, frameon=False,
        fontsize=12, labelcolor=ink, handletextpad=.35, columnspacing=1.0)

    for ax, world, est, actual in zip(axes.flat, cfg.WORLDS, estimates, truths):
        ax.set_title(f"{world}    {titles[world]}", loc="left", x=-.40,
                     pad=39, color=ink, fontsize=15, weight="bold")
        ax.set_xlim(low - pad, high + pad)
        ax.set_xticks(ticks)
        ax.set_ylim(0, heights.sum())
        ax.set_yticks(y, labels, color=ink, fontsize=11, va="center")
        ax.tick_params(axis="x", colors=muted, labelsize=10, length=0, pad=6)
        ax.tick_params(axis="y", length=0, pad=10)
        ax.spines[:].set_visible(False)
        ax.grid(axis="x", color="#DFE6E9", linewidth=.9)
        ax.axvline(0, color="#8FA5B0", linewidth=1)
        ax.hlines(y, est, actual, color="#AABBC3", linewidth=2)
        # The smaller diamond stays visible inside the ring when the means agree.
        ax.scatter(actual, y, s=102, facecolor="white", edgecolor=teal, linewidth=2, zorder=3)
        ax.scatter(est, y, s=30, marker="D", color=orange, edgecolor="white", linewidth=.5, zorder=4)
        for x, name, color, series in ((1.21, "Estimate", orange, est), (1.39, "Truth", teal, actual)):
            ax.text(x, 1.04, name, transform=ax.transAxes, ha="right",
                    color=color, fontsize=10, weight="bold")
            for row, value in zip(y, series):
                ax.text(x, row, f"{value:z.1f}", transform=ax.get_yaxis_transform(),
                        ha="right", va="center", fontsize=11, color=color)

    coverage = cfg.QUANTILES[1] - cfg.QUANTILES[0]
    fig.text(.04, .038, f"Means across {cfg.REPEATS:,} repeats. See lists.md for {coverage:.0%} repeat intervals. "
             "Negative lottery estimates can occur by chance. The simulation cannot establish real call effects.",
             color=muted, fontsize=10.5)
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)
