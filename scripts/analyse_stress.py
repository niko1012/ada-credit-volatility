from pathlib import Path

import pandas as pd


root = Path(__file__).resolve().parents[1]

vix = pd.read_csv(root / "data/raw/vix.csv")
test = pd.read_csv(root / "results/test_predictions.csv")

# Use the highest daily close in the month before each target month.
dates = pd.to_datetime(vix["DATE"], format="%m/%d/%Y")

monthly_peak = vix.groupby(dates.dt.to_period("M"))["CLOSE"].max()

target = pd.PeriodIndex(test["target_month"], freq="M")

test["vix_peak"] = monthly_peak.reindex(target - 1).to_numpy()

# Check that all test months are available.
expected = pd.period_range("2020-01", "2025-12", freq="M")

if not target.sort_values().equals(expected) or test.isna().any().any():
    raise ValueError("Expected 72 complete test months from 2020 to 2025.")

# Check how much the two largest neural network gains affect the results.
exceptional = test["target_month"].isin(["2020-04", "2025-05"])

rows = []

for threshold in (35, 40):

    stress = test["vix_peak"] > threshold

    groups = {
        "Normal": test.loc[~stress],
        "Stress": test.loc[stress],
        "Stress excl. two": test.loc[stress & ~exceptional],
    }

    for model in ("Linear regression", "Neural network"):

        for group, months in groups.items():

            observed = months["observed_volatility"]

            error_b = (months[f"{model} B"] - observed).abs()
            error_c = (months[f"{model} C"] - observed).abs()

            rows.append({
                "Threshold": threshold,
                "Model": model,
                "Group": group,
                "Months": len(months),
                "MAE_B": error_b.mean(),
                "MAE_C": error_c.mean(),
                "MAE_gain_pct": 100 * (1 - error_c.mean() / error_b.mean()),
                "RMSE_gain": (
                    error_b.pow(2).mean() ** 0.5
                    - error_c.pow(2).mean() ** 0.5
                ),
                "Wins": (error_c < error_b).sum(),
            })

results = pd.DataFrame(rows)

results.to_csv(root / "results/stress_analysis.csv", index=False)

print(results.round(2).to_string(index=False))