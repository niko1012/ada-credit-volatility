from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error

from forecast_models import FEATURE_SETS, make_models


project_dir = Path(__file__).resolve().parents[1]
data = pd.read_csv(project_dir / "data" / "processed" / "monthly_dataset.csv")
target_month = pd.PeriodIndex(data["month"], freq="M") + 1

train = data.loc[target_month < "2015-01"]
validation = data.loc[(target_month >= "2015-01") & (target_month < "2020-01")]

target = "next_month_realised_vol"

# Vary one setting at a time around the original network.
settings = [(8, 1.0), (4, 1.0), (16, 1.0), (8, 0.1), (8, 10.0)]

rows = []

for width, alpha in settings:
    for seed in range(42, 52):

        row = {"neurons": width, "alpha": alpha, "seed": seed}

        for label in ("B", "C"):
            features = FEATURE_SETS[label]
            model = make_models()["Neural network"]

            model.set_params(
                mlpregressor__hidden_layer_sizes=(width,),
                mlpregressor__alpha=alpha,
                mlpregressor__random_state=seed,
            )

            model.fit(train[features], train[target])

            fitted = model.predict(train[features])
            forecast = model.predict(validation[features])

            row[f"train_MAE_{label}"] = mean_absolute_error(
                train[target], fitted
            )

            row[f"MAE_{label}"] = mean_absolute_error(
                validation[target], forecast
            )

            row[f"RMSE_{label}"] = np.sqrt(
                mean_squared_error(validation[target], forecast)
            )

        row["MAE_gain"] = row["MAE_B"] - row["MAE_C"]
        row["RMSE_gain"] = row["RMSE_B"] - row["RMSE_C"]

        rows.append(row)

results = pd.DataFrame(rows)

output = project_dir / "results" / "network_sensitivity.csv"
output.parent.mkdir(parents=True, exist_ok=True)
results.to_csv(output, index=False)

print("Original configuration and seed")
print(results.iloc[0].round(3).to_string())

print("\nMedian gains and number of improvements out of 10 seeds")

summary = results.groupby(["neurons", "alpha"], sort=False).agg(
    MAE_gain=("MAE_gain", "median"),
    RMSE_gain=("RMSE_gain", "median"),
    MAE_wins=("MAE_gain", lambda x: (x > 0).sum()),
    RMSE_wins=("RMSE_gain", lambda x: (x > 0).sum()),
)

print(summary.round(3).to_string())

print("\nMedian training and validation MAE")

columns = ["train_MAE_B", "MAE_B", "train_MAE_C", "MAE_C"]

print(
    results.groupby(["neurons", "alpha"], sort=False)[columns]
    .median()
    .round(3)
)