import argparse
from pathlib import Path

from .analysis import segment_churn
from .data import load_and_clean
from .modeling import evaluate_models, score_customers


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Analyze telecom churn and score customers.")
    parser.add_argument(
        "--input", type=Path, default="data/raw/Telco-Customer-Churn.csv", help="Source customer CSV"
    )
    parser.add_argument(
        "--output-dir", type=Path, default="reports/generated", help="Directory for the three CSV reports"
    )
    parser.add_argument(
        "--load-postgres", action="store_true", help="Refresh PostgreSQL tables using TELCO_DATABASE_URL"
    )
    parser.add_argument("--tracking-uri", help="Log the two evaluated models to this MLflow URI")
    return parser


def run(
    input_path: str | Path,
    output_dir: str | Path,
    *,
    load_postgres: bool = False,
    tracking_uri: str | None = None,
) -> None:
    customers = load_and_clean(input_path)
    segments = segment_churn(customers)
    metrics, models = evaluate_models(customers)
    scores = score_customers(customers, models["logistic_regression"])

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    segments.to_csv(output_dir / "segment_churn.csv", index=False)
    metrics.to_csv(output_dir / "model_metrics.csv", index=False)
    scores.to_csv(output_dir / "customer_predictions.csv", index=False)

    churned = customers["Churn"].eq("Yes").sum()
    print(f"{len(customers):,} customers, {churned:,} churned ({churned / len(customers):.2%})")
    for row in metrics.itertuples():
        print(
            f"{row.model} ({row.test_rows:,} test rows): ROC AUC {row.roc_auc:.3f}, recall {row.recall:.2%}"
        )
    print(
        f"{scores['predicted_churn'].sum():,} flagged customers, "
        f"${scores['estimated_monthly_charges_at_risk'].sum():,.2f} in monthly charges at risk"
    )
    print(f"Wrote three CSV reports to {output_dir.resolve()}")

    if load_postgres:
        from .database import load_to_postgres

        load_to_postgres(customers, scores)
        print("Refreshed PostgreSQL tables.")
    if tracking_uri:
        from .mlflow_tracking import log_experiments

        log_experiments(metrics, models, tracking_uri)
        print("Logged both models to MLflow.")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        run(args.input, args.output_dir, load_postgres=args.load_postgres, tracking_uri=args.tracking_uri)
    except (FileNotFoundError, ValueError, ImportError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
