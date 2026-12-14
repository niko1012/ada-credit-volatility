from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error

from forecast_models import FEATURE_SETS, make_models


project_dir = Path(__file__).resolve().parents[1]
dataset_path = project_dir / "data" / "processed" / "monthly_dataset.csv"
dataset = pd.read_csv(dataset_path)

# Match the linear models' split by the month being predicted.
dataset["target_month"] = pd.PeriodIndex(dataset["month"], freq="M") + 1
train = dataset.loc[dataset["target_month"] < "2015-01"]
validation = dataset.loc[
    (dataset["target_month"] >= "2015-01")
    & (dataset["target_month"] < "2020-01")
]

target = "next_month_realised_vol"

results = []
for name, features in FEATURE_SETS.items():
    model = make_models()["Neural network"]
    model.fit(train[features], train[target])
    forecast = model.predict(validation[features])
    results.append(
        {
            "Model": name,
            "MAE": mean_absolute_error(validation[target], forecast),
            "RMSE": np.sqrt(mean_squared_error(validation[target], forecast)),
        }
    )

print(f"Training observations: {len(train)}")
print(f"Validation observations: {len(validation)}")
print("\nNeural network validation results (January 2015 to December 2019)")
print(pd.DataFrame(results).round(2).to_string(index=False))
