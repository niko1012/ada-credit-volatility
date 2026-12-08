from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


project_dir = Path(__file__).resolve().parents[1]
dataset = pd.read_csv(project_dir / "data" / "processed" / "monthly_dataset.csv")

# Refit on the training and validation periods before evaluating on the test set.
target_month = pd.PeriodIndex(dataset["month"], freq="M") + 1
train = dataset.loc[target_month < "2020-01"]
test = dataset.loc[(target_month >= "2020-01") & (target_month <= "2025-12")]

target = "next_month_realised_vol"
feature_sets = {
    "A": ["realised_vol"],
    "B": ["realised_vol", "vix"],
    "C": ["realised_vol", "vix", "ebp_lag1"],
}

predictions = {"Persistence": test["realised_vol"]}

for label, features in feature_sets.items():
    linear = LinearRegression()
    linear.fit(train[features], train[target])
    predictions[f"Linear regression {label}"] = linear.predict(test[features])

    # Keep the network settings used on the validation period.
    network = make_pipeline(
        StandardScaler(),
        MLPRegressor(
            hidden_layer_sizes=(8,),
            activation="relu",
            solver="lbfgs",
            alpha=1.0,
            max_iter=2000,
            random_state=42,
        ),
    )
    network.fit(train[features], train[target])
    predictions[f"Neural network {label}"] = network.predict(test[features])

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
print(pd.DataFrame(results).round(2).to_string(index=False))

# Save the observed volatility and all forecasts for each test month.
test_predictions = pd.DataFrame(predictions, index=test.index)
test_predictions.insert(0, "target_month", target_month[test.index].astype(str))
test_predictions.insert(1, "observed_volatility", test[target])

output_path = project_dir / "results" / "test_predictions.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
test_predictions.to_csv(output_path, index=False)

print(f"\nSaved {len(test_predictions)} monthly forecasts to {output_path.relative_to(project_dir)}")