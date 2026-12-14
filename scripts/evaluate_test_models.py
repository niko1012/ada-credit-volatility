from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error

from forecast_models import FEATURE_SETS, make_models


project_dir = Path(__file__).resolve().parents[1]
dataset = pd.read_csv(project_dir / "data" / "processed" / "monthly_dataset.csv")

# Refit on the training and validation periods before evaluating on the test set.
target_month = pd.PeriodIndex(dataset["month"], freq="M") + 1
train = dataset.loc[target_month < "2020-01"]
test = dataset.loc[(target_month >= "2020-01") & (target_month <= "2025-12")]

target = "next_month_realised_vol"
predictions = {"Persistence": test["realised_vol"]}

for label, features in FEATURE_SETS.items():
    for model_name, model in make_models().items():
        model.fit(train[features], train[target])
        predictions[f"{model_name} {label}"] = model.predict(test[features])

results = []
for name, forecast in predictions.items():
    results.append(
        {
            "Model": name,
            "MAE": mean_absolute_error(test[target], forecast),
            "RMSE": np.sqrt(mean_squared_error(test[target], forecast)),
        }
    )

print(f"Training observations: {len(train)}")
print(f"Test observations: {len(test)}")
print("\nTest results (January 2020 to December 2025)")
scores = pd.DataFrame(results)
print(scores.round(2).to_string(index=False))

# Save the observed volatility and all forecasts for each test month.
test_predictions = pd.DataFrame(predictions, index=test.index)
test_predictions.insert(0, "target_month", target_month[test.index].astype(str))
test_predictions.insert(1, "observed_volatility", test[target])

output_path = project_dir / "results" / "test_predictions.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
test_predictions.to_csv(output_path, index=False)

print(f"\nSaved {len(test_predictions)} monthly forecasts to {output_path.relative_to(project_dir)}")

# Save the full-precision scores used for the final comparison.
scores_path = project_dir / "results" / "test_scores.csv"
scores.to_csv(scores_path, index=False)
print(f"Saved to {scores_path.relative_to(project_dir)}")
