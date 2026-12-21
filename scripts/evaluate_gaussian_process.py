from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from forecast_models import FEATURE_SETS


project_dir = Path(__file__).resolve().parents[1]
data = pd.read_csv(project_dir / "data" / "processed" / "monthly_dataset.csv")

# Use the same target months as the initial validation.
target_month = pd.PeriodIndex(data["month"], freq="M") + 1

train = data.loc[target_month < "2015-01"]
validation = data.loc[
    (target_month >= "2015-01") & (target_month < "2020-01")
]

target = "next_month_realised_vol"

scores = {}

for label in ("B", "C"):
    features = FEATURE_SETS[label]

    # Fit the distance scale and noise level on the training data.
    model = make_pipeline(
        StandardScaler(),
        GaussianProcessRegressor(
            kernel=RBF() + WhiteKernel(),
            normalize_y=True,
        ),
    )

    model.fit(train[features], train[target])
    forecast = model.predict(validation[features])

    scores[label] = {
        "MAE": mean_absolute_error(validation[target], forecast),
        "RMSE": np.sqrt(mean_squared_error(validation[target], forecast)),
    }

results = pd.DataFrame.from_dict(scores, orient="index")
results.index.name = "Model"

results.loc["Gain (B - C)"] = results.loc["B"] - results.loc["C"]

output = project_dir / "results" / "gaussian_process_validation.csv"
output.parent.mkdir(parents=True, exist_ok=True)
results.to_csv(output)

print(f"Training months: {len(train)}")
print(f"Validation months: {len(validation)}")
print(results.round(3).to_string())