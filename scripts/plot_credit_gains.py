from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd


project_dir = Path(__file__).resolve().parents[1]
forecasts = pd.read_csv(project_dir / "results" / "test_predictions.csv")
dates = pd.to_datetime(forecasts["target_month"], format="%Y-%m")
observed = forecasts["observed_volatility"]

fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True)

for ax, model in zip(axes, ["Linear regression", "Neural network"]):
    error_b = forecasts[f"{model} B"] - observed
    error_c = forecasts[f"{model} C"] - observed
    gain = error_b.pow(2) - error_c.pow(2)

    ax.bar(dates, gain, width=22, color="#336689")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title(model, loc="left")
    ax.set_ylabel("Squared error gain")
    ax.margins(y=0.25)

    # Label the two months with the largest absolute impact in each panel.
    for index in gain.abs().nlargest(2).index:
        above_zero = gain.loc[index] > 0
        ax.annotate(
            dates.loc[index].strftime("%b %Y"),
            xy=(dates.loc[index], gain.loc[index]),
            xytext=(0, 4 if above_zero else -4),
            textcoords="offset points",
            ha="center",
            va="bottom" if above_zero else "top",
            fontsize=9,
        )

axes[-1].xaxis.set_major_locator(mdates.YearLocator())
axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
axes[-1].set_xlabel("Forecast target month")
fig.suptitle("Monthly change in squared forecast error from adding the EBP")
fig.tight_layout()

output_path = project_dir / "figures" / "monthly_credit_gains.png"
output_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(output_path, dpi=200, bbox_inches="tight")
plt.close(fig)

print(f"Saved to {output_path.relative_to(project_dir)}")