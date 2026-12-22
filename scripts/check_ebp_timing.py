"""Exploratory timing check. Run after scripts/build_monthly_dataset.py.

The EBP dated t is a hypothetical input for forecasting t+1 at the end of t.
The Fed releases it later. Both credit series use the same revised snapshot.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from forecast_models import FEATURE_SETS, make_models


root = Path(__file__).resolve().parents[1]
data = pd.read_csv(root / "data/processed/monthly_dataset.csv")
origin = pd.PeriodIndex(data["month"], freq="M")
target_month = origin + 1
target = "next_month_realised_vol"

# Match by calendar month, including the final forecast in November 2025.
credit = pd.read_csv(root / "data/snapshots/ebp.csv", parse_dates=["date"])
credit.index = credit["date"].dt.to_period("M")
ebp = credit["ebp"]
data["ebp_current"] = ebp.loc[origin].to_numpy()
np.testing.assert_allclose(data["ebp_lag1"], ebp.loc[origin - 1].to_numpy())
if data.isna().any().any() or not origin.equals(pd.period_range("1990-01", "2025-11", freq="M")):
    raise ValueError("Expected 431 complete monthly observations in chronological order.")

features = {
    "B (no EBP)": FEATURE_SETS["B"],
    "C (lagged)": FEATURE_SETS["C"],
    "C0 (hypothetical)": FEATURE_SETS["B"] + ["ebp_current"],
}

# Repeat the original network over the same ten seeds as the sensitivity study.
# The linear regression is deterministic, so it needs just one fit per input set.
rows = []
for period, start, end in [
    ("Validation", "2015-01", "2019-12"),
    ("Test", "2020-01", "2025-12"),
]:
    train = data.loc[target_month < start]
    sample = data.loc[(target_month >= start) & (target_month <= end)]
    for name in ("Linear regression", "Neural network"):
        seeds = range(42, 52) if name == "Neural network" else [None]
        for seed in seeds:
            for label, columns in features.items():
                model = make_models()[name]
                if seed is not None:
                    model.set_params(mlpregressor__random_state=seed)
                model.fit(train[columns], train[target])
                errors = model.predict(sample[columns]) - sample[target].to_numpy()
                rows.append({
                    "Period": period,
                    "Model": name,
                    "Seed": seed,
                    "Inputs": label,
                    "Train": len(train),
                    "Months": len(sample),
                    "MAE": np.abs(errors).mean(),
                    "RMSE": np.sqrt(np.mean(errors**2)),
                })

scores = pd.DataFrame(rows)
scores["Seed"] = scores["Seed"].astype("Int64")
original = scores.loc[scores["Seed"].isna() | (scores["Seed"] == 42)]
print("Original configuration")
print(original.round(3).to_string(index=False))

network = scores.loc[scores["Model"] == "Neural network"]
print("\nNumber of seeds with lower error using the hypothetical current EBP (out of 10)")
for period, group in network.groupby("Period", sort=False):
    for metric in ("MAE", "RMSE"):
        paired = group.pivot(index="Seed", columns="Inputs", values=metric)
        for baseline in ("B (no EBP)", "C (lagged)"):
            wins = (paired["C0 (hypothetical)"] < paired[baseline]).sum()
            print(f"{period} {metric} vs {baseline}: {wins}/10")

output = root / "results/ebp_timing.csv"
output.parent.mkdir(exist_ok=True)
scores.to_csv(output, index=False)

