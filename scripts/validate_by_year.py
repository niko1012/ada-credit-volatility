from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error

from forecast_models import FEATURE_SETS, make_models


project_dir = Path(__file__).resolve().parents[1]
dataset_path = project_dir / "data" / "processed" / "monthly_dataset.csv"
dataset = pd.read_csv(dataset_path)

# Split by the year of the volatility being predicted.
target_month = pd.PeriodIndex(dataset["month"], freq="M") + 1
target = "next_month_realised_vol"
results = []

for year in range(2015, 2020):
    train = dataset.loc[target_month.year < year]
    validation = dataset.loc[target_month.year == year]

    for model_name, model in make_models().items():
        row = {
            "Year": year,
            "Model": model_name,
            "Train months": len(train),
            "Validation months": len(validation),
        }

        for label in ("B", "C"):
            features = FEATURE_SETS[label]
            model.fit(train[features], train[target])
            forecast = model.predict(validation[features])

            row[f"MAE_{label}"] = mean_absolute_error(validation[target], forecast)
            row[f"RMSE_{label}"] = np.sqrt(
                mean_squared_error(validation[target], forecast)
            )

        # A positive gain means the model with EBP had a lower error.
        row["MAE_gain"] = row["MAE_B"] - row["MAE_C"]
        row["RMSE_gain"] = row["RMSE_B"] - row["RMSE_C"]
        results.append(row)

results = pd.DataFrame(results)

output_path = project_dir / "results" / "yearly_validation.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
results.to_csv(output_path, index=False)

print(results.round(2).to_string(index=False))
print(f"\nSaved to {output_path.relative_to(project_dir)}")