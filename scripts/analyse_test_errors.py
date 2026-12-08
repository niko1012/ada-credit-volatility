from pathlib import Path

import pandas as pd


project_dir = Path(__file__).resolve().parents[1]
forecasts = pd.read_csv(project_dir / "results" / "test_predictions.csv")
observed = forecasts["observed_volatility"]

for model in ("Linear regression", "Neural network"):
    error_b = forecasts[f"{model} B"] - observed
    error_c = forecasts[f"{model} C"] - observed

    # Positive gains mean that adding the EBP reduced the error.
    absolute_gain = error_b.abs() - error_c.abs()
    squared_gain = error_b.pow(2) - error_c.pow(2)

    monthly = forecasts[["target_month", "observed_volatility"]].copy()
    monthly["absolute_error_B"] = error_b.abs()
    monthly["absolute_error_C"] = error_c.abs()
    monthly["squared_error_gain"] = squared_gain

    # Rank months by their impact on the difference in mean squared error.
    largest_impacts = squared_gain.abs().nlargest(5).index

    print(f"\n{model}")
    print(f"Months improved: {(absolute_gain > 0).sum()} / {len(monthly)}")
    print(f"Months worsened: {(absolute_gain < 0).sum()} / {len(monthly)}")
    print(f"Months tied: {(absolute_gain == 0).sum()} / {len(monthly)}")
    print(f"Mean squared error gain: {squared_gain.mean():.2f}")
    print("Five largest monthly impacts on squared error")
    print(monthly.loc[largest_impacts].round(2).to_string(index=False))