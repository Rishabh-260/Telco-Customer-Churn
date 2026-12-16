import pandas as pd
from sklearn.pipeline import Pipeline

from .modeling import TEST_SIZE


def log_experiments(metrics: pd.DataFrame, models: dict[str, Pipeline], tracking_uri: str) -> None:
    """Log only the pipelines fitted on the training split and their holdout metrics."""
    try:
        import mlflow.sklearn
    except ImportError as exc:
        raise ImportError('Install MLflow support with pip install -e ".[mlflow]"') from exc

    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment("telco-customer-churn")
    for row in metrics.to_dict(orient="records"):
        name = row.pop("model")
        model = models[name]
        with mlflow.start_run(run_name=name):
            mlflow.log_params(
                {
                    **model[-1].get_params(),
                    "model": name,
                    "test_size": TEST_SIZE,
                    "test_rows": row.pop("test_rows"),
                    "threshold": row.pop("threshold"),
                }
            )
            mlflow.log_metrics(row)
            # Skops checks the fitted imputer's dtype and the forest's tree objects.
            trusted_types = ["numpy.dtype"]
            if name == "random_forest":
                trusted_types.append("sklearn.tree._tree.Tree")
            mlflow.sklearn.log_model(model, name="model", skops_trusted_types=trusted_types)
