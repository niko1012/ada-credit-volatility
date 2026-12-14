from sklearn.linear_model import LinearRegression
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


FEATURE_SETS = {
    "A": ["realised_vol"],
    "B": ["realised_vol", "vix"],
    "C": ["realised_vol", "vix", "ebp_lag1"],
}


def make_models():
    """Create fresh models for one training period and predictor set."""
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

    return {
        "Linear regression": LinearRegression(),
        "Neural network": network,
    }