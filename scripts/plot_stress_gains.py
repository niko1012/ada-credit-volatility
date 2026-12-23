from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter


root = Path(__file__).resolve().parents[1]
results = pd.read_csv(root / "results" / "stress_analysis.csv")

groups = ["Normal", "Stress", "Stress excl. two"]

labels = [
    "Normal",
    "Stress",
    "Stress excluding\nApr 2020 and May 2025",
]

models = {
    "Linear regression": "#205984",
    "Neural network": "#B54B23",
}

fig, axes = plt.subplots(2, 1, figsize=(10, 6.8), sharex=True)

fig.subplots_adjust(
    left=0.25, right=0.97, top=0.81, bottom=0.16, hspace=0.36
)

for ax, threshold in zip(axes, [35, 40]):

    panel = results.loc[results["Threshold"] == threshold]

    gains = panel.pivot(
        index="Group",
        columns="Model",
        values="MAE_gain_pct",
    )

    counts = panel.groupby("Group")["Months"].first()

    # Keep the same horizontal scale for both thresholds.
    ax.set_title(
        f"Previous month's highest daily VIX close > {threshold}",
        loc="left",
        fontsize=11,
        fontweight="bold",
        pad=8,
    )

    ax.set_xlim(-16, 27)
    ax.set_xticks(range(-10, 26, 5))
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))

    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#E1E6EA", linewidth=0.8)
    ax.axvline(0, color="#44505B", linewidth=1.0)

    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=6)

    positions = [2, 1, 0]

    row_labels = [
        f"{label} (n={counts[group]})"
        for label, group in zip(labels, groups)
    ]

    ax.set_yticks(positions, labels=row_labels)

    for (model, colour), offset in zip(models.items(), [0.18, -0.18]):

        y = [position + offset for position in positions]

        bars = ax.barh(
            y,
            gains.loc[groups, model],
            height=0.30,
            color=colour,
            label=model,
        )

        ax.bar_label(
            bars,
            fmt="%+.2f%%",
            padding=4,
            fontsize=9,
            color=colour,
        )

fig.suptitle(
    "Does adding the EBP reduce forecast errors?",
    fontsize=16,
    fontweight="bold",
    y=0.98,
)

handles, names = axes[0].get_legend_handles_labels()

fig.legend(
    handles,
    names,
    loc="upper center",
    bbox_to_anchor=(0.5, 0.93),
    ncol=2,
    frameon=False,
)

axes[1].set_xlabel(
    "Relative reduction in MAE from adding the EBP",
    labelpad=8,
)

fig.text(
    0.5,
    0.025,
    "Positive values indicate lower error.  "
    "n counts forecast months from January 2020 to December 2025.",
    ha="center",
    fontsize=9,
    color="#44505B",
)

output = root / "figures" / "stress_gains.png"
output.parent.mkdir(parents=True, exist_ok=True)

fig.savefig(output, dpi=220, bbox_inches="tight")
plt.close(fig)

print(f"Saved to {output.relative_to(root)}")