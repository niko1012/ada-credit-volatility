from pathlib import Path

import numpy as np
import pandas as pd


project_dir = Path(__file__).resolve().parents[1]
raw_dir = project_dir / "data" / "raw"
output_path = project_dir / "data" / "processed" / "monthly_dataset.csv"

# Calculate annualised realised volatility from daily S&P 500 returns.
sp500 = pd.read_csv(raw_dir / "sp500.csv", parse_dates=["Date"])
sp500 = sp500.sort_values("Date")
sp500["daily_return"] = sp500["Close"].pct_change(fill_method=None)
sp500["month"] = sp500["Date"].dt.to_period("M")
realised_vol = sp500.groupby("month")["daily_return"].std() * np.sqrt(252) * 100
# Limit floating-point differences across platforms before shifting the target.
realised_vol = realised_vol.round(6)

# Use the closing VIX value from the last trading day of each month.
vix = pd.read_csv(raw_dir / "vix.csv")
vix["DATE"] = pd.to_datetime(vix["DATE"], format="%m/%d/%Y")
vix = vix.sort_values("DATE")
vix["month"] = vix["DATE"].dt.to_period("M")
vix_month_end = vix.groupby("month")["CLOSE"].last()

# Assign each EBP observation to the following calendar month.
credit = pd.read_csv(raw_dir / "ebp.csv", parse_dates=["date"])
credit["month"] = credit["date"].dt.to_period("M") + 1
ebp_lag1 = credit.set_index("month")["ebp"]

# Align the predictors and the next month's target on a monthly calendar.
months = pd.period_range("1990-01", "2025-12", freq="M", name="month")
monthly = pd.DataFrame(index=months)
monthly["realised_vol"] = realised_vol
monthly["vix"] = vix_month_end
monthly["ebp_lag1"] = ebp_lag1
monthly["next_month_realised_vol"] = monthly["realised_vol"].shift(-1)

# December 2025 provides the last target, for the November 2025 forecast.
dataset = monthly.iloc[:-1]

missing = dataset.isna().sum()
if missing.any():
    raise ValueError(f"Missing values in the monthly dataset:\n{missing}")

output_path.parent.mkdir(parents=True, exist_ok=True)
dataset.to_csv(output_path)

print(f"Saved to: {output_path.relative_to(project_dir)}")
print(f"Forecast months: {dataset.index.min()} to {dataset.index.max()}")
print(f"Number of rows: {len(dataset)}")
print(dataset.head(3).round(2).to_string())