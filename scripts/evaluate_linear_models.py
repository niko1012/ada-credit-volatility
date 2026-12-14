from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error

from forecast_models import FEATURE_SETS, make_models


project_dir = Path(__file__).resolve().parents[1]
dataset_path = project_dir / "data" / "processed" / "monthly_dataset.csv"
dataset = pd.read_csv(dataset_path)

# Split by the month being predicted.
target_month = pd.PeriodIndex(dataset["month"], freq="M") + 1
train = dataset.loc[target_month < "2015-01"]
validation = dataset.loc[(target_month >= "2015-01") & (target_month < "2020-01")]

target = "next_month_realised_vol"

# Persistence predicts that next month's volatility equals this month's.
predictions = {"Persistence": validation["realised_vol"]}

for label, features in FEATURE_SETS.items():
    model = make_models()["Linear regression"]
    model.fit(train[features], train[target])
    predictions[f"Linear regression {label}"] = model.predict(validation[features])

results = []
for name, forecast in predictions.items():
    results.append(
        {
            "Model": name,
            "MAE": mean_absolute_error(validation[target], forecast),
            "RMSE": np.sqrt(mean_squared_error(validation[target], forecast)),
        }
    )

print(f"Training observations: {len(train)}")
print(f"Validation observations: {len(validation)}")
print("\nValidation results (January 2015 to December 2019)")
print(pd.DataFrame(results).round(2).to_string(index=False))
